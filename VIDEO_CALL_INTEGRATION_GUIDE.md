# 🎥 Video Call Integration Guide - LearnXChange

## Overview
This guide documents the complete integration of **Jitsi Meet video calling** into the LearnXChange Learning Calendar system.

---

## ✅ What Has Been Implemented

### 1. **Database Changes**
- Added `meeting_room_name` field to store unique Jitsi room identifiers
- Added `meeting_link` field to store full Jitsi meeting URLs
- Automatic generation of unique room names on session creation

### 2. **Backend Implementation**

#### **Models** (`users/models_sessions.py`)
- `meeting_room_name`: CharField for unique room identifier
- `meeting_link`: URLField for full Jitsi URL
- `can_join_video_call` property: Checks if user can join (10 min before start)
- `is_ongoing` property: Checks if session is currently active
- `generate_meeting_room_name()`: Creates unique room names

#### **Views** (`users/views_sessions.py`)
- `session_join_video(pk)`: Renders video call page with Jitsi embed
- `session_end_video(pk)`: Handles call termination and completion
- `session_video_status(pk)`: AJAX endpoint for real-time status checks

#### **URLs** (`users/urls_sessions.py`)
```python
/sessions/<id>/join/                    # Join video call
/sessions/<id>/end/                     # End video call
/api/sessions/<id>/video-status/        # Check call availability
```

### 3. **Frontend Implementation**

#### **Templates Created**
1. **`video_call.html`**: Full-screen Jitsi Meet interface
   - Embedded Jitsi Meet iframe
   - Custom header with session info
   - End call button with completion prompt
   - Loading screen with spinner
   - Auto-cleanup on page unload

2. **`end_video_call.html`**: Call termination page
   - Option to mark session as completed
   - Confirmation dialog
   - Return to session detail

#### **Templates Updated**
1. **`session_detail.html`**
   - "Join Video Call" button (shows 10 min before start)
   - Real-time status checking via AJAX
   - Animated pulse effect on video button
   - Status message for unavailable calls

2. **`calendar.html`**
   - "Join Call" button on upcoming session cards
   - Automatic visibility based on time
   - Checks all sessions every 30 seconds

### 4. **JavaScript Features**
- Real-time video call availability checking
- Auto-refresh every 30 seconds
- Jitsi Meet External API integration
- Event listeners for join/leave/close
- Automatic cleanup and navigation
- Loading state management

---

## 🎯 Key Features

### ✅ Automatic Meeting Link Generation
- Unique room names: `LearnXChange_Session_{id}_{username}`
- Generated automatically on session creation
- Format: `https://meet.jit.si/{room_name}`

### ✅ Time-Based Access Control
- Video call available **10 minutes before** session start
- Accessible until session end time
- Real-time button visibility updates

### ✅ Security & Permissions
- Only session participants can join
- 403 Forbidden for unauthorized users
- Session validation on every request

### ✅ User Experience
- Full-screen video interface
- Custom branding and colors
- Loading screens and animations
- Prejoin page enabled (audio/video check)
- Display names from user profiles

### ✅ Session Management
- Option to mark as completed after call
- Notifications to other participant
- Can rejoin if needed
- Automatic navigation on call end

---

## 📋 Migration Instructions

### Step 1: Run Database Migration
```bash
python manage.py migrate users 0014_learningsession_video_call_fields
```

### Step 2: Generate Meeting Links for Existing Sessions
```python
python manage.py shell
```

```python
from users.models import LearningSession

# Update all existing sessions without meeting links
sessions = LearningSession.objects.filter(meeting_room_name__isnull=True)
for session in sessions:
    session.save()  # This will trigger automatic generation
    print(f"✓ Generated link for: {session.topic}")
```

### Step 3: Test the Integration
1. Create a new learning session
2. Wait until 10 minutes before start time (or adjust system time for testing)
3. Click "Join Video Call" button
4. Test video/audio functionality
5. End call and mark as completed

---

## 🔧 Configuration Options

### Jitsi Meet Settings (in `video_call.html`)
```javascript
configOverwrite: {
    startWithAudioMuted: false,        // Start with mic on
    startWithVideoMuted: false,        // Start with camera on
    prejoinPageEnabled: true,          // Show prejoin page
    enableWelcomePage: false,          // Skip welcome page
    disableDeepLinking: true,          // Disable mobile app prompts
}
```

### Toolbar Customization
The toolbar includes: microphone, camera, screen sharing, chat, recording, settings, and more. Customize in the `interfaceConfigOverwrite` section.

### Time Window Adjustment
To change the "10 minutes before" window, edit `models_sessions.py`:
```python
time_before_start = timedelta(minutes=10)  # Change this value
```

---

## 🎨 UI Customization

### Video Button Styling
The green gradient button with pulse animation can be customized in the `<style>` sections:
```css
.btn-video {
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
}
```

### Video Interface Colors
Update the `video_call.html` template:
```css
.video-container {
    background: #1a1a1a;  /* Dark background */
}
```

---

## 🔗 Integration Points

### Chat System Integration
Add video call button to chat interface:
```html
<a href="{% url 'session_join_video' session.pk %}" 
   class="btn btn-video">
    <i class="fas fa-video"></i> Join Video Call
</a>
```

### Notification Integration
Video call links are automatically included in:
- Session creation notifications
- Session reminder notifications
- Session update notifications

### Progress Tracker Integration
Video calls automatically update session status to "completed" when marked by users.

---

## 📱 Mobile Compatibility

Jitsi Meet is fully responsive and works on:
- ✅ Desktop browsers (Chrome, Firefox, Safari, Edge)
- ✅ Mobile browsers (iOS Safari, Android Chrome)
- ✅ Jitsi Meet mobile apps (optional)

---

## 🔒 Security Considerations

1. **Room Name Uniqueness**: Uses UUID to prevent collisions
2. **Access Control**: Server-side validation on every request
3. **HTTPS Required**: Jitsi Meet requires HTTPS in production
4. **No Recording by Default**: Users must explicitly enable recording
5. **Participant Validation**: Only matched users can join

---

## 🐛 Troubleshooting

### Video Call Button Not Appearing
- Check system time is within 10 minutes of session start
- Verify session status is "upcoming"
- Check browser console for AJAX errors

### Jitsi Meet Not Loading
- Ensure internet connection is active
- Check if `meet.jit.si` is accessible
- Verify HTTPS is enabled in production

### Permission Errors
- Confirm user is session creator or participant
- Check session hasn't been cancelled
- Verify user is logged in

---

## 🚀 Future Enhancements

Potential improvements:
1. **Custom Jitsi Server**: Host your own Jitsi instance
2. **Recording Storage**: Save session recordings to cloud storage
3. **Attendance Tracking**: Automatically track who joined and for how long
4. **Screen Sharing Analytics**: Track when screen sharing was used
5. **Breakout Rooms**: Support for group learning sessions
6. **Waiting Room**: Add waiting room for scheduled sessions
7. **Calendar Reminders**: Email/SMS with video call links

---

## 📞 Support

For issues or questions:
1. Check the Django logs: `python manage.py runserver`
2. Check browser console for JavaScript errors
3. Verify Jitsi Meet API is loading correctly
4. Test with different browsers

---

## ✨ Summary

The video call integration is now **fully functional** and includes:
- ✅ Automatic meeting link generation
- ✅ Time-based access control (10 min before start)
- ✅ Full-screen Jitsi Meet interface
- ✅ Real-time button visibility
- ✅ Session completion workflow
- ✅ Mobile-responsive design
- ✅ Security and permissions
- ✅ Notifications and tracking

**Ready to use!** 🎉

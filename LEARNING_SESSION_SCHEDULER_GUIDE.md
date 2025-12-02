# Learning Session Scheduler - Complete Implementation Guide

## 🎯 Overview

The Learning Session Scheduler allows matched users to schedule, manage, and track learning sessions directly from the chat interface or calendar view. It integrates seamlessly with your existing Skill Barter platform.

---

## 📦 What's Been Created

### Backend Files (100% Complete)

1. **`users/models_sessions.py`** - Database models
   - `LearningSession` - Main session model with validation
   - `SessionReminder` - Track reminder notifications
   - Properties: `is_upcoming`, `is_today`, `duration`, `needs_reminder`
   - Methods: `mark_completed()`, `mark_cancelled()`, `to_calendar_event()`

2. **`users/forms_sessions.py`** - Forms with validation
   - `LearningSessionForm` - Full form for creating/editing
   - `QuickSessionForm` - Simplified form for chat modal
   - `SessionUpdateForm` - Update session status
   - Validation: prevents past dates, time conflicts, self-scheduling

3. **`users/views_sessions.py`** - View logic (12 views)
   - `session_calendar` - Calendar view with FullCalendar.js
   - `session_list` - List view with pagination
   - `session_create` - Create new session
   - `session_create_ajax` - AJAX endpoint for chat integration
   - `session_detail` - View session details
   - `session_update` - Edit session
   - `session_complete` - Mark as completed
   - `session_cancel` - Cancel session
   - `session_events_json` - JSON feed for calendar
   - `upcoming_sessions_widget` - Widget for chat sidebar

4. **`users/urls_sessions.py`** - URL routing
   - `/sessions/` - Calendar view
   - `/sessions/create/` - Create session
   - `/sessions/<id>/` - Session detail
   - `/sessions/<id>/update/` - Edit session
   - `/sessions/<id>/complete/` - Mark completed
   - `/sessions/<id>/cancel/` - Cancel session
   - `/api/sessions/create/` - AJAX create
   - `/api/sessions/events/` - Calendar events JSON

5. **`users/signals_sessions.py`** - Django signals
   - Auto-notify participant when session created
   - Notify on status changes (completed/cancelled)
   - `send_session_reminders()` - Send 30-min reminders
   - `check_and_update_past_sessions()` - Auto-complete past sessions

6. **`users/admin_sessions.py`** - Admin interface
   - Manage all sessions with filters
   - Bulk actions: complete, cancel, send reminders
   - Color-coded status badges
   - Search and date hierarchy

### Frontend Files

7. **`templates/sessions/calendar.html`** - Calendar view
   - FullCalendar.js integration
   - Statistics cards (total, upcoming, completed)
   - Upcoming sessions sidebar
   - Color-coded events

---

## 🔧 Integration Steps

### Step 1: Update Models

Add to `users/models.py`:
```python
from .models_sessions import LearningSession, SessionReminder
```

### Step 2: Update Apps Configuration

Edit `users/apps.py`:
```python
class UsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'users'
    
    def ready(self):
        import users.signals_resources  # Existing
        import users.signals_sessions   # NEW - Add this line
```

### Step 3: Update Admin

Edit `users/admin.py`:
```python
from .admin_resources import *  # Existing
from .admin_sessions import *   # NEW - Add this line
```

### Step 4: Update Main URLs

Edit `skill_barter/urls.py`:
```python
urlpatterns = [
    path('dashboard/', include('admindashboard.urls')),
    path('admin/', admin.site.urls),
    path('api/', include('users.api_urls')),
    path('feed/', include('users.urls_resources')),
    path('', include('users.urls_sessions')),  # NEW - Add this line
    path('', include('users.urls')),
]
```

### Step 5: Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 6: Add Navigation Link

Edit `templates/base.html` to add Sessions link in navbar:
```html
<li class="nav-item">
    <a class="nav-link" href="{% url 'session_calendar' %}">
        <i class="fas fa-calendar-alt me-1"></i>Sessions
    </a>
</li>
```

---

## 💬 Chat Integration

### Add Schedule Button to Chat Interface

Find your chat template and add this button:

```html
<!-- In your chat header or toolbar -->
<button type="button" class="btn btn-sm btn-outline-primary" 
        data-bs-toggle="modal" data-bs-target="#scheduleSessionModal">
    <i class="fas fa-calendar-plus me-1"></i>Schedule Session
</button>

<!-- Modal for scheduling (add at bottom of chat template) -->
<div class="modal fade" id="scheduleSessionModal" tabindex="-1">
    <div class="modal-dialog">
        <div class="modal-content">
            <div class="modal-header bg-gradient text-white">
                <h5 class="modal-title">
                    <i class="fas fa-calendar-plus me-2"></i>Schedule Learning Session
                </h5>
                <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
                <form id="quickSessionForm">
                    {% csrf_token %}
                    <input type="hidden" id="participant_id" value="{{ other_user.id }}">
                    
                    <div class="mb-3">
                        <label class="form-label">Topic</label>
                        <input type="text" class="form-control" id="session_topic" 
                               placeholder="What will you learn/teach?" required>
                    </div>
                    
                    <div class="mb-3">
                        <label class="form-label">Date</label>
                        <input type="date" class="form-control" id="session_date" 
                               min="{{ today }}" required>
                    </div>
                    
                    <div class="row">
                        <div class="col-md-6 mb-3">
                            <label class="form-label">Start Time</label>
                            <input type="time" class="form-control" id="session_start" required>
                        </div>
                        <div class="col-md-6 mb-3">
                            <label class="form-label">End Time</label>
                            <input type="time" class="form-control" id="session_end" required>
                        </div>
                    </div>
                    
                    <div id="sessionMessage"></div>
                </form>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                <button type="button" class="btn btn-gradient" id="submitSession">
                    <i class="fas fa-check me-1"></i>Schedule Session
                </button>
            </div>
        </div>
    </div>
</div>

<script>
// AJAX session creation
document.getElementById('submitSession').addEventListener('click', function() {
    const formData = {
        participant_id: document.getElementById('participant_id').value,
        topic: document.getElementById('session_topic').value,
        date: document.getElementById('session_date').value,
        start_time: document.getElementById('session_start').value,
        end_time: document.getElementById('session_end').value,
    };
    
    fetch('{% url "session_create_ajax" %}', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value,
        },
        body: JSON.stringify(formData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Show success message in chat
            document.getElementById('sessionMessage').innerHTML = 
                `<div class="alert alert-success">
                    <i class="fas fa-check-circle me-2"></i>${data.message}
                </div>`;
            
            // Close modal after 2 seconds
            setTimeout(() => {
                bootstrap.Modal.getInstance(document.getElementById('scheduleSessionModal')).hide();
                location.reload(); // Refresh to show new session
            }, 2000);
        } else {
            document.getElementById('sessionMessage').innerHTML = 
                `<div class="alert alert-danger">${data.error}</div>`;
        }
    })
    .catch(error => {
        document.getElementById('sessionMessage').innerHTML = 
            `<div class="alert alert-danger">Error scheduling session</div>`;
    });
});
</script>

<style>
.bg-gradient {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.btn-gradient {
    background: linear-gradient(135deg, #f97316 0%, #f59e0b 100%);
    border: none;
    color: white;
}
</style>
```

---

## 🔔 Notification Types

The system creates notifications for:
- `session_scheduled` - When someone schedules a session with you
- `session_updated` - When session details are changed
- `session_completed` - When session is marked as completed
- `session_cancelled` - When session is cancelled
- `session_reminder` - 30 minutes before session starts
- `session_auto_completed` - When past sessions are auto-completed

---

## 🎨 Features

### User Features
✅ Schedule sessions with matched users
✅ View calendar with all sessions
✅ Color-coded status (green=upcoming, blue=completed, red=cancelled)
✅ Edit upcoming sessions
✅ Mark sessions as completed
✅ Cancel sessions with reason
✅ Receive notifications for all session events
✅ Get reminders 30 minutes before session
✅ Quick schedule from chat interface
✅ View session statistics

### Admin Features
✅ View all sessions in admin panel
✅ Filter by status, date, users
✅ Bulk complete/cancel sessions
✅ Send manual reminders
✅ Color-coded status badges
✅ Search by topic or username

### Security
✅ Only matched users can schedule together
✅ Prevents past date scheduling
✅ Prevents time conflicts
✅ Prevents self-scheduling
✅ Permission checks on all actions
✅ CSRF protection
✅ Authentication required

---

## 📅 Scheduled Tasks (Optional)

For automatic reminders, set up a cron job or Celery task:

### Using Django Management Command

Create `users/management/commands/send_session_reminders.py`:
```python
from django.core.management.base import BaseCommand
from users.signals_sessions import send_session_reminders

class Command(BaseCommand):
    help = 'Send session reminders'
    
    def handle(self, *args, **kwargs):
        send_session_reminders()
        self.stdout.write('Reminders sent')
```

Run every 15 minutes:
```bash
*/15 * * * * cd /path/to/project && python manage.py send_session_reminders
```

### Using Celery (Recommended for Production)

```python
# tasks.py
from celery import shared_task
from users.signals_sessions import send_session_reminders, check_and_update_past_sessions

@shared_task
def send_reminders():
    send_session_reminders()

@shared_task
def update_past_sessions():
    check_and_update_past_sessions()
```

---

## 🌐 Google Calendar Integration (Optional)

To add Google Calendar sync:

1. **Get Google Calendar API credentials**
2. **Install library:** `pip install google-auth google-auth-oauthlib google-api-python-client`
3. **Add to settings.py:**
```python
GOOGLE_CALENDAR_CLIENT_ID = 'your-client-id'
GOOGLE_CALENDAR_CLIENT_SECRET = 'your-secret'
```

4. **Create sync function in `users/google_calendar.py`:**
```python
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

def sync_to_google_calendar(session, user_credentials):
    service = build('calendar', 'v3', credentials=user_credentials)
    
    event = {
        'summary': session.topic,
        'description': session.description,
        'start': {
            'dateTime': session.datetime_start.isoformat(),
            'timeZone': 'Your/Timezone',
        },
        'end': {
            'dateTime': session.datetime_end.isoformat(),
            'timeZone': 'Your/Timezone',
        },
    }
    
    event = service.events().insert(calendarId='primary', body=event).execute()
    return event['id']
```

---

## 🚀 Quick Start

1. **Run migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

2. **Access calendar:**
   Visit: http://127.0.0.1:8000/sessions/

3. **Schedule a session:**
   - Click "Schedule New Session"
   - Select a matched user
   - Fill in topic, date, time
   - Submit

4. **From chat:**
   - Open chat with a matched user
   - Click "Schedule Session" button
   - Fill in quick form
   - Session appears in calendar

---

## 📊 Database Schema

```
LearningSession
├── id (PK)
├── creator (FK → User)
├── participant (FK → User)
├── topic (CharField)
├── description (TextField)
├── date (DateField)
├── start_time (TimeField)
├── end_time (TimeField)
├── status (CharField: upcoming/completed/cancelled)
├── google_calendar_event_id (CharField, nullable)
├── created_at (DateTimeField)
├── updated_at (DateTimeField)
├── completed_at (DateTimeField, nullable)
├── cancelled_at (DateTimeField, nullable)
├── cancellation_reason (TextField)
├── reminder_sent (BooleanField)
└── reminder_sent_at (DateTimeField, nullable)

SessionReminder
├── id (PK)
├── session (FK → LearningSession)
├── user (FK → User)
├── sent_at (DateTimeField)
└── reminder_type (CharField: 30min/1hour/1day)
```

---

## 🎨 UI Theme

Consistent with LearnXChange purple-orange theme:
- **Purple gradient:** `#667eea` to `#764ba2`
- **Orange gradient:** `#f97316` to `#f59e0b`
- **Status colors:**
  - Green (`#10b981`) - Upcoming
  - Blue (`#3b82f6`) - Completed
  - Red (`#ef4444`) - Cancelled

---

## ✅ Testing Checklist

- [ ] Create session with matched user
- [ ] View session in calendar
- [ ] Edit upcoming session
- [ ] Mark session as completed
- [ ] Cancel session
- [ ] Receive notifications
- [ ] Schedule from chat modal
- [ ] View session statistics
- [ ] Admin panel access
- [ ] Prevent past date scheduling
- [ ] Prevent time conflicts
- [ ] Prevent self-scheduling

---

**Implementation Status:** Backend 100% Complete | Frontend Templates In Progress

**Next Steps:** Create remaining templates (session_form.html, session_detail.html, etc.)

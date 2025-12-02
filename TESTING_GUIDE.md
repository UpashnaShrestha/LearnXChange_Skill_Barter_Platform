# Skill Barter Platform - Testing Guide

## 🧪 Manual Testing Checklist

### 1. User Registration & Authentication

#### Test Registration
- [ ] Navigate to `/register/`
- [ ] Create account with username, email, and password
- [ ] Verify password confirmation works
- [ ] Check for validation errors (weak password, mismatched passwords)
- [ ] Confirm redirect to login page after successful registration

#### Test Login
- [ ] Navigate to `/login/`
- [ ] Login with created credentials
- [ ] Verify redirect to explore page
- [ ] Check that navbar shows user menu
- [ ] Test logout functionality

---

### 2. Profile Management

#### Test Profile Creation
- [ ] Navigate to `/profile/`
- [ ] Add bio and location
- [ ] Add profile picture URL
- [ ] Select skills to learn (at least 2-3)
- [ ] Select skills to teach (at least 2-3)
- [ ] Verify you cannot select same skill in both categories
- [ ] Save profile and verify success message

#### Test Profile Viewing
- [ ] Navigate to `/my-skills/`
- [ ] Verify selected skills display correctly
- [ ] Check skills are grouped by category

---

### 3. Explore & Matching

#### Test Explore Page
- [ ] Navigate to `/explore/`
- [ ] Verify matching users appear
- [ ] Check "can teach you" badges (green)
- [ ] Check "wants to learn from you" badges (blue)
- [ ] Verify "Perfect Match" indicator for mutual matches
- [ ] Test category filter dropdown
- [ ] Test sort functionality
- [ ] Test grid/list view toggle

#### Test Follow System
- [ ] Click follow button on a user card
- [ ] Verify button changes to "Following"
- [ ] Click again to unfollow
- [ ] Check notification is created for followed user
- [ ] Navigate to `/following/` to see followed users

---

### 4. Match Request System

#### Test Sending Match Requests
- [ ] Navigate to `/my-matches/`
- [ ] Go to "Potential" or "Mutual" tab
- [ ] Click "Send Match Request" button
- [ ] Add optional message
- [ ] Verify request appears in "Pending Sent" section
- [ ] Check notification is sent to receiver

#### Test Receiving Match Requests
- [ ] Login as different user
- [ ] Check notification bell for new match request
- [ ] Navigate to `/my-matches/`
- [ ] Go to "Pending" tab
- [ ] View "Requests Received" section
- [ ] Click "Accept" on a request
- [ ] Verify it moves to "Matched" tab
- [ ] Check mutual follows are created

#### Test Rejecting Match Requests
- [ ] Receive a match request
- [ ] Click "Reject" button
- [ ] Confirm rejection
- [ ] Verify it moves to "Rejected" tab

---

### 5. Messaging System

#### Test Starting Conversation
- [ ] Accept a match request first
- [ ] Navigate to matched user's profile
- [ ] Click "Message" button
- [ ] Verify conversation is created
- [ ] Check redirect to conversation page

#### Test Sending Messages
- [ ] Type message in text area
- [ ] Click send button
- [ ] Verify message appears in conversation
- [ ] Check timestamp is correct
- [ ] Send multiple messages

#### Test Message Permissions
- [ ] Try to message a user without accepted match
- [ ] Verify error message appears
- [ ] Confirm messaging only works after match acceptance

#### Test Message Reading
- [ ] Login as message receiver
- [ ] Navigate to `/messages/`
- [ ] Check unread count badge
- [ ] Open conversation
- [ ] Verify messages are marked as read
- [ ] Check unread count decreases

---

### 6. Notification System

#### Test Notification Creation
- [ ] Perform actions that create notifications:
  - Follow a user
  - Send match request
  - Accept match request
  - Send message
- [ ] Check notification bell icon shows count
- [ ] Click bell to view dropdown
- [ ] Verify notifications appear with correct icons

#### Test Notification Reading
- [ ] Navigate to `/notifications/`
- [ ] View all notifications
- [ ] Click "Mark as Read" on individual notification
- [ ] Click "Mark All as Read" button
- [ ] Verify unread count updates

#### Test Notification Links
- [ ] Click on notification link
- [ ] Verify redirect to correct page
- [ ] Check notification context is relevant

---

### 7. User Detail Pages

#### Test User Profile View
- [ ] Click on any user from explore page
- [ ] Navigate to `/user/<id>/`
- [ ] Verify profile information displays
- [ ] Check skills to learn and teach
- [ ] Test follow button
- [ ] Test send match request button
- [ ] Test message button (if matched)

---

### 8. Skills Management

#### Test Skill Listings
- [ ] Navigate to `/skills/`
- [ ] Verify all skills display
- [ ] Check grouping by category
- [ ] Test search functionality
- [ ] Filter by specific category

#### Test Skills by Category
- [ ] Navigate to `/skills/category/Technology/`
- [ ] Verify only Technology skills show
- [ ] Test other categories

---

### 9. User Listings

#### Test All Users
- [ ] Navigate to `/users/`
- [ ] Verify all users display
- [ ] Test search by username
- [ ] Check follow status indicators

#### Test Users by Category
- [ ] Navigate to `/users/category/Technology/`
- [ ] Verify only users with Technology skills show
- [ ] Test other categories

---

### 10. REST API Testing

#### Test API Authentication
```bash
# Register via API
curl -X POST http://127.0.0.1:8000/api/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","email":"test@example.com","password":"testpass123","password_confirm":"testpass123"}'

# Login via API
curl -X POST http://127.0.0.1:8000/api/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"testpass123"}'
```

#### Test API Endpoints
```bash
# Get profile (replace TOKEN with actual JWT token)
curl -X GET http://127.0.0.1:8000/api/profile/ \
  -H "Authorization: Bearer TOKEN"

# Get explore users
curl -X GET http://127.0.0.1:8000/api/users/explore/ \
  -H "Authorization: Bearer TOKEN"

# Get skills
curl -X GET http://127.0.0.1:8000/api/skills/ \
  -H "Authorization: Bearer TOKEN"
```

---

## 🔍 Edge Cases to Test

### Profile Management
- [ ] Try to select same skill in both learn and teach
- [ ] Leave all fields empty and submit
- [ ] Enter very long bio (>500 characters)
- [ ] Enter invalid URL for profile picture

### Matching
- [ ] User with no skills set
- [ ] User with only learning skills
- [ ] User with only teaching skills
- [ ] No matching users available

### Match Requests
- [ ] Send request to same user twice
- [ ] Accept already accepted request
- [ ] Reject already rejected request
- [ ] Send request to yourself

### Messaging
- [ ] Send empty message
- [ ] Send very long message
- [ ] Upload large file attachment
- [ ] Message user without accepted match

### Follow System
- [ ] Follow yourself (should fail)
- [ ] Follow same user twice
- [ ] Unfollow user you're not following

---

## 🎯 Performance Testing

### Load Testing
- [ ] Create 50+ users
- [ ] Each user has 5+ skills
- [ ] Test explore page load time
- [ ] Test search functionality speed
- [ ] Check database query efficiency

### Concurrent Users
- [ ] Login with multiple users simultaneously
- [ ] Send messages from multiple users
- [ ] Create match requests concurrently
- [ ] Check for race conditions

---

## 🔒 Security Testing

### Authentication
- [ ] Try accessing protected pages without login
- [ ] Test JWT token expiration
- [ ] Try using expired token
- [ ] Test CSRF protection on forms

### Authorization
- [ ] Try accessing other user's conversations
- [ ] Try editing other user's profile
- [ ] Try accepting match requests not meant for you
- [ ] Try deleting other user's notifications

### Input Validation
- [ ] SQL injection attempts in search
- [ ] XSS attempts in bio/messages
- [ ] Invalid data types in API requests
- [ ] Malformed JSON in API calls

---

## 📱 Responsive Design Testing

### Mobile Devices
- [ ] Test on iPhone (Safari)
- [ ] Test on Android (Chrome)
- [ ] Check navbar collapse menu
- [ ] Verify touch interactions work
- [ ] Test form inputs on mobile

### Tablets
- [ ] Test on iPad
- [ ] Check layout on medium screens
- [ ] Verify grid layouts adapt

### Desktop
- [ ] Test on Chrome
- [ ] Test on Firefox
- [ ] Test on Edge
- [ ] Test on Safari (Mac)

---

## 🐛 Common Issues & Solutions

### Issue: Migrations not applying
**Solution:**
```bash
python manage.py migrate --run-syncdb
```

### Issue: Static files not loading
**Solution:**
```bash
python manage.py collectstatic --clear
```

### Issue: Skills not appearing
**Solution:**
```bash
python manage.py populate_skills
```

### Issue: Database locked
**Solution:**
Stop all Django processes and restart server

### Issue: CSRF token missing
**Solution:**
Ensure `{% csrf_token %}` is in all forms

---

## ✅ Test Results Template

```
Date: ___________
Tester: ___________

| Feature | Status | Notes |
|---------|--------|-------|
| Registration | ✅/❌ | |
| Login | ✅/❌ | |
| Profile Edit | ✅/❌ | |
| Explore | ✅/❌ | |
| Follow | ✅/❌ | |
| Match Requests | ✅/❌ | |
| Messaging | ✅/❌ | |
| Notifications | ✅/❌ | |
| API | ✅/❌ | |

Overall Status: ___________
Critical Issues: ___________
```

---

## 🚀 Automated Testing (Future)

### Unit Tests
```python
# Example test structure
from django.test import TestCase
from users.models import UserProfile, Skill

class UserProfileTestCase(TestCase):
    def test_profile_creation(self):
        # Test profile creation
        pass
    
    def test_matching_algorithm(self):
        # Test matching logic
        pass
```

### Integration Tests
- Test complete user workflows
- Test API endpoint chains
- Test database transactions

### End-to-End Tests
- Use Selenium for browser automation
- Test complete user journeys
- Verify UI interactions

---

## 📊 Test Coverage Goals

- [ ] 80%+ code coverage
- [ ] All critical paths tested
- [ ] All API endpoints tested
- [ ] All views tested
- [ ] All models tested
- [ ] All forms tested

---

**Happy Testing! 🎉**

# Skill Barter Platform - Deployment Guide

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Database Setup
```bash
# Create and apply migrations
python manage.py makemigrations
python manage.py migrate

# Populate skills database
python manage.py populate_skills
```

### 3. Create Superuser (Admin)
```bash
python manage.py createsuperuser
```

### 4. Run Development Server
```bash
python manage.py runserver
```

Access the application at: `http://127.0.0.1:8000`

---

## 📋 Project Overview

### Core Features Implemented

#### ✅ User Authentication & Profiles
- User registration and login
- Profile management with bio, location, and profile picture
- Skills selection (learn & teach)
- Profile validation (prevents same skill in both categories)

#### ✅ Smart Matching System
- Algorithm finds users with complementary skills
- Shows users who can teach what you want to learn
- Shows users who want to learn what you can teach
- Category-based filtering
- Perfect match indicators

#### ✅ Match Request System
- Send match requests to potential partners
- Accept/reject incoming requests
- Mutual match tracking
- Pending, accepted, and rejected states
- Automatic mutual follow creation on acceptance

#### ✅ Follow System
- Follow/unfollow users
- Track followers and following
- Mutual follow detection
- Real-time follow status updates

#### ✅ Messaging System
- 1-to-1 conversations between matched users
- Message read/unread tracking
- Conversation list with last message preview
- Requires accepted match to message
- File attachment support (images, files)
- Real-time message updates

#### ✅ Notification System
- Follow notifications
- Message notifications
- Match request notifications
- System notifications
- Mark as read functionality
- Real-time notification count
- Toast notifications for new events

#### ✅ REST API
- Complete JWT-based authentication
- User profile endpoints
- Explore/matching endpoints
- Follow system API
- Messaging API
- Notification API
- CORS enabled for frontend integration

#### ✅ Professional UI/UX
- Modern, responsive design
- Bootstrap 5 with custom CSS
- Beautiful gradient effects
- Smooth animations and transitions
- Mobile-friendly interface
- Interactive components
- Real-time updates

---

## 🗂️ Project Structure

```
skill_barter/
├── manage.py                      # Django management script
├── requirements.txt               # Python dependencies
├── db.sqlite3                     # SQLite database
│
├── skill_barter/                  # Main project settings
│   ├── settings.py               # Django settings (JWT, CORS, etc.)
│   ├── urls.py                   # Main URL configuration
│   └── wsgi.py                   # WSGI configuration
│
├── users/                         # Main application
│   ├── models.py                 # Database models
│   ├── views.py                  # Web interface views
│   ├── api_views.py              # REST API views
│   ├── serializers.py            # API serializers
│   ├── forms.py                  # Django forms
│   ├── urls.py                   # Web URLs
│   ├── api_urls.py               # API URLs
│   ├── admin.py                  # Admin configuration
│   └── management/
│       └── commands/
│           └── populate_skills.py # Skill population command
│
├── templates/                     # HTML templates
│   ├── base.html                 # Base template with navbar
│   ├── registration/             # Auth templates
│   │   ├── login.html
│   │   └── register.html
│   └── users/                    # User templates
│       ├── home.html             # Landing page
│       ├── explore.html          # Matching page
│       ├── profile.html          # Profile edit
│       ├── user_detail.html      # User profile view
│       ├── my_matches.html       # Match management
│       ├── messages.html         # Conversation list
│       ├── conversation_detail.html # Chat view
│       ├── notifications.html    # Notifications
│       └── [other templates]
│
└── static/
    └── css/
        └── style.css             # Custom styles
```

---

## 🔧 Database Models

### Skill
- `name`: Skill name (unique)
- `category`: Skill category
- `description`: Optional description

### UserProfile
- `user`: OneToOne with Django User
- `bio`: User biography
- `location`: User location
- `profile_picture`: Profile picture URL
- `skills_to_learn`: ManyToMany with Skill
- `skills_to_teach`: ManyToMany with Skill

### Follow
- `follower`: User who follows
- `followed`: User being followed
- Unique constraint on (follower, followed)

### Match
- `requester`: User sending request
- `receiver`: User receiving request
- `status`: pending/accepted/rejected
- `message`: Optional message
- Unique constraint on (requester, receiver)
- Auto-creates mutual follows on acceptance

### Conversation
- `participant1`: First user
- `participant2`: Second user
- Unique constraint ensures no duplicates
- Ordered by updated_at

### Message
- `conversation`: ForeignKey to Conversation
- `sender`: User who sent message
- `content`: Message text
- `message_type`: text/image/file
- `attachment`: Optional file
- `is_read`: Read status

### Notification
- `recipient`: User receiving notification
- `sender`: User who triggered notification
- `notification_type`: follow/message/match/system
- `title`: Notification title
- `message`: Notification message
- `link`: Optional link
- `is_read`: Read status

---

## 🌐 API Endpoints

### Authentication
```
POST /api/register/              - Register new user
POST /api/login/                 - Login and get JWT tokens
POST /api/token/refresh/         - Refresh JWT token
```

### User Management
```
GET/PUT /api/profile/            - Get/update current user profile
GET /api/users/<id>/             - Get specific user profile
POST /api/users/follow/<id>/     - Follow/unfollow user
GET /api/users/<id>/followers/   - Get user's followers
GET /api/users/<id>/following/   - Get users being followed
```

### Matching & Skills
```
GET /api/users/explore/          - Get matching users (with ?category filter)
GET /api/skills/                 - Get all skills (with ?category filter)
GET /api/skills/categories/      - Get skill categories
```

### Messaging
```
GET /api/conversations/                           - Get all conversations
GET /api/conversations/<id>/                      - Get conversation details
POST /api/conversations/start/<user_id>/          - Start conversation
GET /api/conversations/<id>/messages/             - Get messages
POST /api/conversations/<id>/send/                - Send message
POST /api/conversations/<id>/mark-read/           - Mark messages as read
GET /api/messages/unread-count/                   - Get unread count
```

### Notifications
```
GET /api/notifications/                           - Get all notifications
GET /api/notifications/unread-count/              - Get unread count
POST /api/notifications/<id>/mark-read/           - Mark as read
POST /api/notifications/mark-all-read/            - Mark all as read
DELETE /api/notifications/<id>/delete/            - Delete notification
```

---

## 🎨 Key Features Explained

### Matching Algorithm
The platform uses an intersection-based matching algorithm:
```python
# Find users where:
# - They teach what you want to learn, OR
# - They want to learn what you teach

matching_users = UserProfile.objects.filter(
    Q(skills_to_teach__in=user_learning_skills) |
    Q(skills_to_learn__in=user_teaching_skills)
).exclude(user=current_user).distinct()
```

### Match Request Flow
1. User A sends match request to User B
2. User B receives notification
3. User B can accept or reject
4. On acceptance:
   - Match status changes to 'accepted'
   - Mutual follows are created automatically
   - Both users can now message each other
   - Both users receive notifications

### Messaging Permissions
- Users can only message after an accepted match
- Conversations are automatically created
- Messages are marked as read when viewed
- Unread count is tracked per conversation

---

## 🔐 Security Features

- JWT-based authentication for API
- Session-based authentication for web interface
- CSRF protection on all forms
- Password validation (min 8 characters)
- User-specific data access controls
- XSS protection via Django templates
- SQL injection protection via ORM

---

## 📱 Frontend Integration

The API is ready for React/Next.js frontend:

```javascript
// Example: Login and get token
const response = await fetch('/api/login/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ username: 'user', password: 'pass' })
});
const data = await response.json();
const token = data.tokens.access;

// Example: Get matching users
const users = await fetch('/api/users/explore/', {
  headers: { 'Authorization': `Bearer ${token}` }
});
```

---

## 🛠️ Development Commands

### Create Migrations
```bash
python manage.py makemigrations
```

### Apply Migrations
```bash
python manage.py migrate
```

### Populate Skills
```bash
python manage.py populate_skills
```

### Create Superuser
```bash
python manage.py createsuperuser
```

### Run Tests
```bash
python manage.py test
```

### Access Admin Panel
```
URL: http://127.0.0.1:8000/admin/
Login with superuser credentials
```

---

## 📊 Admin Panel Features

Access at `/admin/` with superuser credentials:

- **Skills**: Manage available skills and categories
- **User Profiles**: View and edit user profiles
- **Follows**: Monitor follow relationships
- **Matches**: View and manage match requests
- **Conversations**: Monitor conversations
- **Messages**: View message history
- **Notifications**: Manage notifications

---

## 🎯 Usage Workflow

### For New Users
1. Register an account
2. Complete profile with bio and location
3. Select skills to learn and teach
4. Explore matching users
5. Send match requests
6. Accept incoming requests
7. Start conversations with matched users

### For Returning Users
1. Login to account
2. Check notifications for new matches/messages
3. Explore new potential matches
4. Manage pending match requests
5. Continue conversations
6. Update skills as needed

---

## 🚀 Production Deployment

### Environment Variables
Create a `.env` file:
```
SECRET_KEY=your-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_URL=your-database-url
```

### Database
- Switch from SQLite to PostgreSQL for production
- Update `DATABASES` in `settings.py`

### Static Files
```bash
python manage.py collectstatic
```

### Security Checklist
- [ ] Set `DEBUG = False`
- [ ] Update `SECRET_KEY`
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Use PostgreSQL instead of SQLite
- [ ] Enable HTTPS
- [ ] Configure CORS properly
- [ ] Set up proper logging
- [ ] Use environment variables for secrets

---

## 📈 Scalability Considerations

### Current Capacity
- SQLite supports up to 100 concurrent users
- Suitable for MVP and small communities

### For Scaling
1. **Database**: Migrate to PostgreSQL
2. **Caching**: Implement Redis for sessions and caching
3. **Media Storage**: Use AWS S3 or similar for file uploads
4. **Background Tasks**: Add Celery for async tasks
5. **Load Balancing**: Use Nginx with multiple workers
6. **WebSockets**: Add Django Channels for real-time messaging

---

## 🐛 Troubleshooting

### Migrations Issues
```bash
# Reset migrations (development only)
python manage.py migrate --fake users zero
python manage.py migrate users
```

### Port Already in Use
```bash
# Use different port
python manage.py runserver 8080
```

### Static Files Not Loading
```bash
# Collect static files
python manage.py collectstatic --noinput
```

### Database Locked
```bash
# Stop all Django processes and restart
```

---

## 📝 Next Steps / Future Enhancements

### Recommended Features
- [ ] User ratings and reviews
- [ ] Skill verification system
- [ ] Video call integration
- [ ] Calendar/scheduling system
- [ ] Payment integration for premium features
- [ ] Advanced search filters
- [ ] Skill level indicators (beginner/intermediate/expert)
- [ ] Achievement badges
- [ ] Community forums
- [ ] Mobile app (React Native)
- [ ] Email notifications
- [ ] Social media integration
- [ ] Analytics dashboard

---

## 📞 Support

For issues or questions:
1. Check the README.md
2. Review the code documentation
3. Check Django documentation: https://docs.djangoproject.com/
4. Check DRF documentation: https://www.django-rest-framework.org/

---

## 📄 License

This project is ready for deployment and can be customized based on your needs.

---

**Built with Django 4.2, Django REST Framework, Bootstrap 5, and modern web technologies.**

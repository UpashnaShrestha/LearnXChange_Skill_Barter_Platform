# 🎓 Skill Barter Platform - Connect, Learn, Teach

> **Production-Ready** | A complete skill exchange platform with smart matching, real-time messaging, and comprehensive REST API.

[![Django](https://img.shields.io/badge/Django-4.2.7-green.svg)](https://www.djangoproject.com/)
[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Production Ready](https://img.shields.io/badge/Production-Ready-success.svg)](PRODUCTION_READY_SUMMARY.md)

A complete skill bartering system with Django REST API backend and modern web interface. Users can teach skills they know and learn skills they want by matching with complementary users through an intelligent matching algorithm.

## ✨ Key Features

### 🔐 **Authentication & Profiles**
- User registration and login (JWT + Session-based)
- Customizable profiles with bio, location, and profile pictures
- Skills selection (learn & teach) with validation
- Profile picture uploads with ImageField support

### 🤝 **Smart Matching System**
- Intelligent algorithm finds users with complementary skills
- Category-based filtering
- Perfect match indicators
- Real-time match request system (pending/accepted/rejected)
- Automatic mutual follow creation on acceptance

### 💬 **Real-Time Communication**
- 1-to-1 messaging between matched users
- File attachments support (images, documents)
- Read receipts and unread message tracking
- Conversation management
- Requires accepted match to message

### 🔔 **Notification System**
- Follow notifications
- Message notifications
- Match request notifications
- System notifications
- Real-time updates with toast notifications
- Mark as read functionality

### 👥 **Social Features**
- Follow/unfollow users
- Mutual follow detection
- Followers and following lists
- User discovery and exploration
- Activity tracking

### 🚀 **REST API**
- Complete JWT-based authentication
- User profile endpoints
- Explore/matching endpoints
- Follow system API
- Messaging API with attachments
- Notification API
- CORS enabled for frontend integration
- Rate limiting (100/hour anon, 1000/hour auth)

### 🎨 **Modern UI/UX**
- Responsive Bootstrap 5 design
- Custom CSS with gradient effects
- Smooth animations and transitions
- Mobile-friendly interface
- Interactive components
- Real-time updates

## 🔄 Matching Algorithm

The system finds users where:
- `currentUser.learn_skills ∩ otherUser.teach_skills ≠ ∅` OR
- `currentUser.teach_skills ∩ otherUser.learn_skills ≠ ∅`

**Example:**
- User A: teach=Pottery, learn=Guitar
- User B: teach=Guitar, learn=Pottery
- **Result**: Perfect match - they appear in each other's explore page

## 🚀 Quick Start

### Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/skill_barter.git
   cd skill_barter
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up database**
   ```bash
   python manage.py migrate
   python manage.py populate_skills
   ```

5. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Web Interface: `http://127.0.0.1:8000`
   - Admin Panel: `http://127.0.0.1:8000/admin/`
   - API Root: `http://127.0.0.1:8000/api/`

### Production Deployment

See [PRODUCTION_DEPLOYMENT.md](PRODUCTION_DEPLOYMENT.md) for comprehensive deployment guides covering:
- Docker deployment
- Heroku deployment
- AWS/DigitalOcean deployment
- Security configuration
- Database setup
- SSL/HTTPS configuration

## 🔗 API Endpoints

### Authentication
- `POST /api/register/` - Register new user
- `POST /api/login/` - Login and get JWT tokens
- `POST /api/token/refresh/` - Refresh JWT token

### User Management
- `GET/PUT /api/profile/` - Get/update current user profile
- `GET /api/users/<id>/` - Get specific user profile
- `POST /api/users/follow/<id>/` - Follow/unfollow user

### Core Features
- `GET /api/users/explore/` - Get matching users (with ?category filter)
- `GET /api/skills/` - Get all skills
- `GET /api/skills/categories/` - Get skill categories

### Example API Usage
```javascript
// Login
const response = await fetch('/api/login/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ username: 'user', password: 'pass' })
});

// Get matching users
const users = await fetch('/api/users/explore/', {
  headers: { 'Authorization': `Bearer ${token}` }
});
```

## 💡 Database Design

### Models
- **User**: Django's built-in user model (username, email, password)
- **UserProfile**: Extended profile with bio, location, skills
- **Skill**: Available skills with categories (Guitar, Finance, etc.)
- **Follow**: User following relationships

### Relationships
```
User (1) ←→ (1) UserProfile
UserProfile (M) ←→ (M) Skill [skills_to_learn]
UserProfile (M) ←→ (M) Skill [skills_to_teach]
User (M) ←→ (M) User [Follow table]
```

## 📁 Project Structure

```
skill_barter/
├── manage.py
├── requirements.txt
├── skill_barter/          # Django settings + JWT/CORS config
├── users/                 # Main app
│   ├── models.py         # User, Profile, Skill, Follow models
│   ├── api_views.py      # REST API views
│   ├── serializers.py    # API serializers
│   ├── views.py          # Web interface views
│   └── management/       # populate_skills command
├── templates/            # Web interface templates
└── static/css/           # Styling
```

## 🛠 Tech Stack

### Backend
- **Framework**: Django 4.2.7
- **API**: Django REST Framework 3.14.0
- **Authentication**: JWT (SimpleJWT) + Session-based
- **Database**: SQLite (dev) / PostgreSQL (production)
- **Caching**: Redis 7
- **Task Queue**: Celery (optional)

### Frontend
- **UI Framework**: Bootstrap 5.3.0
- **JavaScript**: jQuery 3.6.0
- **Icons**: Font Awesome 6.4.0
- **Styling**: Custom CSS with modern gradients

### DevOps & Production
- **Server**: Gunicorn 21.2.0
- **Reverse Proxy**: Nginx
- **Containerization**: Docker & Docker Compose
- **Static Files**: WhiteNoise (compression)
- **Media Storage**: Local / AWS S3
- **Monitoring**: Sentry
- **SSL**: Let's Encrypt

### Security
- HTTPS/SSL enforcement
- CSRF protection
- XSS protection
- Rate limiting
- Secure headers (HSTS, X-Frame-Options, etc.)
- Password validation
- SQL injection protection via ORM

## 🎯 Frontend Integration

The API is ready for React/Next.js frontend:

```javascript
// Example React component
const ExploreUsers = () => {
  const [users, setUsers] = useState([]);
  
  useEffect(() => {
    fetch('/api/users/explore/', {
      headers: { 'Authorization': `Bearer ${token}` }
    })
    .then(res => res.json())
    .then(data => setUsers(data.results));
  }, []);
  
  return (
    <div>
      {users.map(user => (
        <UserCard key={user.id} user={user} />
      ))}
    </div>
  );
};
```

## 📊 Matching Logic Implementation

The `ExploreUsersView` implements your exact specification:

```python
# Find users with opposite skills
matching_users = UserProfile.objects.filter(
    Q(skills_to_teach__in=user_learning_skills) |  # They teach what I learn
    Q(skills_to_learn__in=user_teaching_skills)    # They learn what I teach
).exclude(user=user).distinct()
```

This creates the intersection logic you specified for perfect skill matching.

---

## 📚 Documentation

- **[BUG_FIXES_SUMMARY.md](BUG_FIXES_SUMMARY.md)** - Complete list of all bugs fixed
- **[PRODUCTION_DEPLOYMENT.md](PRODUCTION_DEPLOYMENT.md)** - Comprehensive deployment guide
- **[PRODUCTION_READY_SUMMARY.md](PRODUCTION_READY_SUMMARY.md)** - Production readiness overview
- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - Original deployment documentation
- **[TESTING_GUIDE.md](TESTING_GUIDE.md)** - Testing procedures
- **[MESSAGING_GUIDE.md](MESSAGING_GUIDE.md)** - Messaging system documentation

---

## 🔒 Security Features

- ✅ JWT authentication for API
- ✅ Session-based auth for web
- ✅ CSRF protection on all forms
- ✅ XSS protection via templates
- ✅ SQL injection protection via ORM
- ✅ Rate limiting (100/hour anon, 1000/hour auth)
- ✅ Secure password hashing (PBKDF2)
- ✅ HTTPS/SSL enforcement
- ✅ Security headers (HSTS, X-Frame-Options, etc.)
- ✅ Environment variable management

---

## 🚀 Deployment Options

### Docker (Recommended)
```bash
docker-compose up -d --build
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser
```

### Heroku
```bash
heroku create your-app-name
heroku addons:create heroku-postgresql:mini
git push heroku main
```

### AWS/DigitalOcean
See [PRODUCTION_DEPLOYMENT.md](PRODUCTION_DEPLOYMENT.md) for detailed guides.

---

## 🧪 Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test users

# Check deployment readiness
python manage.py check --deploy
```

---

## 📊 Database Models

- **Skill** - Available skills with categories
- **UserProfile** - Extended user profiles with skills
- **Follow** - User following relationships
- **Match** - Match request system (pending/accepted/rejected)
- **Conversation** - 1-to-1 conversations between users
- **Message** - Individual messages with attachments
- **Notification** - User notifications system

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Django and Django REST Framework communities
- Bootstrap for the UI framework
- All contributors and testers

---

## 📞 Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Check the documentation in the `/docs` folder
- Review the deployment guides

---

## 🎯 Roadmap

### Completed ✅
- User authentication and profiles
- Smart matching algorithm
- Real-time messaging
- Notification system
- Match request workflow
- REST API
- Production deployment setup

### Planned 🚧
- Video call integration
- Skill verification system
- User ratings and reviews
- Calendar/scheduling
- Mobile app (React Native)
- Advanced analytics
- Payment integration

---

**Built with ❤️ using Django, DRF, Bootstrap, and modern web technologies.**

**Status: Production Ready 🚀**

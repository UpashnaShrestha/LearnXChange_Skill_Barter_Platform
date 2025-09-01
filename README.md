# Skill Barter Platform - Connect, Learn, Teach

A complete skill bartering system with Django REST API backend and web interface. Users can teach skills they know and learn skills they want by matching with complementary users.

## 🎯 Core Features

- **User Authentication**: JWT-based session management with registration/login
- **User Profiles**: Skills to teach and learn, followers/following system
- **Smart Matching**: Shows users with opposite skill preferences using intersection logic
- **Follow System**: Connect with relevant users for skill exchange
- **REST API**: Complete API for frontend integration (React/Next.js ready)
- **Web Interface**: Django templates with responsive design

## 🔄 Matching Algorithm

The system finds users where:
- `currentUser.learn_skills ∩ otherUser.teach_skills ≠ ∅` OR
- `currentUser.teach_skills ∩ otherUser.learn_skills ≠ ∅`

**Example:**
- User A: teach=Pottery, learn=Guitar
- User B: teach=Guitar, learn=Pottery
- **Result**: Perfect match - they appear in each other's explore page

## 🚀 Installation

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up database**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

3. **Create sample skills**
   ```bash
   python manage.py populate_skills
   ```

4. **Run server**
   ```bash
   python manage.py runserver
   ```

5. **Access the application**
   - Web Interface: `http://127.0.0.1:8000`
   - API Documentation: `http://127.0.0.1:8000/api/`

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

- **Backend**: Django 4.2 + Django REST Framework
- **Database**: SQLite (supports up to 100 users as specified)
- **Authentication**: JWT tokens via SimpleJWT
- **Frontend Ready**: CORS enabled for React/Next.js
- **Web Interface**: Bootstrap 5 + custom CSS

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

# CHAPTER II - SYSTEM DEVELOPMENT PROCESS
## PART 3: System Design

## 2.4 System Design

### 2.4.1 Database Design

#### 2.4.1.1 Transformation of ER to Relations

**Relation 1: User (Django Built-in)**
```
User(id, username, email, password, first_name, last_name, is_staff, is_active, date_joined)
Primary Key: id
Unique: username, email
```

**Relation 2: Skill**
```
Skill(id, name, category, description)
Primary Key: id
Unique: name
```

**Relation 3: UserProfile**
```
UserProfile(id, user_id, bio, location, latitude, longitude, profile_picture, created_at, updated_at)
Primary Key: id
Foreign Key: user_id REFERENCES User(id) ON DELETE CASCADE
Unique: user_id
```

**Relation 4: UserProfile_skills_to_learn (Many-to-Many)**
```
UserProfile_skills_to_learn(id, userprofile_id, skill_id)
Primary Key: id
Foreign Key: userprofile_id REFERENCES UserProfile(id) ON DELETE CASCADE
Foreign Key: skill_id REFERENCES Skill(id) ON DELETE CASCADE
Unique: (userprofile_id, skill_id)
```

**Relation 5: UserProfile_skills_to_teach (Many-to-Many)**
```
UserProfile_skills_to_teach(id, userprofile_id, skill_id)
Primary Key: id
Foreign Key: userprofile_id REFERENCES UserProfile(id) ON DELETE CASCADE
Foreign Key: skill_id REFERENCES Skill(id) ON DELETE CASCADE
Unique: (userprofile_id, skill_id)
```

**Relation 6: Follow**
```
Follow(id, follower_id, followed_id, created_at)
Primary Key: id
Foreign Key: follower_id REFERENCES User(id) ON DELETE CASCADE
Foreign Key: followed_id REFERENCES User(id) ON DELETE CASCADE
Unique: (follower_id, followed_id)
Check: follower_id != followed_id
```

**Relation 7: Match**
```
Match(id, sender_id, receiver_id, status, message, created_at, updated_at)
Primary Key: id
Foreign Key: sender_id REFERENCES User(id) ON DELETE CASCADE
Foreign Key: receiver_id REFERENCES User(id) ON DELETE CASCADE
Unique: (sender_id, receiver_id)
Check: sender_id != receiver_id
Check: status IN ('pending', 'accepted', 'rejected')
```

**Relation 8: Conversation**
```
Conversation(id, participant1_id, participant2_id, created_at, updated_at)
Primary Key: id
Foreign Key: participant1_id REFERENCES User(id) ON DELETE CASCADE
Foreign Key: participant2_id REFERENCES User(id) ON DELETE CASCADE
Unique: (participant1_id, participant2_id)
Check: participant1_id < participant2_id
```

**Relation 9: Message**
```
Message(id, conversation_id, sender_id, content, message_type, attachment, is_read, is_deleted, is_edited, edited_at, created_at)
Primary Key: id
Foreign Key: conversation_id REFERENCES Conversation(id) ON DELETE CASCADE
Foreign Key: sender_id REFERENCES User(id) ON DELETE CASCADE
Check: message_type IN ('text', 'image', 'file')
Index: (conversation_id, created_at)
```

**Relation 10: Notification**
```
Notification(id, recipient_id, sender_id, notification_type, title, message, link, is_read, created_at)
Primary Key: id
Foreign Key: recipient_id REFERENCES User(id) ON DELETE CASCADE
Foreign Key: sender_id REFERENCES User(id) ON DELETE SET NULL
Check: notification_type IN ('follow', 'message', 'match', 'system')
Index: (recipient_id, is_read, created_at)
```

**Relation 11: SkillRequest**
```
SkillRequest(id, requested_by_id, reviewed_by_id, skill_name, category, description, status, admin_notes, created_at, updated_at)
Primary Key: id
Foreign Key: requested_by_id REFERENCES User(id) ON DELETE CASCADE
Foreign Key: reviewed_by_id REFERENCES User(id) ON DELETE SET NULL
Check: status IN ('pending', 'approved', 'rejected')
```

#### 2.4.1.2 Normalization

**First Normal Form (1NF):**
- All tables have atomic values (no repeating groups)
- Each column contains only one value
- Each row is unique with a primary key
✅ All relations satisfy 1NF

**Second Normal Form (2NF):**
- Must be in 1NF
- All non-key attributes must be fully dependent on the primary key
- No partial dependencies

Analysis:
- UserProfile: All attributes depend on id (not on user_id alone)
- Follow: created_at depends on the composite relationship, not partial
- Match: status, message depend on the complete match relationship
✅ All relations satisfy 2NF

**Third Normal Form (3NF):**
- Must be in 2NF
- No transitive dependencies (non-key attributes depend only on primary key)

Analysis:
- UserProfile: bio, location, latitude, longitude are independent attributes
- Message: content, is_read, created_at depend only on message id
- Notification: title, message, link depend only on notification id
✅ All relations satisfy 3NF

**Boyce-Codd Normal Form (BCNF):**
- Must be in 3NF
- For every functional dependency X → Y, X must be a super key

Analysis:
- All functional dependencies have primary keys or unique constraints as determinants
✅ Database design satisfies BCNF

**Conclusion:** The database schema is fully normalized to BCNF, ensuring data integrity, minimal redundancy, and optimal query performance.

### 2.4.2 Interface and Dialogue Design

#### 2.4.2.1 User Interface Architecture

```
┌─────────────────────────────────────────────────┐
│              Navigation Bar                      │
│  [Logo] [Explore] [Messages] [Matches] [Profile]│
│                              [Notifications] [⚙] │
└─────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────┐
│                                                  │
│              Main Content Area                   │
│                                                  │
│  ┌──────────────┐  ┌──────────────┐            │
│  │              │  │              │            │
│  │   Sidebar    │  │  Primary     │            │
│  │   (Filters)  │  │  Content     │            │
│  │              │  │              │            │
│  └──────────────┘  └──────────────┘            │
│                                                  │
└─────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────┐
│                   Footer                         │
│         © 2024 Skill Barter Platform            │
└─────────────────────────────────────────────────┘
```

#### 2.4.2.2 Key Interface Screens

**1. Login/Registration Screen**
- Clean, centered form design
- Input validation with real-time feedback
- Password strength indicator
- Social login options (future)
- "Forgot Password" link

**2. Profile Management Screen**
- Profile picture upload with preview
- Bio text area with character count
- Location input with map integration
- Skills selection with multi-select dropdowns
- Save/Cancel buttons with confirmation

**3. Explore/Matching Screen**
- Grid/List view toggle
- Category filter sidebar
- User cards showing:
  - Profile picture
  - Username and location
  - Matching skills (highlighted)
  - Match compatibility indicator
  - "Send Request" button
- Pagination controls

**4. Messages Screen**
- Two-panel layout:
  - Left: Conversation list with unread badges
  - Right: Active conversation with messages
- Message input with file attachment
- Real-time message status (sent/read)
- Message actions (edit/delete)

**5. Notifications Screen**
- Chronological list of notifications
- Color-coded by type (follow=blue, message=green, match=orange)
- "Mark all as read" button
- Clickable notifications linking to relevant content
- Delete option for individual notifications

#### 2.4.2.3 Design Principles

1. **Consistency**: Uniform color scheme, typography, and component styling
2. **Responsiveness**: Mobile-first design with Bootstrap grid system
3. **Accessibility**: ARIA labels, keyboard navigation, color contrast compliance
4. **Feedback**: Loading indicators, success/error messages, confirmation dialogs
5. **Simplicity**: Minimal clicks to complete tasks, intuitive navigation

### 2.4.3 Component Diagram (Object-Oriented)

```
┌─────────────────────────────────────────────────────────┐
│                    Presentation Layer                    │
├─────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   Web UI     │  │  REST API    │  │   Admin UI   │ │
│  │ (Templates)  │  │  (JSON)      │  │  (Django)    │ │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘ │
└─────────┼──────────────────┼──────────────────┼─────────┘
          │                  │                  │
┌─────────▼──────────────────▼──────────────────▼─────────┐
│                    Application Layer                     │
├─────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   Views      │  │  API Views   │  │ Serializers  │ │
│  │  (views.py)  │  │(api_views.py)│  │(serializers) │ │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘ │
│         │                  │                  │         │
│  ┌──────▼──────────────────▼──────────────────▼──────┐ │
│  │              Business Logic Layer                  │ │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐  │ │
│  │  │  Matching  │  │ Messaging  │  │Notification│  │ │
│  │  │  Algorithm │  │   System   │  │   System   │  │ │
│  │  └────────────┘  └────────────┘  └────────────┘  │ │
│  └───────────────────────────┬────────────────────────┘ │
└────────────────────────────────┼─────────────────────────┘
                                 │
┌────────────────────────────────▼─────────────────────────┐
│                      Data Layer                          │
├─────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   Models     │  │   Managers   │  │   Signals    │ │
│  │  (models.py) │  │              │  │ (signals.py) │ │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘ │
└─────────┼──────────────────┼──────────────────┼─────────┘
          │                  │                  │
┌─────────▼──────────────────▼──────────────────▼─────────┐
│                    Database Layer                        │
├─────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────┐  │
│  │         Django ORM (Object-Relational Mapper)    │  │
│  └──────────────────────┬───────────────────────────┘  │
│                         │                               │
│  ┌──────────────────────▼───────────────────────────┐  │
│  │  SQLite (Dev) / PostgreSQL (Production)          │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                  External Components                     │
├─────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   Storage    │  │    Cache     │  │   Logging    │ │
│  │  (Media)     │  │   (Redis)    │  │   (Sentry)   │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### 2.4.4 Deployment Diagram

```
┌────────────────────────────────────────────────────────┐
│                    Client Tier                          │
├────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐ │
│  │  Web Browser │  │ Mobile App   │  │  API Client │ │
│  │  (Chrome,    │  │  (Future)    │  │  (Postman)  │ │
│  │   Firefox)   │  │              │  │             │ │
│  └──────┬───────┘  └──────┬───────┘  └──────┬──────┘ │
└─────────┼──────────────────┼──────────────────┼────────┘
          │ HTTPS            │ HTTPS            │ HTTPS
          │                  │                  │
┌─────────▼──────────────────▼──────────────────▼────────┐
│                    Web Server Tier                      │
├────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────┐  │
│  │              Nginx (Reverse Proxy)              │  │
│  │  - SSL/TLS Termination                          │  │
│  │  - Static File Serving                          │  │
│  │  - Load Balancing                               │  │
│  └──────────────────────┬──────────────────────────┘  │
└─────────────────────────┼─────────────────────────────┘
                          │
┌─────────────────────────▼─────────────────────────────┐
│                Application Server Tier                 │
├────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────┐  │
│  │         Gunicorn (WSGI HTTP Server)             │  │
│  │  ┌───────────────────────────────────────────┐  │  │
│  │  │        Django Application                  │  │  │
│  │  │  - Web Views                               │  │  │
│  │  │  - REST API                                │  │  │
│  │  │  - Business Logic                          │  │  │
│  │  │  - ORM                                     │  │  │
│  │  └───────────────────────────────────────────┘  │  │
│  └─────────────────────────┬───────────────────────┘  │
└────────────────────────────┼──────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
┌───────▼────────┐  ┌────────▼────────┐  ┌───────▼────────┐
│  Database Tier │  │   Cache Tier    │  │  Storage Tier  │
├────────────────┤  ├─────────────────┤  ├────────────────┤
│  PostgreSQL    │  │     Redis       │  │  File Storage  │
│  - User Data   │  │  - Sessions     │  │  - Profile Pics│
│  - Skills      │  │  - Cache        │  │  - Attachments │
│  - Messages    │  │  - Rate Limit   │  │  - Media Files │
│  - Matches     │  │                 │  │                │
└────────────────┘  └─────────────────┘  └────────────────┘

┌────────────────────────────────────────────────────────┐
│                  Monitoring & Logging                   │
├────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐ │
│  │    Sentry    │  │  Log Files   │  │  Analytics  │ │
│  │ (Error Track)│  │              │  │             │ │
│  └──────────────┘  └──────────────┘  └─────────────┘ │
└────────────────────────────────────────────────────────┘
```

### 2.4.5 Architecture Patterns

#### 2.4.5.1 MVC (Model-View-Controller) Pattern
The Django framework implements MTV (Model-Template-View), a variant of MVC:

- **Model**: Database models (models.py) - Data structure and business logic
- **Template**: HTML templates - Presentation layer
- **View**: Views and API views - Controller logic

#### 2.4.5.2 RESTful API Architecture
- **Resource-based URLs**: `/api/users/`, `/api/skills/`, `/api/messages/`
- **HTTP Methods**: GET, POST, PUT, DELETE for CRUD operations
- **Stateless**: JWT tokens for authentication
- **JSON Format**: Standard data exchange format

#### 2.4.5.3 Layered Architecture
1. **Presentation Layer**: Templates, API endpoints
2. **Application Layer**: Views, serializers, forms
3. **Business Logic Layer**: Model methods, utility functions
4. **Data Access Layer**: Django ORM, database

#### 2.4.5.4 Repository Pattern
- Models act as repositories for data access
- QuerySets provide abstraction over database queries
- Managers handle complex queries

### 2.4.6 Security Design

#### 2.4.6.1 Authentication & Authorization
- **Password Hashing**: PBKDF2 with SHA256
- **JWT Tokens**: 60-minute expiry, refresh tokens for 7 days
- **Session Management**: Secure cookies with HttpOnly flag
- **Permission Classes**: IsAuthenticated, IsOwner, IsAdmin

#### 2.4.6.2 Data Protection
- **CSRF Protection**: Token-based validation for all POST requests
- **XSS Prevention**: Template auto-escaping, Content Security Policy
- **SQL Injection**: ORM parameterized queries
- **File Upload Security**: Type validation, size limits, sanitization

#### 2.4.6.3 Communication Security
- **HTTPS**: SSL/TLS encryption for all traffic
- **CORS**: Restricted origins for API access
- **Rate Limiting**: Prevent abuse and DDoS attacks
- **Security Headers**: HSTS, X-Frame-Options, X-Content-Type-Options

---

*This section has detailed the comprehensive system design including database normalization, interface design, component architecture, and deployment strategy. The next section will cover implementation details with source code.*

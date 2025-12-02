# CHAPTER II - SYSTEM DEVELOPMENT PROCESS
## PART 4: Implementation

## 2.5 Implementation

### 2.5.1 Tools Used

#### 2.5.1.1 Programming Languages
- **Python 3.11**: Primary backend language
- **JavaScript (ES6)**: Frontend interactivity
- **HTML5**: Markup language for web pages
- **CSS3**: Styling and layout

#### 2.5.1.2 Frameworks and Libraries
- **Django 4.2.7**: Web application framework
- **Django REST Framework 3.14.0**: API development
- **Bootstrap 5.3.0**: Frontend CSS framework
- **jQuery 3.6.0**: JavaScript library

#### 2.5.1.3 Database Platforms
- **SQLite**: Development database
- **PostgreSQL**: Production database

#### 2.5.1.4 Development Tools
- **Visual Studio Code**: Code editor
- **Git**: Version control system
- **Postman**: API testing
- **Docker**: Containerization

#### 2.5.1.5 Additional Libraries
- **Pillow 10.0.1**: Image processing
- **SimpleJWT 5.3.0**: JWT authentication
- **django-cors-headers 4.3.1**: CORS handling
- **Gunicorn 21.2.0**: Production WSGI server
- **WhiteNoise 6.6.0**: Static file serving

### 2.5.2 Implementation Details of Modules

#### Module 1: User Authentication System

**Description**: Handles user registration, login, and authentication using Django's built-in authentication system enhanced with JWT tokens for API access.

**Key Functions:**

**Function 1: User Registration (views.py)**
```python
def register(request):
    """User registration view"""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}!')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})
```
**Output**: Creates new user account and redirects to login page with success message.

**Function 2: API Login with JWT (api_views.py)**
```python
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login(request):
    """Login user and return JWT tokens"""
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return Response({
            'error': 'Username and password required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    user = authenticate(username=username, password=password)
    if user:
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            },
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        })
    
    return Response({
        'error': 'Invalid credentials'
    }, status=status.HTTP_401_UNAUTHORIZED)
```
**Output**: Returns JWT access and refresh tokens for authenticated API access.

#### Module 2: Matching Algorithm System

**Description**: Implements intelligent skill-based matching algorithm to find users with complementary skills.

**Key Function: Get Matching Users (models.py)**
```python
def get_matching_users(self):
    """Find users whose teaching skills match this user's learning skills
    and whose learning skills match this user's teaching skills"""
    from django.db.models import Q
    
    # Get skills this user wants to learn
    learn_skills = self.skills_to_learn.all()
    # Get skills this user can teach
    teach_skills = self.skills_to_teach.all()
    
    if not learn_skills.exists() and not teach_skills.exists():
        return UserProfile.objects.none()
    
    # Find users who can teach what this user wants to learn
    # AND want to learn what this user can teach
    matching_users = UserProfile.objects.filter(
        Q(skills_to_teach__in=learn_skills) |  # They teach what I want to learn
        Q(skills_to_learn__in=teach_skills)    # They want to learn what I teach
    ).exclude(
        user=self.user  # Exclude current user
    ).distinct()
    
    return matching_users
```
**Output**: Returns QuerySet of UserProfile objects with complementary skills.

**Function: Explore View with Matching (views.py)**
```python
@login_required
def explore(request):
    """Explore page showing users with matching opposite skills"""
    try:
        current_profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        current_profile = UserProfile.objects.create(user=request.user)
    
    # Get current user's skills
    user_learning_skills = current_profile.skills_to_learn.all()
    user_teaching_skills = current_profile.skills_to_teach.all()
    
    # Find users with opposite skill preferences
    matching_users = []
    
    if user_learning_skills.exists() or user_teaching_skills.exists():
        # Get potential matches
        matching_profiles = UserProfile.objects.filter(
            Q(skills_to_teach__in=user_learning_skills) |
            Q(skills_to_learn__in=user_teaching_skills)
        ).exclude(user=request.user).distinct().select_related('user')
        
        # Check for each user if a request has been sent
        for profile in matching_profiles:
            # Check match status
            match_status = None
            pending_match = Match.objects.filter(
                Q(sender=request.user, receiver=profile.user) |
                Q(sender=profile.user, receiver=request.user)
            ).first()
            
            if pending_match:
                if pending_match.status == 'pending':
                    if pending_match.sender == request.user:
                        match_status = 'request_sent'
                    else:
                        match_status = 'request_received'
                elif pending_match.status == 'accepted':
                    match_status = 'friends'
            
            # Find skills they can teach to current user
            can_teach_to_user = profile.skills_to_teach.filter(
                id__in=user_learning_skills
            )
            
            # Find skills they want to learn from current user
            wants_to_learn_from_user = profile.skills_to_learn.filter(
                id__in=user_teaching_skills
            )
            
            if can_teach_to_user.exists() or wants_to_learn_from_user.exists():
                matching_users.append({
                    'profile': profile,
                    'can_teach': list(can_teach_to_user),
                    'wants_to_learn': list(wants_to_learn_from_user),
                    'match_status': match_status
                })
    
    context = {
        'matching_users': matching_users,
        'user_learning_skills': user_learning_skills,
        'user_teaching_skills': user_teaching_skills,
    }
    
    return render(request, 'users/explore.html', context)
```
**Output**: Renders explore page with list of matching users showing complementary skills.

#### Module 3: Match Request System

**Description**: Manages match requests between users including sending, accepting, and rejecting requests.

**Function 1: Send Match Request (views.py)**
```python
@login_required
@require_POST
def send_match_request(request):
    """Send a match request to another user"""
    from .models import Match, Notification
    
    user_id = request.POST.get('user_id')
    message = request.POST.get('message', '')
    
    if not user_id:
        return JsonResponse({'error': 'User ID required'}, status=400)
    
    try:
        receiver = User.objects.get(id=user_id)
        
        if receiver == request.user:
            return JsonResponse({
                'error': 'Cannot send match request to yourself'
            }, status=400)
        
        # Check if match already exists
        existing_match = Match.objects.filter(
            Q(sender=request.user, receiver=receiver) |
            Q(sender=receiver, receiver=request.user)
        ).first()
        
        if existing_match:
            return JsonResponse({
                'status': 'error', 
                'error': 'Match request already exists'
            }, status=400)
        
        # Create match request
        match = Match.objects.create(
            sender=request.user,
            receiver=receiver,
            message=message,
            status='pending'
        )
        
        # Create notification
        Notification.objects.create(
            recipient=receiver,
            sender=request.user,
            notification_type='match',
            title='New Match Request',
            message=f'{request.user.username} sent you a match request',
            link=f'/my-matches/'
        )
        
        return JsonResponse({
            'status': 'success',
            'message': f'Match request sent to {receiver.username}'
        })
        
    except User.DoesNotExist:
        return JsonResponse({'error': 'User not found'}, status=404)
```
**Output**: Creates match request and notification, returns JSON success response.

**Function 2: Accept Match Request (models.py)**
```python
def accept(self):
    """Accept the match request and create mutual follows"""
    self.status = 'accepted'
    self.save()
    
    # Create mutual follows if they don't exist
    Follow.objects.get_or_create(follower=self.sender, followed=self.receiver)
    Follow.objects.get_or_create(follower=self.receiver, followed=self.sender)
```
**Output**: Updates match status to accepted and creates mutual follow relationships.

#### Module 4: Messaging System

**Description**: Enables real-time communication between matched users with support for text messages and file attachments.

**Function 1: Send Message (views.py)**
```python
@login_required
@require_POST
def send_message(request):
    """Send a message to another user with support for attachments"""
    from .models import Conversation, Message, Match, Notification
    
    conversation_id = request.POST.get('conversation_id')
    content = request.POST.get('content', '').strip()
    attachment = request.FILES.get('attachment')
    
    if not content and not attachment:
        return JsonResponse({
            'error': 'Message content or attachment is required'
        }, status=400)
    
    try:
        conversation = Conversation.objects.get(id=conversation_id)
        
        # Check if user is a participant
        if not conversation.is_participant(request.user):
            return JsonResponse({
                'error': 'You are not a participant in this conversation'
            }, status=403)
        
        # Check accepted match
        if not conversation.can_message():
            return JsonResponse({
                'error': 'You can only message users who have accepted your match request'
            }, status=403)
        
        # Determine message type
        message_type = 'text'
        if attachment:
            if attachment.content_type.startswith('image/'):
                message_type = 'image'
            else:
                message_type = 'file'
        
        # Create message
        message = Message.objects.create(
            conversation=conversation,
            sender=request.user,
            content=content or '',
            message_type=message_type,
            attachment=attachment
        )
        
        # Update conversation timestamp
        conversation.save()
        
        # Create notification for the other user
        other_user = conversation.get_other_participant(request.user)
        Notification.objects.create(
            recipient=other_user,
            sender=request.user,
            notification_type='message',
            title='New Message',
            message=f'{request.user.username} sent you a message',
            link=f'/messages/conversation/{conversation.id}/'
        )
        
        return JsonResponse({
            'status': 'success',
            'message': {
                'id': message.id,
                'sender': message.sender.username,
                'content': message.content,
                'created_at': message.created_at.isoformat()
            }
        })
        
    except Conversation.DoesNotExist:
        return JsonResponse({'error': 'Conversation not found'}, status=404)
```
**Output**: Creates message with optional attachment and notification, returns JSON with message details.

**Function 2: Get or Create Conversation (models.py)**
```python
@staticmethod
def get_or_create_conversation(user1, user2):
    """Get or create a conversation between two users, ensuring consistent ordering"""
    # Always order users by ID to prevent duplicate conversations
    if user1.id > user2.id:
        user1, user2 = user2, user1
    
    conversation, created = Conversation.objects.get_or_create(
        participant1=user1,
        participant2=user2
    )
    return conversation
```
**Output**: Returns existing conversation or creates new one with consistent participant ordering.

#### Module 5: Notification System

**Description**: Manages user notifications for various activities including follows, messages, and match requests.

**Function 1: Create Follow Notification (models.py)**
```python
@staticmethod
def create_follow_notification(follower, followed):
    """Create a notification when someone follows a user"""
    return Notification.objects.create(
        recipient=followed,
        sender=follower,
        notification_type='follow',
        title='New Follower',
        message=f'{follower.username} started following you',
        link=f'/user/{follower.id}/'
    )
```
**Output**: Creates and returns notification object for new follower.

**Function 2: Mark Notifications as Read (views.py)**
```python
@login_required
@require_POST
def mark_notifications_read(request):
    """Mark notifications as read"""
    notification_id = request.POST.get('notification_id')
    mark_all = request.POST.get('mark_all')
    
    if mark_all:
        # Mark all notifications as read
        updated_count = Notification.objects.filter(
            recipient=request.user,
            is_read=False
        ).update(is_read=True)
        
        return JsonResponse({
            'status': 'success',
            'message': f'{updated_count} notification(s) marked as read'
        })
    elif notification_id:
        # Mark specific notification as read
        try:
            notification = Notification.objects.get(
                id=notification_id,
                recipient=request.user
            )
            notification.mark_as_read()
            
            return JsonResponse({
                'status': 'success',
                'message': 'Notification marked as read'
            })
        except Notification.DoesNotExist:
            return JsonResponse({
                'error': 'Notification not found'
            }, status=404)
```
**Output**: Updates notification read status and returns success response.

#### Module 6: Distance Calculation

**Description**: Calculates geographical distance between users using Haversine formula.

**Function: Calculate Distance (models.py)**
```python
def get_distance_to(self, other_profile):
    """Calculate distance in kilometers between this user and another user"""
    from math import radians, sin, cos, sqrt, atan2
    
    if not all([self.latitude, self.longitude, 
                other_profile.latitude, other_profile.longitude]):
        return None
    
    # Haversine formula
    R = 6371  # Earth's radius in kilometers
    
    lat1, lon1 = radians(float(self.latitude)), radians(float(self.longitude))
    lat2, lon2 = radians(float(other_profile.latitude)), radians(float(other_profile.longitude))
    
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    
    return round(R * c, 2)
```
**Output**: Returns distance in kilometers between two users, or None if location data unavailable.

#### Module 7: REST API Endpoints

**Description**: Provides RESTful API for external integrations and mobile applications.

**Function: Explore Users API (api_views.py)**
```python
class ExploreUsersView(generics.ListAPIView):
    """
    Get users whose teach/learn skills are opposite of current user
    Implements the matching logic: 
    currentUser.learn_skills ∩ otherUser.teach_skills ≠ ∅ OR
    currentUser.teach_skills ∩ otherUser.learn_skills ≠ ∅
    """
    serializer_class = ExploreUserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        try:
            current_profile = user.userprofile
        except UserProfile.DoesNotExist:
            current_profile = UserProfile.objects.create(user=user)
        
        # Get current user's skills
        user_learning_skills = current_profile.skills_to_learn.all()
        user_teaching_skills = current_profile.skills_to_teach.all()
        
        if not user_learning_skills.exists() and not user_teaching_skills.exists():
            return UserProfile.objects.none()
        
        # Find users with matching opposite skills
        matching_users = UserProfile.objects.filter(
            Q(skills_to_teach__in=user_learning_skills) |
            Q(skills_to_learn__in=user_teaching_skills)
        ).exclude(user=user).distinct()
        
        # Filter by category if provided
        category = self.request.query_params.get('category')
        if category:
            matching_users = matching_users.filter(
                Q(skills_to_teach__category=category) |
                Q(skills_to_learn__category=category)
            ).distinct()
        
        return matching_users
```
**Output**: Returns paginated JSON list of matching user profiles.

### 2.5.3 Configuration Files

**settings.py - Core Configuration**
```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'users',
    'admindashboard',
]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
}
```

---

*This section has provided detailed implementation information with key functions and their outputs. The next section will cover comprehensive testing procedures.*

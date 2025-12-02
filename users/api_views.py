from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db.models import Q
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import UserProfile, Skill, Follow, Conversation, Message, Notification, Match
from .serializers import (
    UserRegistrationSerializer, UserProfileSerializer, 
    ExploreUserSerializer, SkillSerializer, FollowSerializer,
    UserProfileUpdateSerializer, MessageSerializer, 
    ConversationSerializer, ConversationDetailSerializer,
    NotificationSerializer, MatchSerializer
)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register(request):
    """Register a new user"""
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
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
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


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
            Q(skills_to_teach__in=user_learning_skills) |  # They teach what I want to learn
            Q(skills_to_learn__in=user_teaching_skills)    # They want to learn what I teach
        ).exclude(user=user).distinct()
        
        # Filter by category if provided
        category = self.request.query_params.get('category')
        if category:
            matching_users = matching_users.filter(
                Q(skills_to_teach__category=category) |
                Q(skills_to_learn__category=category)
            ).distinct()
        
        return matching_users


class UserProfileView(generics.RetrieveUpdateAPIView):
    """Get and update user profile"""
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        profile, created = UserProfile.objects.get_or_create(user=self.request.user)
        return profile
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return UserProfileUpdateSerializer
        return UserProfileSerializer


class UserDetailView(generics.RetrieveAPIView):
    """Get specific user profile by ID"""
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = UserProfile.objects.all()
    lookup_field = 'user_id'


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def follow_user(request, user_id):
    """Follow or unfollow a user"""
    try:
        user_to_follow = User.objects.get(id=user_id)
        
        if user_to_follow == request.user:
            return Response({
                'error': 'Cannot follow yourself'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        follow_obj, created = Follow.objects.get_or_create(
            follower=request.user,
            followed=user_to_follow
        )
        
        if not created:
            # Already following, so unfollow
            follow_obj.delete()
            return Response({
                'status': 'unfollowed',
                'message': f'Unfollowed {user_to_follow.username}'
            })
        else:
            # Create notification for the followed user
            Notification.create_follow_notification(request.user, user_to_follow)
            
            return Response({
                'status': 'followed',
                'message': f'Now following {user_to_follow.username}'
            })
            
    except User.DoesNotExist:
        return Response({
            'error': 'User not found'
        }, status=status.HTTP_404_NOT_FOUND)


class SkillListView(generics.ListAPIView):
    """Get all available skills"""
    serializer_class = SkillSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Skill.objects.all()
    
    def get_queryset(self):
        queryset = Skill.objects.all()
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)
        return queryset.order_by('category', 'name')


class FollowersListView(generics.ListAPIView):
    """Get user's followers"""
    serializer_class = FollowSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user_id = self.kwargs.get('user_id', self.request.user.id)
        return Follow.objects.filter(followed_id=user_id)


class FollowingListView(generics.ListAPIView):
    """Get users that current user is following"""
    serializer_class = FollowSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user_id = self.kwargs.get('user_id', self.request.user.id)
        return Follow.objects.filter(follower_id=user_id)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def skill_categories(request):
    """Get all skill categories"""
    categories = Skill.objects.values_list('category', flat=True).distinct().order_by('category')
    return Response({'categories': list(categories)})


# ==================== MESSAGING ENDPOINTS ====================

def check_accepted_match(user1, user2):
    """Helper function to check if two users have an accepted match"""
    return Match.objects.filter(
        Q(sender=user1, receiver=user2, status='accepted') |
        Q(sender=user2, receiver=user1, status='accepted')
    ).exists()


class ConversationListView(generics.ListAPIView):
    """Get all conversations for the current user"""
    serializer_class = ConversationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        # Get conversations where user is either participant1 or participant2
        return Conversation.objects.filter(
            Q(participant1=user) | Q(participant2=user)
        ).select_related('participant1', 'participant2').prefetch_related('messages')


class ConversationDetailView(generics.RetrieveAPIView):
    """Get a specific conversation with all messages"""
    serializer_class = ConversationDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        return Conversation.objects.filter(
            Q(participant1=user) | Q(participant2=user)
        ).select_related('participant1', 'participant2').prefetch_related('messages__sender')
    
    def retrieve(self, request, *args, **kwargs):
        conversation = self.get_object()
        
        # Check if user is a participant
        if not conversation.is_participant(request.user):
            return Response(
                {'error': 'You are not a participant in this conversation'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Mark all messages from other user as read
        conversation.messages.exclude(sender=request.user).update(is_read=True)
        
        serializer = self.get_serializer(conversation)
        return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def start_conversation(request, user_id):
    """Start or get existing conversation with another user"""
    try:
        other_user = User.objects.get(id=user_id)
        
        if other_user == request.user:
            return Response(
                {'error': 'Cannot start conversation with yourself'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check accepted match
        if not check_accepted_match(request.user, other_user):
            return Response(
                {'error': 'You can only message users who have accepted your match request'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get or create conversation
        conversation = Conversation.get_or_create_conversation(request.user, other_user)
        
        serializer = ConversationDetailSerializer(conversation, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)
        
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def send_message(request, conversation_id):
    """Send a message in a conversation"""
    try:
        conversation = Conversation.objects.get(id=conversation_id)
        
        # Check if user is a participant
        if not conversation.is_participant(request.user):
            return Response(
                {'error': 'You are not a participant in this conversation'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check accepted match
        if not conversation.can_message():
            return Response(
                {'error': 'You can only message users who have accepted your match request'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Validate message content
        content = request.data.get('content', '').strip()
        if not content:
            return Response(
                {'error': 'Message content cannot be empty'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create message
        message = Message.objects.create(
            conversation=conversation,
            sender=request.user,
            content=content
        )
        
        # Update conversation timestamp
        conversation.save()  # This triggers updated_at
        
        serializer = MessageSerializer(message)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
        
    except Conversation.DoesNotExist:
        return Response(
            {'error': 'Conversation not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def conversation_messages(request, conversation_id):
    """Get all messages in a conversation"""
    try:
        conversation = Conversation.objects.get(id=conversation_id)
        
        # Check if user is a participant
        if not conversation.is_participant(request.user):
            return Response(
                {'error': 'You are not a participant in this conversation'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Mark messages as read
        conversation.messages.exclude(sender=request.user).update(is_read=True)
        
        messages = conversation.messages.all()
        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)
        
    except Conversation.DoesNotExist:
        return Response(
            {'error': 'Conversation not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mark_messages_read(request, conversation_id):
    """Mark all messages in a conversation as read"""
    try:
        conversation = Conversation.objects.get(id=conversation_id)
        
        # Check if user is a participant
        if not conversation.is_participant(request.user):
            return Response(
                {'error': 'You are not a participant in this conversation'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Mark all messages from other user as read
        updated_count = conversation.messages.exclude(
            sender=request.user
        ).filter(is_read=False).update(is_read=True)
        
        return Response({
            'status': 'success',
            'marked_read': updated_count
        })
        
    except Conversation.DoesNotExist:
        return Response(
            {'error': 'Conversation not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def unread_count(request):
    """Get total unread message count for current user"""
    user = request.user
    
    # Get all conversations for user
    conversations = Conversation.objects.filter(
        Q(participant1=user) | Q(participant2=user)
    )
    
    total_unread = 0
    for conversation in conversations:
        total_unread += conversation.messages.filter(
            is_read=False
        ).exclude(sender=user).count()
    
    return Response({'unread_count': total_unread})


# ==================== NOTIFICATION ENDPOINTS ====================

class NotificationListView(generics.ListAPIView):
    """Get all notifications for the current user"""
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def unread_notifications_count(request):
    """Get count of unread notifications"""
    count = Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).count()
    return Response({'unread_count': count})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mark_notification_read(request, notification_id):
    """Mark a specific notification as read"""
    try:
        notification = Notification.objects.get(
            id=notification_id,
            recipient=request.user
        )
        notification.mark_as_read()
        return Response({'status': 'success'})
    except Notification.DoesNotExist:
        return Response(
            {'error': 'Notification not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mark_all_notifications_read(request):
    """Mark all notifications as read for current user"""
    updated_count = Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).update(is_read=True)
    
    return Response({
        'status': 'success',
        'marked_read': updated_count
    })


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def delete_notification(request, notification_id):
    """Delete a specific notification"""
    try:
        notification = Notification.objects.get(
            id=notification_id,
            recipient=request.user
        )
        notification.delete()
        return Response({'status': 'success'})
    except Notification.DoesNotExist:
        return Response(
            {'error': 'Notification not found'},
            status=status.HTTP_404_NOT_FOUND
        )


# ==================== MATCH REQUEST ENDPOINTS ====================

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def send_match_request(request, user_id):
    """Send a match request to another user"""
    try:
        receiver = User.objects.get(id=user_id)
        
        if receiver == request.user:
            return Response(
                {'error': 'Cannot send match request to yourself'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if match already exists
        existing_match = Match.objects.filter(
            Q(sender=request.user, receiver=receiver) |
            Q(sender=receiver, receiver=request.user)
        ).first()
        
        if existing_match:
            return Response(
                {'error': 'Match request already exists', 'status': existing_match.status},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create match request
        message = request.data.get('message', '')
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
            link='/my-matches/'
        )
        
        serializer = MatchSerializer(match)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
        
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def accept_match_request(request, match_id):
    """Accept a match request"""
    try:
        match = Match.objects.get(id=match_id, receiver=request.user)
        match.accept()
        
        # Create notification for sender
        Notification.objects.create(
            recipient=match.sender,
            sender=request.user,
            notification_type='match',
            title='Match Request Accepted',
            message=f'{request.user.username} accepted your match request',
            link='/my-matches/'
        )
        
        serializer = MatchSerializer(match)
        return Response(serializer.data)
        
    except Match.DoesNotExist:
        return Response(
            {'error': 'Match request not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def reject_match_request(request, match_id):
    """Reject a match request"""
    try:
        match = Match.objects.get(id=match_id, receiver=request.user)
        match.reject()
        
        serializer = MatchSerializer(match)
        return Response(serializer.data)
        
    except Match.DoesNotExist:
        return Response(
            {'error': 'Match request not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def match_requests(request):
    """Get pending match requests received by current user"""
    pending_requests = Match.objects.filter(
        receiver=request.user,
        status='pending'
    ).select_related('sender').order_by('-created_at')
    
    serializer = MatchSerializer(pending_requests, many=True)
    return Response({
        'count': pending_requests.count(),
        'requests': serializer.data
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def match_requests_sent(request):
    """Get match requests sent by current user"""
    sent_requests = Match.objects.filter(
        sender=request.user
    ).select_related('receiver').order_by('-created_at')
    
    serializer = MatchSerializer(sent_requests, many=True)
    return Response({
        'count': sent_requests.count(),
        'requests': serializer.data
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def accepted_matches(request):
    """Get all accepted matches for current user"""
    matches = Match.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user),
        status='accepted'
    ).select_related('sender', 'receiver').order_by('-updated_at')
    
    serializer = MatchSerializer(matches, many=True)
    return Response({
        'count': matches.count(),
        'matches': serializer.data
    })


@login_required
def potential_matches_count(request):
    """Get count of new potential matches for the current user"""
    try:
        current_profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        return JsonResponse({'count': 0})
    
    # Get user's skills
    user_learning_skills = current_profile.skills_to_learn.all()
    user_teaching_skills = current_profile.skills_to_teach.all()
    
    if not user_learning_skills.exists() and not user_teaching_skills.exists():
        return JsonResponse({'count': 0})
    
    # Find users with complementary skills
    potential_profiles = UserProfile.objects.filter(
        Q(skills_to_teach__in=user_learning_skills) |
        Q(skills_to_learn__in=user_teaching_skills)
    ).exclude(user=request.user).distinct()
    
    # Exclude users already matched
    existing_matches = Match.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user)
    ).values_list('sender_id', 'receiver_id')
    
    excluded_user_ids = set()
    for sender_id, receiver_id in existing_matches:
        excluded_user_ids.add(sender_id)
        excluded_user_ids.add(receiver_id)
    excluded_user_ids.discard(request.user.id)
    
    potential_profiles = potential_profiles.exclude(user_id__in=excluded_user_ids)
    
    count = potential_profiles.count()
    
    return JsonResponse({
        'count': count
    })

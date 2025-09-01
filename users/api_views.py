from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db.models import Q
from .models import UserProfile, Skill, Follow
from .serializers import (
    UserRegistrationSerializer, UserProfileSerializer, 
    ExploreUserSerializer, SkillSerializer, FollowSerializer,
    UserProfileUpdateSerializer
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

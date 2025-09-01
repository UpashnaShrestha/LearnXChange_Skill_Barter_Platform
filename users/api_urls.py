from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import api_views

urlpatterns = [
    # Authentication endpoints
    path('register/', api_views.register, name='api_register'),
    path('login/', api_views.login, name='api_login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # User profile endpoints
    path('profile/', api_views.UserProfileView.as_view(), name='api_profile'),
    path('users/<int:user_id>/', api_views.UserDetailView.as_view(), name='api_user_detail'),
    
    # Explore and matching
    path('users/explore/', api_views.ExploreUsersView.as_view(), name='api_explore'),
    
    # Follow system
    path('users/follow/<int:user_id>/', api_views.follow_user, name='api_follow_user'),
    path('users/<int:user_id>/followers/', api_views.FollowersListView.as_view(), name='api_followers'),
    path('users/<int:user_id>/following/', api_views.FollowingListView.as_view(), name='api_following'),
    
    # Skills
    path('skills/', api_views.SkillListView.as_view(), name='api_skills'),
    path('skills/categories/', api_views.skill_categories, name='api_skill_categories'),
]

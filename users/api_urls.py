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
    
    # Messaging endpoints
    path('conversations/', api_views.ConversationListView.as_view(), name='api_conversations'),
    path('conversations/<int:pk>/', api_views.ConversationDetailView.as_view(), name='api_conversation_detail'),
    path('conversations/start/<int:user_id>/', api_views.start_conversation, name='api_start_conversation'),
    path('conversations/<int:conversation_id>/messages/', api_views.conversation_messages, name='api_conversation_messages'),
    path('conversations/<int:conversation_id>/send/', api_views.send_message, name='api_send_message'),
    path('conversations/<int:conversation_id>/mark-read/', api_views.mark_messages_read, name='api_mark_messages_read'),
    path('messages/unread-count/', api_views.unread_count, name='api_unread_count'),
    
    # Match Request endpoints
    path('match/send/<int:user_id>/', api_views.send_match_request, name='api_send_match_request'),
    path('match/<int:match_id>/accept/', api_views.accept_match_request, name='api_accept_match_request'),
    path('match/<int:match_id>/reject/', api_views.reject_match_request, name='api_reject_match_request'),
    path('match/requests/', api_views.match_requests, name='api_match_requests'),
    path('match/sent/', api_views.match_requests_sent, name='api_match_requests_sent'),
    path('match/accepted/', api_views.accepted_matches, name='api_accepted_matches'),
    
    # Notification endpoints
    path('notifications/', api_views.NotificationListView.as_view(), name='api_notifications'),
    path('notifications/unread-count/', api_views.unread_notifications_count, name='api_unread_notifications_count'),
    path('notifications/<int:notification_id>/mark-read/', api_views.mark_notification_read, name='api_mark_notification_read'),
    path('notifications/mark-all-read/', api_views.mark_all_notifications_read, name='api_mark_all_notifications_read'),
    path('notifications/<int:notification_id>/delete/', api_views.delete_notification, name='api_delete_notification'),
    
    # Potential matches count
    path('potential-matches-count/', api_views.potential_matches_count, name='api_potential_matches_count'),
]

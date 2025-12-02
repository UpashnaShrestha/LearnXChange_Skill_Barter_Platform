from django.urls import path
from . import views

app_name = 'admindashboard'

urlpatterns = [
    # Main dashboard
    path('', views.dashboard_overview, name='dashboard'),
    
    # Management pages
    path('users/', views.users_management, name='users'),
    path('skills/', views.skills_management, name='skills'),
    path('matches/', views.matches_management, name='matches'),
    path('messages/', views.messages_monitoring, name='messages'),
    path('notifications/', views.notifications_management, name='notifications'),
    path('analytics/', views.analytics, name='analytics'),
    path('settings/', views.settings, name='settings'),
    
    # AJAX actions
    path('ajax/toggle-user-status/', views.toggle_user_status, name='toggle_user_status'),
    path('ajax/delete-user/', views.delete_user, name='delete_user'),
    path('ajax/add-skill/', views.add_skill, name='add_skill'),
    path('ajax/delete-skill/', views.delete_skill, name='delete_skill'),
    path('ajax/update-match-status/', views.update_match_status, name='update_match_status'),
    path('ajax/delete-match/', views.delete_match, name='delete_match'),
    path('ajax/delete-conversation/', views.delete_conversation, name='delete_conversation'),
    path('ajax/broadcast-notification/', views.broadcast_notification, name='broadcast_notification'),
    path('ajax/delete-notification/', views.delete_notification, name='delete_notification'),
    path('ajax/approve-skill-request/', views.approve_skill_request, name='approve_skill_request'),
    path('ajax/reject-skill-request/', views.reject_skill_request, name='reject_skill_request'),
]

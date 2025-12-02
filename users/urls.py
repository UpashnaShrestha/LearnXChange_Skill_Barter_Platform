from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from . import views_email
from . import views_skills

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('verification-sent/', views_email.verification_sent, name='verification_sent'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # Password Reset URLs
    path('password-reset/', 
         auth_views.PasswordResetView.as_view(
             template_name='registration/password_reset_form.html',
             email_template_name='registration/password_reset_email.html',
             subject_template_name='registration/password_reset_subject.txt'
         ), 
         name='password_reset'),
    path('password-reset/done/', 
         auth_views.PasswordResetDoneView.as_view(
             template_name='registration/password_reset_done.html'
         ), 
         name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', 
         auth_views.PasswordResetConfirmView.as_view(
             template_name='registration/password_reset_confirm.html'
         ), 
         name='password_reset_confirm'),
    path('password-reset-complete/', 
         auth_views.PasswordResetCompleteView.as_view(
             template_name='registration/password_reset_complete.html'
         ), 
         name='password_reset_complete'),
    
    path('profile/', views.profile, name='profile'),
    path('explore/', views.explore, name='explore'),
    path('follow/', views.follow_user, name='follow_user'),
    path('user/<int:user_id>/', views.user_detail, name='user_detail'),
    
    # Skills URLs
    path('skills/', views.skill_listings, name='skill_listings'),
    path('skills/category/<str:category>/', views.skills_by_category, name='skills_by_category'),
    path('skills/add/', views.add_skill, name='add_skill'),
    
    # Users URLs
    path('users/', views.all_users, name='all_users'),
    path('users/category/<str:category>/', views.users_by_category, name='users_by_category'),
    
    # Messages URLs
    path('messages/', views.messages_view, name='messages'),
    path('messages/conversation/<int:conversation_id>/', views.conversation_detail, name='conversation_detail'),
    path('messages/send/', views.send_message, name='send_message'),
    path('messages/start/<int:user_id>/', views.start_conversation_view, name='start_conversation'),
    
    # Notifications URLs
    path('notifications/', views.all_notifications, name='all_notifications'),
    path('notifications/mark-read/', views.mark_notifications_read, name='mark_notifications_read'),
    
    # User Profile Related URLs
    path('my-skills/', views.my_skills, name='my_skills'),
    path('my-matches/', views.my_matches, name='my_matches'),
    
    # Match Request URLs
    path('match/send/', views.send_match_request, name='send_match_request'),
    path('match/accept/', views.accept_match_request, name='accept_match_request'),
    path('match/reject/', views.reject_match_request, name='reject_match_request'),
    
    # Message Edit/Delete URLs
    path('message/delete/', views.delete_message, name='delete_message'),
    path('message/edit/', views.edit_message, name='edit_message'),
    
    # Legal Pages
    path('privacy/', views.privacy_policy, name='privacy_policy'),
    path('terms/', views.terms_of_service, name='terms_of_service'),
    
    # API URLs
    path('api/notifications/unread/', views.get_unread_notifications, name='get_unread_notifications'),
    path('api/match-requests/', views.get_match_requests, name='get_match_requests'),
    
    # Email Verification URLs
    path('verify-email/<uuid:token>/', views_email.verify_email, name='verify_email'),
    path('resend-verification/', views_email.resend_verification, name='resend_verification'),
    path('verification-pending/', views_email.verification_pending, name='verification_pending'),
    
    # Custom Skill Request URLs
    path('request-skill/', views_skills.request_custom_skill, name='request_custom_skill'),
    path('my-skill-requests/', views_skills.my_skill_requests, name='my_skill_requests'),
    path('api/skill-categories/', views_skills.get_skill_categories, name='get_skill_categories'),
]

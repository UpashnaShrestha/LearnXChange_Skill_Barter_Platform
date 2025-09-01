from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('profile/', views.profile, name='profile'),
    path('explore/', views.explore, name='explore'),
    path('follow/', views.follow_user, name='follow_user'),
    path('user/<int:user_id>/', views.user_detail, name='user_detail'),
    
    # Skills URLs
    path('skills/', views.skill_listings, name='skill_listings'),
    path('skills/category/<str:category>/', views.skills_by_category, name='skills_by_category'),
    
    # Users URLs
    path('users/', views.all_users, name='all_users'),
    path('users/category/<str:category>/', views.users_by_category, name='users_by_category'),
    
    # Messages URLs
    path('messages/', views.messages_view, name='messages'),
    path('messages/send/', views.send_message, name='send_message'),
    
    # Notifications URLs
    path('notifications/', views.all_notifications, name='all_notifications'),
    path('notifications/mark-read/', views.mark_notifications_read, name='mark_notifications_read'),
    
    # User Profile Related URLs
    path('my-skills/', views.my_skills, name='my_skills'),
    path('my-matches/', views.my_matches, name='my_matches'),
    path('following/', views.following, name='following'),
    path('bookmarks/', views.bookmarks, name='bookmarks'),
    path('settings/', views.settings, name='settings'),
]

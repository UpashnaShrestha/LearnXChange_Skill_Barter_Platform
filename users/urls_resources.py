"""
URL patterns for Resource Sharing / SkillFeed
"""
from django.urls import path
from . import views_resources

urlpatterns = [
    # Main feed
    path('', views_resources.resource_feed, name='resource_feed'),
    
    # Create, edit, delete posts
    path('create/', views_resources.create_resource_post, name='create_resource_post'),
    path('<int:pk>/', views_resources.resource_detail, name='resource_detail'),
    path('<int:pk>/edit/', views_resources.edit_post, name='edit_resource_post'),
    path('<int:pk>/delete/', views_resources.delete_post, name='delete_resource_post'),
    
    # Like functionality
    path('<int:pk>/like/', views_resources.toggle_like, name='toggle_like'),
    
    # Comment functionality
    path('comment/<int:pk>/delete/', views_resources.delete_comment, name='delete_comment'),
    
    # Report functionality
    path('<int:pk>/report/', views_resources.report_post, name='report_post'),
    
    # User-specific views
    path('my-posts/', views_resources.my_posts, name='my_resource_posts'),
    path('user/<str:username>/', views_resources.user_resources, name='user_resources'),
    
    # Notifications
    path('notifications/', views_resources.notifications, name='notifications'),
    path('notifications/<int:pk>/read/', views_resources.mark_notification_read, name='mark_notification_read'),
]

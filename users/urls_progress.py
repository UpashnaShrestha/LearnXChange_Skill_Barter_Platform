"""
URL patterns for Progress Tracker
"""
from django.urls import path
from . import views_progress

urlpatterns = [
    # Main dashboard
    path('my-progress/', views_progress.progress_dashboard, name='progress_dashboard'),
    
    # Detail views
    path('my-progress/<int:pk>/', views_progress.progress_detail, name='progress_detail'),
    
    # Manual progress creation
    path('my-progress/create/', views_progress.create_progress_manually, name='create_progress'),
    
    # Notes management
    path('my-progress/note/<int:note_id>/delete/', views_progress.delete_progress_note, name='delete_progress_note'),
    
    # API endpoints
    path('api/progress/stats/', views_progress.progress_stats_api, name='progress_stats_api'),
    
    # Widgets
    path('my-progress/widget/overview/', views_progress.progress_overview, name='progress_overview'),
]

"""
URL patterns for Learning Session Scheduler
"""
from django.urls import path
from . import views_sessions

urlpatterns = [
    # Calendar and list views
    path('sessions/', views_sessions.session_calendar, name='session_calendar'),
    path('sessions/list/', views_sessions.session_list, name='session_list'),
    
    # CRUD operations
    path('sessions/create/', views_sessions.session_create, name='session_create'),
    path('sessions/<int:pk>/', views_sessions.session_detail, name='session_detail'),
    path('sessions/<int:pk>/update/', views_sessions.session_update, name='session_update'),
    path('sessions/<int:pk>/complete/', views_sessions.session_complete, name='session_complete'),
    path('sessions/<int:pk>/cancel/', views_sessions.session_cancel, name='session_cancel'),
    
    # Video Call operations
    path('sessions/<int:pk>/join/', views_sessions.session_join_video, name='session_join_video'),
    path('sessions/<int:pk>/end/', views_sessions.session_end_video, name='session_end_video'),
    
    # AJAX endpoints
    path('api/sessions/create/', views_sessions.session_create_ajax, name='session_create_ajax'),
    path('api/sessions/events/', views_sessions.session_events_json, name='session_events_json'),
    path('api/sessions/<int:pk>/video-status/', views_sessions.session_video_status, name='session_video_status'),
    
    # Widgets
    path('sessions/widget/upcoming/', views_sessions.upcoming_sessions_widget, name='upcoming_sessions_widget'),
]

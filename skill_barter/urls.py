"""skill_barter URL Configuration"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('dashboard/', include('admindashboard.urls')),  # Custom Admin Dashboard
    path('admin/', admin.site.urls),  # Django default admin
    path('api/', include('users.api_urls')),  # REST API endpoints
    path('feed/', include('users.urls_resources')),  
    path('', include('users.urls_sessions')),
    path('', include('users.urls_progress')),
    path('', include('users.urls')),          # Web interface
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

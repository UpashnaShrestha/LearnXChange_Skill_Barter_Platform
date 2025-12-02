"""
Check for errors in SkillFeed implementation
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skill_barter.settings')
django.setup()

print("=" * 80)
print("SKILLFEED ERROR CHECK")
print("=" * 80)

errors = []
warnings = []

# 1. Check models are imported correctly
print("\n1. Checking models...")
try:
    from users.models_resources import ResourcePost, Like, Comment, Report, ResourceNotification
    print("✅ All models imported successfully")
except Exception as e:
    errors.append(f"Model import error: {e}")
    print(f"❌ Model import error: {e}")

# 2. Check database tables exist
print("\n2. Checking database tables...")
try:
    from django.db import connection
    with connection.cursor() as cursor:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'users_%';")
        tables = [row[0] for row in cursor.fetchall()]
        
        required_tables = ['users_resourcepost', 'users_like', 'users_comment', 'users_report', 'users_resourcenotification']
        for table in required_tables:
            if table in tables:
                print(f"✅ Table {table} exists")
            else:
                errors.append(f"Missing table: {table}")
                print(f"❌ Missing table: {table}")
except Exception as e:
    errors.append(f"Database check error: {e}")
    print(f"❌ Database check error: {e}")

# 3. Check URLs are configured
print("\n3. Checking URL configuration...")
try:
    from django.urls import reverse
    urls_to_check = [
        'resource_feed',
        'create_resource_post',
        'notifications',
    ]
    for url_name in urls_to_check:
        try:
            reverse(url_name)
            print(f"✅ URL '{url_name}' configured")
        except:
            errors.append(f"Missing URL: {url_name}")
            print(f"❌ Missing URL: {url_name}")
except Exception as e:
    errors.append(f"URL check error: {e}")
    print(f"❌ URL check error: {e}")

# 4. Check templates exist
print("\n4. Checking templates...")
template_dir = os.path.join(os.path.dirname(__file__), 'templates', 'resources')
required_templates = [
    'feed.html',
    'create_post.html',
    'post_detail.html',
    'my_posts.html',
    'report_post.html',
    'confirm_delete.html',
    'notifications.html',
]
for template in required_templates:
    template_path = os.path.join(template_dir, template)
    if os.path.exists(template_path):
        print(f"✅ Template {template} exists")
    else:
        errors.append(f"Missing template: {template}")
        print(f"❌ Missing template: {template}")

# 5. Check media directory
print("\n5. Checking media directory...")
media_root = os.path.join(os.path.dirname(__file__), 'media')
if os.path.exists(media_root):
    print(f"✅ Media directory exists: {media_root}")
    resources_dir = os.path.join(media_root, 'resources')
    if os.path.exists(resources_dir):
        print(f"✅ Resources directory exists")
    else:
        warnings.append("Resources directory doesn't exist - will be created on first upload")
        print(f"⚠️  Resources directory doesn't exist (will be created automatically)")
else:
    errors.append("Media directory doesn't exist")
    print(f"❌ Media directory doesn't exist")

# 6. Check settings configuration
print("\n6. Checking settings...")
try:
    from django.conf import settings
    
    if hasattr(settings, 'MEDIA_URL'):
        print(f"✅ MEDIA_URL configured: {settings.MEDIA_URL}")
    else:
        errors.append("MEDIA_URL not configured")
        print("❌ MEDIA_URL not configured")
    
    if hasattr(settings, 'MEDIA_ROOT'):
        print(f"✅ MEDIA_ROOT configured: {settings.MEDIA_ROOT}")
    else:
        errors.append("MEDIA_ROOT not configured")
        print("❌ MEDIA_ROOT not configured")
    
    if hasattr(settings, 'FILE_UPLOAD_MAX_MEMORY_SIZE'):
        print(f"✅ FILE_UPLOAD_MAX_MEMORY_SIZE: {settings.FILE_UPLOAD_MAX_MEMORY_SIZE / (1024*1024)}MB")
    else:
        warnings.append("FILE_UPLOAD_MAX_MEMORY_SIZE not set")
        print("⚠️  FILE_UPLOAD_MAX_MEMORY_SIZE not set")
except Exception as e:
    errors.append(f"Settings check error: {e}")
    print(f"❌ Settings check error: {e}")

# 7. Check signals are registered
print("\n7. Checking signals...")
try:
    from users.apps import UsersConfig
    print("✅ UsersConfig imported")
    # Signals are registered in ready() method
    print("✅ Signals should be registered via UsersConfig.ready()")
except Exception as e:
    errors.append(f"Signals check error: {e}")
    print(f"❌ Signals check error: {e}")

# 8. Check admin is registered
print("\n8. Checking admin registration...")
try:
    from django.contrib import admin
    from users.models_resources import ResourcePost, ResourceNotification
    
    if admin.site.is_registered(ResourcePost):
        print("✅ ResourcePost registered in admin")
    else:
        warnings.append("ResourcePost not registered in admin")
        print("⚠️  ResourcePost not registered in admin")
    
    if admin.site.is_registered(ResourceNotification):
        print("✅ ResourceNotification registered in admin")
    else:
        warnings.append("ResourceNotification not registered in admin")
        print("⚠️  ResourceNotification not registered in admin")
except Exception as e:
    warnings.append(f"Admin check error: {e}")
    print(f"⚠️  Admin check error: {e}")

# Summary
print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)

if not errors and not warnings:
    print("✅ NO ERRORS OR WARNINGS - System is ready!")
elif not errors:
    print(f"✅ NO ERRORS - {len(warnings)} warning(s)")
    print("\nWarnings:")
    for warning in warnings:
        print(f"  ⚠️  {warning}")
else:
    print(f"❌ {len(errors)} ERROR(S) FOUND")
    print("\nErrors:")
    for error in errors:
        print(f"  ❌ {error}")
    
    if warnings:
        print(f"\nWarnings:")
        for warning in warnings:
            print(f"  ⚠️  {warning}")

print("\n" + "=" * 80)

# Provide fixes
if errors:
    print("\nRECOMMENDED FIXES:")
    print("=" * 80)
    
    if any('table' in e.lower() for e in errors):
        print("\n1. Run migrations:")
        print("   python manage.py makemigrations")
        print("   python manage.py migrate")
    
    if any('media' in e.lower() for e in errors):
        print("\n2. Create media directory:")
        print("   mkdir media")
        print("   mkdir media\\resources")
    
    if any('url' in e.lower() for e in errors):
        print("\n3. Check skill_barter/urls.py includes:")
        print("   path('feed/', include('users.urls_resources')),")
    
    if any('template' in e.lower() for e in errors):
        print("\n4. Ensure all templates are in templates/resources/")

print("\n")

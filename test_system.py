"""
System Health Check Script
Tests frontend, backend, and database for errors
"""

import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skill_barter.settings')
django.setup()

from django.contrib.auth.models import User
from users.models import Skill, UserProfile, Notification, SkillRequest
from django.db import connection

print("=" * 60)
print("SYSTEM HEALTH CHECK")
print("=" * 60)

# 1. Database Connection Test
print("\n1. DATABASE CONNECTION TEST")
print("-" * 60)
try:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        print("✅ Database connection: OK")
except Exception as e:
    print(f"❌ Database connection: FAILED - {e}")

# 2. Model Tests
print("\n2. MODEL TESTS")
print("-" * 60)

models_to_test = [
    ('User', User),
    ('Skill', Skill),
    ('UserProfile', UserProfile),
    ('Notification', Notification),
    ('SkillRequest', SkillRequest),
]

for model_name, model in models_to_test:
    try:
        count = model.objects.count()
        print(f"✅ {model_name}: {count} records")
    except Exception as e:
        print(f"❌ {model_name}: FAILED - {e}")

# 3. Admin User Test
print("\n3. ADMIN USER TEST")
print("-" * 60)
try:
    admin = User.objects.filter(is_superuser=True).first()
    if admin:
        print(f"✅ Admin user found: {admin.username}")
        print(f"   Email: {admin.email}")
        print(f"   Staff: {admin.is_staff}")
        print(f"   Superuser: {admin.is_superuser}")
    else:
        print("⚠️  No admin user found")
except Exception as e:
    print(f"❌ Admin user check: FAILED - {e}")

# 4. Notification Test
print("\n4. NOTIFICATION SYSTEM TEST")
print("-" * 60)
try:
    total_notifications = Notification.objects.count()
    unread_notifications = Notification.objects.filter(is_read=False).count()
    print(f"✅ Total notifications: {total_notifications}")
    print(f"✅ Unread notifications: {unread_notifications}")
except Exception as e:
    print(f"❌ Notification test: FAILED - {e}")

# 5. Skill Request Test
print("\n5. SKILL REQUEST SYSTEM TEST")
print("-" * 60)
try:
    total_requests = SkillRequest.objects.count()
    pending_requests = SkillRequest.objects.filter(status='pending').count()
    approved_requests = SkillRequest.objects.filter(status='approved').count()
    rejected_requests = SkillRequest.objects.filter(status='rejected').count()
    print(f"✅ Total skill requests: {total_requests}")
    print(f"   Pending: {pending_requests}")
    print(f"   Approved: {approved_requests}")
    print(f"   Rejected: {rejected_requests}")
except Exception as e:
    print(f"❌ Skill request test: FAILED - {e}")

# 6. Signal Test
print("\n6. SIGNAL CONFIGURATION TEST")
print("-" * 60)
try:
    from admindashboard import signals
    print("✅ Signals module imported successfully")
    print("   - notify_admin_new_user")
    print("   - notify_admin_new_skill")
    print("   - notify_admin_skill_request")
except Exception as e:
    print(f"❌ Signal test: FAILED - {e}")

# 7. Context Processor Test
print("\n7. CONTEXT PROCESSOR TEST")
print("-" * 60)
try:
    from admindashboard.context_processors import admin_notifications
    print("✅ Context processor imported successfully")
    print("   - admin_notifications")
except Exception as e:
    print(f"❌ Context processor test: FAILED - {e}")

# 8. URL Configuration Test
print("\n8. URL CONFIGURATION TEST")
print("-" * 60)
try:
    from django.urls import reverse
    urls_to_test = [
        'admindashboard:dashboard',
        'admindashboard:users',
        'admindashboard:skills',
        'admindashboard:matches',
        'admindashboard:messages',
        'admindashboard:notifications',
        'admindashboard:analytics',
        'admindashboard:settings',
    ]
    
    for url_name in urls_to_test:
        try:
            url = reverse(url_name)
            print(f"✅ {url_name}: {url}")
        except Exception as e:
            print(f"❌ {url_name}: FAILED - {e}")
except Exception as e:
    print(f"❌ URL test: FAILED - {e}")

# 9. Template Test
print("\n9. TEMPLATE EXISTENCE TEST")
print("-" * 60)
import os
from django.conf import settings

templates_to_check = [
    'admindashboard/base_admin.html',
    'admindashboard/dashboard.html',
    'admindashboard/users.html',
    'admindashboard/skills.html',
    'admindashboard/matches.html',
    'admindashboard/messages.html',
    'admindashboard/notifications.html',
    'admindashboard/analytics.html',
    'admindashboard/settings.html',
]

for template in templates_to_check:
    template_path = os.path.join(settings.BASE_DIR, 'admindashboard', 'templates', template)
    if os.path.exists(template_path):
        print(f"✅ {template}")
    else:
        print(f"❌ {template}: NOT FOUND")

# Summary
print("\n" + "=" * 60)
print("SYSTEM HEALTH CHECK COMPLETE")
print("=" * 60)
print("\n✅ If all tests passed, your system is ready!")
print("🔗 Access dashboard at: http://127.0.0.1:8000/dashboard/")
print("👤 Login: UpashnaAdmin / djangoproject")
print("\n")

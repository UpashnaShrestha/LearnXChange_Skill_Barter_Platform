"""
Comprehensive Error Check Script
Checks all aspects of the system for errors
"""

import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skill_barter.settings')
django.setup()

from django.contrib.auth.models import User
from users.models import Skill, UserProfile, Notification, SkillRequest, Match, Conversation, Message, Follow
from django.db import connection
from django.core.management import call_command

print("=" * 70)
print("COMPREHENSIVE ERROR CHECK")
print("=" * 70)

errors_found = []
warnings_found = []

# 1. Database Connection
print("\n1. DATABASE CONNECTION")
print("-" * 70)
try:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        print("✅ Database connection: OK")
except Exception as e:
    errors_found.append(f"Database connection: {e}")
    print(f"❌ Database connection: FAILED - {e}")

# 2. Models Check
print("\n2. MODELS CHECK")
print("-" * 70)
models_to_test = [
    ('User', User),
    ('Skill', Skill),
    ('UserProfile', UserProfile),
    ('Notification', Notification),
    ('SkillRequest', SkillRequest),
    ('Match', Match),
    ('Conversation', Conversation),
    ('Message', Message),
    ('Follow', Follow),
]

for model_name, model in models_to_test:
    try:
        count = model.objects.count()
        print(f"✅ {model_name}: {count} records")
    except Exception as e:
        errors_found.append(f"{model_name} model: {e}")
        print(f"❌ {model_name}: FAILED - {e}")

# 3. Migrations Check
print("\n3. MIGRATIONS CHECK")
print("-" * 70)
try:
    from io import StringIO
    from django.core.management import call_command
    
    out = StringIO()
    call_command('showmigrations', '--plan', stdout=out)
    migrations_output = out.getvalue()
    
    if '[X]' in migrations_output or '[ ]' not in migrations_output:
        print("✅ All migrations applied")
    else:
        unapplied = [line for line in migrations_output.split('\n') if '[ ]' in line]
        if unapplied:
            warnings_found.append(f"Unapplied migrations: {len(unapplied)}")
            print(f"⚠️  Unapplied migrations found: {len(unapplied)}")
            for migration in unapplied[:5]:
                print(f"   {migration}")
except Exception as e:
    errors_found.append(f"Migration check: {e}")
    print(f"❌ Migration check: FAILED - {e}")

# 4. Admin User Check
print("\n4. ADMIN USER CHECK")
print("-" * 70)
try:
    admin = User.objects.filter(is_superuser=True).first()
    if admin:
        print(f"✅ Admin user: {admin.username}")
        print(f"   Email: {admin.email}")
        print(f"   Staff: {admin.is_staff}")
        print(f"   Superuser: {admin.is_superuser}")
    else:
        warnings_found.append("No admin user found")
        print("⚠️  No admin user found")
except Exception as e:
    errors_found.append(f"Admin check: {e}")
    print(f"❌ Admin check: FAILED - {e}")

# 5. Template Files Check
print("\n5. TEMPLATE FILES CHECK")
print("-" * 70)
from django.conf import settings

critical_templates = [
    'base.html',
    'users/messages.html',
    'users/conversation_detail.html',
    'admindashboard/base_admin.html',
    'admindashboard/dashboard.html',
]

for template in critical_templates:
    template_path = os.path.join(settings.BASE_DIR, 'templates', template)
    if os.path.exists(template_path):
        print(f"✅ {template}")
    else:
        # Try admindashboard templates path
        alt_path = os.path.join(settings.BASE_DIR, 'admindashboard', 'templates', template)
        if os.path.exists(alt_path):
            print(f"✅ {template}")
        else:
            warnings_found.append(f"Template not found: {template}")
            print(f"⚠️  {template}: NOT FOUND")

# 6. URL Configuration Check
print("\n6. URL CONFIGURATION CHECK")
print("-" * 70)
try:
    from django.urls import reverse
    
    urls_to_test = [
        ('messages', 'messages'),
        ('admindashboard:dashboard', 'admindashboard:dashboard'),
        ('admindashboard:notifications', 'admindashboard:notifications'),
    ]
    
    for url_name, display_name in urls_to_test:
        try:
            url = reverse(url_name)
            print(f"✅ {display_name}: {url}")
        except Exception as e:
            errors_found.append(f"URL {display_name}: {e}")
            print(f"❌ {display_name}: FAILED - {e}")
except Exception as e:
    errors_found.append(f"URL check: {e}")
    print(f"❌ URL check: FAILED - {e}")

# 7. Signals Check
print("\n7. SIGNALS CHECK")
print("-" * 70)
try:
    from admindashboard import signals
    print("✅ Signals module imported")
    
    # Check if signals are registered
    from django.db.models.signals import post_save
    receivers = post_save._live_receivers(User)
    if receivers:
        print(f"✅ User post_save signals: {len(receivers)} registered")
    else:
        warnings_found.append("No User post_save signals registered")
        print("⚠️  No User post_save signals registered")
        
except Exception as e:
    errors_found.append(f"Signals check: {e}")
    print(f"❌ Signals check: FAILED - {e}")

# 8. Context Processors Check
print("\n8. CONTEXT PROCESSORS CHECK")
print("-" * 70)
try:
    from admindashboard.context_processors import admin_notifications
    print("✅ admin_notifications context processor imported")
    
    # Check if it's in settings
    from django.conf import settings
    context_processors = settings.TEMPLATES[0]['OPTIONS']['context_processors']
    if 'admindashboard.context_processors.admin_notifications' in context_processors:
        print("✅ Context processor registered in settings")
    else:
        warnings_found.append("Context processor not in settings")
        print("⚠️  Context processor not registered in settings")
        
except Exception as e:
    errors_found.append(f"Context processor check: {e}")
    print(f"❌ Context processor check: FAILED - {e}")

# 9. Static Files Check
print("\n9. STATIC FILES CHECK")
print("-" * 70)
static_dir = os.path.join(settings.BASE_DIR, 'static')
if os.path.exists(static_dir):
    print(f"✅ Static directory exists: {static_dir}")
    css_dir = os.path.join(static_dir, 'css')
    if os.path.exists(css_dir):
        print(f"✅ CSS directory exists")
    else:
        warnings_found.append("CSS directory not found")
        print("⚠️  CSS directory not found")
else:
    warnings_found.append("Static directory not found")
    print("⚠️  Static directory not found")

# Summary
print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)

if not errors_found and not warnings_found:
    print("\n🎉 ALL CHECKS PASSED! No errors or warnings found.")
    print("\n✅ Your system is ready to use!")
elif not errors_found:
    print(f"\n✅ No critical errors found")
    print(f"⚠️  {len(warnings_found)} warnings found:")
    for warning in warnings_found:
        print(f"   - {warning}")
else:
    print(f"\n❌ {len(errors_found)} ERRORS FOUND:")
    for error in errors_found:
        print(f"   - {error}")
    if warnings_found:
        print(f"\n⚠️  {len(warnings_found)} warnings found:")
        for warning in warnings_found:
            print(f"   - {warning}")

print("\n" + "=" * 70)
print("Access your application at: http://127.0.0.1:8000/")
print("Admin dashboard at: http://127.0.0.1:8000/dashboard/")
print("=" * 70)

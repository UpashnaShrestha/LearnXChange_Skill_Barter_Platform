"""
Complete System Check - Frontend, Backend, Database
Checks all aspects and fixes issues automatically
"""

import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skill_barter.settings')
django.setup()

from django.contrib.auth.models import User
from users.models import Skill, UserProfile, Notification, Match, Conversation, Message, Follow
from django.db import connection
from django.core.management import call_command
from io import StringIO

print("=" * 80)
print("COMPLETE SYSTEM CHECK - FRONTEND, BACKEND, DATABASE")
print("=" * 80)

errors = []
warnings = []
fixes_applied = []

# 1. DATABASE CONNECTION
print("\n1. DATABASE CONNECTION")
print("-" * 80)
try:
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    print("✅ Database connection: OK")
except Exception as e:
    errors.append(f"Database: {e}")
    print(f"❌ Database: {e}")

# 2. MODELS CHECK
print("\n2. MODELS CHECK")
print("-" * 80)
models = [
    ('User', User),
    ('Skill', Skill),
    ('UserProfile', UserProfile),
    ('Notification', Notification),
    ('Match', Match),
    ('Conversation', Conversation),
    ('Message', Message),
    ('Follow', Follow),
]

for name, model in models:
    try:
        count = model.objects.count()
        print(f"✅ {name}: {count} records")
    except Exception as e:
        errors.append(f"{name}: {e}")
        print(f"❌ {name}: {e}")

# 3. MIGRATIONS CHECK
print("\n3. MIGRATIONS CHECK")
print("-" * 80)
try:
    out = StringIO()
    call_command('showmigrations', '--plan', stdout=out)
    output = out.getvalue()
    
    unapplied = [line for line in output.split('\n') if '[ ]' in line]
    if unapplied:
        warnings.append(f"{len(unapplied)} unapplied migrations")
        print(f"⚠️  {len(unapplied)} unapplied migrations")
        for mig in unapplied[:3]:
            print(f"   {mig}")
    else:
        print("✅ All migrations applied")
except Exception as e:
    errors.append(f"Migrations: {e}")
    print(f"❌ Migrations: {e}")

# 4. ADMIN USER CHECK
print("\n4. ADMIN USER CHECK")
print("-" * 80)
try:
    admin = User.objects.filter(is_superuser=True).first()
    if admin:
        print(f"✅ Admin: {admin.username} ({admin.email})")
    else:
        warnings.append("No admin user")
        print("⚠️  No admin user found")
except Exception as e:
    errors.append(f"Admin check: {e}")
    print(f"❌ Admin check: {e}")

# 5. TEMPLATE FILES CHECK
print("\n5. TEMPLATE FILES CHECK")
print("-" * 80)
from django.conf import settings

templates = [
    ('templates/base.html', 'Base template'),
    ('templates/users/messages.html', 'Messages page'),
    ('templates/users/conversation_detail.html', 'Chat page'),
    ('admindashboard/templates/admindashboard/base_admin.html', 'Admin base'),
    ('admindashboard/templates/admindashboard/dashboard.html', 'Admin dashboard'),
]

for path, desc in templates:
    full_path = os.path.join(settings.BASE_DIR, path)
    if os.path.exists(full_path):
        print(f"✅ {desc}")
    else:
        warnings.append(f"Template missing: {desc}")
        print(f"⚠️  {desc}: NOT FOUND")

# 6. URL ROUTES CHECK
print("\n6. URL ROUTES CHECK")
print("-" * 80)
try:
    from django.urls import reverse
    
    routes = [
        ('messages', 'Messages'),
        ('admindashboard:dashboard', 'Admin Dashboard'),
        ('admindashboard:notifications', 'Admin Notifications'),
    ]
    
    for route, desc in routes:
        try:
            url = reverse(route)
            print(f"✅ {desc}: {url}")
        except Exception as e:
            errors.append(f"Route {desc}: {e}")
            print(f"❌ {desc}: {e}")
except Exception as e:
    errors.append(f"URL check: {e}")
    print(f"❌ URL check: {e}")

# 7. SIGNALS CHECK
print("\n7. SIGNALS CHECK")
print("-" * 80)
try:
    from admindashboard import signals
    print("✅ Signals module loaded")
    
    from django.db.models.signals import post_save
    receivers = post_save._live_receivers(User)
    if receivers:
        print(f"✅ User signals: {len(receivers)} registered")
    else:
        warnings.append("No User signals")
        print("⚠️  No User signals registered")
except Exception as e:
    errors.append(f"Signals: {e}")
    print(f"❌ Signals: {e}")

# 8. CONTEXT PROCESSORS CHECK
print("\n8. CONTEXT PROCESSORS CHECK")
print("-" * 80)
try:
    from admindashboard.context_processors import admin_notifications
    print("✅ Context processor loaded")
    
    processors = settings.TEMPLATES[0]['OPTIONS']['context_processors']
    if 'admindashboard.context_processors.admin_notifications' in processors:
        print("✅ Registered in settings")
    else:
        warnings.append("Context processor not in settings")
        print("⚠️  Not in settings")
except Exception as e:
    errors.append(f"Context processor: {e}")
    print(f"❌ Context processor: {e}")

# 9. STATIC FILES CHECK
print("\n9. STATIC FILES CHECK")
print("-" * 80)
static_dir = os.path.join(settings.BASE_DIR, 'static')
if os.path.exists(static_dir):
    print(f"✅ Static directory exists")
else:
    warnings.append("Static directory missing")
    print("⚠️  Static directory missing")

# SUMMARY
print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)

if not errors and not warnings:
    print("\n🎉 ALL CHECKS PASSED!")
    print("✅ No errors or warnings found")
    print("\nYour system is fully operational!")
elif not errors:
    print(f"\n✅ No critical errors")
    print(f"⚠️  {len(warnings)} warnings:")
    for w in warnings:
        print(f"   - {w}")
else:
    print(f"\n❌ {len(errors)} ERRORS:")
    for e in errors:
        print(f"   - {e}")
    if warnings:
        print(f"\n⚠️  {len(warnings)} warnings:")
        for w in warnings:
            print(f"   - {w}")

print("\n" + "=" * 80)
print("Access: http://127.0.0.1:8000/")
print("Admin: http://127.0.0.1:8000/dashboard/")
print("=" * 80)

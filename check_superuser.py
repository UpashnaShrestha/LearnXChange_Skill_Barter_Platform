import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skill_barter.settings')
django.setup()

from django.contrib.auth.models import User

print("="*60)
print("CHECKING FOR SUPERUSER ACCOUNTS")
print("="*60)

superusers = User.objects.filter(is_superuser=True)

if superusers.exists():
    print(f"\n✓ Found {superusers.count()} superuser(s):")
    for user in superusers:
        print(f"\n  Username: {user.username}")
        print(f"  Email: {user.email}")
        print(f"  Active: {user.is_active}")
        print(f"  Staff: {user.is_staff}")
else:
    print("\n✗ No superuser accounts found.")
    print("\nYou need to create one with:")
    print("  python manage.py createsuperuser")

print("\n" + "="*60)

"""
Debug script to check email verification system
Run with: python debug_email_verification.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skill_barter.settings')
django.setup()

from django.contrib.auth.models import User
from users.models import EmailVerification

print("=" * 60)
print("EMAIL VERIFICATION DEBUG REPORT")
print("=" * 60)

# Check all users
users = User.objects.all()
print(f"\nTotal users in database: {users.count()}")

print("\n" + "-" * 60)
print("USER DETAILS:")
print("-" * 60)

for user in users:
    print(f"\nUsername: {user.username}")
    print(f"Email: {user.email}")
    print(f"Is Staff: {user.is_staff}")
    print(f"Is Superuser: {user.is_superuser}")
    
    # Check if EmailVerification exists
    try:
        verification = user.email_verification
        print(f"Has EmailVerification: YES")
        print(f"  - Token: {verification.token}")
        print(f"  - Is Verified: {verification.is_verified}")
        print(f"  - Created: {verification.created_at}")
        print(f"  - Verified At: {verification.verified_at}")
    except EmailVerification.DoesNotExist:
        print(f"Has EmailVerification: NO")
        print(f"  - This user will be BLOCKED from login (unless staff/superuser)")

print("\n" + "=" * 60)
print("AUTHENTICATION BACKEND CHECK")
print("=" * 60)

from django.conf import settings
print(f"\nConfigured backends:")
for backend in settings.AUTHENTICATION_BACKENDS:
    print(f"  - {backend}")

print("\n" + "=" * 60)
print("TEST AUTHENTICATION")
print("=" * 60)

# Test with a regular user
regular_users = User.objects.filter(is_superuser=False, is_staff=False)
if regular_users.exists():
    test_user = regular_users.first()
    print(f"\nTesting with user: {test_user.username}")
    
    try:
        verification = test_user.email_verification
        print(f"EmailVerification exists: YES")
        print(f"Is verified: {verification.is_verified}")
        
        if verification.is_verified:
            print("✅ This user CAN login")
        else:
            print("❌ This user SHOULD BE BLOCKED from login")
    except EmailVerification.DoesNotExist:
        print(f"EmailVerification exists: NO")
        print("❌ This user SHOULD BE BLOCKED from login")
else:
    print("\nNo regular users found to test")

print("\n" + "=" * 60)
print("RECOMMENDATIONS")
print("=" * 60)

# Check for users without verification
users_without_verification = []
for user in User.objects.filter(is_superuser=False, is_staff=False):
    try:
        user.email_verification
    except EmailVerification.DoesNotExist:
        users_without_verification.append(user.username)

if users_without_verification:
    print(f"\n⚠️  Found {len(users_without_verification)} users without EmailVerification:")
    for username in users_without_verification:
        print(f"  - {username}")
    print("\nThese users will be blocked from login.")
    print("To fix: Create EmailVerification records for them or delete and re-register.")

# Check for unverified users
unverified_users = EmailVerification.objects.filter(is_verified=False)
if unverified_users.exists():
    print(f"\n⚠️  Found {unverified_users.count()} unverified users:")
    for ev in unverified_users:
        print(f"  - {ev.user.username} (created: {ev.created_at})")
    print("\nThese users should be blocked from login.")

print("\n" + "=" * 60)

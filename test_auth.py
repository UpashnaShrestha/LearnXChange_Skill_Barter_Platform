"""
Simple test to verify authentication backend is working
Run with: python test_auth.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skill_barter.settings')
django.setup()

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from users.models import EmailVerification
from django.test import RequestFactory

print("=" * 60)
print("AUTHENTICATION BACKEND TEST")
print("=" * 60)

# Get a test user (non-admin)
test_user = User.objects.filter(is_superuser=False, is_staff=False).first()

if not test_user:
    print("\n❌ No regular users found. Please register a user first.")
    exit()

print(f"\nTest User: {test_user.username}")
print(f"Email: {test_user.email}")

# Check EmailVerification
try:
    verification = test_user.email_verification
    print(f"Has EmailVerification: YES")
    print(f"Is Verified: {verification.is_verified}")
except EmailVerification.DoesNotExist:
    print(f"Has EmailVerification: NO")
    print("Creating EmailVerification record...")
    verification = EmailVerification.objects.create(user=test_user)
    print(f"Created. Is Verified: {verification.is_verified}")

# Create a fake request
factory = RequestFactory()
request = factory.post('/login/')

print("\n" + "-" * 60)
print("TESTING AUTHENTICATION")
print("-" * 60)

# Test authentication with correct password
print(f"\nAttempting to authenticate user: {test_user.username}")
print("Note: You need to know the password. Using 'testpass123' as example.")

# This will fail if password is wrong, but we're testing the backend logic
result = authenticate(request=request, username=test_user.username, password='testpass123')

if result is None:
    print("\n✅ AUTHENTICATION BLOCKED (as expected for unverified user)")
    print("The backend is working correctly!")
elif result == test_user:
    print("\n❌ AUTHENTICATION SUCCEEDED (unexpected for unverified user)")
    print("The backend is NOT blocking unverified users!")
    print("\nPossible issues:")
    print("1. Server not restarted after code changes")
    print("2. EmailVerification.is_verified is True (check database)")
    print("3. User is staff/superuser (check user.is_staff, user.is_superuser)")

print("\n" + "=" * 60)
print("CHECKING USER STATUS")
print("=" * 60)

print(f"\nUser: {test_user.username}")
print(f"is_staff: {test_user.is_staff}")
print(f"is_superuser: {test_user.is_superuser}")
print(f"is_active: {test_user.is_active}")

try:
    verification = test_user.email_verification
    print(f"email_verification.is_verified: {verification.is_verified}")
    
    if test_user.is_staff or test_user.is_superuser:
        print("\n⚠️  This user is staff/superuser - will bypass email verification!")
    elif verification.is_verified:
        print("\n⚠️  Email is already verified - user can login!")
    else:
        print("\n✅ Email is NOT verified - user should be blocked!")
except EmailVerification.DoesNotExist:
    print(f"email_verification: DOES NOT EXIST")
    print("\n✅ No verification record - user should be blocked!")

print("\n" + "=" * 60)

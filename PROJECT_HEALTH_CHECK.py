"""
Comprehensive Project Health Check
Run with: python PROJECT_HEALTH_CHECK.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skill_barter.settings')
django.setup()

from django.contrib.auth.models import User
from users.models import EmailVerification, UserProfile, Skill
from django.conf import settings

print("=" * 80)
print("PROJECT HEALTH CHECK - SKILL BARTER")
print("=" * 80)

# 1. Check Database
print("\n" + "=" * 80)
print("1. DATABASE CHECK")
print("=" * 80)

try:
    user_count = User.objects.count()
    print(f"✅ Database connection: OK")
    print(f"   Total users: {user_count}")
    print(f"   Regular users: {User.objects.filter(is_superuser=False, is_staff=False).count()}")
    print(f"   Admin users: {User.objects.filter(is_superuser=True).count()}")
    print(f"   Staff users: {User.objects.filter(is_staff=True).count()}")
except Exception as e:
    print(f"❌ Database connection: FAILED")
    print(f"   Error: {e}")

# 2. Check Email Verification System
print("\n" + "=" * 80)
print("2. EMAIL VERIFICATION SYSTEM")
print("=" * 80)

try:
    ev_count = EmailVerification.objects.count()
    verified_count = EmailVerification.objects.filter(is_verified=True).count()
    unverified_count = EmailVerification.objects.filter(is_verified=False).count()
    
    print(f"✅ EmailVerification model: OK")
    print(f"   Total records: {ev_count}")
    print(f"   Verified: {verified_count}")
    print(f"   Unverified: {unverified_count}")
    
    # Check users without verification
    users_without_ev = []
    for user in User.objects.filter(is_superuser=False, is_staff=False):
        try:
            user.email_verification
        except EmailVerification.DoesNotExist:
            users_without_ev.append(user.username)
    
    if users_without_ev:
        print(f"⚠️  Users without EmailVerification: {len(users_without_ev)}")
        for username in users_without_ev[:5]:
            print(f"     - {username}")
        if len(users_without_ev) > 5:
            print(f"     ... and {len(users_without_ev) - 5} more")
    else:
        print(f"✅ All regular users have EmailVerification records")
        
except Exception as e:
    print(f"❌ EmailVerification check: FAILED")
    print(f"   Error: {e}")

# 3. Check Authentication Backend
print("\n" + "=" * 80)
print("3. AUTHENTICATION BACKEND")
print("=" * 80)

try:
    backends = settings.AUTHENTICATION_BACKENDS
    print(f"✅ Configured backends: {len(backends)}")
    for backend in backends:
        print(f"   - {backend}")
    
    if 'users.backends.EmailOrUsernameBackend' in backends:
        print(f"✅ Custom EmailOrUsernameBackend: CONFIGURED")
    else:
        print(f"❌ Custom EmailOrUsernameBackend: NOT FOUND")
        
except Exception as e:
    print(f"❌ Backend check: FAILED")
    print(f"   Error: {e}")

# 4. Check User Profiles
print("\n" + "=" * 80)
print("4. USER PROFILES")
print("=" * 80)

try:
    profile_count = UserProfile.objects.count()
    users_without_profile = []
    
    for user in User.objects.all():
        try:
            user.userprofile
        except UserProfile.DoesNotExist:
            users_without_profile.append(user.username)
    
    print(f"✅ UserProfile model: OK")
    print(f"   Total profiles: {profile_count}")
    
    if users_without_profile:
        print(f"⚠️  Users without profile: {len(users_without_profile)}")
        for username in users_without_profile[:5]:
            print(f"     - {username}")
    else:
        print(f"✅ All users have profiles")
        
except Exception as e:
    print(f"❌ Profile check: FAILED")
    print(f"   Error: {e}")

# 5. Check Skills
print("\n" + "=" * 80)
print("5. SKILLS SYSTEM")
print("=" * 80)

try:
    skill_count = Skill.objects.count()
    categories = Skill.objects.values_list('category', flat=True).distinct()
    
    print(f"✅ Skills model: OK")
    print(f"   Total skills: {skill_count}")
    print(f"   Categories: {len(categories)}")
    
    if skill_count == 0:
        print(f"⚠️  No skills in database. Run: python manage.py loaddata skills.json")
    
except Exception as e:
    print(f"❌ Skills check: FAILED")
    print(f"   Error: {e}")

# 6. Check Email Configuration
print("\n" + "=" * 80)
print("6. EMAIL CONFIGURATION")
print("=" * 80)

try:
    email_backend = settings.EMAIL_BACKEND
    print(f"✅ Email backend: {email_backend}")
    
    if 'console' in email_backend.lower():
        print(f"   Mode: DEVELOPMENT (emails print to console)")
    else:
        print(f"   Mode: PRODUCTION (emails sent via SMTP)")
        print(f"   Host: {getattr(settings, 'EMAIL_HOST', 'Not configured')}")
        print(f"   Port: {getattr(settings, 'EMAIL_PORT', 'Not configured')}")
    
    print(f"   From email: {settings.DEFAULT_FROM_EMAIL}")
    
except Exception as e:
    print(f"❌ Email config check: FAILED")
    print(f"   Error: {e}")

# 7. Check URLs
print("\n" + "=" * 80)
print("7. URL CONFIGURATION")
print("=" * 80)

try:
    from django.urls import get_resolver
    resolver = get_resolver()
    
    important_urls = [
        'home', 'register', 'login', 'logout', 'profile',
        'verify_email', 'verification_sent', 'resend_verification',
        'password_reset', 'password_reset_done', 'password_reset_confirm', 'password_reset_complete'
    ]
    
    missing_urls = []
    for url_name in important_urls:
        try:
            resolver.reverse(url_name)
        except:
            missing_urls.append(url_name)
    
    if missing_urls:
        print(f"⚠️  Missing URL patterns: {len(missing_urls)}")
        for url in missing_urls:
            print(f"     - {url}")
    else:
        print(f"✅ All important URLs configured")
        
except Exception as e:
    print(f"❌ URL check: FAILED")
    print(f"   Error: {e}")

# 8. Check Static Files
print("\n" + "=" * 80)
print("8. STATIC FILES")
print("=" * 80)

try:
    static_root = getattr(settings, 'STATIC_ROOT', None)
    static_url = settings.STATIC_URL
    
    print(f"✅ Static files configuration:")
    print(f"   STATIC_URL: {static_url}")
    print(f"   STATIC_ROOT: {static_root if static_root else 'Not set (OK for development)'}")
    
except Exception as e:
    print(f"❌ Static files check: FAILED")
    print(f"   Error: {e}")

# 9. Check Templates
print("\n" + "=" * 80)
print("9. TEMPLATES")
print("=" * 80)

try:
    template_dirs = settings.TEMPLATES[0]['DIRS']
    print(f"✅ Template configuration:")
    print(f"   Template directories: {len(template_dirs)}")
    for dir in template_dirs:
        print(f"     - {dir}")
    
    # Check if important templates exist
    import os
    important_templates = [
        'base.html',
        'registration/login.html',
        'registration/register.html',
        'registration/verification_sent.html',
        'registration/password_reset_form.html',
    ]
    
    missing_templates = []
    for template_dir in template_dirs:
        for template in important_templates:
            template_path = os.path.join(template_dir, template)
            if not os.path.exists(template_path):
                missing_templates.append(template)
    
    if missing_templates:
        print(f"⚠️  Missing templates: {len(set(missing_templates))}")
        for template in set(missing_templates):
            print(f"     - {template}")
    else:
        print(f"✅ All important templates exist")
        
except Exception as e:
    print(f"❌ Template check: FAILED")
    print(f"   Error: {e}")

# 10. Security Check
print("\n" + "=" * 80)
print("10. SECURITY SETTINGS")
print("=" * 80)

try:
    debug = settings.DEBUG
    secret_key = settings.SECRET_KEY
    allowed_hosts = settings.ALLOWED_HOSTS
    
    print(f"   DEBUG: {debug}")
    if debug:
        print(f"   ⚠️  DEBUG is True (OK for development, MUST be False in production)")
    
    if 'django-insecure' in secret_key or 'your-secret-key' in secret_key:
        print(f"   ⚠️  SECRET_KEY appears to be default (change for production)")
    else:
        print(f"   ✅ SECRET_KEY appears to be customized")
    
    print(f"   ALLOWED_HOSTS: {allowed_hosts if allowed_hosts else '[] (OK for development)'}")
    
except Exception as e:
    print(f"❌ Security check: FAILED")
    print(f"   Error: {e}")

# Summary
print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)

print("""
✅ = Working correctly
⚠️  = Warning (may need attention)
❌ = Error (needs fixing)

Key Points:
1. Email verification system is implemented
2. Custom authentication backend is configured
3. Password reset functionality is available
4. User profiles and skills system in place

Next Steps:
1. Restart Django server to apply authentication changes
2. Test registration → verification → login flow
3. Verify email blocking works for unverified users
4. Test password reset functionality

For production deployment:
1. Set DEBUG=False
2. Configure real SMTP email settings
3. Set proper SECRET_KEY
4. Configure ALLOWED_HOSTS
5. Collect static files: python manage.py collectstatic
""")

print("=" * 80)

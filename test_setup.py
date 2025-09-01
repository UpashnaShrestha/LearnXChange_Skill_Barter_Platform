#!/usr/bin/env python
"""
Test script to verify Django setup and identify any errors
"""
import os
import sys
import django

def test_django_setup():
    """Test basic Django setup"""
    try:
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skill_barter.settings')
        django.setup()
        print("✅ Django setup successful")
        return True
    except Exception as e:
        print(f"❌ Django setup failed: {e}")
        return False

def test_imports():
    """Test all critical imports"""
    try:
        from users.models import UserProfile, Skill, Follow
        from users.serializers import UserProfileSerializer
        from users.api_views import ExploreUsersView
        print("✅ All imports successful")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

def test_database():
    """Test database connection"""
    try:
        from django.db import connection
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        print("✅ Database connection successful")
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def test_models():
    """Test model creation"""
    try:
        from users.models import Skill
        skill_count = Skill.objects.count()
        print(f"✅ Models working - {skill_count} skills in database")
        return True
    except Exception as e:
        print(f"❌ Model test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🔍 Testing Django Skill Barter Setup\n")
    
    tests = [
        ("Django Setup", test_django_setup),
        ("Imports", test_imports),
        ("Database", test_database),
        ("Models", test_models),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"Testing {test_name}...")
        if test_func():
            passed += 1
        print()
    
    print(f"📊 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your Django app is ready to run.")
        print("\nNext steps:")
        print("1. python manage.py migrate")
        print("2. python manage.py populate_skills")
        print("3. python manage.py runserver")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")

if __name__ == "__main__":
    main()

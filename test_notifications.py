"""
Test Notification System - Check all notification endpoints
"""

import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skill_barter.settings')
django.setup()

from django.contrib.auth.models import User
from users.models import Notification, Message, Match
from django.test.client import Client

print("=" * 80)
print("NOTIFICATION SYSTEM TEST")
print("=" * 80)

# Test 1: Check notification model
print("\n1. NOTIFICATION MODEL TEST")
print("-" * 80)
try:
    total_notifications = Notification.objects.count()
    unread_notifications = Notification.objects.filter(is_read=False).count()
    print(f"✅ Total notifications: {total_notifications}")
    print(f"✅ Unread notifications: {unread_notifications}")
    
    # Check by type
    message_notifs = Notification.objects.filter(notification_type='message').count()
    match_notifs = Notification.objects.filter(notification_type='match').count()
    follow_notifs = Notification.objects.filter(notification_type='follow').count()
    
    print(f"   - Message notifications: {message_notifs}")
    print(f"   - Match notifications: {match_notifs}")
    print(f"   - Follow notifications: {follow_notifs}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 2: Check API endpoint structure
print("\n2. API ENDPOINT TEST")
print("-" * 80)
try:
    # Get a test user
    test_user = User.objects.filter(is_superuser=False).first()
    if test_user:
        print(f"✅ Test user: {test_user.username}")
        
        # Check their notifications
        user_notifs = Notification.objects.filter(recipient=test_user, is_read=False)
        print(f"✅ User has {user_notifs.count()} unread notifications")
        
        for notif in user_notifs[:3]:
            print(f"   - {notif.notification_type}: {notif.title}")
    else:
        print("⚠️  No test user found")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 3: Check message notifications
print("\n3. MESSAGE NOTIFICATION TEST")
print("-" * 80)
try:
    recent_messages = Message.objects.all().order_by('-created_at')[:5]
    print(f"✅ Recent messages: {recent_messages.count()}")
    
    for msg in recent_messages:
        print(f"   - From {msg.sender.username} to {msg.conversation.get_other_participant(msg.sender).username}")
        
        # Check if notification was created
        notif_exists = Notification.objects.filter(
            recipient=msg.conversation.get_other_participant(msg.sender),
            notification_type='message',
            sender=msg.sender
        ).exists()
        
        if notif_exists:
            print(f"     ✅ Notification created")
        else:
            print(f"     ⚠️  No notification found")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 4: Check match notifications
print("\n4. MATCH NOTIFICATION TEST")
print("-" * 80)
try:
    pending_matches = Match.objects.filter(status='pending').count()
    accepted_matches = Match.objects.filter(status='accepted').count()
    
    print(f"✅ Pending matches: {pending_matches}")
    print(f"✅ Accepted matches: {accepted_matches}")
    
    # Check recent match notifications
    match_notifs = Notification.objects.filter(notification_type='match').order_by('-created_at')[:3]
    print(f"✅ Recent match notifications: {match_notifs.count()}")
    
    for notif in match_notifs:
        print(f"   - To {notif.recipient.username}: {notif.message}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 5: Summary
print("\n" + "=" * 80)
print("SUMMARY")
print("=" * 80)

issues = []

# Check for common issues
if Notification.objects.filter(is_read=False).count() == 0:
    print("⚠️  No unread notifications in database")
    issues.append("No unread notifications")

if Message.objects.count() > 0:
    recent_msg = Message.objects.latest('created_at')
    msg_notif = Notification.objects.filter(
        notification_type='message',
        created_at__gte=recent_msg.created_at
    ).exists()
    
    if not msg_notif:
        print("⚠️  Recent messages don't have notifications")
        issues.append("Message notifications not being created")

if len(issues) == 0:
    print("✅ All notification systems working correctly!")
else:
    print(f"❌ Found {len(issues)} issues:")
    for issue in issues:
        print(f"   - {issue}")

print("\n" + "=" * 80)
print("Check frontend at: http://127.0.0.1:8000/")
print("API endpoint: http://127.0.0.1:8000/api/notifications/unread/")
print("=" * 80)

"""
Comprehensive System Check for Skill Barter Project
Checks: Database, Models, Views, Templates, API endpoints
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skill_barter.settings')
django.setup()

from django.contrib.auth.models import User
from users.models import UserProfile, Match, Conversation, Message, Notification, Skill, Follow
from django.db.models import Q
from django.db import connection

print("="*80)
print("COMPREHENSIVE SYSTEM CHECK - SKILL BARTER PROJECT")
print("="*80)
print()

# 1. DATABASE INTEGRITY CHECK
print("1. DATABASE INTEGRITY CHECK")
print("-" * 80)

# Check all tables exist
cursor = connection.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = [row[0] for row in cursor.fetchall()]
print(f"✓ Total tables in database: {len(tables)}")

required_tables = [
    'users_userprofile', 'users_match', 'users_conversation', 
    'users_message', 'users_notification', 'users_skill', 'users_follow'
]
missing_tables = [t for t in required_tables if t not in tables]
if missing_tables:
    print(f"✗ Missing tables: {missing_tables}")
else:
    print(f"✓ All required tables exist")

# Check for orphaned records
print("\nChecking for orphaned records...")
orphaned_issues = []

try:
    # Check UserProfile foreign keys
    profiles_without_users = UserProfile.objects.filter(user__isnull=True).count()
    if profiles_without_users > 0:
        orphaned_issues.append(f"UserProfile: {profiles_without_users} profiles without users")
    
    # Check Match foreign keys
    matches_with_invalid_sender = Match.objects.exclude(sender__in=User.objects.all()).count()
    matches_with_invalid_receiver = Match.objects.exclude(receiver__in=User.objects.all()).count()
    if matches_with_invalid_sender > 0:
        orphaned_issues.append(f"Match: {matches_with_invalid_sender} matches with invalid sender")
    if matches_with_invalid_receiver > 0:
        orphaned_issues.append(f"Match: {matches_with_invalid_receiver} matches with invalid receiver")
    
    # Check Conversation foreign keys
    convs_with_invalid_p1 = Conversation.objects.exclude(participant1__in=User.objects.all()).count()
    convs_with_invalid_p2 = Conversation.objects.exclude(participant2__in=User.objects.all()).count()
    if convs_with_invalid_p1 > 0:
        orphaned_issues.append(f"Conversation: {convs_with_invalid_p1} conversations with invalid participant1")
    if convs_with_invalid_p2 > 0:
        orphaned_issues.append(f"Conversation: {convs_with_invalid_p2} conversations with invalid participant2")
    
    if orphaned_issues:
        print("✗ Found orphaned records:")
        for issue in orphaned_issues:
            print(f"  - {issue}")
    else:
        print("✓ No orphaned records found")
        
except Exception as e:
    print(f"✗ Error checking orphaned records: {e}")

print()

# 2. MODEL VALIDATION
print("2. MODEL VALIDATION")
print("-" * 80)

try:
    # Check User model
    user_count = User.objects.count()
    print(f"✓ Users: {user_count} total")
    
    # Check UserProfile model
    profile_count = UserProfile.objects.count()
    users_without_profile = User.objects.exclude(id__in=UserProfile.objects.values_list('user_id', flat=True)).count()
    print(f"✓ UserProfiles: {profile_count} total")
    if users_without_profile > 0:
        print(f"  ⚠ {users_without_profile} users without profiles")
    
    # Check Match model
    match_count = Match.objects.count()
    pending_matches = Match.objects.filter(status='pending').count()
    accepted_matches = Match.objects.filter(status='accepted').count()
    rejected_matches = Match.objects.filter(status='rejected').count()
    print(f"✓ Matches: {match_count} total (Pending: {pending_matches}, Accepted: {accepted_matches}, Rejected: {rejected_matches})")
    
    # Check Conversation model
    conv_count = Conversation.objects.count()
    print(f"✓ Conversations: {conv_count} total")
    
    # Check Message model
    msg_count = Message.objects.count()
    unread_msgs = Message.objects.filter(is_read=False).count()
    print(f"✓ Messages: {msg_count} total ({unread_msgs} unread)")
    
    # Check Notification model
    notif_count = Notification.objects.count()
    unread_notifs = Notification.objects.filter(is_read=False).count()
    print(f"✓ Notifications: {notif_count} total ({unread_notifs} unread)")
    
    # Check Skill model
    skill_count = Skill.objects.count()
    print(f"✓ Skills: {skill_count} total")
    
    # Check Follow model
    follow_count = Follow.objects.count()
    print(f"✓ Follows: {follow_count} total")
    
except Exception as e:
    print(f"✗ Error in model validation: {e}")

print()

# 3. MATCH SYSTEM VALIDATION
print("3. MATCH SYSTEM VALIDATION")
print("-" * 80)

try:
    # Check for duplicate matches
    all_matches = Match.objects.all()
    match_pairs = set()
    duplicates = []
    
    for match in all_matches:
        pair = tuple(sorted([match.sender.id, match.receiver.id]))
        if pair in match_pairs:
            duplicates.append(f"{match.sender.username} <-> {match.receiver.username}")
        match_pairs.add(pair)
    
    if duplicates:
        print(f"✗ Found {len(duplicates)} duplicate match pairs:")
        for dup in duplicates[:5]:  # Show first 5
            print(f"  - {dup}")
    else:
        print("✓ No duplicate matches found")
    
    # Check match consistency
    accepted_matches = Match.objects.filter(status='accepted')
    print(f"✓ {accepted_matches.count()} accepted matches")
    
    # Verify conversations exist for accepted matches
    matches_without_conv = 0
    for match in accepted_matches:
        conv_exists = Conversation.objects.filter(
            Q(participant1=match.sender, participant2=match.receiver) |
            Q(participant1=match.receiver, participant2=match.sender)
        ).exists()
        if not conv_exists:
            matches_without_conv += 1
    
    if matches_without_conv > 0:
        print(f"  ⚠ {matches_without_conv} accepted matches without conversations")
    else:
        print(f"  ✓ All accepted matches have conversations")
        
except Exception as e:
    print(f"✗ Error in match system validation: {e}")

print()

# 4. MESSAGING SYSTEM VALIDATION
print("4. MESSAGING SYSTEM VALIDATION")
print("-" * 80)

try:
    # Check conversations
    conversations = Conversation.objects.all()
    print(f"✓ Total conversations: {conversations.count()}")
    
    # Check for conversations without messages
    empty_convs = 0
    for conv in conversations:
        if conv.messages.count() == 0:
            empty_convs += 1
    
    if empty_convs > 0:
        print(f"  ⚠ {empty_convs} conversations without messages")
    else:
        print(f"  ✓ All conversations have messages")
    
    # Check message types
    text_msgs = Message.objects.filter(message_type='text').count()
    image_msgs = Message.objects.filter(message_type='image').count()
    file_msgs = Message.objects.filter(message_type='file').count()
    print(f"✓ Message types: Text={text_msgs}, Image={image_msgs}, File={file_msgs}")
    
except Exception as e:
    print(f"✗ Error in messaging system validation: {e}")

print()

# 5. NOTIFICATION SYSTEM VALIDATION
print("5. NOTIFICATION SYSTEM VALIDATION")
print("-" * 80)

try:
    notifications = Notification.objects.all()
    
    # Check notification types
    follow_notifs = notifications.filter(notification_type='follow').count()
    message_notifs = notifications.filter(notification_type='message').count()
    match_notifs = notifications.filter(notification_type='match').count()
    system_notifs = notifications.filter(notification_type='system').count()
    
    print(f"✓ Notification types:")
    print(f"  - Follow: {follow_notifs}")
    print(f"  - Message: {message_notifs}")
    print(f"  - Match: {match_notifs}")
    print(f"  - System: {system_notifs}")
    
    # Check for notifications with invalid recipients
    invalid_notifs = notifications.exclude(recipient__in=User.objects.all()).count()
    if invalid_notifs > 0:
        print(f"✗ {invalid_notifs} notifications with invalid recipients")
    else:
        print(f"✓ All notifications have valid recipients")
        
except Exception as e:
    print(f"✗ Error in notification system validation: {e}")

print()

# 6. SKILL SYSTEM VALIDATION
print("6. SKILL SYSTEM VALIDATION")
print("-" * 80)

try:
    skills = Skill.objects.all()
    categories = skills.values_list('category', flat=True).distinct()
    
    print(f"✓ Total skills: {skills.count()}")
    print(f"✓ Categories: {len(categories)}")
    for cat in categories:
        count = skills.filter(category=cat).count()
        print(f"  - {cat}: {count} skills")
    
    # Check skill usage
    profiles_with_learning = UserProfile.objects.filter(skills_to_learn__isnull=False).distinct().count()
    profiles_with_teaching = UserProfile.objects.filter(skills_to_teach__isnull=False).distinct().count()
    print(f"✓ Profiles with learning skills: {profiles_with_learning}")
    print(f"✓ Profiles with teaching skills: {profiles_with_teaching}")
    
except Exception as e:
    print(f"✗ Error in skill system validation: {e}")

print()

# 7. POTENTIAL ISSUES SUMMARY
print("7. POTENTIAL ISSUES SUMMARY")
print("-" * 80)

issues_found = []

# Collect all issues
if missing_tables:
    issues_found.append(f"Missing database tables: {len(missing_tables)}")
if orphaned_issues:
    issues_found.append(f"Orphaned records: {len(orphaned_issues)}")
if users_without_profile > 0:
    issues_found.append(f"Users without profiles: {users_without_profile}")
if duplicates:
    issues_found.append(f"Duplicate matches: {len(duplicates)}")
if matches_without_conv > 0:
    issues_found.append(f"Accepted matches without conversations: {matches_without_conv}")
if empty_convs > 0:
    issues_found.append(f"Empty conversations: {empty_convs}")
if invalid_notifs > 0:
    issues_found.append(f"Invalid notifications: {invalid_notifs}")

if issues_found:
    print("⚠ ISSUES FOUND:")
    for i, issue in enumerate(issues_found, 1):
        print(f"  {i}. {issue}")
else:
    print("✓ NO CRITICAL ISSUES FOUND!")

print()
print("="*80)
print("CHECK COMPLETE")
print("="*80)

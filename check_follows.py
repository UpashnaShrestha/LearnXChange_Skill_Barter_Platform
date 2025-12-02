#!/usr/bin/env python
import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(__file__))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skill_barter.settings')
django.setup()

from django.contrib.auth.models import User
from users.models import Follow

print("\n" + "="*70)
print("CHECKING MUTUAL FOLLOWS IN DATABASE")
print("="*70 + "\n")

# Get all users
users = User.objects.all()
print(f"Total users in database: {users.count()}\n")

# Get all follows
follows = Follow.objects.all()
print(f"Total follow relationships: {follows.count()}\n")

if follows.count() == 0:
    print("⚠️  No follow relationships found in database!")
    print("\nTo create follows, users need to click the Follow button on the explore page.\n")
    sys.exit(0)

print("ALL FOLLOWS:")
print("-"*70)
for f in follows:
    print(f"  {f.follower.username} → {f.followed.username}")

print("\n" + "="*70)
print("CHECKING FOR MUTUAL FOLLOWS:")
print("="*70 + "\n")

mutual_count = 0
for user1 in users:
    for user2 in users:
        if user1.id >= user2.id:
            continue
        
        follows_12 = Follow.objects.filter(follower=user1, followed=user2).exists()
        follows_21 = Follow.objects.filter(follower=user2, followed=user1).exists()
        
        if follows_12 and follows_21:
            mutual_count += 1
            print(f"✅ {user1.username} ↔ {user2.username} (MUTUAL)")
            print(f"   User IDs: {user1.id} ↔ {user2.id}")
            print(f"   Can message: YES\n")

if mutual_count == 0:
    print("❌ No mutual follows found!")
    print("\nFor users to message each other, they must BOTH follow each other.\n")
else:
    print(f"\n✅ Found {mutual_count} mutual follow pair(s)\n")

print("="*70 + "\n")

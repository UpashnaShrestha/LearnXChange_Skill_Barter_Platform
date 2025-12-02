import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skill_barter.settings')
django.setup()

from django.contrib.auth.models import User
from users.models import Follow

# Get all users
users = User.objects.all()

print("=" * 60)
print("MUTUAL FOLLOW CHECKER")
print("=" * 60)

# Check all follow relationships
all_follows = Follow.objects.all()
print(f"\nTotal follow relationships: {all_follows.count()}\n")

# Find mutual follows
mutual_pairs = []
checked_pairs = set()

for follow in all_follows:
    pair = tuple(sorted([follow.follower.id, follow.followed.id]))
    
    if pair not in checked_pairs:
        checked_pairs.add(pair)
        
        # Check if mutual
        reverse_follow = Follow.objects.filter(
            follower=follow.followed,
            followed=follow.follower
        ).exists()
        
        if reverse_follow:
            mutual_pairs.append({
                'user1': follow.follower,
                'user2': follow.followed
            })

print("MUTUAL FOLLOWS:")
print("-" * 60)

if mutual_pairs:
    for i, pair in enumerate(mutual_pairs, 1):
        print(f"{i}. {pair['user1'].username} ↔ {pair['user2'].username}")
        print(f"   User IDs: {pair['user1'].id} ↔ {pair['user2'].id}")
else:
    print("No mutual follows found")

print("\n" + "=" * 60)
print("ALL FOLLOW RELATIONSHIPS:")
print("-" * 60)

for follow in all_follows:
    print(f"{follow.follower.username} → {follow.followed.username}")

print("\n" + "=" * 60)

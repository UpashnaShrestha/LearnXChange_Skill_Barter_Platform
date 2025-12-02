"""
Test script to check messaging functionality
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skill_barter.settings')
django.setup()

from users.models import Match, Conversation
from django.contrib.auth.models import User
from django.db.models import Q

print("="*60)
print("TESTING MESSAGING FUNCTIONALITY")
print("="*60)
print()

# Get users
try:
    uttam = User.objects.get(email='uttam@gmail.com')
    print(f"✓ Found user: {uttam.username} ({uttam.email})")
except User.DoesNotExist:
    print("✗ User uttam@gmail.com not found")
    uttam = None

try:
    akun = User.objects.get(email='akun@gmail.com')
    print(f"✓ Found user: {akun.username} ({akun.email})")
except User.DoesNotExist:
    print("✗ User akun@gmail.com not found")
    akun = None

print()

if uttam and akun:
    # Check for matches
    print("Checking matches...")
    matches = Match.objects.filter(
        Q(sender=uttam, receiver=akun) | Q(sender=akun, receiver=uttam)
    )
    
    for match in matches:
        print(f"  Match: {match.sender.email} -> {match.receiver.email}")
        print(f"  Status: {match.status}")
        print(f"  Created: {match.created_at}")
        print()
    
    # Check accepted matches for uttam
    print(f"Accepted matches for {uttam.email}:")
    accepted = Match.objects.filter(
        Q(sender=uttam, status='accepted') | Q(receiver=uttam, status='accepted')
    )
    print(f"  Count: {accepted.count()}")
    for m in accepted:
        other = m.receiver if m.sender == uttam else m.sender
        print(f"  - {other.email}")
    print()
    
    # Check accepted matches for akun
    print(f"Accepted matches for {akun.email}:")
    accepted = Match.objects.filter(
        Q(sender=akun, status='accepted') | Q(receiver=akun, status='accepted')
    )
    print(f"  Count: {accepted.count()}")
    for m in accepted:
        other = m.receiver if m.sender == akun else m.sender
        print(f"  - {other.email}")
    print()
    
    # Check conversations
    print("Checking conversations...")
    convs = Conversation.objects.filter(
        Q(participant1=uttam) | Q(participant2=uttam) |
        Q(participant1=akun) | Q(participant2=akun)
    )
    print(f"  Total conversations: {convs.count()}")
    for conv in convs:
        print(f"  - {conv.participant1.email} <-> {conv.participant2.email}")
    print()

print("="*60)
print("TEST COMPLETE")
print("="*60)

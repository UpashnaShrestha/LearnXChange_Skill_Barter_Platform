"""
Unit tests for User models
"""
import pytest
from django.contrib.auth.models import User
from users.models import UserProfile, Skill, Follow, Match, Conversation, Message, Notification


@pytest.mark.django_db
class TestSkillModel:
    """Test Skill model"""
    
    def test_skill_creation(self):
        skill = Skill.objects.create(
            name="Python Programming",
            category="Technology",
            description="Learn Python programming language"
        )
        assert skill.name == "Python Programming"
        assert skill.category == "Technology"
        assert str(skill) == "Python Programming"


@pytest.mark.django_db
class TestUserProfileModel:
    """Test UserProfile model"""
    
    def test_profile_creation(self):
        user = User.objects.create_user(username="testuser", password="testpass123")
        profile = UserProfile.objects.create(
            user=user,
            bio="Test bio",
            location="Kathmandu, Nepal"
        )
        assert profile.user == user
        assert profile.bio == "Test bio"
        assert str(profile) == "testuser's Profile"
    
    def test_matching_users(self):
        # Create users
        user1 = User.objects.create_user(username="user1", password="pass123")
        user2 = User.objects.create_user(username="user2", password="pass123")
        
        profile1 = UserProfile.objects.create(user=user1)
        profile2 = UserProfile.objects.create(user=user2)
        
        # Create skills
        python = Skill.objects.create(name="Python", category="Technology")
        guitar = Skill.objects.create(name="Guitar", category="Music")
        
        # User1 wants to learn Python, can teach Guitar
        profile1.skills_to_learn.add(python)
        profile1.skills_to_teach.add(guitar)
        
        # User2 can teach Python, wants to learn Guitar
        profile2.skills_to_teach.add(python)
        profile2.skills_to_learn.add(guitar)
        
        # Test matching
        matches = profile1.get_matching_users()
        assert profile2 in matches


@pytest.mark.django_db
class TestMatchModel:
    """Test Match model"""
    
    def test_match_creation(self):
        user1 = User.objects.create_user(username="sender", password="pass123")
        user2 = User.objects.create_user(username="receiver", password="pass123")
        
        match = Match.objects.create(
            sender=user1,
            receiver=user2,
            message="Let's exchange skills!",
            status="pending"
        )
        
        assert match.sender == user1
        assert match.receiver == user2
        assert match.status == "pending"
    
    def test_match_accept(self):
        user1 = User.objects.create_user(username="sender", password="pass123")
        user2 = User.objects.create_user(username="receiver", password="pass123")
        
        match = Match.objects.create(sender=user1, receiver=user2)
        match.accept()
        
        assert match.status == "accepted"
        # Check mutual follows created
        assert Follow.objects.filter(follower=user1, followed=user2).exists()
        assert Follow.objects.filter(follower=user2, followed=user1).exists()


@pytest.mark.django_db
class TestConversationModel:
    """Test Conversation model"""
    
    def test_conversation_creation(self):
        user1 = User.objects.create_user(username="user1", password="pass123")
        user2 = User.objects.create_user(username="user2", password="pass123")
        
        conv = Conversation.get_or_create_conversation(user1, user2)
        
        assert conv.is_participant(user1)
        assert conv.is_participant(user2)
        assert conv.get_other_participant(user1) == user2
    
    def test_conversation_ordering(self):
        user1 = User.objects.create_user(username="user1", password="pass123")
        user2 = User.objects.create_user(username="user2", password="pass123")
        
        # Create conversation in different order
        conv1 = Conversation.get_or_create_conversation(user1, user2)
        conv2 = Conversation.get_or_create_conversation(user2, user1)
        
        # Should be the same conversation
        assert conv1.id == conv2.id

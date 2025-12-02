from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import uuid

# Import LearningSession from models_sessions
from .models_sessions import LearningSession


class Skill(models.Model):
    """Model to represent different skills available in the system"""
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['category', 'name']


class SkillRequest(models.Model):
    """Model for users to request new skills that need admin approval"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    requested_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='skill_requests')
    skill_name = models.CharField(max_length=100)
    category = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_notes = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_skill_requests')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.skill_name} - {self.status}"
    
    class Meta:
        ordering = ['-created_at']


class UserProfile(models.Model):
    """Extended user profile with skill preferences"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    location = models.CharField(max_length=100, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    
    # Skills the user wants to learn
    skills_to_learn = models.ManyToManyField(
        Skill, 
        related_name='learners',
        blank=True
    )
    
    # Skills the user can teach
    skills_to_teach = models.ManyToManyField(
        Skill, 
        related_name='teachers',
        blank=True
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def get_distance_to(self, other_profile):
        """Calculate distance in kilometers between this user and another user"""
        from math import radians, sin, cos, sqrt, atan2
        
        if not all([self.latitude, self.longitude, other_profile.latitude, other_profile.longitude]):
            return None
        
        # Haversine formula
        R = 6371  # Earth's radius in kilometers
        
        lat1, lon1 = radians(float(self.latitude)), radians(float(self.longitude))
        lat2, lon2 = radians(float(other_profile.latitude)), radians(float(other_profile.longitude))
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        
        return round(R * c, 2)
    
    def get_matching_users(self):
        """Find users whose teaching skills match this user's learning skills
        and whose learning skills match this user's teaching skills"""
        from django.db.models import Q
        
        # Get skills this user wants to learn
        learn_skills = self.skills_to_learn.all()
        # Get skills this user can teach
        teach_skills = self.skills_to_teach.all()
        
        if not learn_skills.exists() and not teach_skills.exists():
            return UserProfile.objects.none()
        
        # Find users who can teach what this user wants to learn
        # AND want to learn what this user can teach
        matching_users = UserProfile.objects.filter(
            Q(skills_to_teach__in=learn_skills) |  # They teach what I want to learn
            Q(skills_to_learn__in=teach_skills)    # They want to learn what I teach
        ).exclude(
            user=self.user  # Exclude current user
        ).distinct()
        
        return matching_users


class Follow(models.Model):
    """Model to handle user following relationships"""
    follower = models.ForeignKey(
        User, 
        related_name='following', 
        on_delete=models.CASCADE
    )
    followed = models.ForeignKey(
        User, 
        related_name='followers', 
        on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('follower', 'followed')
        
    def __str__(self):
        return f"{self.follower.username} follows {self.followed.username}"


class Match(models.Model):
    """Model to handle skill matching requests between users"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]
    
    sender = models.ForeignKey(
        User,
        related_name='match_requests_sent',
        on_delete=models.CASCADE
    )
    receiver = models.ForeignKey(
        User,
        related_name='match_requests_received',
        on_delete=models.CASCADE
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    message = models.TextField(blank=True, help_text="Optional message from requester")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('sender', 'receiver')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.sender.username} → {self.receiver.username} ({self.status})"
    
    def accept(self):
        """Accept the match request and create mutual follows"""
        self.status = 'accepted'
        self.save()
        
        # Create mutual follows if they don't exist
        Follow.objects.get_or_create(follower=self.sender, followed=self.receiver)
        Follow.objects.get_or_create(follower=self.receiver, followed=self.sender)
    
    def reject(self):
        """Reject the match request"""
        self.status = 'rejected'
        self.save()


class Conversation(models.Model):
    """Model to represent a 1-to-1 conversation between two users"""
    participant1 = models.ForeignKey(
        User,
        related_name='conversations_as_participant1',
        on_delete=models.CASCADE
    )
    participant2 = models.ForeignKey(
        User,
        related_name='conversations_as_participant2',
        on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ('participant1', 'participant2')
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"Conversation between {self.participant1.username} and {self.participant2.username}"
    
    @staticmethod
    def get_or_create_conversation(user1, user2):
        """Get or create a conversation between two users, ensuring consistent ordering"""
        # Always order users by ID to prevent duplicate conversations
        if user1.id > user2.id:
            user1, user2 = user2, user1
        
        conversation, created = Conversation.objects.get_or_create(
            participant1=user1,
            participant2=user2
        )
        return conversation
    
    def get_other_participant(self, user):
        """Get the other participant in the conversation"""
        if self.participant1 == user:
            return self.participant2
        return self.participant1
    
    def is_participant(self, user):
        """Check if user is a participant in this conversation"""
        return user in [self.participant1, self.participant2]
    
    def can_message(self):
        """Check if participants can still message each other (accepted match required)"""
        from django.db.models import Q
        # Check if there's an accepted match between the two users
        accepted_match = Match.objects.filter(
            Q(sender=self.participant1, receiver=self.participant2, status='accepted') |
            Q(sender=self.participant2, receiver=self.participant1, status='accepted')
        ).exists()
        return accepted_match


class Message(models.Model):
    """Model to represent individual messages in a conversation"""
    MESSAGE_TYPES = [
        ('text', 'Text'),
        ('image', 'Image'),
        ('file', 'File'),
    ]
    
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES, default='text')
    attachment = models.FileField(upload_to='message_attachments/', blank=True, null=True)
    is_read = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)
    is_edited = models.BooleanField(default=False)
    edited_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"New message from {self.sender.username}"
    
    def mark_as_read(self):
        """Mark this message as read"""
        if not self.is_read:
            self.is_read = True
            self.save(update_fields=['is_read'])
    
    def soft_delete(self):
        """Soft delete the message"""
        self.is_deleted = True
        self.content = "This message was deleted"
        self.save(update_fields=['is_deleted', 'content'])
    
    def edit_content(self, new_content):
        """Edit message content"""
        from django.utils import timezone
        self.content = new_content
        self.is_edited = True
        self.edited_at = timezone.now()
        self.save(update_fields=['content', 'is_edited', 'edited_at'])


class Notification(models.Model):
    """Model to represent user notifications"""
    NOTIFICATION_TYPES = [
        ('follow', 'New Follower'),
        ('message', 'New Message'),
        ('match', 'New Match'),
        ('system', 'System Notification'),
    ]
    
    recipient = models.ForeignKey(
        User,
        related_name='notifications',
        on_delete=models.CASCADE
    )
    sender = models.ForeignKey(
        User,
        related_name='sent_notifications',
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPES,
        default='system'
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    link = models.CharField(max_length=200, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'is_read', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.notification_type} notification for {self.recipient.username}"
    
    def mark_as_read(self):
        """Mark notification as read"""
        if not self.is_read:
            self.is_read = True
            self.save(update_fields=['is_read'])
    
    @staticmethod
    def create_follow_notification(follower, followed):
        """Create a notification when someone follows a user"""
        return Notification.objects.create(
            recipient=followed,
            sender=follower,
            notification_type='follow',
            title='New Follower',
            message=f'{follower.username} started following you',
            link=f'/user/{follower.id}/'
        )
    
    @staticmethod
    def create_message_notification(sender, recipient, conversation_id):
        """Create a notification when someone sends a message"""
        return Notification.objects.create(
            recipient=recipient,
            sender=sender,
            notification_type='message',
            title='New Message',
            message=f'{sender.username} sent you a message',
            link=f'/messages/conversation/{conversation_id}/'
        )


class EmailVerification(models.Model):
    """Model to handle email verification tokens"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='email_verification')
    token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.username} - {'Verified' if self.is_verified else 'Pending'}"
    
    def is_token_valid(self):
        """Check if token is still valid (24 hours)"""
        if self.is_verified:
            return False
        expiry_time = self.created_at + timedelta(hours=24)
        return timezone.now() < expiry_time
    
    def verify(self):
        """Mark email as verified"""
        self.is_verified = True
        self.verified_at = timezone.now()
        self.save()
    
    class Meta:
        verbose_name = "Email Verification"
        verbose_name_plural = "Email Verifications"






# Progress Tracker Models
class Progress(models.Model):
    """Track user's learning/teaching progress for each skill"""
    
    PROGRESS_TYPE_CHOICES = [
        ('learning', 'Learning'),
        ('teaching', 'Teaching'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='skill_progress')
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name='user_progress')
    progress_type = models.CharField(max_length=20, choices=PROGRESS_TYPE_CHOICES, default='learning')
    total_sessions = models.IntegerField(default=0)
    completed_sessions = models.IntegerField(default=0)
    cancelled_sessions = models.IntegerField(default=0)
    progress_percentage = models.FloatField(default=0.0)
    total_hours = models.FloatField(default=0.0)
    last_session_date = models.DateField(null=True, blank=True)
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    reminder_sent = models.BooleanField(default=False)
    reminder_sent_at = models.DateTimeField(null=True, blank=True)
    target_sessions = models.IntegerField(default=10)
    target_hours = models.FloatField(default=20.0)
    
    class Meta:
        unique_together = ['user', 'skill', 'progress_type']
        ordering = ['-last_updated']
        indexes = [
            models.Index(fields=['user', 'progress_type']),
            models.Index(fields=['skill']),
            models.Index(fields=['progress_percentage']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.skill.name} ({self.progress_type}): {self.progress_percentage}%"
    
    def calculate_progress(self):
        if self.target_sessions > 0:
            self.progress_percentage = min((self.completed_sessions / self.target_sessions) * 100, 100.0)
        else:
            self.progress_percentage = 0.0
        return self.progress_percentage
    
    def update_from_session(self, session, is_completed=True):
        if is_completed:
            self.completed_sessions += 1
            self.last_session_date = session.date
            self.total_hours += session.duration_hours
        else:
            self.cancelled_sessions += 1
        self.total_sessions = self.completed_sessions + self.cancelled_sessions
        self.calculate_progress()
        self.save()
    
    @property
    def is_idle(self):
        if not self.last_session_date:
            return True
        days_since_last = (timezone.now().date() - self.last_session_date).days
        return days_since_last >= 14
    
    @property
    def days_since_last_session(self):
        if not self.last_session_date:
            return None
        return (timezone.now().date() - self.last_session_date).days
    
    @property
    def progress_status(self):
        if self.progress_percentage < 40:
            return 'low'
        elif self.progress_percentage < 70:
            return 'medium'
        else:
            return 'high'
    
    @property
    def progress_color(self):
        colors = {'low': '#ef4444', 'medium': '#f59e0b', 'high': '#10b981'}
        return colors.get(self.progress_status, '#6b7280')
    
    @property
    def sessions_remaining(self):
        return max(self.target_sessions - self.completed_sessions, 0)
    
    @property
    def hours_remaining(self):
        return max(self.target_hours - self.total_hours, 0)
    
    def needs_reminder(self):
        if not self.is_idle:
            return False
        if self.reminder_sent and self.reminder_sent_at:
            days_since_reminder = (timezone.now() - self.reminder_sent_at).days
            if days_since_reminder < 7:
                return False
        return True
    
    def mark_reminder_sent(self):
        self.reminder_sent = True
        self.reminder_sent_at = timezone.now()
        self.save(update_fields=['reminder_sent', 'reminder_sent_at'])


class ProgressMilestone(models.Model):
    """Track milestones achieved in learning/teaching journey"""
    
    MILESTONE_TYPES = [
        ('sessions_5', '5 Sessions Completed'),
        ('sessions_10', '10 Sessions Completed'),
        ('sessions_25', '25 Sessions Completed'),
        ('sessions_50', '50 Sessions Completed'),
        ('hours_10', '10 Hours Completed'),
        ('hours_25', '25 Hours Completed'),
        ('hours_50', '50 Hours Completed'),
        ('progress_50', '50% Progress'),
        ('progress_100', '100% Progress'),
    ]
    
    progress = models.ForeignKey(Progress, on_delete=models.CASCADE, related_name='milestones')
    milestone_type = models.CharField(max_length=20, choices=MILESTONE_TYPES)
    achieved_at = models.DateTimeField(auto_now_add=True)
    notified = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['progress', 'milestone_type']
        ordering = ['-achieved_at']
    
    def __str__(self):
        return f"{self.progress.user.username} - {self.get_milestone_type_display()}"


class ProgressNote(models.Model):
    """Allow users to add notes about their learning progress"""
    
    progress = models.ForeignKey(Progress, on_delete=models.CASCADE, related_name='notes')
    note = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Note by {self.progress.user.username} on {self.created_at.strftime('%Y-%m-%d')}"


class ProgressSessionTracker(models.Model):
    """Track which sessions have been counted in progress to prevent duplicates"""
    
    progress = models.ForeignKey(Progress, on_delete=models.CASCADE, related_name='tracked_sessions')
    session = models.ForeignKey(LearningSession, on_delete=models.CASCADE, related_name='progress_trackers')
    counted_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['progress', 'session']
        ordering = ['-counted_at']
    
    def __str__(self):
        return f"{self.progress.user.username} - {self.session.topic} (counted)"

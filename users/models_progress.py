"""
Progress Tracker Models
Tracks learning and teaching progress for each skill
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta


class Progress(models.Model):
    """
    Track user's learning/teaching progress for each skill
    Auto-updates when sessions are completed
    """
    
    PROGRESS_TYPE_CHOICES = [
        ('learning', 'Learning'),
        ('teaching', 'Teaching'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='skill_progress'
    )
    skill = models.ForeignKey(
        'Skill',
        on_delete=models.CASCADE,
        related_name='user_progress'
    )
    progress_type = models.CharField(
        max_length=20,
        choices=PROGRESS_TYPE_CHOICES,
        default='learning'
    )
    
    # Session tracking
    total_sessions = models.IntegerField(default=0)
    completed_sessions = models.IntegerField(default=0)
    cancelled_sessions = models.IntegerField(default=0)
    
    # Progress calculation
    progress_percentage = models.FloatField(default=0.0)
    
    # Time tracking
    total_hours = models.FloatField(default=0.0)
    last_session_date = models.DateField(null=True, blank=True)
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Reminders
    reminder_sent = models.BooleanField(default=False)
    reminder_sent_at = models.DateTimeField(null=True, blank=True)
    
    # Goals (optional)
    target_sessions = models.IntegerField(default=10, help_text="Target number of sessions to complete")
    target_hours = models.FloatField(default=20.0, help_text="Target hours to complete")
    
    class Meta:
        unique_together = ['user', 'skill', 'progress_type']
        ordering = ['-last_updated']
        indexes = [
            models.Index(fields=['user', 'progress_type']),
            models.Index(fields=['skill']),
            models.Index(fields=['progress_percentage']),
        ]
        verbose_name = "Progress"
        verbose_name_plural = "Progress Records"
    
    def __str__(self):
        return f"{self.user.username} - {self.skill.name} ({self.progress_type}): {self.progress_percentage}%"
    
    def calculate_progress(self):
        """Calculate progress percentage based on completed sessions vs target"""
        if self.target_sessions > 0:
            self.progress_percentage = min(
                (self.completed_sessions / self.target_sessions) * 100,
                100.0
            )
        else:
            self.progress_percentage = 0.0
        return self.progress_percentage
    
    def update_from_session(self, session, is_completed=True):
        """
        Update progress when a session is completed or cancelled
        Args:
            session: LearningSession instance
            is_completed: True if completed, False if cancelled
        """
        if is_completed:
            self.completed_sessions += 1
            self.last_session_date = session.date
            # Add session duration to total hours
            self.total_hours += session.duration_hours
        else:
            self.cancelled_sessions += 1
        
        self.total_sessions = self.completed_sessions + self.cancelled_sessions
        self.calculate_progress()
        self.save()
    
    @property
    def is_idle(self):
        """Check if user hasn't had a session in 14 days"""
        if not self.last_session_date:
            return True
        days_since_last = (timezone.now().date() - self.last_session_date).days
        return days_since_last >= 14
    
    @property
    def days_since_last_session(self):
        """Get number of days since last session"""
        if not self.last_session_date:
            return None
        return (timezone.now().date() - self.last_session_date).days
    
    @property
    def progress_status(self):
        """Get progress status: low, medium, high"""
        if self.progress_percentage < 40:
            return 'low'
        elif self.progress_percentage < 70:
            return 'medium'
        else:
            return 'high'
    
    @property
    def progress_color(self):
        """Get color code for progress bar"""
        status = self.progress_status
        colors = {
            'low': '#ef4444',      # Red
            'medium': '#f59e0b',   # Yellow/Orange
            'high': '#10b981',     # Green
        }
        return colors.get(status, '#6b7280')
    
    @property
    def sessions_remaining(self):
        """Calculate remaining sessions to reach target"""
        return max(self.target_sessions - self.completed_sessions, 0)
    
    @property
    def hours_remaining(self):
        """Calculate remaining hours to reach target"""
        return max(self.target_hours - self.total_hours, 0)
    
    def needs_reminder(self):
        """Check if user needs a reminder (idle for 7+ days and no reminder sent recently)"""
        if not self.is_idle:
            return False
        
        # Don't send reminder if one was sent in last 7 days
        if self.reminder_sent and self.reminder_sent_at:
            days_since_reminder = (timezone.now() - self.reminder_sent_at).days
            if days_since_reminder < 7:
                return False
        
        return True
    
    def mark_reminder_sent(self):
        """Mark that a reminder has been sent"""
        self.reminder_sent = True
        self.reminder_sent_at = timezone.now()
        self.save(update_fields=['reminder_sent', 'reminder_sent_at'])


class ProgressMilestone(models.Model):
    """
    Track milestones achieved in learning/teaching journey
    """
    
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
    
    progress = models.ForeignKey(
        Progress,
        on_delete=models.CASCADE,
        related_name='milestones'
    )
    milestone_type = models.CharField(max_length=20, choices=MILESTONE_TYPES)
    achieved_at = models.DateTimeField(auto_now_add=True)
    notified = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['progress', 'milestone_type']
        ordering = ['-achieved_at']
    
    def __str__(self):
        return f"{self.progress.user.username} - {self.get_milestone_type_display()}"


class ProgressNote(models.Model):
    """
    Allow users to add notes about their learning progress
    """
    
    progress = models.ForeignKey(
        Progress,
        on_delete=models.CASCADE,
        related_name='notes'
    )
    note = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Note by {self.progress.user.username} on {self.created_at.strftime('%Y-%m-%d')}"

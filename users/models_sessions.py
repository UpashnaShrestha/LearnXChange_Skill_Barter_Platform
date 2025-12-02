"""
Learning Session Scheduler Models
Allows matched users to schedule learning sessions
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import datetime, timedelta
import uuid


class LearningSession(models.Model):
    """Model for scheduled learning sessions between matched users"""

    STATUS_CHOICES = [
        ('upcoming', 'Upcoming'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    # Users
    creator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_sessions'
    )
    participant = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='participating_sessions'
    )

    # Session details
    topic = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    # Scheduling
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    # Status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='upcoming'
    )

    # Jitsi Integration
    meeting_room_name = models.CharField(max_length=255, blank=True, null=True)
    meeting_link = models.URLField(blank=True, null=True)

    # Google Calendar
    google_calendar_event_id = models.CharField(
        max_length=255, blank=True, null=True
    )

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancellation_reason = models.TextField(blank=True)

    # Reminder tracking
    reminder_sent = models.BooleanField(default=False)
    reminder_sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-date', '-start_time']
        indexes = [
            models.Index(fields=['creator', 'status']),
            models.Index(fields=['participant', 'status']),
            models.Index(fields=['date', 'status']),
        ]

    def __str__(self):
        return f"{self.topic} - {self.creator.username} & {self.participant.username}"

    # ---------------------------
    # VALIDATION
    # ---------------------------

    def clean(self):
        """Perform model validation before saving."""
        super().clean()
        
        now = timezone.now()
        
        # Date validation
        if self.date:
            if self.date < now.date():
                raise ValidationError("Cannot schedule sessions in the past.")
        
        # Time validation
        if self.start_time and self.end_time:
            if self.end_time <= self.start_time:
                raise ValidationError("End time must be after start time.")
            
            # Check if session is more than 8 hours (likely a time entry error)
            session_duration = datetime.combine(self.date, self.end_time) - datetime.combine(self.date, self.start_time)
            if session_duration > timedelta(hours=8):
                raise ValidationError("Session duration cannot exceed 8 hours.")
        
        # User validation
        if hasattr(self, 'creator') and hasattr(self, 'participant'):
            if self.creator == self.participant:
                raise ValidationError("Cannot schedule a session with yourself.")
            
            # Check for overlapping sessions
            if self.pk:  # Only check for existing sessions
                overlapping = LearningSession.objects.filter(
                    models.Q(creator=self.creator) | models.Q(participant=self.creator),
                    date=self.date,
                    status='upcoming'
                ).exclude(pk=self.pk).filter(
                    models.Q(start_time__lt=self.end_time, end_time__gt=self.start_time)
                )
                
                if overlapping.exists():
                    raise ValidationError("You already have a session scheduled at this time.")

    # ---------------------------
    # SAVE → Auto-generate Jitsi meeting
    # ---------------------------

    def save(self, *args, **kwargs):
        """Save the LearningSession instance with proper validation and defaults."""
        try:
            # Validate the model before saving
            self.full_clean()
            
            # Generate meeting room details if not set
            if not self.meeting_room_name:
                self.meeting_room_name = self.generate_meeting_room_name()
                self.meeting_link = f"https://meet.jit.si/{self.meeting_room_name}"
            
            # Set default status if not provided
            if not hasattr(self, 'status') or not self.status:
                self.status = 'upcoming'
                
            # Set created_at for new instances
            is_new = not self.pk
            if is_new:
                self.created_at = timezone.now()
            
            # Always update the updated_at field
            self.updated_at = timezone.now()
            
            # Handle status changes
            if self.status == 'completed' and not self.completed_at:
                self.completed_at = timezone.now()
                self.cancelled_at = None  # Reset cancelled_at if marked as completed
            elif self.status == 'cancelled' and not self.cancelled_at:
                self.cancelled_at = timezone.now()
                self.completed_at = None  # Reset completed_at if marked as cancelled
            
            # Call the parent class's save method
            super().save(*args, **kwargs)
            
            # If this is a new session, create the first reminder
            if is_new:
                self._create_initial_reminders()
                
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error saving LearningSession {self.id}: {str(e)}")
            raise

    def generate_meeting_room_name(self):
        """Create unique meeting room name"""
        unique_id = str(uuid.uuid4())[:8]
        return f"LXSession_{unique_id}_{self.creator.username}".replace('.', '').replace('@', '')

    # ---------------------------
    # DateTime Utilities
    # ---------------------------

    @property
    def datetime_start(self):
        """Return timezone-aware datetime for session start."""
        if not all([hasattr(self, 'date'), hasattr(self, 'start_time')]):
            return None
        dt = datetime.combine(self.date, self.start_time)
        return timezone.make_aware(dt, timezone.get_current_timezone())

    @property
    def datetime_end(self):
        """Return timezone-aware datetime for session end."""
        if not all([hasattr(self, 'date'), hasattr(self, 'end_time')]):
            return None
        dt = datetime.combine(self.date, self.end_time)
        return timezone.make_aware(dt, timezone.get_current_timezone())

    @property
    def duration(self):
        return self.datetime_end - self.datetime_start
        
    def to_calendar_event(self):
        """Convert session to FullCalendar event format"""
        # Get the session type display name if it exists
        session_type = getattr(self, 'get_session_type_display', lambda: '')
        session_type_display = session_type() if callable(session_type) else ''
        
        # Format start and end times
        start_datetime = timezone.make_aware(datetime.combine(self.date, self.start_time))
        end_datetime = timezone.make_aware(datetime.combine(self.date, self.end_time))
        
        # Determine status and corresponding colors
        if self.status == 'completed':
            bg_color = '#1cc88a'  # Green for completed
            border_color = '#17a673'
        elif self.status == 'cancelled':
            bg_color = '#e74a3b'  # Red for cancelled
            border_color = '#be2617'
        else:
            bg_color = '#4e73df'  # Blue for upcoming
            border_color = '#2e59d9'
        
        return {
            'id': self.id,
            'title': f"{self.topic}",
            'start': start_datetime.isoformat(),
            'end': end_datetime.isoformat(),
            'allDay': False,
            'url': f"/sessions/{self.id}/",
            'backgroundColor': bg_color,
            'borderColor': border_color,
            'textColor': '#ffffff',
            'display': 'block',
            'extendedProps': {
                'status': self.status,
                'type': session_type_display,
                'participant': self.participant.username if self.participant != self.creator else self.creator.username,
                'description': self.description or '',
                'isUpcoming': self.status == 'upcoming',
                'isCompleted': self.status == 'completed',
                'isCancelled': self.status == 'cancelled'
            }
        }

    @property
    def duration_hours(self):
        return self.duration.total_seconds() / 3600

    @property
    def is_upcoming(self):
        return self.datetime_start > timezone.now() and self.status == "upcoming"

    @property
    def is_today(self):
        return self.date == timezone.now().date()

    @property
    def is_past(self):
        return self.datetime_end < timezone.now()

    @property
    def is_ongoing(self):
        """Return True if the session is currently ongoing (between start and end)."""
        if not self.datetime_start or not self.datetime_end:
            return False
        now = timezone.now()
        return self.status == 'upcoming' and self.datetime_start <= now <= self.datetime_end

    @property
    def time_until_start(self):
        return self.datetime_start - timezone.now()

    # ---------------------------
    # Remind before session
    # ---------------------------

    @property
    def needs_reminder(self):
        """Check if a reminder should be sent for this session."""
        if not hasattr(self, 'reminder_sent') or not hasattr(self, 'status'):
            return False
            
        if self.reminder_sent or self.status != 'upcoming':
            return False
            
        time_until = self.time_until_start
        if not time_until:
            return False
            
        # Check for different reminder windows
        reminder_windows = [
            timedelta(days=1),    # 1 day before
            timedelta(hours=1),   # 1 hour before
            timedelta(minutes=30) # 30 minutes before
        ]
        
        for window in reminder_windows:
            if timedelta() < time_until <= window:
                # Check if we've already sent this reminder
                reminder_sent = SessionReminder.objects.filter(
                    session=self,
                    reminder_type={
                        timedelta(days=1): '1day',
                        timedelta(hours=1): '1hour',
                        timedelta(minutes=30): '30min'
                    }[window]
                ).exists()
                return not reminder_sent
                
        return False

    # ---------------------------
    # Joining the video call
    # ---------------------------

    @property
    def can_join_video_call(self):
        """
        Allow joining the video call for any upcoming session until it ends.
        This enables immediate joining right after session creation for both participants.
        """
        try:
            # Must be an upcoming session and have a valid meeting setup
            if self.status != 'upcoming':
                return False
            if not self.meeting_room_name:
                return False

            # Ensure we have valid datetimes
            if not self.datetime_start or not self.datetime_end:
                return False

            # Ensure end time is after start time
            if self.datetime_end <= self.datetime_start:
                return False

            # Allow joining any time up until the session ends
            now = timezone.now()
            return now <= self.datetime_end
            
        except (AttributeError, TypeError) as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error in can_join_video_call for session {self.id}: {str(e)}")
            return False

    # ---------------------------
    # Status Management
    # ---------------------------

    def mark_completed(self):
        """Mark the session as completed and update timestamps."""
        if self.status != 'completed':
            self.status = "completed"
            self.completed_at = timezone.now()
            self.save(update_fields=['status', 'completed_at', 'updated_at'])
            
            # Send completion notifications
            self._send_status_notification('completed')
            return True
        return False

    def mark_cancelled(self, reason=""):
        """Mark the session as cancelled with an optional reason."""
        if self.status != 'cancelled':
            self.status = "cancelled"
            self.cancelled_at = timezone.now()
            self.cancellation_reason = reason
            self.save(update_fields=['status', 'cancelled_at', 'cancellation_reason', 'updated_at'])
            
            # Send cancellation notifications
            self._send_status_notification('cancelled', reason=reason)
            return True
        return False

    def get_other_user(self, user):
        """Get the other user in the session."""
        if not hasattr(self, 'creator') or not hasattr(self, 'participant'):
            return None
        return self.participant if user == self.creator else self.creator
        
    def involves_user(self, user):
        """Check if the given user is involved in this session."""
        if not hasattr(self, 'creator') or not hasattr(self, 'participant'):
            return False
        return user == self.creator or user == self.participant
        
    # ---------------------------
    # Helper Methods
    # ---------------------------
    
    def _create_initial_reminders(self):
        """Create initial reminder records for the session."""
        if not hasattr(self, 'id') or not self.id:
            return
            
        try:
            from .models import Notification
            
            # Create a notification for the participant
            Notification.objects.create(
                recipient=self.participant,
                sender=self.creator,
                notification_type='session_scheduled',
                title=f'New Learning Session: {self.topic}',
                message=f"{self.creator.username} has scheduled a learning session with you on {self.date} at {self.start_time}.",
                link=f"/sessions/{self.id}/"
            )
            
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error creating initial reminders for session {self.id}: {str(e)}")
    
    def _send_status_notification(self, status, reason=""):
        """Send notification about session status change."""
        try:
            from .models import Notification
            
            status_messages = {
                'completed': {
                    'title': 'Session Completed',
                    'message': f"The learning session '{self.topic}' has been marked as completed."
                },
                'cancelled': {
                    'title': 'Session Cancelled',
                    'message': f"The learning session '{self.topic}' has been cancelled."
                }
            }
            
            if status not in status_messages:
                return
                
            # Notify both users
            for user in [self.creator, self.participant]:
                Notification.objects.create(
                    recipient=user,
                    sender=None,  # System notification
                    notification_type=f'session_{status}',
                    title=status_messages[status]['title'],
                    message=status_messages[status]['message'],
                    link=f"/sessions/{self.id}/"
                )
                
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error sending {status} notification for session {self.id}: {str(e)}")


class SessionReminder(models.Model):
    """Model for tracking sent session reminders"""
    REMINDER_TYPES = [
        ('30min', '30 Minutes Before'),
        ('1day', '1 Day Before'),
        ('1hour', '1 Hour Before'),
    ]
    
    session = models.ForeignKey(
        LearningSession,
        on_delete=models.CASCADE,
        related_name='reminders'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='session_reminders'
    )
    reminder_type = models.CharField(
        max_length=20,
        choices=REMINDER_TYPES
    )
    sent_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('session', 'user', 'reminder_type')
        ordering = ['-sent_at']
    
    def __str__(self):
        return f"{self.get_reminder_type_display()} reminder for {self.session} to {self.user.username}"

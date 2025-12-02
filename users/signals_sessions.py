"""
Django signals for Learning Session Scheduler
Handles automatic notifications and reminders
"""
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta

from .models_sessions import LearningSession, SessionReminder


@receiver(post_save, sender=LearningSession)
def notify_session_created(sender, instance, created, **kwargs):
    """Send notification when a new session is created"""
    if created:
        from .models import Notification
        # Notify participant
        Notification.objects.create(
            recipient=instance.participant,
            sender=instance.creator,
            notification_type='system',
            title='New Learning Session',
            message=f'{instance.creator.username} scheduled a learning session: {instance.topic}',
            link=f'/sessions/{instance.pk}/'
        )


@receiver(pre_save, sender=LearningSession)
def notify_session_status_change(sender, instance, **kwargs):
    """Notify users when session status changes"""
    if instance.pk:  # Only for existing sessions
        try:
            from .models import Notification
            old_instance = LearningSession.objects.get(pk=instance.pk)
            
            # Status changed to completed
            if old_instance.status != 'completed' and instance.status == 'completed':
                # Notify both users
                for user in [instance.creator, instance.participant]:
                    Notification.objects.create(
                        recipient=user,
                        sender=None,
                        notification_type='system',
                        title='Session Completed',
                        message=f'Session "{instance.topic}" has been marked as completed',
                        link=f'/sessions/{instance.pk}/'
                    )
            
            # Status changed to cancelled
            elif old_instance.status != 'cancelled' and instance.status == 'cancelled':
                from .models import Notification
                # Notify the other user (not the one who cancelled)
                other_user = instance.participant if instance.creator == instance.creator else instance.creator
                Notification.objects.create(
                    recipient=other_user,
                    sender=None,
                    notification_type='system',
                    title='Session Cancelled',
                    message=f'Session "{instance.topic}" has been cancelled',
                    link=f'/sessions/{instance.pk}/'
                )
        except LearningSession.DoesNotExist:
            pass


def send_session_reminders():
    """
    Send reminders for upcoming sessions (30 minutes before)
    This should be called by a scheduled task (Celery, cron, etc.)
    """
    from .models import Notification  # Moved import here to avoid circular imports
    
    now = timezone.now()
    reminder_time = now + timedelta(minutes=30)
    
    # Find sessions starting in the next 30 minutes that haven't been reminded
    upcoming_sessions = LearningSession.objects.filter(
        status='upcoming',
        reminder_sent=False,
        date=reminder_time.date()
    ).select_related('creator', 'participant')
    
    for session in upcoming_sessions:
        session_start = timezone.make_aware(
            timezone.datetime.combine(session.date, session.start_time)
        )
        
        # Check if session starts within 30 minutes
        time_until = session_start - now
        if timedelta(minutes=0) <= time_until <= timedelta(minutes=30):
            # Send reminder to both users
            for user in [session.creator, session.participant]:
                # Check if reminder already sent
                if not SessionReminder.objects.filter(
                    session=session,
                    user=user,
                    reminder_type='30min'
                ).exists():
                    # Create notification
                    Notification.objects.create(
                        recipient=user,
                        sender=None,
                        notification_type='system',
                        title='Session Reminder',
                        message=f'Reminder: Your session "{session.topic}" starts in 30 minutes!',
                        link=f'/sessions/{session.pk}/'
                    )
                    
                    # Create reminder record
                    SessionReminder.objects.create(
                        session=session,
                        user=user,
                        reminder_type='30min'
                    )
            
            # Mark session as reminded
            session.reminder_sent = True
            session.reminder_sent_at = now
            session.save(update_fields=['reminder_sent', 'reminder_sent_at'])


def check_and_update_past_sessions():
    """
    Automatically mark past sessions as completed if still showing as upcoming
    This should be called by a scheduled task
    """
    from .models import Notification  # Moved import here to avoid circular imports
    
    now = timezone.now()
    
    past_sessions = LearningSession.objects.filter(
        status='upcoming',
        date__lt=now.date()
    ).select_related('creator', 'participant')  # Optimize DB queries
    
    for session in past_sessions:
        session_end = timezone.make_aware(
            timezone.datetime.combine(session.date, session.end_time)
        )
        
        if session_end < now:
            # Auto-complete past sessions
            session.mark_completed()
            
            # Notify both users
            for user in [session.creator, session.participant]:
                Notification.objects.create(
                    recipient=user,
                    sender=None,
                    notification_type='system',
                    title='Session Auto-Completed',
                    message=f'Session "{session.topic}" was automatically marked as completed',
                    link=f'/sessions/{session.pk}/'
                )

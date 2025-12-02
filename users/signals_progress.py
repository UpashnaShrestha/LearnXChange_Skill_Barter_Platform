"""
Django signals for Progress Tracker
Auto-updates progress when sessions are completed
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from .models_sessions import LearningSession
from .models import Notification, Progress, ProgressMilestone


@receiver(post_save, sender=LearningSession)
def update_progress_on_session_completion(sender, instance, created, **kwargs):
    """
    Automatically update progress when a session is completed or cancelled
    Only triggers when status changes to completed/cancelled (not on every save)
    """
    # Only process if session is completed or cancelled
    if instance.status not in ['completed', 'cancelled']:
        return
    
    # Check if this is a status change (not initial creation)
    if created:
        return  # Don't process newly created sessions
    
    # Check if we've already processed this session
    # Use a flag to prevent duplicate processing
    if hasattr(instance, '_progress_updated'):
        return
    
    # Get the skill from session topic
    skill = get_session_skill(instance)
    if not skill:
        return  # Skip if no matching skill found
    
    # Update progress for creator (teaching)
    update_user_progress(
        user=instance.creator,
        skill=skill,
        session=instance,
        progress_type='teaching'
    )
    
    # Update progress for participant (learning)
    update_user_progress(
        user=instance.participant,
        skill=skill,
        session=instance,
        progress_type='learning'
    )
    
    # Mark as processed
    instance._progress_updated = True


def get_session_skill(session):
    """
    Extract skill from session topic
    Try to match session topic with existing skills
    """
    from .models import Skill
    
    # Try to find skill by matching topic keywords
    topic_lower = session.topic.lower()
    
    # First, try exact match with existing skills
    for skill in Skill.objects.all():
        if skill.name.lower() in topic_lower:
            return skill
    
    # Second, try partial match (skill name contains part of topic or vice versa)
    topic_words = [word.lower() for word in session.topic.split() if len(word) > 3]
    for skill in Skill.objects.all():
        skill_words = [word.lower() for word in skill.name.split() if len(word) > 3]
        # Check if any significant words match
        if any(word in topic_lower for word in skill_words) or any(word in skill.name.lower() for word in topic_words):
            return skill
    
    # If no match found, try to find by category keywords
    category_keywords = {
        'Technology': ['python', 'javascript', 'java', 'coding', 'programming', 'web', 'app', 'software', 'development'],
        'Language': ['english', 'spanish', 'french', 'german', 'chinese', 'mandarin', 'japanese', 'korean', 'language'],
        'Music': ['guitar', 'piano', 'singing', 'music', 'drums', 'violin'],
        'Art': ['drawing', 'painting', 'art', 'design', 'sketch'],
        'Sports': ['yoga', 'fitness', 'sports', 'exercise', 'gym'],
        'Business': ['marketing', 'business', 'sales', 'management'],
        'Science': ['biology', 'chemistry', 'physics', 'science'],
    }
    
    # Try to match with category keywords and find existing skill in that category
    for category, keywords in category_keywords.items():
        for keyword in keywords:
            if keyword in topic_lower:
                # Try to find existing skill in this category
                existing_skill = Skill.objects.filter(category=category).first()
                if existing_skill:
                    return existing_skill
    
    # Last resort: return None to avoid creating random skills
    # This will prevent progress tracking for sessions with unclear topics
    return None


def update_user_progress(user, skill, session, progress_type):
    """
    Update or create progress record for a user's skill
    Only counts each session once to prevent duplicates
    """
    from .models import ProgressSessionTracker
    
    if not skill:
        return
    
    # Get or create progress record
    progress, created = Progress.objects.get_or_create(
        user=user,
        skill=skill,
        progress_type=progress_type,
        defaults={
            'total_sessions': 0,
            'completed_sessions': 0,
            'cancelled_sessions': 0,
            'progress_percentage': 0.0,
        }
    )
    
    # Check if this session has already been counted for this progress
    already_counted = ProgressSessionTracker.objects.filter(
        progress=progress,
        session=session
    ).exists()
    
    if already_counted:
        return  # Skip - already counted
    
    # Update progress based on session status
    is_completed = session.status == 'completed'
    progress.update_from_session(session, is_completed=is_completed)
    
    # Mark this session as counted
    ProgressSessionTracker.objects.create(
        progress=progress,
        session=session
    )
    
    # Check for milestones
    check_and_create_milestones(progress)
    
    # Send notification if milestone achieved
    notify_milestone_achievements(progress)


def check_and_create_milestones(progress):
    """
    Check if user has achieved any milestones and create records
    """
    milestones_to_check = []
    
    # Session-based milestones
    if progress.completed_sessions >= 5:
        milestones_to_check.append('sessions_5')
    if progress.completed_sessions >= 10:
        milestones_to_check.append('sessions_10')
    if progress.completed_sessions >= 25:
        milestones_to_check.append('sessions_25')
    if progress.completed_sessions >= 50:
        milestones_to_check.append('sessions_50')
    
    # Hours-based milestones
    if progress.total_hours >= 10:
        milestones_to_check.append('hours_10')
    if progress.total_hours >= 25:
        milestones_to_check.append('hours_25')
    if progress.total_hours >= 50:
        milestones_to_check.append('hours_50')
    
    # Progress-based milestones
    if progress.progress_percentage >= 50:
        milestones_to_check.append('progress_50')
    if progress.progress_percentage >= 100:
        milestones_to_check.append('progress_100')
    
    # Create milestone records if they don't exist
    for milestone_type in milestones_to_check:
        ProgressMilestone.objects.get_or_create(
            progress=progress,
            milestone_type=milestone_type
        )


def notify_milestone_achievements(progress):
    """
    Send notifications for newly achieved milestones
    """
    # Get unnotified milestones
    new_milestones = progress.milestones.filter(notified=False)
    
    for milestone in new_milestones:
        # Create notification
        Notification.objects.create(
            recipient=progress.user,
            sender=None,
            notification_type='system',
            title='Milestone Achieved! 🎉',
            message=f'Congratulations! You achieved: {milestone.get_milestone_type_display()} for {progress.skill.name}',
            link=f'/my-progress/{progress.pk}/'
        )
        
        # Mark as notified
        milestone.notified = True
        milestone.save()


def send_idle_reminders():
    """
    Send reminders to users who haven't had sessions in a while
    This should be called by a scheduled task (Celery, cron, etc.)
    """
    # Get all progress records that need reminders
    idle_progress = Progress.objects.filter(
        last_session_date__isnull=False
    )
    
    for progress in idle_progress:
        if progress.needs_reminder():
            # Send reminder notification
            Notification.objects.create(
                recipient=progress.user,
                sender=None,
                notification_type='system',
                title='Keep Learning! 📚',
                message=f"It's been {progress.days_since_last_session} days since your last {progress.skill.name} session. Schedule a new session to continue your progress!",
                link='/sessions/create/'
            )
            
            # Mark reminder as sent
            progress.mark_reminder_sent()

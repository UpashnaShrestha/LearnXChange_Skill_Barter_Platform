from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from users.models import Skill, Notification, SkillRequest


@receiver(post_save, sender=User)
def notify_admin_new_user(sender, instance, created, **kwargs):
    """Notify all admin users when a new user registers"""
    if created and not instance.is_staff and not instance.is_superuser:
        # Get all admin users
        admin_users = User.objects.filter(is_staff=True) | User.objects.filter(is_superuser=True)
        
        for admin in admin_users.distinct():
            Notification.objects.create(
                recipient=admin,
                sender=instance,
                title="New User Registered",
                message=f"New user '{instance.username}' has joined the platform.",
                notification_type='system'
            )


@receiver(post_save, sender=Skill)
def notify_admin_new_skill(sender, instance, created, **kwargs):
    """Notify all admin users when a new skill is added"""
    if created:
        # Get all admin users
        admin_users = User.objects.filter(is_staff=True) | User.objects.filter(is_superuser=True)
        
        for admin in admin_users.distinct():
            Notification.objects.create(
                recipient=admin,
                sender=None,  # System notification
                title="New Skill Added",
                message=f"New skill '{instance.name}' in category '{instance.category}' has been added to the platform.",
                notification_type='system'
            )


@receiver(post_save, sender=SkillRequest)
def notify_admin_skill_request(sender, instance, created, **kwargs):
    """Notify all admin users when a user requests a new skill"""
    if created:
        # Get all admin users
        admin_users = User.objects.filter(is_staff=True) | User.objects.filter(is_superuser=True)
        
        for admin in admin_users.distinct():
            Notification.objects.create(
                recipient=admin,
                sender=instance.requested_by,
                title="New Skill Request",
                message=f"User '{instance.requested_by.username}' has requested a new skill: '{instance.skill_name}' in category '{instance.category}'. Please review and approve/reject.",
                notification_type='system'
            )

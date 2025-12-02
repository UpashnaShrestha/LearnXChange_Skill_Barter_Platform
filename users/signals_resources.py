"""
Django signals for Resource Sharing notifications
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models_resources import Like, Comment, ResourceNotification


@receiver(post_save, sender=Like)
def create_like_notification(sender, instance, created, **kwargs):
    """Create notification when someone likes a post"""
    if created:
        # Don't notify if user likes their own post
        if instance.user != instance.post.author:
            ResourceNotification.objects.create(
                recipient=instance.post.author,
                sender=instance.user,
                notification_type='like',
                post=instance.post,
                message=f"{instance.user.username} liked your post: {instance.post.title[:50]}"
            )


@receiver(post_save, sender=Comment)
def create_comment_notification(sender, instance, created, **kwargs):
    """Create notification when someone comments on a post"""
    if created:
        # Don't notify if user comments on their own post
        if instance.user != instance.post.author:
            ResourceNotification.objects.create(
                recipient=instance.post.author,
                sender=instance.user,
                notification_type='comment',
                post=instance.post,
                comment=instance,
                message=f"{instance.user.username} commented on your post: {instance.post.title[:50]}"
            )
        
        # If it's a reply to another comment, notify the parent comment author
        if instance.parent and instance.user != instance.parent.user:
            ResourceNotification.objects.create(
                recipient=instance.parent.user,
                sender=instance.user,
                notification_type='reply',
                post=instance.post,
                comment=instance,
                message=f"{instance.user.username} replied to your comment"
            )

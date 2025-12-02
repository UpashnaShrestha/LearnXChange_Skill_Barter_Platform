from users.models import Notification


def admin_notifications(request):
    """Context processor to add unread notification count to all admin templates"""
    if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
        unread_count = Notification.objects.filter(
            recipient=request.user,
            is_read=False
        ).count()
        return {'unread_notifications_count': unread_count}
    return {'unread_notifications_count': 0}

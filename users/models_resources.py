"""
Resource Sharing / SkillFeed Models
Social media-style feed for sharing learning materials and tutorials
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import FileExtensionValidator
import os


def resource_file_path(instance, filename):
    """Generate file path for resource uploads"""
    # File will be uploaded to MEDIA_ROOT/resources/<user_id>/<filename>
    ext = filename.split('.')[-1]
    filename = f"{timezone.now().strftime('%Y%m%d_%H%M%S')}_{instance.author.id}.{ext}"
    return os.path.join('resources', str(instance.author.id), filename)


class ResourcePost(models.Model):
    """Model for resource sharing posts"""
    CATEGORY_CHOICES = [
        ('tutorial', 'Tutorial'),
        ('article', 'Article'),
        ('video', 'Video'),
        ('document', 'Document'),
        ('code', 'Code/Project'),
        ('book', 'Book/eBook'),
        ('course', 'Course'),
        ('other', 'Other'),
    ]
    
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resource_posts')
    title = models.CharField(max_length=200)
    description = models.TextField(max_length=2000)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    
    # File upload (optional)
    file = models.FileField(
        upload_to=resource_file_path,
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['pdf', 'doc', 'docx', 'txt', 'jpg', 'jpeg', 'png', 
                                  'gif', 'mp4', 'mp3', 'zip', 'ppt', 'pptx', 'xlsx']
            )
        ],
        help_text="Allowed: PDF, DOC, images, videos, archives (max 50MB)"
    )
    
    # External link (optional)
    external_link = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        help_text="YouTube, Google Drive, GitHub, etc."
    )
    
    # Hashtags for categorization
    hashtags = models.CharField(
        max_length=200,
        blank=True,
        help_text="Comma-separated hashtags (e.g., #Python, #WebDev, #AI)"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    views_count = models.PositiveIntegerField(default=0)
    is_pinned = models.BooleanField(default=False)  # Admin can pin important posts
    
    class Meta:
        ordering = ['-is_pinned', '-created_at']
        indexes = [
            models.Index(fields=['author', '-created_at']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['category']),
        ]
        verbose_name = "Resource Post"
        verbose_name_plural = "Resource Posts"
    
    def __str__(self):
        return f"{self.title} by {self.author.username}"
    
    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('resource_detail', kwargs={'pk': self.pk})
    
    @property
    def like_count(self):
        """Get total number of likes"""
        return self.likes.count()
    
    @property
    def comment_count(self):
        """Get total number of comments"""
        return self.comments.count()
    
    def is_liked_by(self, user):
        """Check if user has liked this post"""
        if user.is_authenticated:
            return self.likes.filter(user=user).exists()
        return False
    
    def get_hashtags_list(self):
        """Return list of hashtags"""
        if self.hashtags:
            return [tag.strip() for tag in self.hashtags.split(',') if tag.strip()]
        return []
    
    @property
    def file_size_mb(self):
        """Get file size in MB"""
        if self.file:
            return round(self.file.size / (1024 * 1024), 2)
        return 0
    
    @property
    def file_extension(self):
        """Get file extension"""
        if self.file:
            return os.path.splitext(self.file.name)[1][1:].upper()
        return None


class Like(models.Model):
    """Model for post likes"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resource_likes')
    post = models.ForeignKey(ResourcePost, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'post')  # Prevent duplicate likes
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['post', '-created_at']),
        ]
        verbose_name = "Like"
        verbose_name_plural = "Likes"
    
    def __str__(self):
        return f"{self.user.username} likes {self.post.title}"


class Comment(models.Model):
    """Model for post comments"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resource_comments')
    post = models.ForeignKey(ResourcePost, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_edited = models.BooleanField(default=False)
    
    # Optional: Reply to another comment (nested comments)
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies'
    )
    
    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['post', 'created_at']),
        ]
        verbose_name = "Comment"
        verbose_name_plural = "Comments"
    
    def __str__(self):
        return f"{self.user.username} on {self.post.title}"
    
    @property
    def reply_count(self):
        """Get number of replies to this comment"""
        return self.replies.count()


class Report(models.Model):
    """Model for reporting inappropriate content"""
    REASON_CHOICES = [
        ('spam', 'Spam or misleading'),
        ('inappropriate', 'Inappropriate content'),
        ('harassment', 'Harassment or hate speech'),
        ('copyright', 'Copyright violation'),
        ('misinformation', 'False or misleading information'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('reviewed', 'Reviewed'),
        ('action_taken', 'Action Taken'),
        ('dismissed', 'Dismissed'),
    ]
    
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports_made')
    post = models.ForeignKey(ResourcePost, on_delete=models.CASCADE, related_name='reports')
    reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    description = models.TextField(max_length=500, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Admin review
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reports_reviewed'
    )
    admin_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ('reporter', 'post')  # One report per user per post
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', '-created_at']),
        ]
        verbose_name = "Report"
        verbose_name_plural = "Reports"
    
    def __str__(self):
        return f"Report by {self.reporter.username} on {self.post.title}"


class ResourceNotification(models.Model):
    """Model for resource sharing notifications"""
    NOTIFICATION_TYPES = [
        ('like', 'Like'),
        ('comment', 'Comment'),
        ('reply', 'Reply'),
        ('mention', 'Mention'),
    ]
    
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resource_notifications')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resource_notifications_sent')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    post = models.ForeignKey(ResourcePost, on_delete=models.CASCADE, null=True, blank=True)
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, null=True, blank=True)
    
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', '-created_at']),
            models.Index(fields=['recipient', 'is_read']),
        ]
        verbose_name = "Resource Notification"
        verbose_name_plural = "Resource Notifications"
    
    def __str__(self):
        return f"Notification for {self.recipient.username}: {self.message}"
    
    @property
    def time_since(self):
        """Get human-readable time since notification"""
        from django.utils.timesince import timesince
        return timesince(self.created_at)

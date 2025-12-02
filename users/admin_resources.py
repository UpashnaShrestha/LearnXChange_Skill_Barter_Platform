"""
Admin configuration for Resource Sharing / SkillFeed
"""
from django.contrib import admin
from django.utils.html import format_html
from .models_resources import ResourcePost, Like, Comment, Report, ResourceNotification


@admin.register(ResourcePost)
class ResourcePostAdmin(admin.ModelAdmin):
    """Admin interface for ResourcePost"""
    list_display = ['title', 'author', 'category', 'created_at', 'like_count', 'comment_count', 'views_count', 'is_pinned', 'has_file', 'has_link']
    list_filter = ['category', 'is_pinned', 'created_at']
    search_fields = ['title', 'description', 'author__username', 'hashtags']
    readonly_fields = ['created_at', 'updated_at', 'views_count', 'like_count', 'comment_count']
    list_editable = ['is_pinned']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        ('Post Information', {
            'fields': ('author', 'title', 'description', 'category')
        }),
        ('Content', {
            'fields': ('file', 'external_link', 'hashtags')
        }),
        ('Metadata', {
            'fields': ('views_count', 'like_count', 'comment_count', 'is_pinned', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_file(self, obj):
        """Display if post has a file"""
        if obj.file:
            return format_html('<span style="color: green;">✓</span>')
        return format_html('<span style="color: gray;">✗</span>')
    has_file.short_description = 'File'
    
    def has_link(self, obj):
        """Display if post has an external link"""
        if obj.external_link:
            return format_html('<span style="color: green;">✓</span>')
        return format_html('<span style="color: gray;">✗</span>')
    has_link.short_description = 'Link'
    
    actions = ['pin_posts', 'unpin_posts', 'delete_selected']
    
    def pin_posts(self, request, queryset):
        """Pin selected posts"""
        updated = queryset.update(is_pinned=True)
        self.message_user(request, f'{updated} post(s) pinned successfully.')
    pin_posts.short_description = 'Pin selected posts'
    
    def unpin_posts(self, request, queryset):
        """Unpin selected posts"""
        updated = queryset.update(is_pinned=False)
        self.message_user(request, f'{updated} post(s) unpinned successfully.')
    unpin_posts.short_description = 'Unpin selected posts'


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    """Admin interface for Like"""
    list_display = ['user', 'post', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'post__title']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Admin interface for Comment"""
    list_display = ['user', 'post', 'content_preview', 'created_at', 'is_edited']
    list_filter = ['is_edited', 'created_at']
    search_fields = ['user__username', 'post__title', 'content']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    def content_preview(self, obj):
        """Show preview of comment content"""
        return obj.content[:100] + '...' if len(obj.content) > 100 else obj.content
    content_preview.short_description = 'Content'


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    """Admin interface for Report - for content moderation"""
    list_display = ['reporter', 'post', 'reason', 'status', 'created_at', 'reviewed_by']
    list_filter = ['status', 'reason', 'created_at']
    search_fields = ['reporter__username', 'post__title', 'description']
    readonly_fields = ['reporter', 'post', 'created_at', 'reviewed_at']
    list_editable = ['status']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        ('Report Information', {
            'fields': ('reporter', 'post', 'reason', 'description', 'created_at')
        }),
        ('Review', {
            'fields': ('status', 'reviewed_by', 'reviewed_at', 'admin_notes')
        }),
    )
    
    actions = ['mark_reviewed', 'mark_action_taken', 'dismiss_reports']
    
    def mark_reviewed(self, request, queryset):
        """Mark reports as reviewed"""
        from django.utils import timezone
        updated = queryset.update(status='reviewed', reviewed_by=request.user, reviewed_at=timezone.now())
        self.message_user(request, f'{updated} report(s) marked as reviewed.')
    mark_reviewed.short_description = 'Mark as reviewed'
    
    def mark_action_taken(self, request, queryset):
        """Mark reports as action taken"""
        from django.utils import timezone
        updated = queryset.update(status='action_taken', reviewed_by=request.user, reviewed_at=timezone.now())
        self.message_user(request, f'{updated} report(s) marked as action taken.')
    mark_action_taken.short_description = 'Mark as action taken'
    
    def dismiss_reports(self, request, queryset):
        """Dismiss reports"""
        from django.utils import timezone
        updated = queryset.update(status='dismissed', reviewed_by=request.user, reviewed_at=timezone.now())
        self.message_user(request, f'{updated} report(s) dismissed.')
    dismiss_reports.short_description = 'Dismiss reports'


@admin.register(ResourceNotification)
class ResourceNotificationAdmin(admin.ModelAdmin):
    """Admin interface for Resource Notification"""
    list_display = ['recipient', 'sender', 'notification_type', 'message', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['recipient__username', 'sender__username', 'message']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    def mark_as_read(self, request, queryset):
        """Mark notifications as read"""
        updated = queryset.update(is_read=True)
        self.message_user(request, f'{updated} notification(s) marked as read.')
    mark_as_read.short_description = 'Mark as read'
    
    def mark_as_unread(self, request, queryset):
        """Mark notifications as unread"""
        updated = queryset.update(is_read=False)
        self.message_user(request, f'{updated} notification(s) marked as unread.')
    mark_as_unread.short_description = 'Mark as unread'

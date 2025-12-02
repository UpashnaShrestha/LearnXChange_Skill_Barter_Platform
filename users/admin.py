from django.contrib import admin
from .models import Skill, UserProfile, Follow, Match, Conversation, Message, Notification, EmailVerification, SkillRequest
from .admin_resources import *
from .admin_sessions import *
from .admin_progress import *

@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'description']
    list_filter = ['category']
    search_fields = ['name', 'category']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'location', 'created_at']
    list_filter = ['created_at', 'location']
    search_fields = ['user__username', 'user__email', 'bio']
    filter_horizontal = ['skills_to_learn', 'skills_to_teach']


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ['follower', 'followed', 'created_at']
    list_filter = ['created_at']
    search_fields = ['follower__username', 'followed__username']


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ['sender', 'receiver', 'status', 'created_at', 'updated_at']
    list_filter = ['status', 'created_at']
    search_fields = ['sender__username', 'receiver__username']
    readonly_fields = ['created_at', 'updated_at']
    actions = ['accept_matches', 'reject_matches']
    
    def accept_matches(self, request, queryset):
        for match in queryset:
            match.accept()
        self.message_user(request, f"{queryset.count()} match(es) accepted.")
    accept_matches.short_description = "Accept selected matches"
    
    def reject_matches(self, request, queryset):
        queryset.update(status='rejected')
        self.message_user(request, f"{queryset.count()} match(es) rejected.")
    reject_matches.short_description = "Reject selected matches"


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['id', 'participant1', 'participant2', 'created_at', 'updated_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['participant1__username', 'participant2__username']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'conversation', 'sender', 'content_preview', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['sender__username', 'content']
    readonly_fields = ['created_at']
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['id', 'recipient', 'sender', 'notification_type', 'title', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['recipient__username', 'sender__username', 'title', 'message']
    readonly_fields = ['created_at']
    
    def message_preview(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
    message_preview.short_description = 'Message'


@admin.register(EmailVerification)
class EmailVerificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'is_verified', 'created_at', 'verified_at']
    list_filter = ['is_verified', 'created_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['token', 'created_at', 'verified_at']


@admin.register(SkillRequest)
class SkillRequestAdmin(admin.ModelAdmin):
    list_display = ['skill_name', 'category', 'requested_by', 'status', 'created_at']
    list_filter = ['status', 'category', 'created_at']
    search_fields = ['skill_name', 'requested_by__username', 'category']
    readonly_fields = ['requested_by', 'created_at', 'updated_at']
    actions = ['approve_requests', 'reject_requests']
    
    fieldsets = (
        ('Skill Information', {
            'fields': ('skill_name', 'category', 'description')
        }),
        ('Request Details', {
            'fields': ('requested_by', 'status', 'admin_notes')
        }),
        ('Review Information', {
            'fields': ('reviewed_by', 'created_at', 'updated_at')
        }),
    )
    
    def approve_requests(self, request, queryset):
        count = 0
        for skill_request in queryset.filter(status='pending'):
            skill_request.approve(request.user)
            count += 1
        self.message_user(request, f"{count} skill request(s) approved and skills created.")
    approve_requests.short_description = "Approve selected skill requests"
    
    def reject_requests(self, request, queryset):
        count = 0
        for skill_request in queryset.filter(status='pending'):
            skill_request.reject(request.user)
            count += 1
        self.message_user(request, f"{count} skill request(s) rejected.")
    reject_requests.short_description = "Reject selected skill requests"

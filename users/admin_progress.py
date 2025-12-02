"""
Admin interface for Progress Tracker
"""
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import Progress, ProgressMilestone, ProgressNote


@admin.register(Progress)
class ProgressAdmin(admin.ModelAdmin):
    """Admin interface for Progress tracking"""
    
    list_display = [
        'user', 'skill', 'progress_type', 'progress_badge',
        'completed_sessions', 'total_hours', 'last_session_date', 'is_idle_badge'
    ]
    list_filter = ['progress_type', 'last_session_date', 'created_at']
    search_fields = ['user__username', 'skill__name']
    readonly_fields = ['last_updated', 'created_at', 'progress_percentage']
    date_hierarchy = 'last_session_date'
    ordering = ['-last_updated']
    
    fieldsets = (
        ('User & Skill', {
            'fields': ('user', 'skill', 'progress_type')
        }),
        ('Session Tracking', {
            'fields': ('total_sessions', 'completed_sessions', 'cancelled_sessions', 'total_hours')
        }),
        ('Progress', {
            'fields': ('progress_percentage', 'target_sessions', 'target_hours')
        }),
        ('Dates', {
            'fields': ('last_session_date', 'last_updated', 'created_at'),
            'classes': ('collapse',)
        }),
        ('Reminders', {
            'fields': ('reminder_sent', 'reminder_sent_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['recalculate_progress', 'send_reminders']
    
    def progress_badge(self, obj):
        """Display progress with color badge"""
        color = obj.progress_color
        return format_html(
            '<div style="background: {}; width: 100px; height: 20px; border-radius: 10px; position: relative;">'
            '<div style="background: rgba(255,255,255,0.3); width: {}%; height: 100%; border-radius: 10px;"></div>'
            '<span style="position: absolute; top: 0; left: 50%; transform: translateX(-50%); '
            'color: white; font-weight: bold; font-size: 11px; line-height: 20px;">{:.1f}%</span>'
            '</div>',
            color,
            obj.progress_percentage,
            obj.progress_percentage
        )
    progress_badge.short_description = 'Progress'
    
    def is_idle_badge(self, obj):
        """Display idle status"""
        if obj.is_idle:
            return format_html(
                '<span style="background-color: #ef4444; color: white; padding: 3px 8px; '
                'border-radius: 12px; font-size: 10px; font-weight: bold;">IDLE</span>'
            )
        return format_html(
            '<span style="background-color: #10b981; color: white; padding: 3px 8px; '
            'border-radius: 12px; font-size: 10px; font-weight: bold;">ACTIVE</span>'
        )
    is_idle_badge.short_description = 'Status'
    
    def recalculate_progress(self, request, queryset):
        """Recalculate progress for selected records"""
        count = 0
        for progress in queryset:
            progress.calculate_progress()
            progress.save()
            count += 1
        self.message_user(request, f'Recalculated progress for {count} record(s).')
    recalculate_progress.short_description = 'Recalculate progress'
    
    def send_reminders(self, request, queryset):
        """Send reminders for idle progress"""
        from .models import Notification
        count = 0
        
        for progress in queryset:
            if progress.needs_reminder():
                Notification.objects.create(
                    recipient=progress.user,
                    sender=None,
                    notification_type='system',
                    title='Keep Learning! 📚',
                    message=f"Continue your {progress.skill.name} journey! It's been {progress.days_since_last_session} days since your last session.",
                    link='/my-progress/'
                )
                progress.mark_reminder_sent()
                count += 1
        
        self.message_user(request, f'Sent reminders for {count} record(s).')
    send_reminders.short_description = 'Send reminders to idle users'


@admin.register(ProgressMilestone)
class ProgressMilestoneAdmin(admin.ModelAdmin):
    """Admin interface for Progress Milestones"""
    
    list_display = ['progress', 'milestone_type', 'achieved_at', 'notified']
    list_filter = ['milestone_type', 'notified', 'achieved_at']
    search_fields = ['progress__user__username', 'progress__skill__name']
    readonly_fields = ['achieved_at']
    date_hierarchy = 'achieved_at'
    ordering = ['-achieved_at']


@admin.register(ProgressNote)
class ProgressNoteAdmin(admin.ModelAdmin):
    """Admin interface for Progress Notes"""
    
    list_display = ['progress', 'note_preview', 'created_at']
    list_filter = ['created_at']
    search_fields = ['progress__user__username', 'progress__skill__name', 'note']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    def note_preview(self, obj):
        """Show preview of note"""
        return obj.note[:50] + '...' if len(obj.note) > 50 else obj.note
    note_preview.short_description = 'Note'

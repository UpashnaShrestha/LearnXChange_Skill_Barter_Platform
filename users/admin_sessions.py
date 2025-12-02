"""
Admin interface for Learning Session Scheduler
"""
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils import timezone
from .models_sessions import LearningSession, SessionReminder


@admin.register(LearningSession)
class LearningSessionAdmin(admin.ModelAdmin):
    """Admin interface for Learning Sessions"""
    
    list_display = [
        'topic', 'creator', 'participant', 'date', 'start_time', 
        'end_time', 'status_badge', 'created_at'
    ]
    list_filter = ['status', 'date', 'created_at']
    search_fields = ['topic', 'creator__username', 'participant__username', 'description']
    readonly_fields = ['created_at', 'updated_at', 'completed_at', 'cancelled_at', 'reminder_sent_at']
    date_hierarchy = 'date'
    ordering = ['-date', '-start_time']
    
    fieldsets = (
        ('Participants', {
            'fields': ('creator', 'participant')
        }),
        ('Session Details', {
            'fields': ('topic', 'description', 'date', 'start_time', 'end_time')
        }),
        ('Status', {
            'fields': ('status', 'cancellation_reason')
        }),
        ('Reminders', {
            'fields': ('reminder_sent', 'reminder_sent_at'),
            'classes': ('collapse',)
        }),
        ('Google Calendar', {
            'fields': ('google_calendar_event_id',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'completed_at', 'cancelled_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_as_completed', 'mark_as_cancelled', 'send_reminders']
    
    def status_badge(self, obj):
        """Display status with color badge"""
        colors = {
            'upcoming': '#10b981',
            'completed': '#3b82f6',
            'cancelled': '#ef4444',
        }
        color = colors.get(obj.status, '#6b7280')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 12px; font-size: 11px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def mark_as_completed(self, request, queryset):
        """Mark selected sessions as completed"""
        updated = 0
        for session in queryset.filter(status='upcoming'):
            session.mark_completed()
            updated += 1
        self.message_user(request, f'{updated} session(s) marked as completed.')
    mark_as_completed.short_description = 'Mark as completed'
    
    def mark_as_cancelled(self, request, queryset):
        """Mark selected sessions as cancelled"""
        updated = 0
        for session in queryset.filter(status='upcoming'):
            session.mark_cancelled('Cancelled by admin')
            updated += 1
        self.message_user(request, f'{updated} session(s) cancelled.')
    mark_as_cancelled.short_description = 'Cancel sessions'
    
    def send_reminders(self, request, queryset):
        """Send reminders for selected sessions"""
        from .models import Notification
        sent = 0
        
        for session in queryset.filter(status='upcoming', reminder_sent=False):
            if session.is_upcoming:
                # Send to both users
                for user in [session.creator, session.participant]:
                    Notification.objects.create(
                        user=user,
                        notification_type='session_reminder',
                        message=f'Reminder: Session "{session.topic}" on {session.date}',
                        link=f'/sessions/{session.pk}/'
                    )
                
                session.reminder_sent = True
                session.reminder_sent_at = timezone.now()
                session.save()
                sent += 1
        
        self.message_user(request, f'Reminders sent for {sent} session(s).')
    send_reminders.short_description = 'Send reminders'


@admin.register(SessionReminder)
class SessionReminderAdmin(admin.ModelAdmin):
    """Admin interface for Session Reminders"""
    
    list_display = ['session', 'user', 'reminder_type', 'sent_at']
    list_filter = ['reminder_type', 'sent_at']
    search_fields = ['session__topic', 'user__username']
    readonly_fields = ['sent_at']
    date_hierarchy = 'sent_at'
    ordering = ['-sent_at']

"""
Views for Learning Session Scheduler
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Q
from django.core.paginator import Paginator
from datetime import datetime, timedelta
import json

from .models_sessions import LearningSession, SessionReminder
from .forms_sessions import LearningSessionForm
from .models import Notification


@login_required
def session_calendar(request):
    """Calendar view showing all user's sessions"""
    # Get all sessions involving the user
    sessions = LearningSession.objects.filter(
        Q(creator=request.user) | Q(participant=request.user)
    ).select_related('creator', 'participant')
    
    # Get upcoming sessions
    upcoming_sessions = sessions.filter(
        status='upcoming',
        date__gte=timezone.now().date()
    ).order_by('date', 'start_time')[:5]
    
    # Statistics
    total_sessions = sessions.count()
    upcoming_count = sessions.filter(status='upcoming').count()
    completed_count = sessions.filter(status='completed').count()
    
    context = {
        'upcoming_sessions': upcoming_sessions,
        'total_sessions': total_sessions,
        'upcoming_count': upcoming_count,
        'completed_count': completed_count,
    }
    
    return render(request, 'sessions/calendar.html', context)


@login_required
def session_list(request):
    """List view of all sessions"""
    # Filter by status
    status_filter = request.GET.get('status', 'all')
    
    sessions = LearningSession.objects.filter(
        Q(creator=request.user) | Q(participant=request.user)
    ).select_related('creator', 'participant')
    
    if status_filter != 'all':
        sessions = sessions.filter(status=status_filter)
    
    # Pagination
    paginator = Paginator(sessions, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'status_filter': status_filter,
    }
    
    return render(request, 'sessions/session_list.html', context)


@login_required
def session_create(request):
    """Create a new learning session"""
    if request.method == 'POST':
        form = LearningSessionForm(request.POST, user=request.user)
        if form.is_valid():
            session = form.save(commit=False)
            session.creator = request.user
            session.save()
            
            # Create notification for participant
            Notification.objects.create(
                recipient=session.participant,
                sender=request.user,
                notification_type='system',
                title='New Learning Session',
                message=f'{request.user.username} scheduled a learning session: {session.topic}',
                link=f'/sessions/{session.pk}/'
            )
            
            messages.success(request, f'Session "{session.topic}" scheduled successfully!')
            return redirect('session_calendar')
    else:
        form = LearningSessionForm(user=request.user)
    
    return render(request, 'sessions/session_form.html', {'form': form, 'action': 'Create'})


@login_required
def session_create_ajax(request):
    """AJAX endpoint for creating session from chat"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            participant_id = data.get('participant_id')
            topic = data.get('topic')
            date_str = data.get('date')
            start_time_str = data.get('start_time')
            end_time_str = data.get('end_time')
            
            # Validate participant
            from django.contrib.auth.models import User
            participant = User.objects.get(id=participant_id)
            
            # Create session
            session = LearningSession.objects.create(
                creator=request.user,
                participant=participant,
                topic=topic,
                date=datetime.strptime(date_str, '%Y-%m-%d').date(),
                start_time=datetime.strptime(start_time_str, '%H:%M').time(),
                end_time=datetime.strptime(end_time_str, '%H:%M').time(),
            )
            
            # Create notification
            Notification.objects.create(
                recipient=participant,
                sender=request.user,
                notification_type='system',
                title='New Learning Session',
                message=f'{request.user.username} scheduled a learning session: {topic}',
                link=f'/sessions/{session.pk}/'
            )
            
            return JsonResponse({
                'success': True,
                'message': f'Session "{topic}" scheduled for {date_str}',
                'session_id': session.pk,
                'session_url': f'/sessions/{session.pk}/'
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=400)
    
    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


@login_required
def session_detail(request, pk):
    """View session details"""
    session = get_object_or_404(LearningSession, pk=pk)
    
    # Check if user is involved in this session
    if not session.involves_user(request.user):
        messages.error(request, 'You do not have permission to view this session.')
        return redirect('session_calendar')
    
    context = {
        'session': session,
        'other_user': session.get_other_user(request.user),
        'now': timezone.now(),
    }
    
    return render(request, 'sessions/session_detail.html', context)


@login_required
def session_update(request, pk):
    """Update/edit a session"""
    session = get_object_or_404(LearningSession, pk=pk)
    
    # Only creator can edit
    if session.creator != request.user:
        messages.error(request, 'Only the session creator can edit it.')
        return redirect('session_detail', pk=pk)
    
    # Cannot edit completed or cancelled sessions
    if session.status != 'upcoming':
        messages.error(request, 'Cannot edit completed or cancelled sessions.')
        return redirect('session_detail', pk=pk)
    
    if request.method == 'POST':
        form = LearningSessionForm(request.POST, instance=session, user=request.user)
        if form.is_valid():
            form.save()
            
            # Notify participant of changes
            Notification.objects.create(
                recipient=session.participant,
                sender=request.user,
                notification_type='system',
                title='Session Updated',
                message=f'{request.user.username} updated the session: {session.topic}',
                link=f'/sessions/{session.pk}/'
            )
            
            messages.success(request, 'Session updated successfully!')
            return redirect('session_detail', pk=pk)
    else:
        form = LearningSessionForm(instance=session, user=request.user)
    
    return render(request, 'sessions/session_form.html', {
        'form': form,
        'action': 'Update',
        'session': session
    })


@login_required
def session_complete(request, pk):
    """Mark session as completed"""
    session = get_object_or_404(LearningSession, pk=pk)
    
    # Check if user is involved
    if not session.involves_user(request.user):
        messages.error(request, 'You do not have permission to modify this session.')
        return redirect('session_calendar')
    
    if session.status == 'upcoming':
        session.mark_completed()
        
        # Notify the other user
        other_user = session.get_other_user(request.user)
        Notification.objects.create(
            recipient=other_user,
            sender=request.user,
            notification_type='system',
            title='Session Completed',
            message=f'{request.user.username} marked the session "{session.topic}" as completed',
            link=f'/sessions/{session.pk}/'
        )
        
        messages.success(request, 'Session marked as completed!')
    else:
        messages.error(request, 'This session cannot be marked as completed.')
    
    return redirect('session_detail', pk=pk)


@login_required
def session_cancel(request, pk):
    """Cancel a session"""
    session = get_object_or_404(LearningSession, pk=pk)
    
    # Check if user is involved
    if not session.involves_user(request.user):
        messages.error(request, 'You do not have permission to cancel this session.')
        return redirect('session_calendar')
    
    if request.method == 'POST':
        reason = request.POST.get('cancellation_reason', '')
        
        if session.status == 'upcoming':
            session.mark_cancelled(reason)
            
            # Notify the other user
            other_user = session.get_other_user(request.user)
            Notification.objects.create(
                recipient=other_user,
                sender=request.user,
                notification_type='system',
                title='Session Cancelled',
                message=f'{request.user.username} cancelled the session: {session.topic}',
                link=f'/sessions/{session.pk}/'
            )
            
            messages.success(request, 'Session cancelled.')
            return redirect('session_calendar')
        else:
            messages.error(request, 'This session cannot be cancelled.')
            return redirect('session_detail', pk=pk)
    
    return render(request, 'sessions/session_cancel.html', {'session': session})


@login_required
def session_events_json(request):
    """Return sessions as JSON for FullCalendar"""
    sessions = LearningSession.objects.filter(
        Q(creator=request.user) | Q(participant=request.user)
    ).select_related('creator', 'participant')
    
    events = [session.to_calendar_event() for session in sessions]
    
    return JsonResponse(events, safe=False)


@login_required
def upcoming_sessions_widget(request):
    """Widget showing upcoming sessions (for chat sidebar)"""
    upcoming = LearningSession.objects.filter(
        Q(creator=request.user) | Q(participant=request.user),
        status='upcoming',
        date__gte=timezone.now().date()
    ).select_related('creator', 'participant').order_by('date', 'start_time')[:3]
    
    return render(request, 'sessions/widgets/upcoming_sessions.html', {
        'upcoming_sessions': upcoming
    })


@login_required
def session_join_video(request, pk):
    """Join video call for a session"""
    session = get_object_or_404(LearningSession, pk=pk)
    
    # Check if user is involved in this session
    if not session.involves_user(request.user):
        messages.error(request, 'You do not have permission to join this video call.')
        return redirect('session_calendar')
    
    # Check if video call can be joined
    if not session.can_join_video_call:
        messages.error(request, 'This video call is not available. Ensure the session is upcoming and the meeting is set up.')
        return redirect('session_detail', pk=pk)
    
    # Get user display name
    user_display_name = request.user.get_full_name() or request.user.username
    other_user = session.get_other_user(request.user)
    
    context = {
        'session': session,
        'user_display_name': user_display_name,
        'other_user': other_user,
        'meeting_room_name': session.meeting_room_name,
    }
    
    return render(request, 'sessions/video_call.html', context)


@login_required
def session_end_video(request, pk):
    """End video call and optionally mark session as completed"""
    session = get_object_or_404(LearningSession, pk=pk)
    
    # Check if user is involved in this session
    if not session.involves_user(request.user):
        messages.error(request, 'You do not have permission to modify this session.')
        return redirect('session_calendar')
    
    if request.method == 'POST':
        mark_completed = request.POST.get('mark_completed', 'no') == 'yes'
        
        if mark_completed and session.status == 'upcoming':
            session.mark_completed()
            
            # Notify the other user
            other_user = session.get_other_user(request.user)
            Notification.objects.create(
                recipient=other_user,
                sender=request.user,
                notification_type='system',
                title='Session Completed',
                message=f'{request.user.username} marked the session "{session.topic}" as completed',
                link=f'/sessions/{session.pk}/'
            )
            
            messages.success(request, 'Video call ended and session marked as completed!')
        else:
            messages.info(request, 'Video call ended. You can rejoin if needed.')
        
        return redirect('session_detail', pk=pk)
    
    other_user = session.get_other_user(request.user)
    return render(request, 'sessions/end_video_call.html', {'session': session, 'other_user': other_user})


@login_required
def session_video_status(request, pk):
    """AJAX endpoint to check if video call can be joined"""
    session = get_object_or_404(LearningSession, pk=pk)
    
    # Check if user is involved
    if not session.involves_user(request.user):
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    return JsonResponse({
        'can_join': session.can_join_video_call,
        'is_ongoing': session.is_ongoing,
        'status': session.status,
        'meeting_link': session.meeting_link,
        'time_until_start': str(session.time_until_start) if session.time_until_start else None,
    })

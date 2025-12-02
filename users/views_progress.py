"""
Views for Progress Tracker
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Sum, Avg, Count, F
from django.core.paginator import Paginator

from .models import Progress, ProgressMilestone, ProgressNote, Match, UserProfile
from .models import Skill
from .models_sessions import LearningSession
from .forms_sessions import LearningSessionForm


@login_required
def progress_dashboard(request):
    """
    Main dashboard showing all user's learning and teaching progress
    """
    # Get filter type (learning or teaching)
    progress_type = request.GET.get('type', 'all')
    
    # Get user's progress records
    if progress_type == 'all':
        progress_records = Progress.objects.filter(user=request.user)
    else:
        progress_records = Progress.objects.filter(
            user=request.user,
            progress_type=progress_type
        )
    
    progress_records = progress_records.select_related('skill').order_by('-progress_percentage', '-last_updated')
    
    # Calculate statistics
    total_skills = progress_records.count()
    total_sessions = progress_records.aggregate(Sum('completed_sessions'))['completed_sessions__sum'] or 0
    total_hours = progress_records.aggregate(Sum('total_hours'))['total_hours__sum'] or 0
    avg_progress = progress_records.aggregate(Avg('progress_percentage'))['progress_percentage__avg'] or 0
    
    # Get recent milestones
    recent_milestones = ProgressMilestone.objects.filter(
        progress__user=request.user
    ).select_related('progress', 'progress__skill').order_by('-achieved_at')[:5]
    
    # Get idle skills (no activity in 14+ days)
    idle_skills = progress_records.filter(
        last_session_date__isnull=False
    )
    idle_count = sum(1 for p in idle_skills if p.is_idle)
    
    # Categorize progress by status
    low_progress = progress_records.filter(progress_percentage__lt=40)
    medium_progress = progress_records.filter(progress_percentage__gte=40, progress_percentage__lt=70)
    high_progress = progress_records.filter(progress_percentage__gte=70)
    
    context = {
        'progress_records': progress_records,
        'progress_type': progress_type,
        'total_skills': total_skills,
        'total_sessions': total_sessions,
        'total_hours': round(total_hours, 1),
        'avg_progress': round(avg_progress, 1),
        'recent_milestones': recent_milestones,
        'idle_count': idle_count,
        'low_progress_count': low_progress.count(),
        'medium_progress_count': medium_progress.count(),
        'high_progress_count': high_progress.count(),
    }
    
    return render(request, 'progress/dashboard.html', context)


@login_required
def progress_detail(request, pk):
    """
    Detailed view of progress for a specific skill with session scheduling
    """
    progress = get_object_or_404(
        Progress,
        pk=pk,
        user=request.user
    )
    
    # Get all sessions for this skill
    sessions = LearningSession.objects.filter(
        Q(creator=request.user) | Q(participant=request.user),
        topic__icontains=progress.skill.name
    ).order_by('-date')[:10]
    
    # Get milestones for this progress
    milestones = progress.milestones.all().order_by('-achieved_at')
    
    # Get notes for this progress
    notes = progress.notes.all().order_by('-created_at')
    
    # Get available teachers for this skill
    skill_name = progress.skill.name.lower()
    available_teachers = UserProfile.objects.filter(
        skills_to_teach__name__iexact=skill_name
    ).exclude(user=request.user).distinct()
    
    # Get matches for this user that include this skill
    matches = Match.objects.filter(
        (Q(sender=request.user) | Q(receiver=request.user)) &
        Q(status='accepted') &
        (Q(sender__userprofile__skills_to_teach__name__iexact=skill_name) |
         Q(receiver__userprofile__skills_to_teach__name__iexact=skill_name))
    ).select_related('sender', 'receiver')
    
    # Create a set of matched users who can teach this skill
    matched_teachers = set()
    for match in matches:
        other_user = match.receiver if match.sender == request.user else match.sender
        if other_user.userprofile.skills_to_teach.filter(name__iexact=skill_name).exists():
            matched_teachers.add(other_user)
    
    # Handle form submission for session scheduling
    if request.method == 'POST' and 'schedule_session' in request.POST:
        form = LearningSessionForm(request.POST, user=request.user)
        if form.is_valid():
            session = form.save(commit=False)
            session.creator = request.user
            session.topic = progress.skill.name  # Pre-fill with skill name
            session.save()
            
            messages.success(request, 'Session scheduled successfully!')
            return redirect('progress_detail', pk=pk)
    else:
        # Initialize form with skill name pre-filled
        form = LearningSessionForm(
            user=request.user,
            initial={'topic': progress.skill.name}
        )
    
    # Handle note creation
    if request.method == 'POST' and 'add_note' in request.POST:
        note_text = request.POST.get('note')
        if note_text:
            ProgressNote.objects.create(
                progress=progress,
                note=note_text
            )
            messages.success(request, 'Note added successfully!')
            return redirect('progress_detail', pk=pk)
    
    # Handle goal update
    if request.method == 'POST' and 'update_goals' in request.POST:
        target_sessions = request.POST.get('target_sessions')
        target_hours = request.POST.get('target_hours')
        
        if target_sessions:
            progress.target_sessions = int(target_sessions)
        if target_hours:
            progress.target_hours = float(target_hours)
        
        progress.calculate_progress()
        progress.save()
        messages.success(request, 'Goals updated successfully!')
        return redirect('progress_detail', pk=pk)
    
    # Get current date for the date picker
    from datetime import date
    
    context = {
        'progress': progress,
        'sessions': sessions,
        'milestones': milestones,
        'notes': notes,
        'available_teachers': available_teachers,
        'matched_teachers': matched_teachers,
        'session_form': form,
        'today': date.today(),
    }
    
    return render(request, 'progress/detail.html', context)


@login_required
def progress_stats_api(request):
    """
    API endpoint returning JSON data for progress statistics
    Useful for charts and graphs
    """
    progress_type = request.GET.get('type', 'all')
    
    if progress_type == 'all':
        progress_records = Progress.objects.filter(user=request.user)
    else:
        progress_records = Progress.objects.filter(
            user=request.user,
            progress_type=progress_type
        )
    
    # Prepare data for charts
    data = {
        'skills': [],
        'progress_percentages': [],
        'completed_sessions': [],
        'total_hours': [],
        'colors': [],
    }
    
    for progress in progress_records.select_related('skill'):
        data['skills'].append(progress.skill.name)
        data['progress_percentages'].append(progress.progress_percentage)
        data['completed_sessions'].append(progress.completed_sessions)
        data['total_hours'].append(progress.total_hours)
        data['colors'].append(progress.progress_color)
    
    return JsonResponse(data)


@login_required
def delete_progress_note(request, note_id):
    """Delete a progress note"""
    note = get_object_or_404(
        ProgressNote,
        pk=note_id,
        progress__user=request.user
    )
    progress_id = note.progress.pk
    note.delete()
    messages.success(request, 'Note deleted successfully!')
    return redirect('progress_detail', pk=progress_id)


@login_required
def progress_overview(request):
    """
    Quick overview widget for dashboard/homepage
    Shows top 3 skills in progress
    """
    top_progress = Progress.objects.filter(
        user=request.user
    ).select_related('skill').order_by('-progress_percentage')[:3]
    
    return render(request, 'progress/widgets/overview.html', {
        'top_progress': top_progress
    })


@login_required
def create_progress_manually(request):
    """
    Allow users to manually create progress tracking for a skill
    (in case they want to track skills without sessions)
    """
    if request.method == 'POST':
        skill_id = request.POST.get('skill')
        progress_type = request.POST.get('progress_type', 'learning')
        target_sessions = request.POST.get('target_sessions', 10)
        target_hours = request.POST.get('target_hours', 20)
        
        skill = get_object_or_404(Skill, pk=skill_id)
        
        # Check if progress already exists
        progress, created = Progress.objects.get_or_create(
            user=request.user,
            skill=skill,
            progress_type=progress_type,
            defaults={
                'target_sessions': int(target_sessions),
                'target_hours': float(target_hours),
            }
        )
        
        if created:
            messages.success(request, f'Started tracking progress for {skill.name}!')
        else:
            messages.info(request, f'You are already tracking {skill.name}.')
        
        return redirect('progress_dashboard')
    
    # GET request - show form
    skills = Skill.objects.all().order_by('name')
    
    # Exclude skills already being tracked
    tracked_skill_ids = Progress.objects.filter(
        user=request.user
    ).values_list('skill_id', flat=True)
    
    available_skills = skills.exclude(id__in=tracked_skill_ids)
    
    return render(request, 'progress/create.html', {
        'skills': available_skills
    })

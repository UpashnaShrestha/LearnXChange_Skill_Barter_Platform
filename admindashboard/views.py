from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q, Count, Avg
from django.db.models.functions import TruncMonth, TruncDate
from django.utils import timezone
from datetime import timedelta
from users.models import UserProfile, Skill, Match, Conversation, Message, Notification, Follow
import json


# Helper function to check if user is staff
def is_staff_user(user):
    return user.is_staff or user.is_superuser


# Dashboard Overview
@login_required
@user_passes_test(is_staff_user, login_url='/login/')
def dashboard_overview(request):
    """Main dashboard overview page"""
    # Get unread notifications count for admin
    unread_notifications_count = Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).count()
    
    # Get statistics
    total_users = User.objects.count()
    total_skills = Skill.objects.count()
    total_matches = Match.objects.count()
    total_messages = Message.objects.count()
    total_conversations = Conversation.objects.count()
    total_notifications = Notification.objects.count()
    total_follows = Follow.objects.count()
    
    # Get status-based counts
    pending_matches = Match.objects.filter(status='pending').count()
    accepted_matches = Match.objects.filter(status='accepted').count()
    rejected_matches = Match.objects.filter(status='rejected').count()
    
    # Get recent data
    recent_users = User.objects.select_related('userprofile').order_by('-date_joined')[:5]
    recent_matches = Match.objects.select_related('sender', 'receiver').order_by('-created_at')[:5]
    recent_messages = Message.objects.select_related('sender', 'conversation').order_by('-created_at')[:10]
    
    # Get active users (users with messages in last 7 days)
    week_ago = timezone.now() - timedelta(days=7)
    recent_message_senders = Message.objects.filter(created_at__gte=week_ago).values_list('sender', flat=True).distinct()
    active_users = User.objects.filter(
        Q(id__in=recent_message_senders) |
        Q(match_requests_sent__created_at__gte=week_ago)
    ).distinct().count()
    
    # Get users registered this month
    month_start = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    new_users_this_month = User.objects.filter(date_joined__gte=month_start).count()
    
    # Get skill categories
    skill_categories = Skill.objects.values('category').annotate(count=Count('id')).order_by('-count')
    
    # Get match statistics
    match_stats = {
        'total_matches': total_matches,
        'pending_matches': pending_matches,
        'accepted_matches': accepted_matches,
        'rejected_matches': rejected_matches,
    }
    
    context = {
        'total_users': total_users,
        'total_skills': total_skills,
        'total_matches': total_matches,
        'total_messages': total_messages,
        'total_conversations': total_conversations,
        'total_notifications': total_notifications,
        'total_follows': total_follows,
        'pending_matches': pending_matches,
        'accepted_matches': accepted_matches,
        'rejected_matches': rejected_matches,
        'recent_users': recent_users,
        'recent_matches': recent_matches,
        'recent_messages': recent_messages,
        'active_users': active_users,
        'new_users_this_month': new_users_this_month,
        'skill_categories': skill_categories,
        'match_stats': match_stats,
        'unread_notifications_count': unread_notifications_count,
    }
    
    return render(request, 'admindashboard/dashboard.html', context)


# Users Management
@login_required
@user_passes_test(is_staff_user, login_url='/login/')
def users_management(request):
    """Manage all users with search and filter"""
    
    users = User.objects.select_related('userprofile').all().order_by('-date_joined')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter == 'active':
        users = users.filter(is_active=True)
    elif status_filter == 'inactive':
        users = users.filter(is_active=False)
    elif status_filter == 'staff':
        users = users.filter(is_staff=True)
    
    # Add profile completeness
    users_data = []
    for user in users:
        try:
            profile = user.userprofile
            completeness = 0
            if profile.bio:
                completeness += 25
            if profile.location:
                completeness += 25
            if profile.skills_to_learn.exists():
                completeness += 25
            if profile.skills_to_teach.exists():
                completeness += 25
            
            users_data.append({
                'user': user,
                'profile': profile,
                'completeness': completeness,
                'matches_count': Match.objects.filter(Q(sender=user) | Q(receiver=user)).count(),
                'messages_count': Message.objects.filter(sender=user).count(),
            })
        except UserProfile.DoesNotExist:
            users_data.append({
                'user': user,
                'profile': None,
                'completeness': 0,
                'matches_count': 0,
                'messages_count': 0,
            })
    
    context = {
        'users_data': users_data,
        'search_query': search_query,
        'status_filter': status_filter,
    }
    
    return render(request, 'admindashboard/users.html', context)


# Skills Management
@login_required
@user_passes_test(is_staff_user, login_url='/login/')
def skills_management(request):
    """Manage all skills with category filters"""
    
    skills = Skill.objects.all().order_by('category', 'name')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        skills = skills.filter(
            Q(name__icontains=search_query) |
            Q(category__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Filter by category
    category_filter = request.GET.get('category', '')
    if category_filter:
        skills = skills.filter(category=category_filter)
    
    # Get categories for filter
    categories = Skill.objects.values_list('category', flat=True).distinct().order_by('category')
    
    # Add learner and teacher counts
    skills_data = []
    for skill in skills:
        skills_data.append({
            'skill': skill,
            'learners_count': skill.learners.count(),
            'teachers_count': skill.teachers.count(),
        })
    
    context = {
        'skills_data': skills_data,
        'categories': categories,
        'search_query': search_query,
        'category_filter': category_filter,
    }
    
    return render(request, 'admindashboard/skills.html', context)


# Matches Management
@login_required
@user_passes_test(is_staff_user, login_url='/login/')
def matches_management(request):
    """Manage all match requests"""
    
    matches = Match.objects.select_related('sender', 'receiver').all().order_by('-created_at')
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        matches = matches.filter(status=status_filter)
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        matches = matches.filter(
            Q(sender__username__icontains=search_query) |
            Q(receiver__username__icontains=search_query)
        )
    
    context = {
        'matches': matches,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    
    return render(request, 'admindashboard/matches.html', context)


# Messages Monitoring
@login_required
@user_passes_test(is_staff_user, login_url='/login/')
def messages_monitoring(request):
    """Monitor all conversations and messages"""
    
    conversations = Conversation.objects.select_related(
        'participant1', 'participant2'
    ).prefetch_related('messages').all().order_by('-updated_at')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        conversations = conversations.filter(
            Q(participant1__username__icontains=search_query) |
            Q(participant2__username__icontains=search_query)
        )
    
    # Add message counts
    conversations_data = []
    for conv in conversations:
        conversations_data.append({
            'conversation': conv,
            'message_count': conv.messages.count(),
            'last_message': conv.messages.last(),
            'unread_count': conv.messages.filter(is_read=False).count(),
        })
    
    context = {
        'conversations_data': conversations_data,
        'search_query': search_query,
    }
    
    return render(request, 'admindashboard/messages.html', context)


# Notifications Management
@login_required
@user_passes_test(is_staff_user, login_url='/login/')
def notifications_management(request):
    """Manage all notifications and skill requests"""
    from users.models import SkillRequest
    
    notifications = Notification.objects.select_related('recipient', 'sender').all().order_by('-created_at')
    
    # Get pending skill requests
    pending_skill_requests = SkillRequest.objects.select_related('requested_by').filter(
        status='pending'
    ).order_by('-created_at')
    
    # Filter by type
    type_filter = request.GET.get('type', '')
    if type_filter:
        notifications = notifications.filter(notification_type=type_filter)
    
    # Filter by read status
    read_filter = request.GET.get('read', '')
    if read_filter == 'unread':
        notifications = notifications.filter(is_read=False)
    elif read_filter == 'read':
        notifications = notifications.filter(is_read=True)
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        notifications = notifications.filter(
            Q(recipient__username__icontains=search_query) |
            Q(title__icontains=search_query) |
            Q(message__icontains=search_query)
        )
    
    context = {
        'notifications': notifications,
        'pending_skill_requests': pending_skill_requests,
        'type_filter': type_filter,
        'read_filter': read_filter,
        'search_query': search_query,
    }
    
    return render(request, 'admindashboard/notifications.html', context)


# Analytics
@login_required
@user_passes_test(is_staff_user, login_url='/login/')
def analytics(request):
    """Analytics and charts"""
    
    # Most popular skills (by learners + teachers)
    skills = Skill.objects.annotate(
        learner_count=Count('learners'),
        teacher_count=Count('teachers')
    ).order_by('-learner_count', '-teacher_count')[:10]
    
    popular_skills_data = {
        'labels': [skill.name for skill in skills],
        'learners': [skill.learner_count for skill in skills],
        'teachers': [skill.teacher_count for skill in skills],
    }
    
    # User growth over time (last 12 months)
    twelve_months_ago = timezone.now() - timedelta(days=365)
    user_growth = User.objects.filter(
        date_joined__gte=twelve_months_ago
    ).annotate(
        month=TruncMonth('date_joined')
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month')
    
    growth_data = {
        'labels': [item['month'].strftime('%b %Y') for item in user_growth],
        'counts': [item['count'] for item in user_growth],
    }
    
    # Match status distribution
    match_stats = {
        'pending': Match.objects.filter(status='pending').count(),
        'accepted': Match.objects.filter(status='accepted').count(),
        'rejected': Match.objects.filter(status='rejected').count(),
    }
    
    # Messages per day (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    messages_per_day = Message.objects.filter(
        created_at__gte=thirty_days_ago
    ).annotate(
        day=TruncDate('created_at')
    ).values('day').annotate(
        count=Count('id')
    ).order_by('day')
    
    messages_data = {
        'labels': [item['day'].strftime('%b %d') for item in messages_per_day],
        'counts': [item['count'] for item in messages_per_day],
    }
    
    # Active users by matches
    from django.db.models import F, Value
    from django.db.models.functions import Coalesce
    
    active_users_data_list = []
    top_users = User.objects.annotate(
        sent_count=Count('match_requests_sent'),
        received_count=Count('match_requests_received')
    ).order_by('-sent_count')[:10]
    
    for user in top_users:
        match_count = user.sent_count + user.received_count
        message_count = Message.objects.filter(sender=user).count()
        if match_count > 0:
            active_users_data_list.append({
                'username': user.username,
                'match_count': match_count,
                'message_count': message_count
            })
    
    active_users_data = {
        'labels': [u['username'] for u in active_users_data_list],
        'matches': [u['match_count'] for u in active_users_data_list],
        'messages': [u['message_count'] for u in active_users_data_list],
    }
    
    # Skill categories distribution
    category_stats = Skill.objects.values('category').annotate(
        count=Count('id')
    ).order_by('-count')
    
    category_data = {
        'labels': [item['category'] for item in category_stats],
        'counts': [item['count'] for item in category_stats],
    }
    
    context = {
        'popular_skills_data': json.dumps(popular_skills_data),
        'growth_data': json.dumps(growth_data),
        'match_stats': json.dumps(match_stats),
        'messages_data': json.dumps(messages_data),
        'active_users_data': json.dumps(active_users_data),
        'category_data': json.dumps(category_data),
    }
    
    return render(request, 'admindashboard/analytics.html', context)


# Settings
@login_required
@user_passes_test(is_staff_user, login_url='/login/')
def settings(request):
    """Admin settings page"""
    
    if request.method == 'POST':
        # Handle profile update
        user = request.user
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        user.save()
        
        return JsonResponse({'status': 'success', 'message': 'Profile updated successfully'})
    
    context = {
        'admin_user': request.user,
    }
    
    return render(request, 'admindashboard/settings.html', context)


# AJAX Actions
@login_required
@user_passes_test(is_staff_user, login_url='/login/')
@require_POST
def toggle_user_status(request):
    """Toggle user active status"""
    user_id = request.POST.get('user_id')
    
    try:
        user = User.objects.get(id=user_id)
        user.is_active = not user.is_active
        user.save()
        
        return JsonResponse({
            'status': 'success',
            'message': f'User {user.username} is now {"active" if user.is_active else "inactive"}',
            'is_active': user.is_active
        })
    except User.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'User not found'}, status=404)


@login_required
@user_passes_test(is_staff_user, login_url='/login/')
@require_POST
def delete_user(request):
    """Delete a user"""
    user_id = request.POST.get('user_id')
    
    try:
        user = User.objects.get(id=user_id)
        username = user.username
        user.delete()
        
        return JsonResponse({
            'status': 'success',
            'message': f'User {username} deleted successfully'
        })
    except User.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'User not found'}, status=404)


@login_required
@user_passes_test(is_staff_user, login_url='/login/')
@require_POST
def add_skill(request):
    """Add a new skill"""
    skill_name = request.POST.get('skill_name')
    skill_category = request.POST.get('skill_category')
    skill_description = request.POST.get('skill_description', '')
    
    if not skill_name or not skill_category:
        return JsonResponse({'status': 'error', 'message': 'Skill name and category are required'}, status=400)
    
    # Check if skill already exists
    if Skill.objects.filter(name__iexact=skill_name).exists():
        return JsonResponse({'status': 'error', 'message': f'Skill "{skill_name}" already exists'}, status=400)
    
    try:
        skill = Skill.objects.create(
            name=skill_name,
            category=skill_category,
            description=skill_description
        )
        
        return JsonResponse({
            'status': 'success',
            'message': f'Skill "{skill_name}" created successfully',
            'skill_id': skill.id
        })
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


@login_required
@user_passes_test(is_staff_user, login_url='/login/')
@require_POST
def delete_skill(request):
    """Delete a skill"""
    skill_id = request.POST.get('skill_id')
    
    try:
        skill = Skill.objects.get(id=skill_id)
        skill_name = skill.name
        skill.delete()
        
        return JsonResponse({
            'status': 'success',
            'message': f'Skill {skill_name} deleted successfully'
        })
    except Skill.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Skill not found'}, status=404)


@login_required
@user_passes_test(is_staff_user, login_url='/login/')
@require_POST
def update_match_status(request):
    """Update match status"""
    match_id = request.POST.get('match_id')
    new_status = request.POST.get('status')
    
    try:
        match = Match.objects.get(id=match_id)
        match.status = new_status
        match.save()
        
        return JsonResponse({
            'status': 'success',
            'message': f'Match status updated to {new_status}'
        })
    except Match.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Match not found'}, status=404)


@login_required
@user_passes_test(is_staff_user, login_url='/login/')
@require_POST
def delete_match(request):
    """Delete a match"""
    match_id = request.POST.get('match_id')
    
    try:
        match = Match.objects.get(id=match_id)
        match.delete()
        
        return JsonResponse({
            'status': 'success',
            'message': 'Match deleted successfully'
        })
    except Match.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Match not found'}, status=404)


@login_required
@user_passes_test(is_staff_user, login_url='/login/')
@require_POST
def delete_conversation(request):
    """Delete a conversation"""
    conversation_id = request.POST.get('conversation_id')
    
    try:
        conversation = Conversation.objects.get(id=conversation_id)
        conversation.delete()
        
        return JsonResponse({
            'status': 'success',
            'message': 'Conversation deleted successfully'
        })
    except Conversation.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Conversation not found'}, status=404)


@login_required
@user_passes_test(is_staff_user, login_url='/login/')
@require_POST
def broadcast_notification(request):
    """Send system notification to all users"""
    title = request.POST.get('title')
    message = request.POST.get('message')
    notification_type = request.POST.get('notification_type', 'system')
    
    if not title or not message:
        return JsonResponse({'status': 'error', 'message': 'Title and message are required'}, status=400)
    
    try:
        # Get all active users
        users = User.objects.filter(is_active=True)
        
        # Create notification for each user
        notifications_created = 0
        for user in users:
            Notification.objects.create(
                recipient=user,
                sender=request.user,
                title=title,
                message=message,
                notification_type=notification_type
            )
            notifications_created += 1
        
        return JsonResponse({
            'status': 'success',
            'message': f'System notification sent to {notifications_created} users successfully'
        })
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


@login_required
@user_passes_test(is_staff_user, login_url='/login/')
@require_POST
def delete_notification(request):
    """Delete a notification"""
    notification_id = request.POST.get('notification_id')
    
    try:
        notification = Notification.objects.get(id=notification_id)
        notification.delete()
        
        return JsonResponse({
            'status': 'success',
            'message': 'Notification deleted successfully'
        })
    except Notification.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Notification not found'}, status=404)


@login_required
@user_passes_test(is_staff_user, login_url='/login/')
@require_POST
def approve_skill_request(request):
    """Approve a skill request and create the skill"""
    from users.models import SkillRequest
    
    request_id = request.POST.get('request_id')
    
    try:
        skill_request = SkillRequest.objects.get(id=request_id, status='pending')
        
        # Approve the request (this also creates the skill)
        skill = skill_request.approve(request.user)
        
        # Send notification to user
        Notification.objects.create(
            recipient=skill_request.requested_by,
            sender=request.user,
            notification_type='system',
            title='Skill Request Approved! 🎉',
            message=f'Your skill request "{skill.name}" has been approved and is now available for selection!',
            link='/profile/'
        )
        
        return JsonResponse({
            'status': 'success',
            'message': f'Skill "{skill.name}" approved and created successfully!',
            'skill_name': skill.name
        })
    except SkillRequest.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Skill request not found or already processed'}, status=404)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


@login_required
@user_passes_test(is_staff_user, login_url='/login/')
@require_POST
def reject_skill_request(request):
    """Reject a skill request"""
    from users.models import SkillRequest
    
    request_id = request.POST.get('request_id')
    admin_notes = request.POST.get('admin_notes', '')
    
    try:
        skill_request = SkillRequest.objects.get(id=request_id, status='pending')
        
        # Add admin notes if provided
        if admin_notes:
            skill_request.admin_notes = admin_notes
        
        # Reject the request
        skill_request.reject(request.user)
        
        # Send notification to user
        rejection_message = f'Your skill request "{skill_request.skill_name}" was not approved.'
        if admin_notes:
            rejection_message += f' Reason: {admin_notes}'
        
        Notification.objects.create(
            recipient=skill_request.requested_by,
            sender=request.user,
            notification_type='system',
            title='Skill Request Update',
            message=rejection_message,
            link='/my-skill-requests/'
        )
        
        return JsonResponse({
            'status': 'success',
            'message': f'Skill request "{skill_request.skill_name}" rejected successfully'
        })
    except SkillRequest.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Skill request not found'}, status=404)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

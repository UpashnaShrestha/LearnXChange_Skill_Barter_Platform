from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q
from .models import UserProfile, Skill, Follow
from .forms import UserProfileForm
import json


def home(request):
    """Home page view"""
    return render(request, 'users/home.html')


def register(request):
    """User registration view"""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}!')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required
def profile(request):
    """User profile view and edit"""
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=profile)
    
    context = {
        'form': form,
        'profile': profile,
        'skills': Skill.objects.all()
    }
    return render(request, 'users/profile.html', context)


@login_required
def explore(request):
    """Explore page showing users with matching opposite skills"""
    try:
        current_profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        current_profile = UserProfile.objects.create(user=request.user)
    
    # Get current user's skills
    user_learning_skills = current_profile.skills_to_learn.all()
    user_teaching_skills = current_profile.skills_to_teach.all()
    
    # Find users with opposite skill preferences
    matching_users = []
    
    if user_learning_skills.exists() or user_teaching_skills.exists():
        # Find users who teach what current user wants to learn
        # OR want to learn what current user teaches
        potential_matches = UserProfile.objects.filter(
            Q(skills_to_teach__in=user_learning_skills) |
            Q(skills_to_learn__in=user_teaching_skills)
        ).exclude(user=request.user).distinct()
        
        # Get following status for each user
        following_ids = Follow.objects.filter(
            follower=request.user
        ).values_list('followed_id', flat=True)
        
        for profile in potential_matches:
            # Calculate match details
            can_teach_to_user = profile.skills_to_teach.filter(
                id__in=user_learning_skills.values_list('id', flat=True)
            )
            wants_to_learn_from_user = profile.skills_to_learn.filter(
                id__in=user_teaching_skills.values_list('id', flat=True)
            )
            
            if can_teach_to_user.exists() or wants_to_learn_from_user.exists():
                matching_users.append({
                    'profile': profile,
                    'can_teach': list(can_teach_to_user),
                    'wants_to_learn': list(wants_to_learn_from_user),
                    'is_following': profile.user.id in following_ids
                })
    
    # Get all skills for filtering
    all_skills = Skill.objects.all().order_by('category', 'name')
    
    # Filter by category if requested
    category_filter = request.GET.get('category')
    if category_filter:
        matching_users = [
            user for user in matching_users 
            if any(skill.category == category_filter for skill in user['can_teach']) or
               any(skill.category == category_filter for skill in user['wants_to_learn'])
        ]
    
    # Get unique categories for filter dropdown
    categories = Skill.objects.values_list('category', flat=True).distinct().order_by('category')
    
    context = {
        'matching_users': matching_users,
        'user_learning_skills': user_learning_skills,
        'user_teaching_skills': user_teaching_skills,
        'all_skills': all_skills,
        'categories': categories,
        'selected_category': category_filter
    }
    
    return render(request, 'users/explore.html', context)


@login_required
@require_POST
def follow_user(request):
    """AJAX view to follow/unfollow a user"""
    user_id = request.POST.get('user_id')
    
    if not user_id:
        return JsonResponse({'error': 'User ID required'}, status=400)
    
    try:
        user_to_follow = get_object_or_404(UserProfile, user_id=user_id).user
        
        if user_to_follow == request.user:
            return JsonResponse({'error': 'Cannot follow yourself'}, status=400)
        
        follow_obj, created = Follow.objects.get_or_create(
            follower=request.user,
            followed=user_to_follow
        )
        
        if not created:
            # Already following, so unfollow
            follow_obj.delete()
            return JsonResponse({
                'status': 'unfollowed',
                'message': f'Unfollowed {user_to_follow.username}'
            })
        else:
            return JsonResponse({
                'status': 'followed',
                'message': f'Now following {user_to_follow.username}'
            })
            
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def user_detail(request, user_id):
    """View to show detailed user profile"""
    profile = get_object_or_404(UserProfile, user_id=user_id)
    
    # Check if current user is following this user
    is_following = Follow.objects.filter(
        follower=request.user,
        followed=profile.user
    ).exists()
    
    context = {
        'profile': profile,
        'is_following': is_following
    }
    
    return render(request, 'users/user_detail.html', context)


# Skills Views
@login_required
def skill_listings(request):
    """View all skills with search and filter capabilities"""
    skills = Skill.objects.all().order_by('category', 'name')
    categories = Skill.objects.values_list('category', flat=True).distinct().order_by('category')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        skills = skills.filter(
            Q(name__icontains=search_query) | 
            Q(category__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    context = {
        'skills': skills,
        'categories': categories,
        'search_query': search_query
    }
    return render(request, 'users/skill_listings.html', context)


@login_required
def skills_by_category(request, category):
    """View skills filtered by category"""
    skills = Skill.objects.filter(category=category).order_by('name')
    categories = Skill.objects.values_list('category', flat=True).distinct().order_by('category')
    
    context = {
        'skills': skills,
        'categories': categories,
        'selected_category': category
    }
    return render(request, 'users/skills_by_category.html', context)


# Users Views
@login_required
def all_users(request):
    """View all users with search and filter capabilities"""
    users = UserProfile.objects.select_related('user').all().order_by('-created_at')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        users = users.filter(
            Q(user__username__icontains=search_query) |
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(bio__icontains=search_query) |
            Q(location__icontains=search_query)
        )
    
    # Get following status
    following_ids = Follow.objects.filter(
        follower=request.user
    ).values_list('followed_id', flat=True)
    
    for user in users:
        user.is_following = user.user.id in following_ids
    
    context = {
        'users': users,
        'search_query': search_query
    }
    return render(request, 'users/all_users.html', context)


@login_required
def users_by_category(request, category):
    """View users filtered by skill category"""
    users = UserProfile.objects.filter(
        Q(skills_to_learn__category=category) |
        Q(skills_to_teach__category=category)
    ).select_related('user').distinct().order_by('-created_at')
    
    # Get following status
    following_ids = Follow.objects.filter(
        follower=request.user
    ).values_list('followed_id', flat=True)
    
    for user in users:
        user.is_following = user.user.id in following_ids
    
    context = {
        'users': users,
        'selected_category': category
    }
    return render(request, 'users/users_by_category.html', context)


# Messages Views
@login_required
def messages_view(request):
    """View user messages"""
    # Placeholder for messaging system
    context = {
        'messages': [],  # Will be replaced with actual message model
        'conversations': []  # Will be replaced with conversation model
    }
    return render(request, 'users/messages.html', context)


@login_required
@require_POST
def send_message(request):
    """Send a message to another user"""
    # Placeholder for message sending functionality
    recipient_id = request.POST.get('recipient_id')
    subject = request.POST.get('subject', '')
    content = request.POST.get('content', '')
    
    if not content.strip():
        return JsonResponse({'error': 'Message content is required'}, status=400)
    
    # Here you would create a Message model and save the message
    # For now, just return success
    return JsonResponse({
        'status': 'sent',
        'message': 'Message sent successfully!'
    })


# Notifications Views
@login_required
def all_notifications(request):
    """View all user notifications"""
    # Placeholder for notification system
    context = {
        'notifications': []  # Will be replaced with actual notification model
    }
    return render(request, 'users/notifications.html', context)


@login_required
@require_POST
def mark_notifications_read(request):
    """Mark notifications as read"""
    # Placeholder for marking notifications as read
    return JsonResponse({
        'status': 'success',
        'message': 'Notifications marked as read'
    })


# User Profile Related Views
@login_required
def my_skills(request):
    """View and manage user's skills"""
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    learning_skills = profile.skills_to_learn.all().order_by('category', 'name')
    teaching_skills = profile.skills_to_teach.all().order_by('category', 'name')
    
    context = {
        'profile': profile,
        'learning_skills': learning_skills,
        'teaching_skills': teaching_skills,
        'all_skills': Skill.objects.all().order_by('category', 'name')
    }
    return render(request, 'users/my_skills.html', context)


@login_required
def my_matches(request):
    """View user's skill matches"""
    try:
        current_profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        current_profile = UserProfile.objects.create(user=request.user)
    
    # Get matching users (reuse logic from explore view)
    user_learning_skills = current_profile.skills_to_learn.all()
    user_teaching_skills = current_profile.skills_to_teach.all()
    
    matching_users = []
    if user_learning_skills.exists() or user_teaching_skills.exists():
        potential_matches = UserProfile.objects.filter(
            Q(skills_to_teach__in=user_learning_skills) |
            Q(skills_to_learn__in=user_teaching_skills)
        ).exclude(user=request.user).distinct()
        
        following_ids = Follow.objects.filter(
            follower=request.user
        ).values_list('followed_id', flat=True)
        
        for profile in potential_matches:
            can_teach_to_user = profile.skills_to_teach.filter(
                id__in=user_learning_skills.values_list('id', flat=True)
            )
            wants_to_learn_from_user = profile.skills_to_learn.filter(
                id__in=user_teaching_skills.values_list('id', flat=True)
            )
            
            if can_teach_to_user.exists() or wants_to_learn_from_user.exists():
                matching_users.append({
                    'profile': profile,
                    'can_teach': list(can_teach_to_user),
                    'wants_to_learn': list(wants_to_learn_from_user),
                    'is_following': profile.user.id in following_ids
                })
    
    context = {
        'matching_users': matching_users,
        'user_learning_skills': user_learning_skills,
        'user_teaching_skills': user_teaching_skills
    }
    return render(request, 'users/my_matches.html', context)


@login_required
def following(request):
    """View users that current user is following"""
    following_relationships = Follow.objects.filter(
        follower=request.user
    ).select_related('followed__userprofile')
    
    context = {
        'following_relationships': following_relationships
    }
    return render(request, 'users/following.html', context)


@login_required
def bookmarks(request):
    """View bookmarked users (placeholder)"""
    # Placeholder for bookmark system
    context = {
        'bookmarked_users': []  # Will be replaced with actual bookmark model
    }
    return render(request, 'users/bookmarks.html', context)


@login_required
def settings(request):
    """User settings page"""
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    context = {
        'profile': profile
    }
    return render(request, 'users/settings.html', context)

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q
from .models import UserProfile, Skill, Follow, Match, Notification, Conversation, Message
from .forms import UserProfileForm
import json


def home(request):
    """Home page view"""
    return render(request, 'users/home.html')


def register(request):
    """User registration view with email validation"""
    from .forms import CustomUserCreationForm
    from .utils import send_verification_email
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            email = form.cleaned_data.get('email')
            
            # Send verification email
            try:
                send_verification_email(user, request)
                # Redirect to verification sent page
                return redirect('verification_sent')
            except Exception as e:
                messages.warning(
                    request, 
                    f'Account created but verification email failed to send. Please contact support or try resending the verification email.'
                )
                return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required
def profile(request):
    """View and edit user profile"""
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            profile_instance = form.save(commit=False)
            
            # Save latitude and longitude from hidden fields
            latitude = request.POST.get('latitude')
            longitude = request.POST.get('longitude')
            
            if latitude and longitude:
                try:
                    profile_instance.latitude = float(latitude)
                    profile_instance.longitude = float(longitude)
                except (ValueError, TypeError):
                    pass
            
            profile_instance.save()
            form.save_m2m()  # Save many-to-many relationships
            
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=profile)
    
    # Group skills by category
    from collections import defaultdict
    skills_by_category = defaultdict(list)
    for skill in Skill.objects.all().order_by('category', 'name'):
        skills_by_category[skill.category].append(skill)
    
    # Get user's resource posts
    from .models_resources import ResourcePost
    user_posts = ResourcePost.objects.filter(author=request.user).order_by('-created_at')[:5]
    total_posts = ResourcePost.objects.filter(author=request.user).count()
    
    # Calculate post statistics
    total_likes = sum(post.like_count for post in ResourcePost.objects.filter(author=request.user))
    total_comments = sum(post.comment_count for post in ResourcePost.objects.filter(author=request.user))
    
    return render(request, 'users/profile.html', {
        'form': form,
        'profile': profile,
        'skills_by_category': dict(skills_by_category),
        'user_posts': user_posts,
        'total_posts': total_posts,
        'total_likes': total_likes,
        'total_comments': total_comments,
    })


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
    seen_user_ids = set()  # Track users we've already added
    
    if user_learning_skills.exists() or user_teaching_skills.exists():
        # Get potential matches - get unique user IDs first, then fetch profiles
        matching_user_ids = set(
            UserProfile.objects.filter(
                Q(skills_to_teach__in=user_learning_skills) |
                Q(skills_to_learn__in=user_teaching_skills)
            ).exclude(user=request.user).values_list('user_id', flat=True).distinct()
        )
        
        # Fetch the actual profiles for these unique user IDs
        matching_profiles = UserProfile.objects.filter(
            user_id__in=matching_user_ids
        ).select_related('user')
        
        # Check for each user if a request has been sent or if they're already friends
        for profile in matching_profiles:
            # Skip if we've already processed this user
            if profile.user.id in seen_user_ids:
                continue
            
            seen_user_ids.add(profile.user.id)
            
            # Check match status
            match_status = None
            pending_match = Match.objects.filter(
                Q(sender=request.user, receiver=profile.user) |
                Q(sender=profile.user, receiver=request.user)
            ).first()
            
            if pending_match:
                if pending_match.status == 'pending':
                    if pending_match.sender == request.user:
                        match_status = 'request_sent'
                    else:
                        match_status = 'request_received'
                elif pending_match.status == 'accepted':
                    match_status = 'friends'
            
            # Find skills they can teach to current user
            can_teach_to_user = profile.skills_to_teach.filter(id__in=user_learning_skills)
            
            # Find skills they want to learn from current user
            wants_to_learn_from_user = profile.skills_to_learn.filter(id__in=user_teaching_skills)
            
            if can_teach_to_user.exists() or wants_to_learn_from_user.exists():
                matching_users.append({
                        'profile': profile,
                        'can_teach': list(can_teach_to_user),
                        'wants_to_learn': list(wants_to_learn_from_user),
                        'match_status': match_status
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
    
    # Get sorting/filtering options
    sort_by = request.GET.get('sort', 'best_match')  # best_match, newest, most_skills, nearest
    
    # Apply sorting
    if sort_by == 'newest':
        # Sort by most recently joined users
        matching_users.sort(key=lambda x: x['profile'].created_at, reverse=True)
    elif sort_by == 'most_skills':
        # Sort by users with most matching skills
        matching_users.sort(
            key=lambda x: len(x['can_teach']) + len(x['wants_to_learn']), 
            reverse=True
        )
    elif sort_by == 'nearest' and current_profile.latitude and current_profile.longitude:
        # Sort by distance (only if current user has location)
        for user_data in matching_users:
            distance = current_profile.get_distance_to(user_data['profile'])
            user_data['distance'] = distance if distance else float('inf')
        matching_users.sort(key=lambda x: x.get('distance', float('inf')))
    # else: best_match (default order - already optimal)
    
    # Get unique categories for filter dropdown
    categories = Skill.objects.values_list('category', flat=True).distinct().order_by('category')
    
    # Calculate match quality for each user
    for user_data in matching_users:
        match_score = len(user_data['can_teach']) + len(user_data['wants_to_learn'])
        user_data['match_score'] = match_score
        user_data['is_perfect_match'] = len(user_data['can_teach']) > 0 and len(user_data['wants_to_learn']) > 0
    
    context = {
        'matching_users': matching_users,
        'user_learning_skills': user_learning_skills,
        'user_teaching_skills': user_teaching_skills,
        'all_skills': all_skills,
        'categories': categories,
        'selected_category': category_filter,
        'sort_by': sort_by
    }
    
    return render(request, 'users/explore.html', context)


@login_required
@require_POST
def follow_user(request):
    """AJAX view to follow/unfollow a user"""
    from .models import Notification
    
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
            # Create notification for the followed user
            Notification.create_follow_notification(request.user, user_to_follow)
            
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
    
    # Check match status
    match_status = None
    pending_match = Match.objects.filter(
        Q(sender=request.user, receiver=profile.user) |
        Q(sender=profile.user, receiver=request.user)
    ).first()
    
    if pending_match:
        if pending_match.status == 'pending':
            if pending_match.sender == request.user:
                match_status = 'request_sent'
            else:
                match_status = 'request_received'
        elif pending_match.status == 'accepted':
            match_status = 'friends'
    
    # Calculate distance if both users have location data
    distance = None
    try:
        current_profile = request.user.userprofile
        if all([current_profile.latitude, current_profile.longitude, 
                profile.latitude, profile.longitude]):
            distance = current_profile.get_distance_to(profile)
    except UserProfile.DoesNotExist:
        pass
    
    context = {
        'profile': profile,
        'is_following': is_following,
        'match_status': match_status,
        'distance': distance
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
    
    # Group skills by category for the template
    from itertools import groupby
    skills_by_category = []
    for category, group in groupby(skills, key=lambda x: x.category):
        skills_by_category.append({
            'grouper': category,
            'list': list(group)
        })
    
    context = {
        'skills': skills,
        'categories': categories,
        'search_query': search_query,
        'skills_by_category': skills_by_category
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


@login_required
def add_skill(request):
    """Add a new skill (requires admin approval)"""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        category = request.POST.get('category', '').strip()
        description = request.POST.get('description', '').strip()
        
        if not name or not category:
            messages.error(request, 'Skill name and category are required.')
            return redirect(request.META.get('HTTP_REFERER', 'skill_listings'))
        
        # Check if skill already exists
        if Skill.objects.filter(name__iexact=name).exists():
            messages.warning(request, f'The skill "{name}" already exists in the system.')
            return redirect(request.META.get('HTTP_REFERER', 'skill_listings'))
        
        # Create the skill
        skill = Skill.objects.create(
            name=name,
            category=category,
            description=description if description else f'Learn and teach {name}'
        )
        
        # Send notification to admins (optional)
        admin_users = User.objects.filter(is_staff=True)
        for admin in admin_users:
            Notification.objects.create(
                recipient=admin,
                sender=request.user,
                notification_type='system',
                title='New Skill Added',
                message=f'{request.user.username} added a new skill: {name} ({category})',
                link=f'/admin/users/skill/{skill.id}/change/'
            )
        
        messages.success(request, f'Skill "{name}" has been added successfully!')
        return redirect('skills_by_category', category=category)
    
    return redirect('skill_listings')


# Users Views
@login_required
def all_users(request):
    """View all users with search and filter capabilities"""
    users = UserProfile.objects.select_related('user').all()
    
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
    
    # Sorting options
    sort_by = request.GET.get('sort', 'newest')
    if sort_by == 'newest':
        users = users.order_by('-created_at')
    elif sort_by == 'oldest':
        users = users.order_by('created_at')
    elif sort_by == 'username':
        users = users.order_by('user__username')
    elif sort_by == 'most_popular':
        # Sort by number of followers (annotate with count)
        from django.db.models import Count
        users = users.annotate(
            follower_count=Count('user__followers')
        ).order_by('-follower_count')
    
    # Get following status
    following_ids = Follow.objects.filter(
        follower=request.user
    ).values_list('followed_id', flat=True)
    
    for user in users:
        user.is_following = user.user.id in following_ids
    
    context = {
        'users': users,
        'search_query': search_query,
        'sort_by': sort_by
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
    """View user messages and conversations"""
    from .models import Conversation, Message
    
    # Get all conversations for current user
    conversations = Conversation.objects.filter(
        Q(participant1=request.user) | Q(participant2=request.user)
    ).select_related('participant1', 'participant2').prefetch_related('messages')
    
    # Add additional info to each conversation
    conversation_list = []
    for conv in conversations:
        other_user = conv.get_other_participant(request.user)
        last_message = conv.messages.last()
        unread_count = conv.messages.filter(is_read=False).exclude(sender=request.user).count()
        
        conversation_list.append({
            'conversation': conv,
            'other_user': other_user,
            'last_message': last_message,
            'unread_count': unread_count,
            'can_message': conv.can_message()
        })
    
    # Get users with accepted match requests (all matched users)
    accepted_matches = Match.objects.filter(
        Q(sender=request.user, status='accepted') |
        Q(receiver=request.user, status='accepted')
    ).select_related('sender', 'receiver')
    
    potential_chats = []
    
    for match in accepted_matches:
        # Get the other user
        other_user = match.receiver if match.sender == request.user else match.sender
        
        # Get last message from this user
        try:
            conversation = Conversation.objects.filter(
                Q(participant1=request.user, participant2=other_user) |
                Q(participant1=other_user, participant2=request.user)
            ).first()
            
            last_message = None
            if conversation:
                last_message = conversation.messages.last()
            
            # Add to potential chats with last message info
            potential_chats.append({
                'user': other_user,
                'last_message': last_message
            })
        except:
            # Fallback if conversation doesn't exist
            potential_chats.append({
                'user': other_user,
                'last_message': None
            })
    
    context = {
        'conversations': conversation_list,
        'potential_chats': potential_chats
    }
    return render(request, 'users/messages.html', context)


@login_required
def conversation_detail(request, conversation_id):
    """View a specific conversation with messages"""
    from django.contrib import messages as django_messages
    from .models import Conversation, Message
    
    try:
        conversation = Conversation.objects.get(id=conversation_id)
        
        # Check if user is a participant
        if not conversation.is_participant(request.user):
            django_messages.error(request, 'You do not have access to this conversation.')
            return redirect('messages')
        
        # Check if users can still message each other
        # Removed warning message as it's already shown in the template
        
        # Mark all messages from other user as read
        conversation.messages.exclude(sender=request.user).update(is_read=True)
        
        # Get all messages
        conversation_messages = conversation.messages.all()
        other_user = conversation.get_other_participant(request.user)
        
        context = {
            'conversation': conversation,
            'messages': conversation_messages,
            'other_user': other_user,
            'can_message': conversation.can_message()
        }
        return render(request, 'users/conversation_detail.html', context)
        
    except Conversation.DoesNotExist:
        messages.error(request, 'Conversation not found.')
        return redirect('messages')


@login_required
@require_POST
def send_message(request):
    """Send a message to another user with support for attachments"""
    from .models import Conversation, Message, Match, Notification
    
    conversation_id = request.POST.get('conversation_id')
    content = request.POST.get('content', '').strip()
    attachment = request.FILES.get('attachment')
    
    if not content and not attachment:
        return JsonResponse({'error': 'Message content or attachment is required'}, status=400)
    
    try:
        conversation = Conversation.objects.get(id=conversation_id)
        
        # Check if user is a participant
        if not conversation.is_participant(request.user):
            return JsonResponse({'error': 'You are not a participant in this conversation'}, status=403)
        
        # Check accepted match
        if not conversation.can_message():
            return JsonResponse({'error': 'You can only message users who have accepted your match request'}, status=403)
        
        # Determine message type
        message_type = 'text'
        if attachment:
            if attachment.content_type.startswith('image/'):
                message_type = 'image'
            else:
                message_type = 'file'
        
        # Create message
        message = Message.objects.create(
            conversation=conversation,
            sender=request.user,
            content=content or '',
            message_type=message_type,
            attachment=attachment
        )
        
        # Update conversation timestamp
        conversation.save()
        
        # Create notification for the other user
        other_user = conversation.get_other_participant(request.user)
        Notification.objects.create(
            recipient=other_user,
            sender=request.user,
            notification_type='message',
            title='New Message',
            message=f'{request.user.username} sent you a message',
            link=f'/messages/conversation/{conversation.id}/'
        )
        
        return JsonResponse({
            'status': 'success',
            'message': {
                'id': message.id,
                'sender': message.sender.username,
                'content': message.content,
                'message_type': message.message_type,
                'attachment_url': message.attachment.url if message.attachment else None,
                'created_at': message.created_at.isoformat(),
                'is_read': message.is_read
            }
        })
        
    except Conversation.DoesNotExist:
        return JsonResponse({'error': 'Conversation not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def start_conversation_view(request, user_id):
    """Start a conversation with another user"""
    from .models import Conversation, Match
    
    try:
        other_user = User.objects.get(id=user_id)
        
        if other_user == request.user:
            messages.error(request, 'You cannot start a conversation with yourself.')
            return redirect('explore')
        
        # Check for accepted match
        accepted_match = Match.objects.filter(
            Q(sender=request.user, receiver=other_user, status='accepted') |
            Q(sender=other_user, receiver=request.user, status='accepted')
        ).exists()
        
        if not accepted_match:
            messages.error(request, 'You can only message users who have accepted your match request.')
            return redirect('user_detail', user_id=user_id)
        
        # Get or create conversation
        conversation = Conversation.get_or_create_conversation(request.user, other_user)
        
        return redirect('conversation_detail', conversation_id=conversation.id)
        
    except User.DoesNotExist:
        messages.error(request, 'User not found.')
        return redirect('explore')


# Notifications Views
@login_required
def all_notifications(request):
    """View all user notifications"""
    notifications = Notification.objects.filter(
        recipient=request.user
    ).order_by('-created_at')
    
    context = {
        'notifications': notifications
    }
    return render(request, 'users/notifications.html', context)


@login_required
@require_POST
def mark_notifications_read(request):
    """Mark notifications as read"""
    notification_id = request.POST.get('notification_id')
    mark_all = request.POST.get('mark_all')
    
    if mark_all:
        # Mark all notifications as read
        updated_count = Notification.objects.filter(
            recipient=request.user,
            is_read=False
        ).update(is_read=True)
        
        return JsonResponse({
            'status': 'success',
            'message': f'{updated_count} notification(s) marked as read'
        })
    elif notification_id:
        # Mark specific notification as read
        try:
            notification = Notification.objects.get(
                id=notification_id,
                recipient=request.user
            )
            notification.mark_as_read()
            
            return JsonResponse({
                'status': 'success',
                'message': 'Notification marked as read'
            })
        except Notification.DoesNotExist:
            return JsonResponse({
                'error': 'Notification not found'
            }, status=404)
    else:
        return JsonResponse({
            'error': 'No notification specified'
        }, status=400)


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
    """View user's skill matches with different statuses"""
    from .models import Match
    
    try:
        current_profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        current_profile = UserProfile.objects.create(user=request.user)
    
    # Get user's skills
    user_learning_skills = current_profile.skills_to_learn.all()
    user_teaching_skills = current_profile.skills_to_teach.all()
    
    # Get all match requests
    pending_sent = Match.objects.filter(sender=request.user, status='pending')
    pending_received = Match.objects.filter(receiver=request.user, status='pending')
    accepted_matches = Match.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user),
        status='accepted'
    )
    rejected_matches = Match.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user),
        status='rejected'
    )
    
    # Find potential matches (users with complementary skills)
    potential_matches = []
    
    # Get all users who have at least one skill that matches the current user's needs
    # or who need at least one skill that the current user has
    potential_profiles = UserProfile.objects.filter(
        Q(skills_to_teach__in=user_learning_skills) |
        Q(skills_to_learn__in=user_teaching_skills)
    ).exclude(user=request.user).distinct()
    
    # Exclude users who already have a match request
    existing_matches = Match.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user)
    ).values_list('sender_id', 'receiver_id')
    
    # Flatten the list of user IDs from existing matches
    matched_user_ids = set()
    for m in existing_matches:
        matched_user_ids.add(m[0])
        matched_user_ids.add(m[1])
    
    # Filter out users who already have a match request
    potential_profiles = potential_profiles.exclude(user_id__in=matched_user_ids)
    
    # Get the current user's followings and followers
    following = Follow.objects.filter(follower=request.user).values_list('followed_id', flat=True)
    followers = Follow.objects.filter(followed=request.user).values_list('follower_id', flat=True)
    mutual_followers = set(following).intersection(set(followers))
    
    # Find mutual matches (users who follow each other and have complementary skills)
    mutual_matches = []
    if mutual_followers:
        mutual_profiles = potential_profiles.filter(user_id__in=mutual_followers)
        
        for profile in mutual_profiles:
            # Check if there's a mutual follow
            if profile.user.id in mutual_followers:
                # Calculate matching skills
                can_teach_to_user = profile.skills_to_teach.filter(
                    id__in=user_learning_skills.values_list('id', flat=True)
                )
                wants_to_learn_from_user = profile.skills_to_learn.filter(
                    id__in=user_teaching_skills.values_list('id', flat=True)
                )
                
                if can_teach_to_user.exists() or wants_to_learn_from_user.exists():
                    mutual_matches.append({
                        'profile': profile,
                        'can_teach': can_teach_to_user,
                        'wants_to_learn': wants_to_learn_from_user,
                        'is_mutual': True
                    })
    
    # Process potential matches
    for profile in potential_profiles:
        # Calculate matching skills
        can_teach_to_user = profile.skills_to_teach.filter(
            id__in=user_learning_skills.values_list('id', flat=True)
        )
        wants_to_learn_from_user = profile.skills_to_learn.filter(
            id__in=user_teaching_skills.values_list('id', flat=True)
        )
        
        # Only include if there's at least one matching skill in either direction
        if can_teach_to_user.exists() or wants_to_learn_from_user.exists():
            potential_matches.append({
                'profile': profile,
                'can_teach': can_teach_to_user,
                'wants_to_learn': wants_to_learn_from_user,
                'is_mutual': profile.user.id in mutual_followers
            })
    
    context = {
        'potential_matches': potential_matches,
        'pending_sent': pending_sent,
        'pending_received': pending_received,
        'accepted_matches': accepted_matches,
        'rejected_matches': rejected_matches,
        'user_learning_skills': user_learning_skills,
        'user_teaching_skills': user_teaching_skills,
        'mutual_matches': mutual_matches
    }
    return render(request, 'users/my_matches.html', context)


# Removed unused views: following, bookmarks, settings
# These features were removed from the navigation menu


# Match Request Views
@login_required
@require_POST
def send_match_request(request):
    """Send a match request to another user"""
    from .models import Match, Notification
    
    user_id = request.POST.get('user_id')
    message = request.POST.get('message', '')
    
    if not user_id:
        return JsonResponse({'error': 'User ID required'}, status=400)
    
    try:
        receiver = User.objects.get(id=user_id)
        
        if receiver == request.user:
            return JsonResponse({'error': 'Cannot send match request to yourself'}, status=400)
        
        # Check if match already exists
        existing_match = Match.objects.filter(
            Q(sender=request.user, receiver=receiver) |
            Q(sender=receiver, receiver=request.user)
        ).first()
        
        if existing_match:
            return JsonResponse({'status': 'error', 'error': 'Match request already exists'}, status=400)
        
        # Create match request
        match = Match.objects.create(
            sender=request.user,
            receiver=receiver,
            message=message,
            status='pending'
        )
        
        # Create notification
        Notification.objects.create(
            recipient=receiver,
            sender=request.user,
            notification_type='match',
            title='New Match Request',
            message=f'{request.user.username} sent you a match request',
            link=f'/my-matches/'
        )
        
        # Get the updated count of pending requests for the receiver
        pending_count = Match.objects.filter(
            receiver=receiver,
            status='pending'
        ).count()
        
        return JsonResponse({
            'status': 'success',
            'message': f'Match request sent to {receiver.username}',
            'pending_count': pending_count
        })
        
    except User.DoesNotExist:
        return JsonResponse({'error': 'User not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
def accept_match_request(request):
    """Accept a match request"""
    from .models import Match, Notification
    
    match_id = request.POST.get('match_id')
    
    if not match_id:
        return JsonResponse({'error': 'Match ID required'}, status=400)
    
    try:
        match = Match.objects.get(id=match_id, receiver=request.user)
        match.accept()
        
        # Create notification for sender
        Notification.objects.create(
            recipient=match.sender,
            sender=request.user,
            notification_type='match',
            title='Match Request Accepted',
            message=f'{request.user.username} accepted your match request',
            link=f'/my-matches/'
        )
        
        # Get the updated count of pending requests for the current user
        pending_count = Match.objects.filter(
            receiver=request.user,
            status='pending'
        ).count()
        
        return JsonResponse({
            'status': 'success',
            'message': 'Match request accepted',
            'pending_count': pending_count
        })
        
    except Match.DoesNotExist:
        return JsonResponse({'error': 'Match request not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
def reject_match_request(request):
    """Reject a match request"""
    from .models import Match, Notification
    
    match_id = request.POST.get('match_id')
    
    if not match_id:
        return JsonResponse({'error': 'Match ID required'}, status=400)
    
    try:
        match = Match.objects.get(id=match_id, receiver=request.user)
        match.reject()
        
        # Create notification for sender
        Notification.objects.create(
            recipient=match.sender,
            sender=request.user,
            notification_type='match',
            title='Match Request Rejected',
            message=f'{request.user.username} rejected your match request',
            link='/my-matches/'
        )
        
        # Get the updated count of pending requests for the current user
        pending_count = Match.objects.filter(
            receiver=request.user,
            status='pending'
        ).count()
        
        return JsonResponse({
            'status': 'success',
            'message': 'Match request rejected',
            'pending_count': pending_count
        })
        
    except Match.DoesNotExist:
        return JsonResponse({'error': 'Match request not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# API endpoint for unread notifications
@login_required
def get_match_requests(request):
    """API endpoint to get pending match requests"""
    from django.utils import timezone
    from django.utils.timesince import timesince
    
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    
    # Get pending match requests for the current user
    pending_requests = Match.objects.filter(
        receiver=request.user,
        status='pending'
    ).select_related('sender').order_by('-created_at')
    
    requests_data = []
    for match in pending_requests:
        # Get the time difference in a human-readable format
        time_ago = timesince(match.created_at, timezone.now())
        
        # Get the sender's profile picture if available
        try:
            profile = match.sender.userprofile
            if profile.profile_picture and hasattr(profile.profile_picture, 'url'):
                sender_avatar = profile.profile_picture.url
            else:
                sender_avatar = None
        except (UserProfile.DoesNotExist, ValueError):
            sender_avatar = None
        
        requests_data.append({
            'id': match.id,
            'sender_id': match.sender.id,
            'sender_name': match.sender.get_full_name() or match.sender.username,
            'sender_username': match.sender.username,
            'sender_avatar': request.build_absolute_uri(sender_avatar) if sender_avatar else None,
            'message': match.message,
            'time_ago': f"{time_ago} ago",
            'created_at': match.created_at.isoformat()
        })
    
    return JsonResponse({
        'status': 'success',
        'count': pending_requests.count(),
        'requests': requests_data
    })


@login_required
def get_unread_notifications(request):
    """API endpoint to get unread notifications"""
    notifications = Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).order_by('-created_at')[:10]
    
    notifications_data = []
    for notification in notifications:
        notifications_data.append({
            'id': notification.id,
            'title': notification.title,
            'message': notification.message,
            'notification_type': notification.notification_type,
            'link': notification.link,
            'created_at': notification.created_at.isoformat(),
            'is_read': notification.is_read,
            'sender': notification.sender.username if notification.sender else None,
            'sender_name': notification.sender.get_full_name() if notification.sender and notification.sender.get_full_name() else (notification.sender.username if notification.sender else 'Someone')
        })
    
    return JsonResponse({
        'status': 'success',
        'unread_count': notifications.count(),
        'notifications': notifications_data
    })


@login_required
@require_POST
def delete_message(request):
    """Delete a message (soft delete)"""
    message_id = request.POST.get('message_id')
    
    if not message_id:
        return JsonResponse({'error': 'Message ID is required'}, status=400)
    
    try:
        message = Message.objects.get(id=message_id, sender=request.user)
        message.soft_delete()
        
        return JsonResponse({
            'status': 'success',
            'message': 'Message deleted'
        })
    except Message.DoesNotExist:
        return JsonResponse({'error': 'Message not found or you are not the sender'}, status=404)
    except Exception as e:
        import traceback
        print(f"Error deleting message: {str(e)}")
        print(traceback.format_exc())
        return JsonResponse({'error': 'Error deleting message. Please try again.'}, status=500)


@login_required
@require_POST
def edit_message(request):
    """Edit a message"""
    message_id = request.POST.get('message_id')
    new_content = request.POST.get('content', '').strip()
    
    if not message_id:
        return JsonResponse({'error': 'Message ID is required'}, status=400)
    
    if not new_content:
        return JsonResponse({'error': 'Message content cannot be empty'}, status=400)
    
    try:
        message = Message.objects.get(id=message_id, sender=request.user)
        
        # Don't allow editing deleted messages
        if message.is_deleted:
            return JsonResponse({'error': 'Cannot edit deleted message'}, status=400)
        
        message.edit_content(new_content)
        
        return JsonResponse({
            'status': 'success',
            'message': 'Message updated',
            'new_content': new_content,
            'edited_at': message.edited_at.strftime('%Y-%m-%d %H:%M:%S') if message.edited_at else None
        })
    except Message.DoesNotExist:
        return JsonResponse({'error': 'Message not found or you are not the sender'}, status=404)
    except Exception as e:
        import traceback
        print(f"Error editing message: {str(e)}")
        print(traceback.format_exc())
        return JsonResponse({'error': f'Error editing message. Please try again.'}, status=500)


def privacy_policy(request):
    """Privacy Policy page"""
    return render(request, 'users/privacy_policy.html')


def terms_of_service(request):
    """Terms of Service page"""
    return render(request, 'users/terms_of_service.html')

"""
Views for Resource Sharing / SkillFeed
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST
from .models_resources import ResourcePost, Like, Comment, Report, ResourceNotification
from .forms_resources import ResourcePostForm, CommentForm, ReportForm, ResourceSearchForm


def resource_feed(request):
    """Main feed view - display all resource posts"""
    # Get search/filter parameters
    search_form = ResourceSearchForm(request.GET)
    posts = ResourcePost.objects.select_related('author', 'author__userprofile').prefetch_related('likes', 'comments')
    
    # Add is_liked flag for each post
    if request.user.is_authenticated:
        for post in posts:
            post.user_has_liked = post.is_liked_by(request.user)
    else:
        for post in posts:
            post.user_has_liked = False
    
    # Apply filters
    if search_form.is_valid():
        query = search_form.cleaned_data.get('query')
        category = search_form.cleaned_data.get('category')
        sort_by = search_form.cleaned_data.get('sort_by', 'recent')
        
        # Search by title, description, hashtags, or author
        if query:
            posts = posts.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(hashtags__icontains=query) |
                Q(author__username__icontains=query)
            )
        
        # Filter by category
        if category:
            posts = posts.filter(category=category)
        
        # Sort
        if sort_by == 'popular':
            posts = posts.annotate(like_count=Count('likes')).order_by('-like_count', '-created_at')
        elif sort_by == 'discussed':
            posts = posts.annotate(comment_count=Count('comments')).order_by('-comment_count', '-created_at')
        else:  # recent
            posts = posts.order_by('-is_pinned', '-created_at')
    
    # Pagination
    paginator = Paginator(posts, 10)  # 10 posts per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_form': search_form,
        'total_posts': posts.count(),
    }
    return render(request, 'resources/feed.html', context)


@login_required
def create_resource_post(request):
    """Create a new resource post"""
    if request.method == 'POST':
        form = ResourcePostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, '🎉 Your resource has been shared successfully!')
            return redirect('resource_detail', pk=post.pk)
    else:
        form = ResourcePostForm()
    
    context = {
        'form': form,
    }
    return render(request, 'resources/create_post.html', context)


def resource_detail(request, pk):
    """View a single resource post with comments"""
    post = get_object_or_404(
        ResourcePost.objects.select_related('author', 'author__userprofile')
        .prefetch_related('likes', 'comments__user', 'comments__user__userprofile'),
        pk=pk
    )
    
    # Increment view count
    post.views_count += 1
    post.save(update_fields=['views_count'])
    
    # Handle comment submission
    if request.method == 'POST' and request.user.is_authenticated:
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.user = request.user
            comment.post = post
            comment.save()
            
            # Create notification for post author (if not commenting on own post)
            if post.author != request.user:
                ResourceNotification.objects.create(
                    recipient=post.author,
                    sender=request.user,
                    notification_type='comment',
                    post=post,
                    comment=comment,
                    message=f"{request.user.username} commented on your post"
                )
            
            messages.success(request, 'Comment added successfully!')
            return redirect('resource_detail', pk=pk)
    else:
        comment_form = CommentForm()
    
    # Get comments
    comments = post.comments.filter(parent=None).select_related('user', 'user__userprofile')
    
    context = {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
        'is_liked': post.is_liked_by(request.user) if request.user.is_authenticated else False,
    }
    return render(request, 'resources/post_detail.html', context)


@login_required
@require_POST
def toggle_like(request, pk):
    """Like or unlike a post (AJAX endpoint)"""
    post = get_object_or_404(ResourcePost, pk=pk)
    
    # Check if already liked
    like = Like.objects.filter(user=request.user, post=post).first()
    
    if like:
        # Unlike
        like.delete()
        liked = False
        message = 'Post unliked'
    else:
        # Like
        Like.objects.create(user=request.user, post=post)
        liked = True
        message = 'Post liked!'
        
        # Create notification for post author (if not liking own post)
        if post.author != request.user:
            ResourceNotification.objects.create(
                recipient=post.author,
                sender=request.user,
                notification_type='like',
                post=post,
                message=f"{request.user.username} liked your post"
            )
    
    # Return JSON response for AJAX
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'liked': liked,
            'like_count': post.like_count,
            'message': message
        })
    
    # Fallback for non-AJAX
    messages.success(request, message)
    return redirect('resource_detail', pk=pk)


@login_required
def delete_comment(request, pk):
    """Delete a comment (only by author)"""
    comment = get_object_or_404(Comment, pk=pk)
    post_pk = comment.post.pk
    
    if comment.user == request.user or request.user.is_staff:
        comment.delete()
        messages.success(request, 'Comment deleted successfully.')
    else:
        messages.error(request, 'You can only delete your own comments.')
    
    return redirect('resource_detail', pk=post_pk)


@login_required
def edit_post(request, pk):
    """Edit a resource post (only by author)"""
    post = get_object_or_404(ResourcePost, pk=pk)
    
    if post.author != request.user and not request.user.is_staff:
        messages.error(request, 'You can only edit your own posts.')
        return redirect('resource_detail', pk=pk)
    
    if request.method == 'POST':
        form = ResourcePostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, 'Post updated successfully!')
            return redirect('resource_detail', pk=pk)
    else:
        form = ResourcePostForm(instance=post)
    
    context = {
        'form': form,
        'post': post,
        'is_edit': True,
    }
    return render(request, 'resources/create_post.html', context)


@login_required
def delete_post(request, pk):
    """Delete a resource post (only by author or admin)"""
    post = get_object_or_404(ResourcePost, pk=pk)
    
    if post.author != request.user and not request.user.is_staff:
        messages.error(request, 'You can only delete your own posts.')
        return redirect('resource_detail', pk=pk)
    
    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Post deleted successfully.')
        return redirect('resource_feed')
    
    context = {
        'post': post,
    }
    return render(request, 'resources/confirm_delete.html', context)


@login_required
def report_post(request, pk):
    """Report a post for inappropriate content"""
    post = get_object_or_404(ResourcePost, pk=pk)
    
    # Check if already reported by this user
    existing_report = Report.objects.filter(reporter=request.user, post=post).first()
    if existing_report:
        messages.warning(request, 'You have already reported this post.')
        return redirect('resource_detail', pk=pk)
    
    if request.method == 'POST':
        form = ReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.reporter = request.user
            report.post = post
            report.save()
            messages.success(request, 'Thank you for your report. Our team will review it shortly.')
            return redirect('resource_detail', pk=pk)
    else:
        form = ReportForm()
    
    context = {
        'form': form,
        'post': post,
    }
    return render(request, 'resources/report_post.html', context)


@login_required
def my_posts(request):
    """View user's own posts"""
    posts = ResourcePost.objects.filter(author=request.user).select_related('author').prefetch_related('likes', 'comments')
    
    # Pagination
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'total_posts': posts.count(),
    }
    return render(request, 'resources/my_posts.html', context)


@login_required
def notifications(request):
    """View user notifications"""
    notifications = ResourceNotification.objects.filter(recipient=request.user).select_related('sender', 'post')
    
    # Mark all as read
    if request.GET.get('mark_read') == 'all':
        notifications.filter(is_read=False).update(is_read=True)
        messages.success(request, 'All notifications marked as read.')
        return redirect('notifications')
    
    # Pagination
    paginator = Paginator(notifications, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'unread_count': notifications.filter(is_read=False).count(),
    }
    return render(request, 'resources/notifications.html', context)


@login_required
def mark_notification_read(request, pk):
    """Mark a single notification as read"""
    notification = get_object_or_404(ResourceNotification, pk=pk, recipient=request.user)
    notification.is_read = True
    notification.save()
    
    # Redirect to the related post
    if notification.post:
        return redirect('resource_detail', pk=notification.post.pk)
    
    return redirect('notifications')


def user_resources(request, username):
    """View all posts by a specific user"""
    from django.contrib.auth.models import User
    user = get_object_or_404(User, username=username)
    posts = ResourcePost.objects.filter(author=user).select_related('author').prefetch_related('likes', 'comments')
    
    # Pagination
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'profile_user': user,
        'total_posts': posts.count(),
    }
    return render(request, 'resources/user_posts.html', context)

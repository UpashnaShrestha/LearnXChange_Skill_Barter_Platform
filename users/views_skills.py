"""
Views for custom skill requests
"""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import SkillRequest, Skill


@login_required
@require_POST
def request_custom_skill(request):
    """Handle custom skill request submission - Now adds skill directly without admin approval"""
    try:
        skill_name = request.POST.get('skill_name', '').strip()
        category = request.POST.get('category', '').strip()
        description = request.POST.get('description', '').strip()
        
        if not skill_name or not category:
            return JsonResponse({
                'status': 'error',
                'message': 'Skill name and category are required'
            }, status=400)
        
        # Check if skill already exists
        if Skill.objects.filter(name__iexact=skill_name).exists():
            return JsonResponse({
                'status': 'error',
                'message': f'Skill "{skill_name}" already exists in our database'
            }, status=400)
        
        # Create skill directly without admin approval
        skill = Skill.objects.create(
            name=skill_name,
            category=category,
            description=description or f'User-contributed skill: {skill_name}'
        )
        
        # Also create a skill request record for tracking (auto-approved)
        skill_request = SkillRequest.objects.create(
            requested_by=request.user,
            skill_name=skill_name,
            category=category,
            description=description,
            status='approved',  # Auto-approved
            reviewed_by=request.user  # Self-approved
        )
        
        return JsonResponse({
            'status': 'success',
            'message': f'Skill "{skill_name}" has been added successfully! You can now use it in your profile.',
            'skill_id': skill.id,
            'request_id': skill_request.id
        })
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': f'An error occurred: {str(e)}'
        }, status=500)


@login_required
def my_skill_requests(request):
    """View user's skill requests"""
    requests = SkillRequest.objects.filter(requested_by=request.user)
    
    context = {
        'skill_requests': requests,
        'pending_count': requests.filter(status='pending').count(),
        'approved_count': requests.filter(status='approved').count(),
        'rejected_count': requests.filter(status='rejected').count(),
    }
    
    return render(request, 'users/my_skill_requests.html', context)


def get_skill_categories(request):
    """Get list of skill categories for dropdown"""
    categories = Skill.objects.values_list('category', flat=True).distinct().order_by('category')
    
    # Add common categories that might not exist yet
    default_categories = [
        'Technology', 'Arts', 'Music', 'Sports', 'Languages', 
        'Business', 'Academic & Learning', 'Health & Fitness', 
        'Cooking & Culinary', 'Crafts & DIY', 'Other'
    ]
    
    # Combine and deduplicate
    all_categories = sorted(set(list(categories) + default_categories))
    
    return JsonResponse({
        'categories': all_categories
    })

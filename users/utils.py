"""
Utility functions for email verification
"""
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from django.contrib.sites.shortcuts import get_current_site


def send_verification_email(user, request):
    """Send verification email to user"""
    from .models import EmailVerification
    
    # Create or get verification token
    verification, created = EmailVerification.objects.get_or_create(user=user)
    
    # Build verification URL
    current_site = get_current_site(request)
    verification_url = f"http://{current_site.domain}/verify-email/{verification.token}/"
    
    # Email context
    context = {
        'user': user,
        'verification_url': verification_url,
        'site_name': 'Skill Barter',
    }
    
    # Render email templates
    html_message = render_to_string('emails/verification_email.html', context)
    plain_message = strip_tags(html_message)
    
    # Send email
    send_mail(
        subject='Verify Your Email - Skill Barter',
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@skillbarter.com',
        recipient_list=[user.email],
        html_message=html_message,
        fail_silently=False,
    )
    
    return verification


def send_welcome_email(user):
    """Send welcome email after verification"""
    context = {
        'user': user,
        'site_name': 'Skill Barter',
    }
    
    html_message = render_to_string('emails/welcome_email.html', context)
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject='Welcome to Skill Barter!',
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@skillbarter.com',
        recipient_list=[user.email],
        html_message=html_message,
        fail_silently=True,
    )

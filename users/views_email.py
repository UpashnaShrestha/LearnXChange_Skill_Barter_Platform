"""
Email verification views
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import EmailVerification
from .utils import send_welcome_email, send_verification_email


def verify_email(request, token):
    """Verify user email with token"""
    try:
        verification = EmailVerification.objects.get(token=token)
        
        if verification.is_verified:
            messages.info(request, 'Your email is already verified. You can login now.')
            return redirect('login')
        
        if not verification.is_token_valid():
            messages.error(request, 'This verification link has expired. Please request a new one.')
            return redirect('resend_verification')
        
        # Verify the email
        verification.verify()
        
        # Send welcome email
        try:
            send_welcome_email(verification.user)
        except:
            pass  # Don't fail if welcome email doesn't send
        
        messages.success(request, f'Email verified successfully! Welcome to Skill Barter, {verification.user.username}!')
        return redirect('login')
        
    except EmailVerification.DoesNotExist:
        messages.error(request, 'Invalid verification link.')
        return redirect('login')


@login_required
def resend_verification(request):
    """Resend verification email"""
    try:
        verification = request.user.email_verification
        
        if verification.is_verified:
            messages.info(request, 'Your email is already verified.')
            return redirect('profile')
        
        # Send new verification email
        send_verification_email(request.user, request)
        messages.success(request, f'Verification email sent to {request.user.email}. Please check your inbox.')
        
    except EmailVerification.DoesNotExist:
        # Create new verification
        send_verification_email(request.user, request)
        messages.success(request, f'Verification email sent to {request.user.email}.')
    
    return redirect('profile')


def verification_pending(request):
    """Show verification pending page"""
    return render(request, 'registration/verification_pending.html')


def verification_sent(request):
    """Show verification email sent confirmation page"""
    return render(request, 'registration/verification_sent.html')

"""
Custom authentication backend to allow login with email or username
Also enforces email verification before allowing login
"""
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import User
from django.db.models import Q
import logging

logger = logging.getLogger(__name__)


class EmailOrUsernameBackend(ModelBackend):
    """
    Authenticate using either username or email address
    Requires email verification before allowing login
    """
    def authenticate(self, request, username=None, password=None, **kwargs):
        logger.info(f"EmailOrUsernameBackend.authenticate called for username: {username}")
        
        if username is None or password is None:
            return None
        
        try:
            # Try to find user by username or email
            user = User.objects.get(
                Q(username=username) | Q(email=username)
            )
        except User.DoesNotExist:
            # Run the default password hasher once to reduce timing
            # difference between existing and non-existing users
            User().set_password(password)
            return None
        except User.MultipleObjectsReturned:
            # If multiple users with same email (shouldn't happen with our validation)
            # fall back to username only
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                return None
        
        # Check password and if user can authenticate
        if user.check_password(password) and self.user_can_authenticate(user):
            logger.info(f"Password check passed for user: {user.username}")
            
            # Skip email verification for superusers/staff
            if user.is_superuser or user.is_staff:
                logger.info(f"User {user.username} is staff/superuser - bypassing email verification")
                return user
            
            # Check if email is verified for regular users
            is_verified = self.is_email_verified(user)
            logger.info(f"Email verification status for {user.username}: {is_verified}")
            
            if not is_verified:
                logger.warning(f"Blocking login for unverified user: {user.username}")
                # Store error message in request session for display
                if request:
                    from django.contrib import messages
                    messages.error(
                        request, 
                        'Please verify your email address before logging in. '
                        'Check your inbox for the verification link.'
                    )
                return None
            
            logger.info(f"Login successful for verified user: {user.username}")
            return user
        
        return None
    
    def is_email_verified(self, user):
        """
        Check if user's email is verified
        Returns False if not verified or if no verification record exists
        """
        try:
            verification = user.email_verification
            logger.info(f"EmailVerification found for {user.username}: is_verified={verification.is_verified}")
            return verification.is_verified
        except Exception as e:
            # If no verification record exists, block login
            # This ensures ALL users must verify their email
            logger.warning(f"No EmailVerification record for {user.username}: {e}")
            return False

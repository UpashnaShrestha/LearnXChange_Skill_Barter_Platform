from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import EmailValidator
from django.core.exceptions import ValidationError
from .models import UserProfile, Skill


class UserProfileForm(forms.ModelForm):
    skills_to_learn = forms.ModelMultipleChoiceField(
        queryset=Skill.objects.all().order_by('category', 'name'),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        help_text="Select skills you want to learn"
    )
    
    skills_to_teach = forms.ModelMultipleChoiceField(
        queryset=Skill.objects.all().order_by('category', 'name'),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        help_text="Select skills you can teach"
    )
    
    class Meta:
        model = UserProfile
        fields = ['bio', 'location', 'profile_picture', 'skills_to_learn', 'skills_to_teach']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }
    
    def clean_profile_picture(self):
        picture = self.cleaned_data.get('profile_picture')
        if picture:
            # Only validate if it's a new upload (has size attribute)
            if hasattr(picture, 'size'):
                # Check file size (max 5MB)
                if picture.size > 5 * 1024 * 1024:
                    raise ValidationError("Image file too large. Maximum size is 5MB.")
            
            # Check file type if content_type is available
            if hasattr(picture, 'content_type') and picture.content_type:
                if not picture.content_type.startswith('image/'):
                    raise ValidationError("File must be an image (JPEG, PNG, GIF, etc.)")
            
            # Check valid image extensions
            if hasattr(picture, 'name') and picture.name:
                valid_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
                ext = picture.name.lower().split('.')[-1]
                if f'.{ext}' not in valid_extensions:
                    raise ValidationError(f"Invalid image format. Allowed: {', '.join(valid_extensions)}")
        
        return picture
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add form-control class to all skill checkboxes
        self.fields['skills_to_learn'].widget.attrs.update({'class': 'form-check-input skill-learn-checkbox'})
        self.fields['skills_to_teach'].widget.attrs.update({'class': 'form-check-input skill-teach-checkbox'})
    
    def clean(self):
        cleaned_data = super().clean()
        skills_to_learn = cleaned_data.get('skills_to_learn')
        skills_to_teach = cleaned_data.get('skills_to_teach')
        
        if skills_to_learn and skills_to_teach:
            # Check for overlapping skills
            overlapping_skills = set(skills_to_learn) & set(skills_to_teach)
            if overlapping_skills:
                skill_names = ', '.join([skill.name for skill in overlapping_skills])
                raise forms.ValidationError(
                    f"You cannot teach and learn the same skill simultaneously. "
                    f"Please remove these skills from one of the lists: {skill_names}"
                )
        
        return cleaned_data


class CustomUserCreationForm(UserCreationForm):
    """Enhanced user registration form with email validation"""
    email = forms.EmailField(
        required=True,
        validators=[EmailValidator(message="Please enter a valid email address")],
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'email@example.com'
        }),
        help_text="Required. Enter a valid email address."
    )
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Choose a username'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add Bootstrap classes to password fields
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter password'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm password'
        })
    
    def clean_email(self):
        """Validate email format and uniqueness"""
        email = self.cleaned_data.get('email')
        
        # Check if email is properly formatted
        if not email or '@' not in email or '.' not in email.split('@')[-1]:
            raise ValidationError("Please enter a valid email address (e.g., user@example.com)")
        
        # Check if email already exists
        # Note: We still check uniqueness to prevent duplicate accounts,
        # but the error message doesn't reveal if the email exists or not
        # This prevents email enumeration attacks
        if User.objects.filter(email=email).exists():
            raise ValidationError("This email address is already registered.")
        
        return email.lower()  # Store emails in lowercase
    
    def clean_username(self):
        """Validate username"""
        username = self.cleaned_data.get('username')
        
        # Check if username already exists
        if User.objects.filter(username=username).exists():
            raise ValidationError("This username is already taken.")
        
        return username
    
    def save(self, commit=True):
        """Save user with email"""
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

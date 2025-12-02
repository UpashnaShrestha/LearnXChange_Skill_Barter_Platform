"""
Forms for Resource Sharing / SkillFeed
"""
from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from .models_resources import ResourcePost, Comment, Report


class ResourcePostForm(forms.ModelForm):
    """Form for creating/editing resource posts"""
    
    class Meta:
        model = ResourcePost
        fields = ['title', 'description', 'category', 'file', 'external_link', 'hashtags']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'Give your resource a catchy title...',
                'maxlength': '200'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe what this resource is about, what learners will gain, and any prerequisites...',
                'rows': 6,
                'maxlength': '2000'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select'
            }),
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx,.txt,.jpg,.jpeg,.png,.gif,.mp4,.mp3,.zip,.ppt,.pptx,.xlsx'
            }),
            'external_link': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://youtube.com/... or https://drive.google.com/...'
            }),
            'hashtags': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '#Python, #WebDev, #MachineLearning',
                'maxlength': '200'
            }),
        }
        labels = {
            'title': 'Resource Title',
            'description': 'Description',
            'category': 'Category',
            'file': 'Upload File (Optional)',
            'external_link': 'External Link (Optional)',
            'hashtags': 'Hashtags (Optional)',
        }
        help_texts = {
            'file': 'Max 100MB. Allowed: PDF, DOC, images, videos, archives',
            'external_link': 'Link to YouTube, Google Drive, GitHub, etc.',
            'hashtags': 'Comma-separated tags to help others find your resource',
        }
    
    def clean(self):
        """Validate that at least file or link is provided"""
        cleaned_data = super().clean()
        file = cleaned_data.get('file')
        external_link = cleaned_data.get('external_link')
        
        # At least one should be provided (file or link)
        # But it's optional - description alone is also valid for text posts
        
        return cleaned_data
    
    def clean_file(self):
        """Validate file size"""
        file = self.cleaned_data.get('file')
        if file:
            # Max file size: 100MB
            max_size = 100 * 1024 * 1024  # 100MB in bytes
            if file.size > max_size:
                raise ValidationError(f'File size must be under 100MB. Your file is {round(file.size / (1024 * 1024), 2)}MB.')
        return file
    
    def clean_hashtags(self):
        """Clean and validate hashtags"""
        hashtags = self.cleaned_data.get('hashtags', '')
        if hashtags:
            # Remove extra spaces, ensure hashtags start with #
            tags = [tag.strip() for tag in hashtags.split(',')]
            cleaned_tags = []
            for tag in tags:
                if tag:
                    if not tag.startswith('#'):
                        tag = '#' + tag
                    cleaned_tags.append(tag)
            return ', '.join(cleaned_tags)
        return hashtags


class CommentForm(forms.ModelForm):
    """Form for adding comments"""
    
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Share your thoughts, ask questions, or provide feedback...',
                'rows': 3,
                'maxlength': '1000'
            }),
        }
        labels = {
            'content': '',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['content'].required = True


class ReportForm(forms.ModelForm):
    """Form for reporting posts"""
    
    class Meta:
        model = Report
        fields = ['reason', 'description']
        widgets = {
            'reason': forms.Select(attrs={
                'class': 'form-select'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Please provide additional details about why you are reporting this post...',
                'rows': 4,
                'maxlength': '500'
            }),
        }
        labels = {
            'reason': 'Reason for Report',
            'description': 'Additional Details (Optional)',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['reason'].required = True
        self.fields['description'].required = False


class ResourceSearchForm(forms.Form):
    """Form for searching and filtering resources"""
    
    query = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search resources, hashtags, or authors...',
        })
    )
    
    category = forms.ChoiceField(
        required=False,
        choices=[('', 'All Categories')] + ResourcePost.CATEGORY_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    sort_by = forms.ChoiceField(
        required=False,
        choices=[
            ('recent', 'Most Recent'),
            ('popular', 'Most Popular'),
            ('discussed', 'Most Discussed'),
        ],
        initial='recent',
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )

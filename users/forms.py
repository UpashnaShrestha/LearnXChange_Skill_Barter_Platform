from django import forms
from .models import UserProfile, Skill


class UserProfileForm(forms.ModelForm):
    skills_to_learn = forms.ModelMultipleChoiceField(
        queryset=Skill.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        help_text="Select skills you want to learn"
    )
    
    skills_to_teach = forms.ModelMultipleChoiceField(
        queryset=Skill.objects.all(),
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
            'profile_picture': forms.URLInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add form-control class to all skill checkboxes
        self.fields['skills_to_learn'].widget.attrs.update({'class': 'form-check-input'})
        self.fields['skills_to_teach'].widget.attrs.update({'class': 'form-check-input'})

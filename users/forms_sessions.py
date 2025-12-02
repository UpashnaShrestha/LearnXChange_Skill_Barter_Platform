"""
Forms for Learning Session Scheduler
"""
from datetime import datetime

from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.db.models import Q
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

from .models_sessions import LearningSession
from .models import Match

class LearningSessionForm(forms.ModelForm):

    class Meta:
        model = LearningSession
        fields = ['participant', 'topic', 'description', 'date', 'start_time', 'end_time']
        widgets = {
            'participant': forms.Select(attrs={'class': 'form-select'}),
            'topic': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'start_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'end_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

        # Filter participants to only matched users
        if user and user.is_authenticated:
            try:
                matched_user_ids = Match.objects.filter(
                    Q(sender=user, status='accepted') |
                    Q(receiver=user, status='accepted')
                ).values_list('sender_id', 'receiver_id')

                matched_users = set()
                for s, r in matched_user_ids:
                    if s != user.id:
                        matched_users.add(s)
                    if r != user.id:
                        matched_users.add(r)

                UserModel = get_user_model()
                self.fields['participant'].queryset = UserModel.objects.filter(id__in=matched_users)

                if not matched_users:
                    self.fields['participant'].widget.attrs['disabled'] = True
                    self.fields['participant'].help_text = _("You must match with users first.")
            except Exception as e:
                # Log the error and disable the participant field
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Error initializing LearningSessionForm: {str(e)}")
                self.fields['participant'].widget.attrs['disabled'] = True
                self.fields['participant'].help_text = _("Error loading available users. Please try again later.")

    def save(self, commit=True):
        if not self.user or not self.user.is_authenticated:
            raise ValidationError(_("You must be logged in to create a session."))
            
        session = super().save(commit=False)
        session.creator = self.user
        
        if commit:
            try:
                session.full_clean()  # Run model validation
                session.save()
            except ValidationError as e:
                raise ValidationError(_("Error saving session: %(error)s") % {'error': str(e)})
            except Exception as e:
                import logging
                logging.getLogger(__name__).error(f"Error saving session: {str(e)}")
                raise ValidationError(_("An error occurred while saving the session. Please try again."))
                
        return session

    # ---------------------
    # VALIDATION
    # ---------------------

    def clean_date(self):
        date = self.cleaned_data.get("date")
        if date and date < timezone.now().date():
            raise ValidationError("Cannot schedule a session in the past.")
        return date

    def clean(self):
        cleaned_data = super().clean()
        
        date = cleaned_data.get("date")
        start = cleaned_data.get("start_time")
        end = cleaned_data.get("end_time")
        participant = cleaned_data.get("participant")
        
        # If we have validation errors from other fields, don't proceed
        if self.errors:
            return cleaned_data

        if not (date and start and end and participant):
            return cleaned_data

        # Create timezone-aware datetime objects for comparison
        tz = timezone.get_current_timezone()
        start_dt = timezone.make_aware(datetime.combine(date, start), tz)
        end_dt = timezone.make_aware(datetime.combine(date, end), tz)
        now = timezone.now()

        # End after start
        if end_dt <= start_dt:
            raise ValidationError("End time must be after the start time.")

        # Duration check (max 4 hours)
        duration = end_dt - start_dt
        if duration.total_seconds() > 4 * 3600:  # 4 hours in seconds
            raise ValidationError("Session duration cannot exceed 4 hours.")

        # No scheduling in the past
        if start_dt < now:
            raise ValidationError("Cannot schedule sessions in the past.")

        # No self-scheduling
        if participant == self.user:
            raise ValidationError("You cannot schedule a session with yourself.")

        # Time conflict check
        from django.db.models import Q
        
        # Get all sessions that could conflict
        conflicts = LearningSession.objects.filter(
            date=date,
            status="upcoming"
        ).filter(
            Q(creator=self.user) | Q(participant=self.user) |
            Q(creator=participant) | Q(participant=participant)
        )

        if self.instance.pk:
            conflicts = conflicts.exclude(pk=self.instance.pk)

        for session in conflicts:
            session_start = timezone.make_aware(
                datetime.combine(session.date, session.start_time), tz
            )
            session_end = timezone.make_aware(
                datetime.combine(session.date, session.end_time), tz
            )
            
            # Check for time overlap
            if (start_dt < session_end and end_dt > session_start):
                raise ValidationError(
                    f"Time conflict with existing session: "
                    f"{session.topic} ({session.start_time.strftime('%I:%M %p')} - {session.end_time.strftime('%I:%M %p')})"
                )

        return cleaned_data

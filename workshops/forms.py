from django import forms

from .models import Workshop, WorkshopProposal


class WorkshopForm(forms.ModelForm):
    """Form for creating and updating workshop records with client & server validation."""

    class Meta:
        model = Workshop
        fields = (
            'title',
            'speaker_name',
            'speaker_email',
            'session_date',
            'start_time',
            'end_time',
            'venue',
            'seat_limit',
            'status',
            'description',
        )
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Applied Machine Learning Lab', 'minlength': 3}),
            'speaker_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Dr. Priya Nair', 'minlength': 2}),
            'speaker_email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'speaker@university.edu'}),
            'session_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'venue': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'CS Seminar Hall 201'}),
            'seat_limit': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 1000}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'minlength': 15, 'placeholder': 'Describe topics, prerequisites, and hands-on outcomes...'}),
        }


class WorkshopProposalForm(forms.ModelForm):
    """Form for submitting validated workshop proposals."""

    class Meta:
        model = WorkshopProposal
        fields = (
            'proposed_title',
            'speaker_name',
            'speaker_email',
            'proposed_date',
            'duration_hours',
            'venue',
            'expected_seats',
            'description',
        )
        widgets = {
            'proposed_title': forms.TextInput(attrs={'class': 'form-control', 'minlength': 3, 'placeholder': 'Proposed workshop title'}),
            'speaker_name': forms.TextInput(attrs={'class': 'form-control', 'minlength': 2, 'placeholder': 'Speaker full name'}),
            'speaker_email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'speaker@domain.edu'}),
            'proposed_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'duration_hours': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5', 'min': '0.5', 'max': '12.0'}),
            'venue': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Suggested lab or auditorium'}),
            'expected_seats': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 1000}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'minlength': 15, 'placeholder': 'Outline the workshop agenda and target audience...'}),
        }

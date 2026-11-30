from datetime import datetime, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class Workshop(models.Model):
    """Departmental workshop or seminar session managed via Django ORM."""

    STATUS_UPCOMING = 'upcoming'
    STATUS_ONGOING = 'ongoing'
    STATUS_COMPLETED = 'completed'
    STATUS_CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (STATUS_UPCOMING, 'Upcoming'),
        (STATUS_ONGOING, 'Ongoing'),
        (STATUS_COMPLETED, 'Completed'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    title = models.CharField(max_length=200)
    speaker_name = models.CharField(max_length=150)
    speaker_email = models.EmailField()
    session_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    venue = models.CharField(max_length=200)
    seat_limit = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(1000)]
    )
    description = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_UPCOMING,
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='workshops',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['session_date', 'start_time']

    def __str__(self):
        return f'{self.title} ({self.session_date})'

    @property
    def duration_hours(self):
        if self.start_time and self.end_time:
            start_dt = datetime.combine(self.session_date or timezone.localdate(), self.start_time)
            end_dt = datetime.combine(self.session_date or timezone.localdate(), self.end_time)
            diff = end_dt - start_dt
            return round(diff.total_seconds() / 3600, 2)
        return 0

    def clean(self):
        errors = {}
        if not self.title or len(self.title.strip()) < 3:
            errors['title'] = 'Workshop title must be at least 3 characters long.'
        if not self.speaker_name or len(self.speaker_name.strip()) < 2:
            errors['speaker_name'] = 'Speaker name must be at least 2 characters long.'
        if not self.venue or len(self.venue.strip()) < 2:
            errors['venue'] = 'Venue must be at least 2 characters long.'
        if not self.description or len(self.description.strip()) < 15:
            errors['description'] = 'Description must be at least 15 characters long.'

        if self.session_date and self.status == self.STATUS_UPCOMING:
            if self.session_date < timezone.localdate():
                errors['session_date'] = 'Upcoming workshop date cannot be in the past.'

        if self.start_time and self.end_time:
            base_date = self.session_date or timezone.localdate()
            start_dt = datetime.combine(base_date, self.start_time)
            end_dt = datetime.combine(base_date, self.end_time)
            if end_dt <= start_dt:
                errors['end_time'] = 'End time must be after start time.'
            elif (end_dt - start_dt) > timedelta(hours=12):
                errors['end_time'] = 'Workshop duration cannot exceed 12 hours in a single session.'

        if errors:
            raise ValidationError(errors)


class WorkshopProposal(models.Model):
    """Validated workshop proposal submitted by participants or faculty."""

    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending Review'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    proposed_title = models.CharField(max_length=200)
    speaker_name = models.CharField(max_length=150)
    speaker_email = models.EmailField()
    proposed_date = models.DateField()
    duration_hours = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        validators=[MinValueValidator(Decimal('0.5')), MaxValueValidator(Decimal('12.0'))],
    )
    venue = models.CharField(max_length=200)
    expected_seats = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(1000)]
    )
    description = models.TextField()
    submitted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='workshop_proposals',
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Proposal: {self.proposed_title}'

    def clean(self):
        errors = {}
        if not self.proposed_title or len(self.proposed_title.strip()) < 3:
            errors['proposed_title'] = 'Proposed title must be at least 3 characters long.'
        if not self.speaker_name or len(self.speaker_name.strip()) < 2:
            errors['speaker_name'] = 'Speaker name must be at least 2 characters long.'
        if not self.venue or len(self.venue.strip()) < 2:
            errors['venue'] = 'Preferred venue must be specified.'
        if not self.description or len(self.description.strip()) < 15:
            errors['description'] = 'Proposal description must be at least 15 characters long.'
        if self.proposed_date and self.proposed_date < timezone.localdate():
            errors['proposed_date'] = 'Proposed session date cannot be in the past.'
        if errors:
            raise ValidationError(errors)

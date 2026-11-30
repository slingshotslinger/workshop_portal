from django.contrib.auth.models import User
from django.db import models

from .validators import validate_image_file


class UserProfile(models.Model):
    """Extended profile for workshop portal participants and coordinators."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    profile_image = models.ImageField(
        upload_to='profile_images/',
        blank=True,
        null=True,
        validators=[validate_image_file],
    )
    department = models.CharField(max_length=120, default='Computer Science')
    bio = models.TextField(max_length=500, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.user.username} Profile'

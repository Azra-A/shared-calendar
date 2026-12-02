from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)

    class Meta:
        ordering = ['username']

    def __str__(self):
        return self.username


class UserProfile(models.Model):
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    bio = models.TextField(
        max_length=300,
        blank=True
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True
    )
    timezone = models.CharField(
        max_length=50,
        default='Europe/Sofia'
    )
    email_notifications = models.BooleanField(
        default=True
    )

    class Meta:
        ordering = ['user__username']

    def __str__(self):
        return f"{self.user.username}'s Profile"

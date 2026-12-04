from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinLengthValidator
from django.db import models


class Tag(models.Model):
    name = models.CharField(
        max_length=30,
        unique=True,
        validators=[MinLengthValidator(2)],
    )

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Event(models.Model):
    title = models.CharField(
        max_length=120,
        validators=[MinLengthValidator(3)],
    )
    description = models.TextField(
        blank=True,
    )
    location = models.CharField(
        max_length=150,
        blank=True,
    )
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    calendar = models.ForeignKey(
        'calendars.SharedCalendar',
        on_delete=models.CASCADE,
        related_name='events',
    )
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_events',
    )
    tags = models.ManyToManyField(
        Tag,
        related_name='events',
        blank=True,
    )

    class Meta:
        ordering = ['start_time']

    def __str__(self):
        return f"{self.title} ({self.calendar.title})"

    def clean(self):
        super().clean()
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValidationError({'end_time': 'End time must be after the start time.'})

    @property
    def going_count(self):
        return self.rsvps.filter(response='going').count()

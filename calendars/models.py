from django.conf import settings
from django.core.validators import MinLengthValidator, RegexValidator
from django.db import models


class Category(models.Model):
    class ColorChoices(models.TextChoices):
        GREEN = 'green', 'Green'
        YELLOW = 'yellow', 'Yellow'
        BLUE = 'blue', 'Blue'
        RED = 'red', 'Red'
        GRAY = 'gray', 'Gray'

    name = models.CharField(max_length=50, unique=True)
    color = models.CharField(
        max_length=20,
        choices=ColorChoices.choices,
        default=ColorChoices.GREEN,
    )

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class SharedCalendar(models.Model):
    title = models.CharField(
        max_length=100,
        validators=[MinLengthValidator(3)],
    )
    description = models.TextField(
        blank=True
    )
    is_public = models.BooleanField(
        default=False
    )
    is_featured = models.BooleanField(
        default=False
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='owned_calendars',
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='calendars',
    )
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='joined_calendars',
        blank=True,
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def member_count(self):
        return self.members.count()

    @property
    def upcoming_events_count(self):
        from django.utils import timezone
        return self.events.filter(start_time__gte=timezone.now()).count()

from django.conf import settings
from django.db import models


class CalendarInvitation(models.Model):
    class StatusChoices(models.TextChoices):
        PENDING = 'pending', 'Pending'
        ACCEPTED = 'accepted', 'Accepted'
        DECLINED = 'declined', 'Declined'

    calendar = models.ForeignKey(
        'calendars.SharedCalendar',
        on_delete=models.CASCADE,
        related_name='invitations',
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_invitations',
    )
    invitee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='received_invitations',
    )
    status = models.CharField(
        max_length=10,
        choices=StatusChoices.choices,
        default=StatusChoices.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['calendar', 'invitee'],
                name='unique_calendar_invitation',
            )
        ]

    def __str__(self):
        return f"Invite for {self.invitee} to {self.calendar}"


class RSVP(models.Model):
    class ResponseChoices(models.TextChoices):
        GOING = 'going', 'Going'
        MAYBE = 'maybe', 'Maybe'
        NOT_GOING = 'not_going', 'Not Going'

    event = models.ForeignKey(
        'events.Event',
        on_delete=models.CASCADE,
        related_name='rsvps',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='event_rsvps',
    )
    response = models.CharField(
        max_length=10,
        choices=ResponseChoices.choices,
        default=ResponseChoices.GOING,
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        constraints = [
            models.UniqueConstraint(
                fields=['event', 'user'],
                name='unique_event_rsvp',
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.event} ({self.response})"
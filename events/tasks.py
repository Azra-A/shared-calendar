from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from events.models import Event


@shared_task
def send_upcoming_event_reminders():
    now = timezone.now()
    upcoming_events = Event.objects.filter(
        start_time__gte=now,
        start_time__lte=now + timedelta(hours=24),
    ).select_related('calendar', 'calendar__owner').prefetch_related('calendar__members')

    sent_count = 0
    for event in upcoming_events:
        recipients = set(event.calendar.members.all())
        recipients.add(event.calendar.owner)

        for user in recipients:
            profile = getattr(user, 'profile', None)
            if not user.email or not profile or not profile.email_notifications:
                continue

            send_mail(
                subject=f'Upcoming Event Reminder: {event.title}',
                message=(
                    f'Hi {user.username},\n\n'
                    f'Reminder: "{event.title}" on calendar "{event.calendar.title}" '
                    f'starts at {event.start_time:%Y-%m-%d %H:%M}.'
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=True,
            )
            sent_count += 1

    return sent_count
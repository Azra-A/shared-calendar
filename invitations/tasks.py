from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from invitations.models import CalendarInvitation


@shared_task
def send_invitation_email(invitation_id):
    invitation = CalendarInvitation.objects.select_related('calendar', 'sender', 'invitee').filter(pk=invitation_id).first()
    if not invitation or not invitation.invitee.email:
        return

    subject = f"Invitation to join {invitation.calendar.title}"
    message = (
        f"Hi {invitation.invitee.username},\n\n"
        f"{invitation.sender.username} invited you to join the calendar "
        f"'{invitation.calendar.title}' on SharedCalendar.\n"
        f"Log in to accept or decline the invitation."
    )
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[invitation.invitee.email],
        fail_silently=True,
    )


@shared_task
def cleanup_old_declined_invitations():
    cutoff = timezone.now() - timedelta(days=30)
    deleted_count, _ = CalendarInvitation.objects.filter(
        status=CalendarInvitation.StatusChoices.DECLINED,
        created_at__lt=cutoff,
    ).delete()
    return f"Deleted {deleted_count} old declined invitations."


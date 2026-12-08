from django.test import TestCase, Client
from datetime import timedelta
from django.core import mail
from django.db import IntegrityError
from django.urls import reverse
from django.utils import timezone

from accounts.models import CustomUser
from calendars.models import SharedCalendar
from invitations.forms import InvitationForm
from invitations.models import CalendarInvitation
from invitations.tasks import cleanup_old_declined_invitations, send_invitation_email


class InvitationModelAndFormTests(TestCase):
    def setUp(self):
        self.sender = CustomUser.objects.create_user(
            username='inv_sender',
            email='sender@example.com',
            password='pAssw0rd1234',
        )
        self.invitee = CustomUser.objects.create_user(
            username='inv_invitee',
            email='invitee@example.com',
            password='pAssw0rd1234',
        )
        self.calendar = SharedCalendar.objects.create(
            title='Private Club',
            owner=self.sender,
        )

    def test_invitationForm_whenNonExistentUsername__shouldReturnFalse(self):
        form = InvitationForm(data={'invitee_username': 'ghost_user'})

        is_valid = form.is_valid()

        self.assertFalse(is_valid)

    def test_calendarInvitation_whenDuplicateCalendarAndInvitee__shouldRaiseError(self):
        CalendarInvitation.objects.create(
            calendar=self.calendar,
            sender=self.sender,
            invitee=self.invitee,
        )

        with self.assertRaises(IntegrityError):
            CalendarInvitation.objects.create(
                calendar=self.calendar,
                sender=self.sender,
                invitee=self.invitee,
            )


class InvitationViewAndTaskTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.sender = CustomUser.objects.create_user(
            username='task_sender',
            email='task_sender@example.com',
            password='pAssw0rd1234',
        )
        self.invitee = CustomUser.objects.create_user(
            username='task_invitee',
            email='task_invitee@example.com',
            password='pAssw0rd1234',
        )
        self.calendar = SharedCalendar.objects.create(
            title='Dev Team Calendar',
            owner=self.sender,
        )

    def test_invitationRespondView_whenAccepted__shouldAddInviteeToCalendarMembers(self):
        invitation = CalendarInvitation.objects.create(
            calendar=self.calendar,
            sender=self.sender,
            invitee=self.invitee,
        )
        self.client.force_login(self.invitee)
        url = reverse('invitation-respond', kwargs={'pk': invitation.pk, 'action': 'accept'})

        response = self.client.post(url)
        invitation.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(invitation.status, CalendarInvitation.StatusChoices.ACCEPTED)
        self.assertIn(self.invitee, self.calendar.members.all())

    def test_sendInvitationEmailTask_whenCalled__shouldSendEmailToInvitee(self):
        invitation = CalendarInvitation.objects.create(
            calendar=self.calendar,
            sender=self.sender,
            invitee=self.invitee,
        )

        send_invitation_email(invitation.pk)

        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Dev Team Calendar', mail.outbox[0].subject)
        self.assertEqual(mail.outbox[0].to, ['task_invitee@example.com'])

    def test_cleanupOldDeclinedInvitationsTask_whenCalled__shouldDeleteOnlyOldDeclined(self):
        old_declined = CalendarInvitation.objects.create(
            calendar=self.calendar,
            sender=self.sender,
            invitee=self.invitee,
            status=CalendarInvitation.StatusChoices.DECLINED,
        )
        CalendarInvitation.objects.filter(pk=old_declined.pk).update(
            created_at=timezone.now() - timedelta(days=35)
        )

        other_user = CustomUser.objects.create_user(
            username='recent_invitee',
            email='recent@example.com',
            password='pAssw0rd1234',
        )
        recent_declined = CalendarInvitation.objects.create(
            calendar=self.calendar,
            sender=self.sender,
            invitee=other_user,
            status=CalendarInvitation.StatusChoices.DECLINED,
        )

        cleanup_old_declined_invitations()

        self.assertFalse(CalendarInvitation.objects.filter(pk=old_declined.pk).exists())
        self.assertTrue(CalendarInvitation.objects.filter(pk=recent_declined.pk).exists())

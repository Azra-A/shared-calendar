from django.test import TestCase, Client
from datetime import timedelta
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone

from accounts.models import CustomUser
from calendars.models import SharedCalendar
from events.models import Event


class EventModelTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='event_creator',
            email='creator@example.com',
            password='pAssw0rd1234',
        )
        self.calendar = SharedCalendar.objects.create(
            title='Project Calendar',
            is_public=True,
            owner=self.user,
        )

    def test_eventClean_whenEndTimeBeforeStartTime__shouldRaiserror(self):
        start = timezone.now() + timedelta(hours=3)
        end = timezone.now() + timedelta(hours=1)
        event = Event(
            title='Invalid Event',
            start_time=start,
            end_time=end,
            calendar=self.calendar,
            creator=self.user,
        )

        with self.assertRaises(ValidationError):
            event.full_clean()

    def test_eventClean_whenEndTimeAfterStartTime__shouldPassValidation(self):
        start = timezone.now() + timedelta(hours=1)
        end = timezone.now() + timedelta(hours=3)
        event = Event(
            title='Valid Workshop',
            start_time=start,
            end_time=end,
            calendar=self.calendar,
            creator=self.user,
        )

        event.full_clean()
        event.save()

        self.assertIsNotNone(event.pk)


class EventViewsAndAPITests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(
            username='event_host',
            email='host@example.com',
            password='pAssw0rd1234',
        )
        self.calendar = SharedCalendar.objects.create(
            title='Community Events',
            is_public=True,
            owner=self.user,
        )
        now = timezone.now()
        self.event = Event.objects.create(
            title='Django Meetup',
            start_time=now + timedelta(days=1),
            end_time=now + timedelta(days=1, hours=2),
            calendar=self.calendar,
            creator=self.user,
        )

    def test_eventListView_whenGetRequest__shouldReturn200(self):
        url = reverse('event-list')

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

    def test_eventApiDetailView_whenGetRequest__shouldReturnEventJson(self):
        url = reverse('api-event-detail', kwargs={'pk': self.event.pk})

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['title'], 'Django Meetup')

    def test_eventCreateView_whenLoggedInNonMember__shouldReturn403(self):
        outsider = CustomUser.objects.create_user(
            username='outsider',
            email='outsider@example.com',
            password='pAssw0rd1234',
        )
        private_cal = SharedCalendar.objects.create(
            title='Members Only',
            is_public=False,
            owner=self.user,
        )
        self.client.force_login(outsider)
        url = reverse('event-create', kwargs={'calendar_pk': private_cal.pk})

        response = self.client.get(url)

        self.assertEqual(response.status_code, 403)

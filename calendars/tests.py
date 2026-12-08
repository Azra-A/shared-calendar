from django.test import TestCase, Client
from datetime import timedelta
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone

from accounts.models import CustomUser
from calendars.forms import CalendarEditForm
from calendars.models import Category, SharedCalendar
from events.models import Event


class SharedCalendarModelTests(TestCase):
    def setUp(self):
        self.owner = CustomUser.objects.create_user(
            username='cal_owner',
            email='owner@example.com',
            password='pAssw0rd1234',
        )

    def test_sharedCalendar_whenTitleTooShort__shouldRaiseValidationError(self):
        calendar = SharedCalendar(title='Ab', owner=self.owner)

        with self.assertRaises(ValidationError):
            calendar.full_clean()

    def test_sharedCalendar_upcomingEventsCount__shouldCountOnlyFutureEvents(self):
        calendar = SharedCalendar.objects.create(title='Study Schedule', owner=self.owner)
        now = timezone.now()
        Event.objects.create(
            title='Past Lecture',
            start_time=now - timedelta(days=2),
            end_time=now - timedelta(days=2, hours=-1),
            calendar=calendar,
            creator=self.owner,
        )
        Event.objects.create(
            title='Upcoming Exam',
            start_time=now + timedelta(days=1),
            end_time=now + timedelta(days=1, hours=2),
            calendar=calendar,
            creator=self.owner,
        )

        upcoming_count = calendar.upcoming_events_count

        self.assertEqual(upcoming_count, 1)


class CalendarFormTests(TestCase):
    def test_calendarEditForm_whenInitialized__shouldDisableOwnerUsernameField(self):
        owner = CustomUser.objects.create_user(
            username='form_owner',
            email='form_owner@example.com',
            password='pAssw0rd1234',
        )
        calendar = SharedCalendar.objects.create(title='Team Hub', owner=owner)

        form = CalendarEditForm(instance=calendar)

        self.assertTrue(form.fields['owner_username'].disabled)


class CalendarViewsAndAPITests(TestCase):
    def setUp(self):
        self.client = Client()
        self.owner = CustomUser.objects.create_user(
            username='view_owner',
            email='view_owner@example.com',
            password='pAssw0rd1234',
        )
        self.other_user = CustomUser.objects.create_user(
            username='intruder',
            email='intruder@example.com',
            password='pAssw0rd1234',
        )
        self.category = Category.objects.create(
            name='University',
            color=Category.ColorChoices.RED
        )
        self.calendar = SharedCalendar.objects.create(
            title='Public Team Calendar',
            is_public=True,
            owner=self.owner,
            category=self.category,
        )

    def test_calendarApiListView_whenGetRequest__shouldReturn200WithData(self):
        url = reverse('api-calendar-list')

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

    def test_calendarDetailView_whenPrivateCalendarAndAnonymous__shouldReturn404(self):
        private_cal = SharedCalendar.objects.create(
            title='Private Group',
            is_public=False,
            owner=self.owner,
        )
        url = reverse('calendar-detail', kwargs={'pk': private_cal.pk})

        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)

    def test_calendarApiListView_whenAnonymous__shouldHidePrivateCalendars(self):
        SharedCalendar.objects.create(
            title='Secret Schedule',
            is_public=False,
            owner=self.owner,
        )
        url = reverse('api-calendar-list')

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Secret Schedule')

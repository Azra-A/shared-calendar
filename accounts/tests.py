from django.test import TestCase, Client
from django.urls import reverse

from accounts.forms import RegisterForm, ProfileEditForm
from accounts.models import CustomUser, UserProfile


class RegisterFormTests(TestCase):
    def test_registerForm_whenValidData__shouldReturnTrue(self):
        form_data = {
            'username': 'sofia_dev',
            'email': 'sofia@example.com',
            'password1': 'pAssw0rd1234',
            'password2': 'pAssw0rd1234',
        }

        form = RegisterForm(data=form_data)

        self.assertTrue(form.is_valid())

    def test_registerForm_whenDuplicateEmail__shouldReturnFalse(self):
        CustomUser.objects.create_user(
            username='existing_user',
            email='duplicate@example.com',
            password='pAssw0rd1234',
        )
        form_data = {
            'username': 'new_user',
            'email': 'duplicate@example.com',
            'password1': 'pAssw0rd1234',
            'password2': 'pAssw0rd1234',
        }

        form = RegisterForm(data=form_data)

        self.assertFalse(form.is_valid())


class ProfileEditFormTests(TestCase):
    def test_profileEditForm_whenInitialized__shouldHaveDisabledUsernameField(self):
        user = CustomUser.objects.create_user(
            username='azra_test',
            email='azra_test@example.com',
            password='pAssw0rd1234',
        )
        profile, _ = UserProfile.objects.get_or_create(user=user)

        form = ProfileEditForm(instance=profile)

        self.assertTrue(form.fields['username'].disabled)


class AccountViewsTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(
            username='member_one',
            email='member1@example.com',
            password='pAssw0rd1234',
        )
        UserProfile.objects.get_or_create(user=self.user)

    def test_profileDetailView_whenAnonymousUser__shouldRedirectToLogin(self):
        url = reverse('profile-detail')

        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_profileDetailView_whenAuthenticatedUser__shouldReturn200(self):
        self.client.force_login(self.user)
        url = reverse('profile-detail')

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

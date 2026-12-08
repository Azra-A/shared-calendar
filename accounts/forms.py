from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from accounts.models import CustomUser, UserProfile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
        error_messages={'unique': 'An account with this email already exists.'},
    )

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'email')
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Choose a username'}),
        }
        help_texts = {
            'username': 'Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.',
        }


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'Enter your username'}),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter your password'}),
    )


class ProfileEditForm(forms.ModelForm):
    username = forms.CharField(disabled=True, required=False, label='Username')
    email = forms.EmailField(
        required=True,
        label='Email',
        widget=forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
    )

    class Meta:
        model = UserProfile
        fields = ('username', 'email', 'bio', 'city', 'avatar', 'email_notifications')
        labels = {
            'bio': 'About You',
            'city': 'City',
            'avatar': 'Profile Picture',
            'email_notifications': 'Receive email reminders for upcoming events',
        }
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tell your group a bit about yourself...'}),
            'city': forms.TextInput(attrs={'placeholder': 'e.g., Varna'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user_id:
            self.fields['username'].initial = self.instance.user.username
            self.fields['email'].initial = self.instance.user.email

    def clean_email(self):
        email = self.cleaned_data['email'].strip()
        qs = CustomUser.objects.filter(email__iexact=email)
        if self.instance and self.instance.user_id:
            qs = qs.exclude(pk=self.instance.user_id)
        if qs.exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.email = self.cleaned_data['email']
        if commit:
            user.save(update_fields=['email'])
            profile.save()
        return profile

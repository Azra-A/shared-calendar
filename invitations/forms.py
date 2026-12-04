from django import forms

from accounts.models import CustomUser
from invitations.models import CalendarInvitation, RSVP


class InvitationForm(forms.ModelForm):
    invitee_username = forms.CharField(
        label='Username to Invite',
        widget=forms.TextInput(attrs={'placeholder': 'Enter exact username'}),
    )

    class Meta:
        model = CalendarInvitation
        fields = ('invitee_username',)

    def clean_invitee_username(self):
        username = self.cleaned_data['invitee_username']
        try:
            user = CustomUser.objects.get(username=username)
        except CustomUser.DoesNotExist:
            raise forms.ValidationError('No user found with that username.')
        self.cleaned_data['invitee_user'] = user
        return username


class RSVPForm(forms.ModelForm):
    class Meta:
        model = RSVP
        fields = ('response',)
        widgets = {
            'response': forms.Select(attrs={'class': 'form-select'}),
        }

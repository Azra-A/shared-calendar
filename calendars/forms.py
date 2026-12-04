from django import forms
from calendars.models import SharedCalendar


class CalendarCreateForm(forms.ModelForm):
    class Meta:
        model = SharedCalendar
        fields = ('title', 'description', 'category', 'city', 'is_public')
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g., SoftUni Study Group'}),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'What is this calendar for?'}),
            'city': forms.TextInput(attrs={'placeholder': 'Optional city (e.g., Varna)'}),
        }


class CalendarEditForm(forms.ModelForm):
    owner_username = forms.CharField(disabled=True, required=False, label='Calendar Owner')

    class Meta:
        model = SharedCalendar
        fields = ('owner_username', 'title', 'description', 'category', 'city', 'is_public')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.owner_id:
            self.fields['owner_username'].initial = self.instance.owner.username

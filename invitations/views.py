from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, CreateView, DeleteView

from calendars.models import SharedCalendar
from events.views import get_accessible_events
from invitations.forms import InvitationForm, RSVPForm
from invitations.models import CalendarInvitation, RSVP
from invitations.tasks import send_invitation_email


class InvitationListView(LoginRequiredMixin, ListView):
    model = CalendarInvitation
    template_name = 'invitations/invitation-list.html'
    context_object_name = 'invitations'

    def get_queryset(self):
        return CalendarInvitation.objects.filter(invitee=self.request.user, status='pending')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['sent_invitations'] = CalendarInvitation.objects.filter(sender=self.request.user)
        return context


class InvitationCreateView(LoginRequiredMixin, CreateView):
    model = CalendarInvitation
    form_class = InvitationForm
    template_name = 'invitations/invitation-create.html'

    def dispatch(self, request, *args, **kwargs):
        self.calendar = get_object_or_404(SharedCalendar, pk=kwargs['calendar_pk'], owner=request.user)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        invitee = form.cleaned_data['invitee_user']
        invitation, created = CalendarInvitation.objects.get_or_create(
            calendar=self.calendar,
            invitee=invitee,
            defaults={'sender': self.request.user},
        )
        if created:
            send_invitation_email.delay(invitation.id)
        return redirect('calendar-detail', pk=self.calendar.pk)


class InvitationDeleteView(LoginRequiredMixin, DeleteView):
    model = CalendarInvitation
    template_name = 'invitations/invitation-delete.html'
    success_url = reverse_lazy('invitation-list')

    def get_queryset(self):
        return CalendarInvitation.objects.filter(sender=self.request.user)


class InvitationRespondView(LoginRequiredMixin, View):
    def post(self, request, pk, action):
        invitation = get_object_or_404(CalendarInvitation, pk=pk, invitee=request.user, status='pending')
        if action == 'accept':
            invitation.status = 'accepted'
            invitation.save()
            invitation.calendar.members.add(request.user)
        elif action == 'decline':
            invitation.status = 'declined'
            invitation.save()
        else:
            return HttpResponseBadRequest('Invalid invitation action.')
        return redirect('invitation-list')


class RSVPSubmitView(LoginRequiredMixin, View):
    def post(self, request, event_pk):
        event = get_object_or_404(get_accessible_events(request.user), pk=event_pk)
        rsvp, _ = RSVP.objects.get_or_create(event=event, user=request.user)
        form = RSVPForm(request.POST, instance=rsvp)
        if form.is_valid():
            form.save()
        return redirect('event-detail', pk=event.pk)

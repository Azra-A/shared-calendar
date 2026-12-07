from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from rest_framework import generics, permissions

from calendars.models import SharedCalendar
from common.mixins import OwnerRequiredMixin
from common.permissions import IsCreatorOrReadOnly
from events.forms import EventForm
from events.models import Event
from events.serializers import EventSerializer
from invitations.forms import RSVPForm
from invitations.models import RSVP


class EventListView(ListView):
    model = Event
    template_name = 'events/event-list.html'
    context_object_name = 'events'
    paginate_by = 10

    def get_queryset(self):
        return Event.objects.filter(calendar__is_public=True).order_by('start_time')


class EventDetailView(DetailView):
    model = Event
    template_name = 'events/event-detail.html'
    context_object_name = 'event'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            existing_rsvp = RSVP.objects.filter(event=self.object, user=self.request.user).first()
            context['rsvp_form'] = RSVPForm(instance=existing_rsvp)
            context['user_rsvp'] = existing_rsvp
        return context


class EventCreateView(LoginRequiredMixin, CreateView):
    model = Event
    form_class = EventForm
    template_name = 'events/event-create.html'

    def dispatch(self, request, *args, **kwargs):
        self.calendar = get_object_or_404(SharedCalendar, pk=kwargs['calendar_pk'])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.calendar = self.calendar
        form.instance.creator = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('calendar-detail', kwargs={'pk': self.calendar.pk})


class EventUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = Event
    form_class = EventForm
    template_name = 'events/event-edit.html'
    owner_field = 'creator'

    def get_success_url(self):
        return reverse_lazy('event-detail', kwargs={'pk': self.object.pk})


class EventDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = Event
    template_name = 'events/event-delete.html'
    owner_field = 'creator'

    def get_success_url(self):
        return reverse_lazy('calendar-detail', kwargs={'pk': self.object.calendar.pk})


# API
class EventListCreateAPIView(generics.ListCreateAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)


class EventDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsCreatorOrReadOnly]



from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from rest_framework import generics, permissions

from calendars.forms import CalendarCreateForm, CalendarEditForm
from calendars.models import Category, SharedCalendar
from calendars.serializers import SharedCalendarSerializer
from common.mixins import OwnerRequiredMixin, OwnerOrModeratorRequiredMixin
from common.permissions import IsOwnerOrReadOnly


def get_accessible_calendars(user):
    public_qs = SharedCalendar.objects.filter(is_public=True)
    if user.is_authenticated:
        owned_qs = SharedCalendar.objects.filter(owner=user)
        member_qs = SharedCalendar.objects.filter(members=user)
        return (public_qs | owned_qs | member_qs).distinct()
    return public_qs


class CalendarListView(ListView):
    model = SharedCalendar
    template_name = 'calendars/calendar-list.html'
    context_object_name = 'calendars'
    paginate_by = 9

    def get_queryset(self):
        qs = SharedCalendar.objects.filter(is_public=True)

        category_id = self.request.GET.get('category')
        query = self.request.GET.get('q')
        city_filter = self.request.GET.get('city')

        if category_id:
            qs = qs.filter(category_id=category_id)
        if query:
            qs = qs.filter(title__icontains=query)
        if city_filter and self.request.user.is_authenticated:
            profile = getattr(self.request.user, 'profile', None)
            if profile and profile.city:
                qs = qs.filter(owner__profile__city__iexact=profile.city)

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context


class CalendarDetailView(DetailView):
    model = SharedCalendar
    template_name = 'calendars/calendar-detail.html'
    context_object_name = 'calendar'

    def get_queryset(self):
        return get_accessible_calendars(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['events'] = self.object.events.order_by('start_time')
        return context


class CalendarCreateView(LoginRequiredMixin, CreateView):
    model = SharedCalendar
    form_class = CalendarCreateForm
    template_name = 'calendars/calendar-create.html'
    success_url = reverse_lazy('calendar-list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        self.object.members.add(self.request.user)
        return response


class CalendarUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = SharedCalendar
    form_class = CalendarEditForm
    template_name = 'calendars/calendar-edit.html'

    def get_success_url(self):
        return reverse_lazy('calendar-detail', kwargs={'pk': self.object.pk})


class CalendarDeleteView(LoginRequiredMixin, OwnerOrModeratorRequiredMixin, DeleteView):
    model = SharedCalendar
    template_name = 'calendars/calendar-delete.html'
    success_url = reverse_lazy('calendar-list')
    moderator_permission = 'calendars.delete_sharedcalendar'


# API
class CalendarListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = SharedCalendarSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return get_accessible_calendars(self.request.user)

    def perform_create(self, serializer):
        calendar = serializer.save(owner=self.request.user)
        calendar.members.add(self.request.user)


class CalendarDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = SharedCalendarSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    def get_queryset(self):
        return get_accessible_calendars(self.request.user)

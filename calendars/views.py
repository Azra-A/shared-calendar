from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from calendars.forms import CalendarCreateForm, CalendarEditForm
from calendars.models import Category, SharedCalendar
from common.mixins import OwnerRequiredMixin


class CalendarListView(ListView):
    model = SharedCalendar
    template_name = 'calendars/calendar_list.html'
    context_object_name = 'calendars'
    paginate_by = 9

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            qs = SharedCalendar.objects.filter(
                Q(is_public=True) | Q(owner=user) | Q(members=user)
            ).distinct()
        else:
            qs = SharedCalendar.objects.filter(is_public=True)

        category_id = self.request.GET.get('category')
        query = self.request.GET.get('q')
        if category_id:
            qs = qs.filter(category_id=category_id)
        if query:
            qs = qs.filter(Q(title__icontains=query) | Q(description__icontains=query))
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context


class CalendarDetailView(DetailView):
    model = SharedCalendar
    template_name = 'calendars/calendar_detail.html'
    context_object_name = 'calendar'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['events'] = self.object.events.order_by('start_time')
        return context


class CalendarCreateView(LoginRequiredMixin, CreateView):
    model = SharedCalendar
    form_class = CalendarCreateForm
    template_name = 'calendars/calendar_form.html'
    success_url = reverse_lazy('calendar-list')

    def get_initial(self):
        initial = super().get_initial()
        profile = getattr(self.request.user, 'profile', None)
        if profile and profile.city:
            initial['city'] = profile.city
        return initial

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        self.object.members.add(self.request.user)
        return response


class CalendarUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = SharedCalendar
    form_class = CalendarEditForm
    template_name = 'calendars/calendar_form.html'

    def get_success_url(self):
        return reverse_lazy('calendar-detail', kwargs={'pk': self.object.pk})


class CalendarDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = SharedCalendar
    template_name = 'calendars/calendar_confirm_delete.html'
    success_url = reverse_lazy('calendar-list')

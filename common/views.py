from django.shortcuts import render
from django.utils import timezone
from django.views.generic import TemplateView

from calendars.models import SharedCalendar
from events.models import Event


class HomeView(TemplateView):
    template_name = 'common/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['featured_calendars'] = SharedCalendar.objects.filter(is_public=True)[:6]
        context['upcoming_events'] = Event.objects.filter(
            calendar__is_public=True,
            start_time__gte=timezone.now(),
        ).order_by('start_time')[:5]

        if self.request.user.is_authenticated and getattr(self.request.user, 'profile', None) and self.request.user.profile.city:
            context['local_calendars'] = SharedCalendar.objects.filter(
                is_public=True,
                owner__profile__city__iexact=self.request.user.profile.city,
            )[:4]
        return context


def custom_404(request, exception):
    return render(request, 'errors/404.html', status=404)


def custom_500(request):
    return render(request, 'errors/500.html', status=500)


def custom_403(request, exception):
    return render(request, 'errors/403.html', status=403)


from django.urls import path

from calendars.views import CalendarListCreateAPIView, CalendarDetailAPIView
from calendars.views import CalendarListView, CalendarCreateView, CalendarDetailView, CalendarUpdateView, CalendarDeleteView

urlpatterns = [
    path('', CalendarListView.as_view(), name='calendar-list'),
    path('create/', CalendarCreateView.as_view(), name='calendar-create'),
    path('<int:pk>/', CalendarDetailView.as_view(), name='calendar-detail'),
    path('<int:pk>/edit/', CalendarUpdateView.as_view(), name='calendar-edit'),
    path('<int:pk>/delete/', CalendarDeleteView.as_view(), name='calendar-delete'),
    path('api/', CalendarListCreateAPIView.as_view(), name='api-calendar-list'),
    path('api/<int:pk>/', CalendarDetailAPIView.as_view(), name='api-calendar-detail'),
]
from django.urls import path

from events.views import EventListCreateAPIView, EventDetailAPIView
from events.views import EventListView, EventCreateView, EventDetailView, EventUpdateView, EventDeleteView

urlpatterns = [
    path('', EventListView.as_view(), name='event-list'),
    path('calendar/<int:calendar_pk>/create/', EventCreateView.as_view(), name='event-create'),
    path('<int:pk>/', EventDetailView.as_view(), name='event-detail'),
    path('<int:pk>/edit/', EventUpdateView.as_view(), name='event-edit'),
    path('<int:pk>/delete/', EventDeleteView.as_view(), name='event-delete'),
    path('api/', EventListCreateAPIView.as_view(), name='api-event-list'),
    path('api/<int:pk>/', EventDetailAPIView.as_view(), name='api-event-detail'),
]
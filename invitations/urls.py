from django.urls import path
from invitations.views import InvitationListView, InvitationCreateView, InvitationRespondView, RSVPSubmitView, InvitationDeleteView

urlpatterns = [
    path('', InvitationListView.as_view(), name='invitation-list'),
    path('calendar/<int:calendar_pk>/send/', InvitationCreateView.as_view(), name='invitation-send'),
    path('<int:pk>/delete/', InvitationDeleteView.as_view(), name='invitation-delete'),
    path('<int:pk>/<str:action>/', InvitationRespondView.as_view(), name='invitation-respond'),
    path('rsvp/<int:event_pk>/', RSVPSubmitView.as_view(), name='rsvp-submit'),
]
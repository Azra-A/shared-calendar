from django.contrib import admin
from invitations.models import CalendarInvitation, RSVP


@admin.register(CalendarInvitation)
class CalendarInvitationAdmin(admin.ModelAdmin):
    list_display = ('calendar', 'sender', 'invitee', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('calendar__title', 'invitee__username')


@admin.register(RSVP)
class RSVPAdmin(admin.ModelAdmin):
    list_display = ('event', 'user', 'response', 'updated_at')
    list_filter = ('response',)
    search_fields = ('event__title', 'user__username')
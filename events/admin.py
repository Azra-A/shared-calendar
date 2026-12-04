from django.contrib import admin
from events.models import Event, Tag


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'calendar', 'creator', 'start_time', 'end_time')
    list_filter = ('calendar', 'tags')
    search_fields = ('title', 'description', 'location')

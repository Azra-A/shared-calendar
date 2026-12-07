from rest_framework import serializers

from calendars.models import SharedCalendar
from events.serializers import EventSerializer


class SharedCalendarSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source='owner.username')
    events = EventSerializer(many=True, read_only=True)

    class Meta:
        model = SharedCalendar
        fields = [
            'id',
            'title',
            'description',
            'category',
            'is_public',
            'owner',
            'events',
        ]

from django.contrib import admin
from calendars.models import Category, SharedCalendar


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'color_hex')
    search_fields = ('name',)


@admin.register(SharedCalendar)
class SharedCalendarAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'category', 'is_public', 'is_featured', 'created_at')
    list_filter = ('is_public', 'is_featured', 'category')
    search_fields = ('title', 'description', 'owner__username')

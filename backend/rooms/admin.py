from django.contrib import admin
from .models import Room


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('code', 'room_type', 'capacity')
    list_filter = ('room_type',)
    search_fields = ('code',)


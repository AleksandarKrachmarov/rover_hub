from django.contrib import admin

from core.models import Announcement

@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ['title', 'short_content', 'is_active', 'created_at']
    search_fields = ['title']
    list_filter = ['is_active', 'created_at']
    list_editable = ['is_active']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']

    @admin.display(description='content')
    def short_content(self, obj):
        if obj.content:
            return obj.content if len(obj.content) < 40 else f'{obj.content[:40]}...'
        return '-'


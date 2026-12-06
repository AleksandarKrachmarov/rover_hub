from django.contrib import admin

from components.models import Component


@admin.register(Component)
class ComponentAdmin(admin.ModelAdmin):
    list_display = ['name', 'short_description', 'manufacturer', 'has_photo', 'category', 'created_at']
    search_fields = ['name', 'description', 'manufacturer']
    list_filter = ['category', 'created_at']
    ordering = ['name']
    readonly_fields = ['created_at']

    @admin.display(description='description')
    def short_description(self, obj):
        if obj.description:
            return obj.description if len(obj.description) < 40 else f'{obj.description[:40]}...'
        return '-'

    @admin.display(boolean=True, description='photo')
    def has_photo(self, obj):
        return bool(obj.photo)


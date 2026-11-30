from django.contrib import admin

from build_logs.models import BuildLog


@admin.register(BuildLog)
class BuildLogAdmin(admin.ModelAdmin):
    list_display = ['title', 'short_description', 'author', 'project', 'has_photo', 'created_at']
    search_fields = ['title', 'description', 'author__username', 'project__name']
    list_filter = ['author', 'project', 'created_at']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']

    @admin.display(description='description')
    def short_description(self, obj):
        if obj.description:
            return obj.description if len(obj.description) < 40 else f'{obj.description[:40]}...'
        return '-'

    @admin.display(boolean=True, description='photo')
    def has_photo(self, obj):
        return bool(obj.photo)

from django.contrib import admin

from projects.models import Tag, Project, ProjectComponent, BuildLog


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    search_fields = ['name']
    prepopulated_fields = {'slug': ['name']}

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'short_description', 'status', 'has_cover_image', 'creator', 'created_at']
    search_fields = ['name', 'description', 'creator__username', 'tags__name']
    list_filter = ['status', 'creator', 'tags', 'created_at']
    filter_horizontal = ['tags']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at', 'updated_at']

    @admin.display(description='description')
    def short_description(self, obj):
        if obj.description:
            return obj.description if len(obj.description) < 40 else f'{obj.description[:40]}...'
        return '-'

    @admin.display(boolean=True, description='cover_image')
    def has_cover_image(self, obj):
        return bool(obj.cover_image)

@admin.register(ProjectComponent)
class ProjectComponentAdmin(admin.ModelAdmin):
    list_display = ['project', 'component', 'quantity']
    search_fields = ['project__name', 'component__name']
    list_filter = ['project', 'component__category']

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

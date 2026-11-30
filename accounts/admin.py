from django.contrib import admin

from accounts.models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'has_avatar', 'short_bio']
    search_fields = ['user__username', 'user__email']
    list_filter = ['user__is_active']

    @admin.display(boolean=True, description='Avatar')
    def has_avatar(self, obj):
        return bool(obj.avatar)

    @admin.display(description='Bio')
    def short_bio(self, obj):
        if obj.bio:
            return obj.bio if len(obj.bio) < 40 else f'{obj.bio[:40]}...'
        return '-'
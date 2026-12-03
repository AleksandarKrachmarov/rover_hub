from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    @property
    def role(self):
        groups = [group.name for group in self.user.groups.all()]
        if "Moderators" in groups:
            return "Moderator"
        return "Roboticist"

    def __str__(self):
        return f'{self.user.username} Profile'
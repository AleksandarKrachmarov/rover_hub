from django.conf.global_settings import AUTH_USER_MODEL
from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch.dispatcher import receiver

from accounts.models import UserProfile


@receiver(post_save, sender=AUTH_USER_MODEL)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

    roboticist_group, _ = Group.objects.get_or_create(name='Roboticists')
    instance.groups.add(roboticist_group)

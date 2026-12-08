from django.contrib.auth.mixins import UserPassesTestMixin
from django.shortcuts import get_object_or_404

from projects.models import Project


class ProjectOwnerMixin(UserPassesTestMixin):
    def test_func(self):
        project = self.get_object()
        return project.creator == self.request.user

class ProjectChildOwnerMixin(UserPassesTestMixin):
    def get_project(self):
        if 'project_pk' in self.kwargs:
            return get_object_or_404(Project, pk=self.kwargs['project_pk'])
        return self.get_object().project

    def test_func(self):
        return self.get_project().creator == self.request.user

class OwnerOrModeratorDeleteMixin(UserPassesTestMixin):
    moderator_permission = None
    owner_field = 'creator'

    def test_func(self):
        obj = self.get_object()
        user = self.request.user
        owner = getattr(obj, self.owner_field, None)

        is_owner = owner == user
        is_moderator = (
            user.is_superuser or
            (self.moderator_permission and user.has_perm(self.moderator_permission)) or
            user.groups.filter(name='Moderators').exists()
        )

        return is_owner or is_moderator
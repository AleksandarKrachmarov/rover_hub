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
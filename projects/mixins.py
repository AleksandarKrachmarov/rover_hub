from django.contrib.auth.mixins import UserPassesTestMixin

class ProjectOwnerMixin(UserPassesTestMixin):
    def test_func(self):
        project = self.get_object()
        return project.creator == self.request.user

class ProjectCreatorBuildLogMixin(UserPassesTestMixin):
    def test_func(self):
        return self.get_object().project.creator == self.request.user
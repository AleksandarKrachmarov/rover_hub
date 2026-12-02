from django.shortcuts import render
from django.views.generic.list import ListView

from core.models import Announcement
from projects.models import Project


class HomeView(ListView):
    model = Announcement
    template_name = 'core/home.html'
    context_object_name = 'announcements'

    def get_queryset(self):
        return Announcement.objects.filter(is_active=True)[:5]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['projects_count'] = Project.objects.count()
        return context
from django.contrib.auth import get_user_model
from django.http import request
from django.shortcuts import render
from django.views.generic import ListView, DetailView

from projects.models import Project, Tag

User = get_user_model()


class ProjectListView(ListView):
    model = Project
    template_name = 'projects/projects_list.html'
    context_object_name = 'projects'
    paginate_by = 9

    SORT_OPTIONS = {
        'newest': '-created_at',
        'oldest': 'created_at',
        'name_asc': 'name',
        'name_desc': '-name',
    }


    def get_queryset(self):
        queryset = Project.objects.select_related('creator').prefetch_related('tags')
        queryset = self.filter(queryset)
        queryset = self.sort(queryset)
        return queryset

    def filter(self, queryset):
        search = self.request.GET.get('search', '').strip()
        status = self.request.GET.get('status', '').strip()
        creator = self.request.GET.get('creator', '').strip()
        tag = self.request.GET.get('tag', '').strip()

        if search:
            queryset = queryset.filter(name__icontains=search)

        if status:
            queryset = queryset.filter(status=status)

        if creator:
            queryset = queryset.filter(creator__username=creator)

        if tag:
            queryset = queryset.filter(tags__slug=tag)

        return queryset.distinct()

    def sort(self, queryset):
        sort_key = self.request.GET.get('sort', 'newest').strip()
        ordering = self.SORT_OPTIONS.get(sort_key, '-created_at')

        return queryset.order_by(ordering)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        query_params = self.request.GET.copy()

        context.update({
            'total_projects_count': Project.objects.count(),
            'shown_projects_count': context['paginator'].count,
            'statuses': Project.Status.choices,
            'creators': User.objects.filter(projects__isnull=False).distinct().order_by('username'),
            'tags': Tag.objects.all().order_by('name'),
            'current_search': self.request.GET.get('search', '').strip(),
            'selected_status': self.request.GET.get('status', '').strip(),
            'selected_creator': self.request.GET.get('creator', '').strip(),
            'selected_tag': self.request.GET.get('tag', '').strip(),
            'selected_sort': self.request.GET.get('sort', 'newest').strip(),
            'str_query': query_params.urlencode(),
        })

        return context


class ProjectDetailView(DetailView):
    model = Project
    template_name = 'projects/project_detail.html'
    context_object_name = 'project'

    def get_queryset(self):
        queryset = (Project.objects
                    .select_related('creator')
                    .prefetch_related('tags', 'projectcomponent_set__component', 'logs__author'))

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        project = self.object
        user = self.request.user

        context['user_is_owner'] = user.is_authenticated and project.creator == user

        return context
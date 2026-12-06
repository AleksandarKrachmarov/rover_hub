from typing import Any

from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from projects.forms import ProjectForm, BuildLogForm
from projects.mixins import ProjectOwnerMixin, ProjectCreatorBuildLogMixin
from projects.models import Project, Tag, BuildLog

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
        query_params.pop('page', None)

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

class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_create_and_update.html'

    def form_valid(self, form):
        form.instance.creator = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('projects:project_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create Project'
        context['submit_text'] = 'Create Project'

        return context

class ProjectUpdateView(LoginRequiredMixin, ProjectOwnerMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_create_and_update.html'

    def get_success_url(self):
        return reverse_lazy('projects:project_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Edit Project'
        context['submit_text'] = 'Save Changes'

        return context

class ProjectDeleteView(LoginRequiredMixin, ProjectOwnerMixin, DeleteView):
    model = Project
    template_name = 'projects/project_delete.html'
    success_url = reverse_lazy('projects:projects_list')


class BuildLogDetailView(DetailView):
    model = BuildLog
    template_name = 'projects/build_log_detail.html'
    context_object_name = 'build_log'

    def get_queryset(self):
        queryset = BuildLog.objects.select_related('project', 'project__creator', 'author')
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        log = self.object
        context['user_is_owner'] = user.is_authenticated and log.author == user

        return context

class BuildLogCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = BuildLog
    form_class = BuildLogForm
    template_name = 'projects/build_log_create_and_update.html'

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.project = get_object_or_404(Project, pk=kwargs['project_pk'])

    def test_func(self):
        return self.project.creator == self.request.user

    def form_valid(self, form):
        form.instance.project = self.project
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['project'] = self.project
        context['title'] = 'Create Build Log'
        context['submit_text'] = 'Create Build Log'

        return context

    def get_success_url(self):
        return reverse_lazy('projects:build_log_detail', kwargs={'pk': self.object.pk})

class BuildLogUpdateView(LoginRequiredMixin, ProjectCreatorBuildLogMixin, UpdateView):
    model = BuildLog
    form_class = BuildLogForm
    template_name = 'projects/build_log_create_and_update.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['project'] = self.object.project
        context['title'] = 'Edit Build Log'
        context['submit_text'] = 'Save Changes'

        return context

    def get_success_url(self):
        return reverse_lazy('projects:build_log_detail', kwargs={'pk': self.object.pk})

class BuildLogDeleteView(LoginRequiredMixin, ProjectCreatorBuildLogMixin, DeleteView):
    model = BuildLog
    template_name = 'projects/build_log_delete.html'

    def get_success_url(self):
        return reverse_lazy('projects:project_detail', kwargs={'pk': self.object.project.pk})
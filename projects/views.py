from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.utils import timezone
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from projects.forms import ProjectForm, BuildLogForm, ProjectComponentForm
from projects.mixins import ProjectOwnerMixin, ProjectChildOwnerMixin, OwnerOrModeratorDeleteMixin
from projects.models import Project, Tag, BuildLog, ProjectComponent
from projects.report_generator import generate_project_report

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

        context['report_url'] = None
        context['report_updated'] = None
        if context['user_is_owner']:
            filename = f'project_{project.pk}_report.json'
            report_path = Path(settings.MEDIA_ROOT) / 'project_reports' / filename
            if report_path.is_file():
                context['report_url'] = f'{settings.MEDIA_URL}project_reports/{filename}'
                context['report_updated'] = datetime.fromtimestamp(
                    report_path.stat().st_mtime, tz=timezone.get_current_timezone()
                )

        return context

class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_create_and_update.html'

    def form_valid(self, form):
        form.instance.creator = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('projects:project_detail', kwargs={'pk': self.object.pk})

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
        return reverse('projects:project_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Edit Project'
        context['submit_text'] = 'Save Changes'

        return context

class ProjectDeleteView(LoginRequiredMixin, OwnerOrModeratorDeleteMixin, DeleteView):
    model = Project
    template_name = 'projects/project_delete.html'
    moderator_permission = 'projects.delete_project'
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

class BuildLogCreateView(LoginRequiredMixin, ProjectChildOwnerMixin, CreateView):
    model = BuildLog
    form_class = BuildLogForm
    template_name = 'projects/build_log_create_and_update.html'

    def form_valid(self, form):
        form.instance.project = self.get_project()
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['project'] = self.get_project()
        context['title'] = 'Create Build Log'
        context['submit_text'] = 'Create Build Log'

        return context

    def get_success_url(self):
        return reverse('projects:build_log_detail', kwargs={'pk': self.object.pk})

class BuildLogUpdateView(LoginRequiredMixin, ProjectChildOwnerMixin, UpdateView):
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
        return reverse('projects:build_log_detail', kwargs={'pk': self.object.pk})

class BuildLogDeleteView(LoginRequiredMixin, OwnerOrModeratorDeleteMixin, DeleteView):
    model = BuildLog
    owner_field = 'author'
    moderator_permission = 'projects.delete_buildlog'
    template_name = 'projects/build_log_delete.html'

    def get_success_url(self):
        return reverse('projects:project_detail', kwargs={'pk': self.object.project.pk})


class ProjectComponentCreateView(LoginRequiredMixin,ProjectChildOwnerMixin , CreateView):
    model = ProjectComponent
    form_class = ProjectComponentForm
    template_name = 'projects/project_component_create_and_update.html'

    def form_valid(self, form):
        project = self.get_project()
        component = form.cleaned_data['component']
        quantity = form.cleaned_data['quantity']

        existing = ProjectComponent.objects.filter(project=project, component=component).first()

        if existing:
            existing.quantity += quantity
            existing.save()
            return HttpResponseRedirect(self.get_success_url())

        form.instance.project = project
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['project'] = self.get_project()
        context['title'] = 'Add Component to Project'
        context['submit_text'] = 'Add Component'

        return context

    def get_success_url(self):
        return reverse('projects:project_detail', kwargs={'pk': self.kwargs['project_pk']})

class ProjectComponentUpdateView(LoginRequiredMixin, ProjectChildOwnerMixin, UpdateView):
    model = ProjectComponent
    form_class = ProjectComponentForm
    template_name = 'projects/project_component_create_and_update.html'

    def get_form(self, form_class = None):
        form = super().get_form(form_class)
        form.fields['component'].disabled = True
        return form

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['project'] = self.get_project()
        context['title'] = 'Edit Component Quantity'
        context['submit_text'] = 'Save Changes'

        return context

    def get_success_url(self):
        return reverse('projects:project_detail', kwargs={'pk': self.object.project.pk})

class ProjectComponentDeleteView(LoginRequiredMixin, ProjectChildOwnerMixin, DeleteView):
    model = ProjectComponent
    template_name = 'projects/project_component_delete.html'

    def get_success_url(self):
        return reverse('projects:project_detail', kwargs={'pk': self.object.project.pk})


class GenerateProjectReportView(LoginRequiredMixin, UserPassesTestMixin ,View):
    def dispatch(self, request, *args, **kwargs):
        self.project = get_object_or_404(Project, pk=self.kwargs['pk'])
        return super().dispatch(request, *args, **kwargs)

    def test_func(self):
        return self.project.creator == self.request.user

    def post(self, request, *args, **kwargs):
        components = [
            {
                'name': project_comp.component.name,
                'quantity': project_comp.quantity
            }
            for project_comp in self.project.projectcomponent_set.select_related('component')
        ]

        logs = [
            {
                'title': log.title,
                'description': log.description,
                'author': log.author.username,
                'created_at': log.created_at.isoformat(),
            }
            for log in self.project.logs.all().select_related('author').order_by('-created_at')
        ]

        generate_project_report(self.project.pk, self.project.name, components, logs)

        return redirect('projects:project_detail', pk=self.project.pk)

from django.urls import path

from projects.views import ProjectListView, ProjectDetailView, ProjectCreateView, ProjectUpdateView, \
    ProjectDeleteView, BuildLogDetailView, BuildLogCreateView, BuildLogUpdateView, BuildLogDeleteView, \
    ProjectComponentCreateView, ProjectComponentUpdateView, ProjectComponentDeleteView, GenerateProjectReportView

app_name = 'projects'

urlpatterns = [
    path('', ProjectListView.as_view(), name='projects_list'),
    path('<int:pk>/', ProjectDetailView.as_view(), name='project_detail'),
    path('add/', ProjectCreateView.as_view(), name='project_create'),
    path('<int:pk>/edit/', ProjectUpdateView.as_view(), name='project_update'),
    path('<int:pk>/delete/', ProjectDeleteView.as_view(), name='project_delete'),
    path('logs/<int:pk>/', BuildLogDetailView.as_view(), name='build_log_detail'),
    path('<int:project_pk>/logs/add/', BuildLogCreateView.as_view(), name='build_log_create'),
    path('logs/<int:pk>/edit/', BuildLogUpdateView.as_view(), name='build_log_update'),
    path('logs/<int:pk>/delete/', BuildLogDeleteView.as_view(), name='build_log_delete'),
    path('<int:project_pk>/components/add/', ProjectComponentCreateView.as_view(), name='project_component_add'),
    path('components/<int:pk>/edit', ProjectComponentUpdateView.as_view(), name='project_component_update'),
    path('components/<int:pk>/delete', ProjectComponentDeleteView.as_view(), name='project_component_delete'),
    path('<int:pk>/generate-report/', GenerateProjectReportView.as_view(), name='generate_report'),
]
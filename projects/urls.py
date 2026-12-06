from django.urls import path

from projects.views import ProjectListView, ProjectDetailView, ProjectCreateView, ProjectUpdateView, \
    ProjectDeleteView, BuildLogDetailView, BuildLogCreateView, BuildLogUpdateView, BuildLogDeleteView

app_name = 'projects'

urlpatterns = [
    path('', ProjectListView.as_view(), name='projects_list'),
    path('create/', ProjectCreateView.as_view(), name='project_create'),
    path('<int:pk>/', ProjectDetailView.as_view(), name='project_detail'),
    path('<int:pk>/update/', ProjectUpdateView.as_view(), name='project_update'),
    path('<int:pk>/delete/', ProjectDeleteView.as_view(), name='project_delete'),
    path('logs/<int:pk>/', BuildLogDetailView.as_view(), name='build_log_detail'),
    path('<int:project_pk>/logs/create/', BuildLogCreateView.as_view(), name='build_log_create'),
    path('logs/<int:pk>/update/', BuildLogUpdateView.as_view(), name='build_log_update'),
    path('logs/<int:pk>/delete/', BuildLogDeleteView.as_view(), name='build_log_delete'),
]
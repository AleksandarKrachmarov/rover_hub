from django.urls import path

from projects.views import ProjectListView, ProjectDetailView, ComponentsListView

app_name = 'projects'


urlpatterns = [
    path('', ProjectListView.as_view(), name='projects_list'),
    path('<int:pk>/', ProjectDetailView.as_view(), name='project_detail'),
    path('components/', ComponentsListView.as_view(), name='components_list'),
]
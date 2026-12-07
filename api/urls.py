from django.urls import path

from api.views import ProjectSummaryAPIView

app_name = 'api'

urlpatterns = [
    path('projects/<int:pk>/summary/', ProjectSummaryAPIView.as_view(), name='project_summary'),
]
from django.db.models import Count, Sum, Value
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from api.permissions import IsProjectCreator
from api.serializers import ProjectSummarySerializer
from projects.models import Project


class ProjectSummaryAPIView(APIView):
    permission_classes = (IsAuthenticated, IsProjectCreator)

    def get(self, request, pk):
        queryset = Project.objects.select_related('creator').annotate(
            components_count=Count('projectcomponent', distinct=True),
            total_components_units=Coalesce(Sum('projectcomponent__quantity'), Value(0)),
            logs_count=Count('logs', distinct=True),
        )

        project = get_object_or_404(queryset, pk=pk)

        self.check_object_permissions(request, project)
        serializer = ProjectSummarySerializer(project)

        return Response(serializer.data)
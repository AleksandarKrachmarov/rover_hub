from rest_framework import serializers


class ProjectSummarySerializer(serializers.Serializer):
    project_id = serializers.IntegerField(source='id', read_only=True)
    name = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    components_count = serializers.IntegerField(read_only=True)
    total_components_units = serializers.IntegerField(read_only=True)
    logs_count = serializers.IntegerField(read_only=True)
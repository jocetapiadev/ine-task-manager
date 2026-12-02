from rest_framework import serializers
from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "status",
            "category",
            "trend_direction",
            "projected_rate",
            "created_at",
        ]
        read_only_fields = ["category", "trend_direction", "projected_rate", "created_at"]

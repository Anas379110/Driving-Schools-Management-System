from rest_framework import serializers

from .models import Trainee


class TraineeSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source="branch.name", read_only=True)
    required_practical_hours = serializers.ReadOnlyField()

    class Meta:
        model = Trainee
        fields = [
            "id", "branch", "branch_name", "full_name", "phone", "national_id",
            "license_category", "status", "notes", "required_practical_hours", "registered_at",
        ]
        read_only_fields = ["id", "registered_at"]

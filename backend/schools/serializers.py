from rest_framework import serializers

from .models import Branch, Instructor, Vehicle


class BranchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Branch
        fields = ["id", "name", "city", "address", "phone", "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]


class InstructorSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source="branch.name", read_only=True)

    class Meta:
        model = Instructor
        fields = ["id", "branch", "branch_name", "full_name", "phone", "license_categories", "is_active", "hired_at"]
        read_only_fields = ["id"]


class VehicleSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source="branch.name", read_only=True)

    class Meta:
        model = Vehicle
        fields = ["id", "branch", "branch_name", "plate_number", "model", "transmission", "is_active"]
        read_only_fields = ["id"]

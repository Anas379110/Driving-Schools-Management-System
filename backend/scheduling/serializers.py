from datetime import timedelta

from rest_framework import serializers

from .models import Lesson


class LessonSerializer(serializers.ModelSerializer):
    trainee_name = serializers.CharField(source="trainee.full_name", read_only=True)
    instructor_name = serializers.CharField(source="instructor.full_name", read_only=True)
    vehicle_plate = serializers.CharField(source="vehicle.plate_number", read_only=True)

    class Meta:
        model = Lesson
        fields = [
            "id", "branch", "trainee", "trainee_name", "instructor", "instructor_name",
            "vehicle", "vehicle_plate", "kind", "scheduled_start", "duration_minutes",
            "status", "notes", "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate(self, attrs):
        # merge incoming attrs over the existing instance for partial-safe checks
        instance = self.instance
        def val(key):
            return attrs.get(key, getattr(instance, key) if instance else None)

        branch = val("branch")
        trainee = val("trainee")
        instructor = val("instructor")
        vehicle = val("vehicle")
        kind = val("kind")
        start = val("scheduled_start")
        duration = val("duration_minutes") or 60

        errors = {}
        if branch and trainee and trainee.branch_id != branch.id:
            errors["trainee"] = "Trainee belongs to a different branch."
        if branch and instructor and instructor.branch_id != branch.id:
            errors["instructor"] = "Instructor belongs to a different branch."
        if branch and vehicle and vehicle.branch_id != branch.id:
            errors["vehicle"] = "Vehicle belongs to a different branch."
        if kind == "practical" and vehicle is None:
            errors["vehicle"] = "Practical lessons require a vehicle."
        if duration < 15:
            errors["duration_minutes"] = "A lesson is at least 15 minutes."
        if errors:
            raise serializers.ValidationError(errors)

        if branch and start:
            end = start + timedelta(minutes=duration)
            exclude_id = instance.id if instance else None
            if Lesson.overlapping(branch=branch, start=start, end=end, instructor=instructor, exclude_id=exclude_id):
                raise serializers.ValidationError({"instructor": "Instructor already has a lesson in this time window."})
            if vehicle is not None and Lesson.overlapping(branch=branch, start=start, end=end, vehicle=vehicle, exclude_id=exclude_id):
                raise serializers.ValidationError({"vehicle": "Vehicle is already booked in this time window."})
        return attrs

from rest_framework import serializers

from .models import Exam


class ExamSerializer(serializers.ModelSerializer):
    trainee_name = serializers.CharField(source="trainee.full_name", read_only=True)

    class Meta:
        model = Exam
        fields = [
            "id", "branch", "trainee", "trainee_name", "kind", "taken_at",
            "score", "max_score", "passed", "examiner_name", "notes", "created_at",
        ]
        read_only_fields = ["id", "passed", "created_at"]

    def validate(self, attrs):
        branch = attrs.get("branch") or (self.instance.branch if self.instance else None)
        trainee = attrs.get("trainee") or (self.instance.trainee if self.instance else None)
        score = attrs.get("score")
        max_score = attrs.get("max_score") or (self.instance.max_score if self.instance else 100)
        errors = {}
        if branch and trainee and trainee.branch_id != branch.id:
            errors["trainee"] = "Trainee belongs to a different branch."
        if max_score is not None and max_score <= 0:
            errors["max_score"] = "Max score must be positive."
        if score is not None and max_score and (score < 0 or score > max_score):
            errors["score"] = "Score must be between 0 and max score."
        if errors:
            raise serializers.ValidationError(errors)
        return attrs

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from schools.models import Branch, Instructor, Vehicle
from trainees.models import Trainee


class Lesson(models.Model):
    KIND_CHOICES = [("theory", "Theory"), ("practical", "Practical")]
    STATUS_CHOICES = [
        ("scheduled", "Scheduled"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
        ("no_show", "No-show"),
    ]

    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="lessons")
    trainee = models.ForeignKey(Trainee, on_delete=models.CASCADE, related_name="lessons")
    instructor = models.ForeignKey(Instructor, on_delete=models.CASCADE, related_name="lessons")
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True, related_name="lessons")
    kind = models.CharField(max_length=10, choices=KIND_CHOICES, default="practical")
    scheduled_start = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(default=60)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="scheduled")
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-scheduled_start"]

    def __str__(self):
        return f"{self.trainee} @ {self.scheduled_start:%Y-%m-%d %H:%M}"

    @property
    def scheduled_end(self):
        from datetime import timedelta

        return self.scheduled_start + timedelta(minutes=self.duration_minutes)

    def clean(self):
        errors = {}
        if self.trainee_id and self.branch_id and self.trainee.branch_id != self.branch_id:
            errors["trainee"] = "Trainee belongs to a different branch."
        if self.instructor_id and self.branch_id and self.instructor.branch_id != self.branch_id:
            errors["instructor"] = "Instructor belongs to a different branch."
        if self.vehicle_id and self.branch_id and self.vehicle.branch_id != self.branch_id:
            errors["vehicle"] = "Vehicle belongs to a different branch."
        if self.kind == "practical" and self.vehicle_id is None:
            errors["vehicle"] = "Practical lessons require a vehicle."
        if self.duration_minutes and self.duration_minutes < 15:
            errors["duration_minutes"] = "A lesson is at least 15 minutes."
        if errors:
            raise ValidationError(errors)

    @classmethod
    def overlapping(cls, *, branch, start, end, instructor=None, vehicle=None, exclude_id=None):
        """Active (non-cancelled) lessons overlapping the [start, end) window."""
        qs = cls.objects.filter(
            branch=branch,
            status__in=["scheduled", "completed"],
            scheduled_start__lt=end,
        ).exclude(scheduled_start__lte=start - timezone.timedelta(hours=12))
        # filter precise overlap in python for db-agnostic duration math
        result = []
        for lesson in qs:
            if lesson.scheduled_end > start and lesson.scheduled_start < end:
                result.append(lesson)
        if exclude_id:
            result = [l for l in result if l.id != exclude_id]
        if instructor is not None:
            result = [l for l in result if l.instructor_id == instructor.id]
        if vehicle is not None:
            result = [l for l in result if l.vehicle_id == vehicle.id]
        return result

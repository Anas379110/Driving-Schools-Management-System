from django.core.exceptions import ValidationError
from django.db import models

from schools.models import Branch
from trainees.models import Trainee

PASS_THRESHOLD_RATIO = 0.7


class Exam(models.Model):
    KIND_CHOICES = [("theory", "Theory"), ("practical", "Practical")]

    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="exams")
    trainee = models.ForeignKey(Trainee, on_delete=models.CASCADE, related_name="exams")
    kind = models.CharField(max_length=10, choices=KIND_CHOICES)
    taken_at = models.DateField()
    score = models.DecimalField(max_digits=6, decimal_places=2)
    max_score = models.DecimalField(max_digits=6, decimal_places=2, default=100)
    passed = models.BooleanField(default=False)
    examiner_name = models.CharField(max_length=160, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-taken_at"]

    def __str__(self):
        return f"{self.trainee} {self.kind} {self.taken_at}"

    def clean(self):
        errors = {}
        if self.trainee_id and self.branch_id and self.trainee.branch_id != self.branch_id:
            errors["trainee"] = "Trainee belongs to a different branch."
        if self.max_score is not None and self.max_score <= 0:
            errors["max_score"] = "Max score must be positive."
        if self.score is not None and self.max_score and (self.score < 0 or self.score > self.max_score):
            errors["score"] = "Score must be between 0 and max score."
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        if self.max_score and self.max_score > 0:
            self.passed = (self.score / self.max_score) >= PASS_THRESHOLD_RATIO
        super().save(*args, **kwargs)

from django.db import models

from schools.models import Branch


class Trainee(models.Model):
    LICENSE_CATEGORY_CHOICES = [
        ("A", "A - Motorcycle"),
        ("B", "B - Private car"),
        ("C", "C - Light truck"),
        ("D", "D - Heavy vehicle"),
    ]
    STATUS_CHOICES = [
        ("active", "Active"),
        ("suspended", "Suspended"),
        ("graduated", "Graduated"),
        ("withdrawn", "Withdrawn"),
    ]
    # default practical hours required per license category before readiness
    REQUIRED_PRACTICAL_HOURS = {"A": 20, "B": 30, "C": 35, "D": 40}

    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="trainees")
    full_name = models.CharField(max_length=160)
    phone = models.CharField(max_length=40, blank=True, default="")
    national_id = models.CharField(max_length=40, unique=True)
    license_category = models.CharField(max_length=1, choices=LICENSE_CATEGORY_CHOICES, default="B")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="active")
    notes = models.TextField(blank=True, default="")
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-registered_at"]

    def __str__(self):
        return self.full_name

    @property
    def required_practical_hours(self):
        return self.REQUIRED_PRACTICAL_HOURS.get(self.license_category, 30)

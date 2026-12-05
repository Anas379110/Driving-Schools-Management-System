from django.db import models


class Branch(models.Model):
    name = models.CharField(max_length=120)
    city = models.CharField(max_length=120, blank=True, default="")
    address = models.CharField(max_length=255, blank=True, default="")
    phone = models.CharField(max_length=40, blank=True, default="")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Instructor(models.Model):
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="instructors")
    full_name = models.CharField(max_length=160)
    phone = models.CharField(max_length=40, blank=True, default="")
    # comma-separated license category codes the instructor may teach, e.g. "B,A"
    license_categories = models.CharField(max_length=60, default="B")
    is_active = models.BooleanField(default=True)
    hired_at = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name


class Vehicle(models.Model):
    TRANSMISSION_CHOICES = [("manual", "Manual"), ("automatic", "Automatic")]

    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="vehicles")
    plate_number = models.CharField(max_length=30, unique=True)
    model = models.CharField(max_length=120, blank=True, default="")
    transmission = models.CharField(max_length=10, choices=TRANSMISSION_CHOICES, default="manual")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["plate_number"]

    def __str__(self):
        return self.plate_number

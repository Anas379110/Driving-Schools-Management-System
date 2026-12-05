from datetime import timedelta

from django.utils import timezone
from rest_framework import generics

from .models import Lesson
from .serializers import LessonSerializer


class LessonListCreateView(generics.ListCreateAPIView):
    queryset = Lesson.objects.select_related("trainee", "instructor", "vehicle")
    serializer_class = LessonSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        p = self.request.query_params
        if p.get("branch"):
            qs = qs.filter(branch_id=p["branch"])
        if p.get("trainee"):
            qs = qs.filter(trainee_id=p["trainee"])
        if p.get("instructor"):
            qs = qs.filter(instructor_id=p["instructor"])
        if p.get("status"):
            qs = qs.filter(status=p["status"])
        if p.get("kind"):
            qs = qs.filter(kind=p["kind"])
        if p.get("date"):
            qs = qs.filter(scheduled_start__date=p["date"])
        if p.get("upcoming") == "true":
            qs = qs.filter(scheduled_start__gte=timezone.now(), status="scheduled")
        return qs


class LessonDetailView(generics.RetrieveUpdateAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer

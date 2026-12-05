from rest_framework import generics

from .models import Exam
from .serializers import ExamSerializer


class ExamListCreateView(generics.ListCreateAPIView):
    queryset = Exam.objects.select_related("trainee")
    serializer_class = ExamSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        p = self.request.query_params
        if p.get("branch"):
            qs = qs.filter(branch_id=p["branch"])
        if p.get("trainee"):
            qs = qs.filter(trainee_id=p["trainee"])
        if p.get("kind"):
            qs = qs.filter(kind=p["kind"])
        if p.get("passed") in ("true", "false"):
            qs = qs.filter(passed=(p["passed"] == "true"))
        return qs


class ExamDetailView(generics.RetrieveUpdateAPIView):
    queryset = Exam.objects.all()
    serializer_class = ExamSerializer

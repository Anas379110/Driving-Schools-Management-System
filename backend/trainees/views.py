from rest_framework import filters, generics

from .models import Trainee
from .serializers import TraineeSerializer


class TraineeListCreateView(generics.ListCreateAPIView):
    queryset = Trainee.objects.select_related("branch")
    serializer_class = TraineeSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["full_name", "phone", "national_id"]

    def get_queryset(self):
        qs = super().get_queryset()
        branch = self.request.query_params.get("branch")
        if branch:
            qs = qs.filter(branch_id=branch)
        status = self.request.query_params.get("status")
        if status:
            qs = qs.filter(status=status)
        category = self.request.query_params.get("license_category")
        if category:
            qs = qs.filter(license_category=category)
        return qs


class TraineeDetailView(generics.RetrieveUpdateAPIView):
    queryset = Trainee.objects.all()
    serializer_class = TraineeSerializer

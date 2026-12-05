from rest_framework import filters, generics

from .models import Branch, Instructor, Vehicle
from .serializers import BranchSerializer, InstructorSerializer, VehicleSerializer


class BranchListCreateView(generics.ListCreateAPIView):
    queryset = Branch.objects.all()
    serializer_class = BranchSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["name", "city"]


class BranchDetailView(generics.RetrieveUpdateAPIView):
    queryset = Branch.objects.all()
    serializer_class = BranchSerializer


class _BranchScopedMixin:
    def get_queryset(self):
        qs = super().get_queryset()
        branch = self.request.query_params.get("branch")
        if branch:
            qs = qs.filter(branch_id=branch)
        active = self.request.query_params.get("active")
        if active in ("true", "false"):
            qs = qs.filter(is_active=(active == "true"))
        return qs


class InstructorListCreateView(_BranchScopedMixin, generics.ListCreateAPIView):
    queryset = Instructor.objects.select_related("branch")
    serializer_class = InstructorSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["full_name", "phone"]


class InstructorDetailView(generics.RetrieveUpdateAPIView):
    queryset = Instructor.objects.all()
    serializer_class = InstructorSerializer


class VehicleListCreateView(_BranchScopedMixin, generics.ListCreateAPIView):
    queryset = Vehicle.objects.select_related("branch")
    serializer_class = VehicleSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["plate_number", "model"]


class VehicleDetailView(generics.RetrieveUpdateAPIView):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerializer

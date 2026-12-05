from django.urls import path

from .views import (
    BranchDetailView,
    BranchListCreateView,
    InstructorDetailView,
    InstructorListCreateView,
    VehicleDetailView,
    VehicleListCreateView,
)

urlpatterns = [
    path("branches", BranchListCreateView.as_view(), name="branch-list"),
    path("branches/<int:pk>", BranchDetailView.as_view(), name="branch-detail"),
    path("instructors", InstructorListCreateView.as_view(), name="instructor-list"),
    path("instructors/<int:pk>", InstructorDetailView.as_view(), name="instructor-detail"),
    path("vehicles", VehicleListCreateView.as_view(), name="vehicle-list"),
    path("vehicles/<int:pk>", VehicleDetailView.as_view(), name="vehicle-detail"),
]

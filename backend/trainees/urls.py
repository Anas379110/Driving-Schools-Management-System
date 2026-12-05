from django.urls import path

from .views import TraineeDetailView, TraineeListCreateView

urlpatterns = [
    path("trainees", TraineeListCreateView.as_view(), name="trainee-list"),
    path("trainees/<int:pk>", TraineeDetailView.as_view(), name="trainee-detail"),
]

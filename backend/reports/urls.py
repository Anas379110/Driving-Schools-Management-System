from django.urls import path

from .views import DashboardView, LessonsCsvView, ReadinessReportView, TraineesCsvView

urlpatterns = [
    path("reports/dashboard", DashboardView.as_view(), name="reports-dashboard"),
    path("reports/readiness", ReadinessReportView.as_view(), name="reports-readiness"),
    path("reports/lessons.csv", LessonsCsvView.as_view(), name="reports-lessons-csv"),
    path("reports/trainees.csv", TraineesCsvView.as_view(), name="reports-trainees-csv"),
]

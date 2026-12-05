from django.urls import path

from .views import LessonDetailView, LessonListCreateView

urlpatterns = [
    path("lessons", LessonListCreateView.as_view(), name="lesson-list"),
    path("lessons/<int:pk>", LessonDetailView.as_view(), name="lesson-detail"),
]

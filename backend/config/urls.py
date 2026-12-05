from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health(_request):
    return JsonResponse({"status": "ok", "service": "drivschool-api"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health/", health),
    path("api/v1/auth/", include("core.auth_urls")),
    path("api/v1/", include("schools.urls")),
    path("api/v1/", include("trainees.urls")),
    path("api/v1/", include("scheduling.urls")),
    path("api/v1/", include("exams.urls")),
    path("api/v1/", include("reports.urls")),
]

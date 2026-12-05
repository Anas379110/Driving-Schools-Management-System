from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient


class CoreTests(TestCase):
    def test_health_is_public(self):
        resp = APIClient().get("/api/v1/health/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["status"], "ok")
        self.assertEqual(resp.json()["service"], "drivschool-api")

    def test_jwt_token_flow(self):
        get_user_model().objects.create_superuser("jwt-admin", "a@example.com", "pass12345")
        client = APIClient()
        resp = client.post("/api/v1/auth/token/", {"username": "jwt-admin", "password": "pass12345"}, format="json")
        self.assertEqual(resp.status_code, 200, resp.content)
        token = resp.json()["access"]
        authed = APIClient()
        authed.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.assertEqual(authed.get("/api/v1/reports/dashboard").status_code, 200)

    def test_business_endpoints_require_auth(self):
        client = APIClient()
        for url in [
            "/api/v1/branches",
            "/api/v1/trainees",
            "/api/v1/lessons",
            "/api/v1/exams",
            "/api/v1/reports/dashboard",
            "/api/v1/reports/readiness",
            "/api/v1/reports/lessons.csv",
            "/api/v1/reports/trainees.csv",
        ]:
            resp = client.get(url)
            self.assertEqual(resp.status_code, 401, f"{url} should require auth, got {resp.status_code}")

    def test_seed_data_command(self):
        from django.core.management import call_command

        call_command("seed_data")
        from schools.models import Branch
        from trainees.models import Trainee
        from scheduling.models import Lesson
        from exams.models import Exam

        self.assertEqual(Branch.objects.count(), 2)
        self.assertEqual(Trainee.objects.count(), 6)
        self.assertEqual(Lesson.objects.filter(status="completed").count(), 6 * 4 + (14 + 18 + 22 + 26 + 14 + 18))
        self.assertEqual(Lesson.objects.filter(status="scheduled").count(), 12)
        self.assertEqual(Exam.objects.count(), 12)
        # idempotent
        call_command("seed_data")
        self.assertEqual(Branch.objects.count(), 2)

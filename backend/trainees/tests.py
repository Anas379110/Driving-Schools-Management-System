from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from schools.models import Branch

from .models import Trainee


class TraineeTests(TestCase):
    def setUp(self):
        get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345")
        self.client = APIClient()
        token = self.client.post(
            "/api/v1/auth/token/", {"username": "admin", "password": "pass12345"}, format="json"
        ).json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.branch = Branch.objects.create(name="Main")

    def test_create_trainee(self):
        resp = self.client.post(
            "/api/v1/trainees",
            {"branch": self.branch.id, "full_name": "Test Person", "national_id": "N-1", "license_category": "B"},
            format="json",
        )
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(resp.json()["required_practical_hours"], 30)

    def test_required_hours_per_category(self):
        self.assertEqual(Trainee(branch=self.branch, license_category="A").required_practical_hours, 20)
        self.assertEqual(Trainee(branch=self.branch, license_category="D").required_practical_hours, 40)

    def test_national_id_unique(self):
        Trainee.objects.create(branch=self.branch, full_name="One", national_id="N-9")
        resp = self.client.post(
            "/api/v1/trainees", {"branch": self.branch.id, "full_name": "Two", "national_id": "N-9"}, format="json"
        )
        self.assertEqual(resp.status_code, 400)

    def test_status_filter(self):
        Trainee.objects.create(branch=self.branch, full_name="A", national_id="S-1", status="active")
        Trainee.objects.create(branch=self.branch, full_name="G", national_id="S-2", status="graduated")
        resp = self.client.get("/api/v1/trainees?status=graduated")
        self.assertEqual(len(resp.json()["results"]), 1)
        self.assertEqual(resp.json()["results"][0]["full_name"], "G")

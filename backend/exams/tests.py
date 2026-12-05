from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from schools.models import Branch
from trainees.models import Trainee

from .models import Exam


class ExamTests(TestCase):
    def setUp(self):
        get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345")
        self.client = APIClient()
        token = self.client.post(
            "/api/v1/auth/token/", {"username": "admin", "password": "pass12345"}, format="json"
        ).json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.branch = Branch.objects.create(name="Main")
        self.other = Branch.objects.create(name="Other")
        self.trainee = Trainee.objects.create(branch=self.branch, full_name="Tr", national_id="T-1")
        self.today = timezone.now().date().isoformat()

    def test_pass_threshold_70_percent(self):
        resp = self.client.post(
            "/api/v1/exams",
            {"branch": self.branch.id, "trainee": self.trainee.id, "kind": "theory",
             "taken_at": self.today, "score": "70", "max_score": "100"},
            format="json",
        )
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertTrue(resp.json()["passed"])
        resp = self.client.post(
            "/api/v1/exams",
            {"branch": self.branch.id, "trainee": self.trainee.id, "kind": "theory",
             "taken_at": self.today, "score": "69.99", "max_score": "100"},
            format="json",
        )
        self.assertEqual(resp.status_code, 201)
        self.assertFalse(resp.json()["passed"])

    def test_score_bounds(self):
        resp = self.client.post(
            "/api/v1/exams",
            {"branch": self.branch.id, "trainee": self.trainee.id, "kind": "theory",
             "taken_at": self.today, "score": "101", "max_score": "100"},
            format="json",
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("score", resp.json())

    def test_branch_mismatch(self):
        foreign = Trainee.objects.create(branch=self.other, full_name="F", national_id="T-9")
        resp = self.client.post(
            "/api/v1/exams",
            {"branch": self.branch.id, "trainee": foreign.id, "kind": "theory",
             "taken_at": self.today, "score": "80", "max_score": "100"},
            format="json",
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("trainee", resp.json())

    def test_passed_filter(self):
        Exam.objects.create(branch=self.branch, trainee=self.trainee, kind="theory",
                            taken_at=self.today, score=90, max_score=100)
        Exam.objects.create(branch=self.branch, trainee=self.trainee, kind="practical",
                            taken_at=self.today, score=50, max_score=100)
        resp = self.client.get("/api/v1/exams?passed=true")
        self.assertEqual(len(resp.json()["results"]), 1)
        self.assertEqual(resp.json()["results"][0]["kind"], "theory")

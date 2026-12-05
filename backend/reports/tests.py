from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from exams.models import Exam
from scheduling.models import Lesson
from schools.models import Branch, Instructor, Vehicle
from trainees.models import Trainee


class ReportTests(TestCase):
    def setUp(self):
        get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345")
        self.client = APIClient()
        token = self.client.post(
            "/api/v1/auth/token/", {"username": "admin", "password": "pass12345"}, format="json"
        ).json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.branch = Branch.objects.create(name="Main")
        self.instructor = Instructor.objects.create(branch=self.branch, full_name="Ins")
        self.vehicle = Vehicle.objects.create(branch=self.branch, plate_number="P-1")
        self.trainee = Trainee.objects.create(
            branch=self.branch, full_name="Tr", national_id="T-1", license_category="B"
        )

    def _complete_hours(self, hours):
        # space completed practical lessons so they never overlap (2h apart)
        base = timezone.now() - timedelta(days=90)
        n = int(hours)  # 60-minute lessons
        for i in range(n):
            Lesson.objects.create(
                branch=self.branch, trainee=self.trainee, instructor=self.instructor,
                vehicle=self.vehicle, kind="practical",
                scheduled_start=base + timedelta(hours=2 * i), duration_minutes=60,
                status="completed",
            )

    def test_dashboard_keys(self):
        resp = self.client.get("/api/v1/reports/dashboard")
        self.assertEqual(resp.status_code, 200, resp.content)
        data = resp.json()
        for key in ["trainees_total", "instructors_active", "lessons_today", "upcoming_lessons", "exam_pass_rate_30d"]:
            self.assertIn(key, data)
        self.assertEqual(data["trainees_total"], 1)

    def test_readiness_requires_hours_and_passes(self):
        self._complete_hours(30)  # exactly required for category B
        # no exams yet -> not ready
        resp = self.client.get(f"/api/v1/reports/readiness?trainee={self.trainee.id}")
        data = resp.json()
        self.assertTrue(data["hours_met"])
        self.assertFalse(data["ready_for_license"])
        # pass theory + practical
        today = timezone.now().date()
        Exam.objects.create(branch=self.branch, trainee=self.trainee, kind="theory",
                            taken_at=today, score=80, max_score=100)
        Exam.objects.create(branch=self.branch, trainee=self.trainee, kind="practical",
                            taken_at=today, score=75, max_score=100)
        data = self.client.get(f"/api/v1/reports/readiness?trainee={self.trainee.id}").json()
        self.assertTrue(data["ready_for_license"])

    def test_readiness_best_exam_score_used(self):
        self._complete_hours(30)
        today = timezone.now().date()
        Exam.objects.create(branch=self.branch, trainee=self.trainee, kind="theory",
                            taken_at=today, score=40, max_score=100)
        Exam.objects.create(branch=self.branch, trainee=self.trainee, kind="theory",
                            taken_at=today, score=85, max_score=100)
        Exam.objects.create(branch=self.branch, trainee=self.trainee, kind="practical",
                            taken_at=today, score=90, max_score=100)
        data = self.client.get(f"/api/v1/reports/readiness?trainee={self.trainee.id}").json()
        self.assertTrue(data["theory_passed"])
        self.assertTrue(data["ready_for_license"])

    def test_lessons_csv(self):
        Lesson.objects.create(
            branch=self.branch, trainee=self.trainee, instructor=self.instructor,
            vehicle=self.vehicle, kind="practical",
            scheduled_start=timezone.now() + timedelta(days=1), duration_minutes=60,
        )
        resp = self.client.get("/api/v1/reports/lessons.csv")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp["Content-Type"], "text/csv; charset=utf-8-sig")
        body = resp.content.decode("utf-8-sig")
        self.assertIn("duration_minutes", body.splitlines()[0])
        self.assertIn("Tr", body)

    def test_trainees_csv(self):
        resp = self.client.get("/api/v1/reports/trainees.csv")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("T-1", resp.content.decode("utf-8-sig"))

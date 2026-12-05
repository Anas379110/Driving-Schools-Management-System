from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from schools.models import Branch, Instructor, Vehicle
from trainees.models import Trainee

from .models import Lesson


class LessonTests(TestCase):
    def setUp(self):
        get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345")
        self.client = APIClient()
        token = self.client.post(
            "/api/v1/auth/token/", {"username": "admin", "password": "pass12345"}, format="json"
        ).json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.branch = Branch.objects.create(name="Main")
        self.other_branch = Branch.objects.create(name="Other")
        self.instructor = Instructor.objects.create(branch=self.branch, full_name="Ins")
        self.vehicle = Vehicle.objects.create(branch=self.branch, plate_number="P-1")
        self.trainee = Trainee.objects.create(branch=self.branch, full_name="Tr", national_id="T-1")
        self.start = timezone.now() + timedelta(days=2)

    def payload(self, **over):
        data = {
            "branch": self.branch.id,
            "trainee": self.trainee.id,
            "instructor": self.instructor.id,
            "vehicle": self.vehicle.id,
            "kind": "practical",
            "scheduled_start": self.start.isoformat(),
            "duration_minutes": 60,
        }
        data.update(over)
        return data

    def test_create_lesson(self):
        resp = self.client.post("/api/v1/lessons", self.payload(), format="json")
        self.assertEqual(resp.status_code, 201, resp.content)

    def test_practical_requires_vehicle(self):
        resp = self.client.post("/api/v1/lessons", self.payload(vehicle=None), format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("vehicle", resp.json())

    def test_theory_needs_no_vehicle(self):
        resp = self.client.post("/api/v1/lessons", self.payload(vehicle=None, kind="theory"), format="json")
        self.assertEqual(resp.status_code, 201, resp.content)

    def test_instructor_overlap_rejected(self):
        self.assertEqual(self.client.post("/api/v1/lessons", self.payload(), format="json").status_code, 201)
        other_vehicle = Vehicle.objects.create(branch=self.branch, plate_number="P-2")
        other_trainee = Trainee.objects.create(branch=self.branch, full_name="T2", national_id="T-2")
        resp = self.client.post(
            "/api/v1/lessons",
            self.payload(vehicle=other_vehicle.id, trainee=other_trainee.id,
                         scheduled_start=(self.start + timedelta(minutes=30)).isoformat()),
            format="json",
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("instructor", resp.json())

    def test_vehicle_overlap_rejected(self):
        self.assertEqual(self.client.post("/api/v1/lessons", self.payload(), format="json").status_code, 201)
        other_instructor = Instructor.objects.create(branch=self.branch, full_name="Ins2")
        other_trainee = Trainee.objects.create(branch=self.branch, full_name="T2", national_id="T-2")
        resp = self.client.post(
            "/api/v1/lessons",
            self.payload(instructor=other_instructor.id, trainee=other_trainee.id,
                         scheduled_start=(self.start + timedelta(minutes=59)).isoformat()),
            format="json",
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("vehicle", resp.json())

    def test_adjacent_lessons_allowed(self):
        self.assertEqual(self.client.post("/api/v1/lessons", self.payload(), format="json").status_code, 201)
        resp = self.client.post(
            "/api/v1/lessons",
            self.payload(scheduled_start=(self.start + timedelta(minutes=60)).isoformat()),
            format="json",
        )
        self.assertEqual(resp.status_code, 201, resp.content)

    def test_cancelled_lesson_frees_slot(self):
        resp = self.client.post("/api/v1/lessons", self.payload(), format="json")
        lid = resp.json()["id"]
        self.client.patch(f"/api/v1/lessons/{lid}", {"status": "cancelled"}, format="json")
        resp = self.client.post("/api/v1/lessons", self.payload(), format="json")
        self.assertEqual(resp.status_code, 201, resp.content)

    def test_branch_mismatch_rejected(self):
        foreign = Trainee.objects.create(branch=self.other_branch, full_name="F", national_id="T-9")
        resp = self.client.post("/api/v1/lessons", self.payload(trainee=foreign.id), format="json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("trainee", resp.json())

    def test_min_duration(self):
        resp = self.client.post("/api/v1/lessons", self.payload(duration_minutes=10), format="json")
        self.assertEqual(resp.status_code, 400)

    def test_upcoming_filter(self):
        Lesson.objects.create(
            branch=self.branch, trainee=self.trainee, instructor=self.instructor,
            vehicle=self.vehicle, kind="practical",
            scheduled_start=timezone.now() - timedelta(days=1), duration_minutes=60, status="completed",
        )
        Lesson.objects.create(
            branch=self.branch, trainee=self.trainee, instructor=self.instructor,
            vehicle=self.vehicle, kind="practical",
            scheduled_start=timezone.now() + timedelta(days=1), duration_minutes=60, status="scheduled",
        )
        resp = self.client.get("/api/v1/lessons?upcoming=true")
        self.assertEqual(len(resp.json()["results"]), 1)

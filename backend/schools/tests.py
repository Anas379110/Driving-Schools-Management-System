from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Branch, Instructor, Vehicle


class SchoolTests(TestCase):
    def setUp(self):
        get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345")
        self.client = APIClient()
        token = self.client.post(
            "/api/v1/auth/token/", {"username": "admin", "password": "pass12345"}, format="json"
        ).json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.branch = Branch.objects.create(name="Main Branch", city="Damascus")

    def test_branch_crud(self):
        resp = self.client.post("/api/v1/branches", {"name": "Second Branch", "city": "Aleppo"}, format="json")
        self.assertEqual(resp.status_code, 201, resp.content)
        bid = resp.json()["id"]
        resp = self.client.patch(f"/api/v1/branches/{bid}", {"is_active": False}, format="json")
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(resp.json()["is_active"])

    def test_instructor_scoped_by_branch(self):
        other = Branch.objects.create(name="Other")
        Instructor.objects.create(branch=self.branch, full_name="Ins A")
        Instructor.objects.create(branch=other, full_name="Ins B")
        resp = self.client.get(f"/api/v1/instructors?branch={self.branch.id}")
        self.assertEqual(len(resp.json()["results"]), 1)
        self.assertEqual(resp.json()["results"][0]["full_name"], "Ins A")

    def test_vehicle_plate_unique(self):
        Vehicle.objects.create(branch=self.branch, plate_number="X-1")
        resp = self.client.post("/api/v1/vehicles", {"branch": self.branch.id, "plate_number": "X-1"}, format="json")
        self.assertEqual(resp.status_code, 400)

    def test_instructor_active_filter(self):
        Instructor.objects.create(branch=self.branch, full_name="Active One", is_active=True)
        Instructor.objects.create(branch=self.branch, full_name="Gone One", is_active=False)
        resp = self.client.get("/api/v1/instructors?active=true")
        self.assertEqual(len(resp.json()["results"]), 1)
        self.assertEqual(resp.json()["results"][0]["full_name"], "Active One")

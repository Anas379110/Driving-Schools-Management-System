"""Deterministic sample data: branches, instructors, vehicles, trainees, lessons, exams."""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from exams.models import Exam
from scheduling.models import Lesson
from schools.models import Branch, Instructor, Vehicle
from trainees.models import Trainee


class Command(BaseCommand):
    help = "Seed deterministic sample data for the driving school system."

    def handle(self, *args, **options):
        if Branch.objects.exists():
            self.stdout.write("Data already seeded; skipping.")
            return

        now = timezone.now()
        b1 = Branch.objects.create(name="Al-Amal Driving School - Damascus", city="Damascus", phone="+963 11 555 1001")
        b2 = Branch.objects.create(name="Al-Amal Driving School - Aleppo", city="Aleppo", phone="+963 21 555 1002")

        instructors = {
            b1: [
                Instructor.objects.create(branch=b1, full_name="Samer Khoury", phone="+963 94 555 1101", license_categories="B"),
                Instructor.objects.create(branch=b1, full_name="Rana Haddad", phone="+963 94 555 1102", license_categories="B,A"),
                Instructor.objects.create(branch=b1, full_name="Fadi Nassar", phone="+963 94 555 1103", license_categories="C,D"),
            ],
            b2: [
                Instructor.objects.create(branch=b2, full_name="Lina Othman", phone="+963 94 555 1104", license_categories="B"),
                Instructor.objects.create(branch=b2, full_name="Omar Saleh", phone="+963 94 555 1105", license_categories="B,C"),
            ],
        }
        vehicles = {
            b1: [
                Vehicle.objects.create(branch=b1, plate_number="DAM-1021", model="Kia Rio 2022", transmission="manual"),
                Vehicle.objects.create(branch=b1, plate_number="DAM-1022", model="Hyundai Accent 2023", transmission="automatic"),
                Vehicle.objects.create(branch=b1, plate_number="DAM-2040", model="Isuzu NPR 2021", transmission="manual"),
            ],
            b2: [
                Vehicle.objects.create(branch=b2, plate_number="ALP-3010", model="Kia Rio 2021", transmission="manual"),
                Vehicle.objects.create(branch=b2, plate_number="ALP-3011", model="Toyota Corolla 2022", transmission="automatic"),
            ],
        }
        trainees = {
            b1: [
                Trainee.objects.create(branch=b1, full_name="Ahmad Hariri", phone="+963 99 555 1201", national_id="DS-0001", license_category="B"),
                Trainee.objects.create(branch=b1, full_name="Maya Akkad", phone="+963 99 555 1202", national_id="DS-0002", license_category="B"),
                Trainee.objects.create(branch=b1, full_name="Hassan Darwish", phone="+963 99 555 1203", national_id="DS-0003", license_category="C"),
                Trainee.objects.create(branch=b1, full_name="Sara Bitar", phone="+963 99 555 1204", national_id="DS-0004", license_category="A"),
            ],
            b2: [
                Trainee.objects.create(branch=b2, full_name="Yousef Najjar", phone="+963 99 555 1205", national_id="DS-0005", license_category="B"),
                Trainee.objects.create(branch=b2, full_name="Dima Khoury", phone="+963 99 555 1206", national_id="DS-0006", license_category="B"),
            ],
        }

        # past completed lessons (spread over the last months) + upcoming scheduled ones
        for branch, tlist in trainees.items():
            ins = instructors[branch]
            veh = vehicles[branch]
            for i, t in enumerate(tlist):
                completed = 14 + (i % 4) * 4  # 14..26 practical lessons
                for j in range(completed):
                    start = now - timedelta(days=90 - j * 3, hours=(i + j) % 6)
                    Lesson.objects.create(
                        branch=branch, trainee=t, instructor=ins[(i + j) % len(ins)],
                        vehicle=veh[(i + j) % len(veh)], kind="practical",
                        scheduled_start=start, duration_minutes=60, status="completed",
                    )
                for j in range(4):
                    start = now - timedelta(days=80 - j * 5, hours=(i + j) % 6)
                    Lesson.objects.create(
                        branch=branch, trainee=t, instructor=ins[(i + j + 1) % len(ins)],
                        kind="theory", scheduled_start=start, duration_minutes=45, status="completed",
                    )
                # upcoming
                for j in range(2):
                    start = now + timedelta(days=j + 1, hours=i + 1)
                    Lesson.objects.create(
                        branch=branch, trainee=t, instructor=ins[(i + j) % len(ins)],
                        vehicle=veh[(i + j) % len(veh)], kind="practical",
                        scheduled_start=start, duration_minutes=60, status="scheduled",
                    )
                # exams: theory passed for most, practical mixed
                Exam.objects.create(
                    branch=branch, trainee=t, kind="theory", taken_at=(now - timedelta(days=20 + i)).date(),
                    score=78 + (i * 4) % 18, max_score=100, examiner_name="Traffic Dept.",
                )
                if i % 2 == 0:
                    Exam.objects.create(
                        branch=branch, trainee=t, kind="practical", taken_at=(now - timedelta(days=10 + i)).date(),
                        score=72 + (i * 6) % 20, max_score=100, examiner_name="Traffic Dept.",
                    )
                else:
                    Exam.objects.create(
                        branch=branch, trainee=t, kind="practical", taken_at=(now - timedelta(days=12 + i)).date(),
                        score=58 + (i * 3) % 8, max_score=100, examiner_name="Traffic Dept.",
                    )
        self.stdout.write(self.style.SUCCESS("Seeded driving school sample data."))

import csv
from datetime import timedelta
from decimal import Decimal

from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from rest_framework.permissions import IsAdminUser
from rest_framework.views import APIView

from exams.models import Exam
from scheduling.models import Lesson
from schools.models import Branch, Instructor, Vehicle
from trainees.models import Trainee


def _completed_practical_minutes(trainee):
    lessons = Lesson.objects.filter(trainee=trainee, kind="practical", status="completed")
    return sum(l.duration_minutes for l in lessons)


def _best_scores(trainee):
    best = {"theory": None, "practical": None}
    for kind in ("theory", "practical"):
        exams = Exam.objects.filter(trainee=trainee, kind=kind)
        best_exam = None
        best_ratio = None
        for e in exams:
            if e.max_score and e.max_score > 0:
                ratio = Decimal(e.score) / Decimal(e.max_score)
                if best_ratio is None or ratio > best_ratio:
                    best_ratio = ratio
                    best_exam = e
        if best_exam is not None:
            best[kind] = {
                "score": str(best_exam.score),
                "max_score": str(best_exam.max_score),
                "passed": best_exam.passed,
                "taken_at": str(best_exam.taken_at),
            }
    return best


def _readiness_payload(trainee):
    completed_minutes = _completed_practical_minutes(trainee)
    completed_hours = round(completed_minutes / 60, 2)
    required_hours = trainee.required_practical_hours
    best = _best_scores(trainee)
    theory_passed = bool(best["theory"] and best["theory"]["passed"])
    practical_passed = bool(best["practical"] and best["practical"]["passed"])
    hours_met = completed_hours >= required_hours
    return {
        "trainee_id": trainee.id,
        "trainee_name": trainee.full_name,
        "license_category": trainee.license_category,
        "status": trainee.status,
        "required_practical_hours": required_hours,
        "completed_practical_hours": completed_hours,
        "hours_met": hours_met,
        "best_theory": best["theory"],
        "best_practical": best["practical"],
        "theory_passed": theory_passed,
        "practical_passed": practical_passed,
        "ready_for_license": hours_met and theory_passed and practical_passed,
    }


class ReadinessReportView(APIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        qs = Trainee.objects.select_related("branch")
        if request.GET.get("trainee"):
            qs = qs.filter(id=request.GET["trainee"])
        if request.GET.get("branch"):
            qs = qs.filter(branch_id=request.GET["branch"])
        payload = [_readiness_payload(t) for t in qs]
        if request.GET.get("trainee") and payload:
            return JsonResponse(payload[0])
        return JsonResponse({"results": payload})


class DashboardView(APIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        branch_id = request.GET.get("branch")
        now = timezone.now()
        today = now.date()
        week_start = today - timedelta(days=today.weekday())
        month_start = today.replace(day=1)

        def scoped(qs, field="branch_id"):
            return qs.filter(**{field: branch_id}) if branch_id else qs

        lessons = scoped(Lesson.objects.all())
        lessons_this_month = lessons.filter(scheduled_start__date__gte=month_start, status="completed")
        practical_minutes_month = sum(
            l.duration_minutes for l in lessons_this_month.filter(kind="practical")
        )
        exams = scoped(Exam.objects.all())
        exams_30d = exams.filter(taken_at__gte=today - timedelta(days=30))
        pass_count = exams_30d.filter(passed=True).count()
        upcoming = (
            lessons.filter(scheduled_start__gte=now, status="scheduled")
            .select_related("trainee", "instructor", "vehicle")
            .order_by("scheduled_start")[:10]
        )
        by_status = {}
        for row in scoped(Trainee.objects.all()).values("status"):
            by_status[row["status"]] = by_status.get(row["status"], 0) + 1

        return JsonResponse(
            {
                "branch": branch_id,
                "trainees_total": scoped(Trainee.objects.all()).count(),
                "trainees_by_status": by_status,
                "instructors_active": scoped(Instructor.objects.filter(is_active=True)).count(),
                "vehicles_active": scoped(Vehicle.objects.filter(is_active=True)).count(),
                "lessons_today": lessons.filter(scheduled_start__date=today).count(),
                "lessons_this_week": lessons.filter(scheduled_start__date__gte=week_start).count(),
                "completed_lessons_this_month": lessons_this_month.count(),
                "practical_hours_this_month": round(practical_minutes_month / 60, 2),
                "exams_last_30d": exams_30d.count(),
                "exam_pass_rate_30d": round(pass_count / exams_30d.count(), 4) if exams_30d.count() else None,
                "upcoming_lessons": [
                    {
                        "id": l.id,
                        "trainee": l.trainee.full_name,
                        "instructor": l.instructor.full_name,
                        "vehicle": l.vehicle.plate_number if l.vehicle else None,
                        "kind": l.kind,
                        "scheduled_start": l.scheduled_start.isoformat(),
                        "duration_minutes": l.duration_minutes,
                    }
                    for l in upcoming
                ],
            }
        )


class _CsvView(APIView):
    permission_classes = [IsAdminUser]
    filename = "export.csv"
    header = []

    def rows(self, request):
        return []

    def get(self, request):
        resp = HttpResponse(content_type="text/csv; charset=utf-8-sig")
        resp["Content-Disposition"] = f'attachment; filename="{self.filename}"'
        resp.write("﻿")
        writer = csv.writer(resp)
        writer.writerow(self.header)
        for row in self.rows(request):
            writer.writerow(row)
        return resp


class LessonsCsvView(_CsvView):
    filename = "lessons.csv"
    header = ["id", "branch", "trainee", "instructor", "vehicle", "kind", "scheduled_start", "duration_minutes", "status"]

    def rows(self, request):
        qs = Lesson.objects.select_related("branch", "trainee", "instructor", "vehicle").order_by("-scheduled_start")
        if request.GET.get("branch"):
            qs = qs.filter(branch_id=request.GET["branch"])
        for l in qs:
            yield [
                l.id, l.branch.name, l.trainee.full_name, l.instructor.full_name,
                l.vehicle.plate_number if l.vehicle else "",
                l.kind, l.scheduled_start.isoformat(), l.duration_minutes, l.status,
            ]


class TraineesCsvView(_CsvView):
    filename = "trainees.csv"
    header = ["id", "branch", "full_name", "phone", "national_id", "license_category", "status", "registered_at"]

    def rows(self, request):
        qs = Trainee.objects.select_related("branch").order_by("-registered_at")
        if request.GET.get("branch"):
            qs = qs.filter(branch_id=request.GET["branch"])
        for t in qs:
            yield [t.id, t.branch.name, t.full_name, t.phone, t.national_id, t.license_category, t.status, t.registered_at.isoformat()]

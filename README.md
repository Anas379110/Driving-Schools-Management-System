# Driving Schools Management System

A bilingual (Arabic RTL / English LTR) administration system for driving schools
with multiple branches: branch, instructor and vehicle management, trainee
registration per license category, lesson scheduling with conflict prevention,
theory/practical exam records, and readiness reports for the driving-license test.

## Status

| Layer | State |
| --- | --- |
| Backend API (Django REST) | Implemented, 31 tests passing in CI |
| Admin UI (Nuxt 3, ar/en) | Implemented, built in CI |
| Docker (compose + CI docker smoke) | Implemented |
| Hosting | Deployment in progress — links added once verified live |

## Stack

- **Backend:** Django 5 + Django REST Framework + SimpleJWT, PostgreSQL, Redis cache
- **Frontend:** Nuxt 3 + Pinia + @nuxtjs/i18n (Arabic RTL default, English LTR)
- **Infra:** Docker, docker-compose, GitHub Actions CI (backend tests, frontend build, docker smoke)

## Features

- Admin-only JWT authentication (staff users), throttled token endpoint
- School structure: branches, instructors (license categories they teach), vehicles
  (plate, model, transmission), all scoped per branch
- Trainees: registration per branch with national ID, license category A/B/C/D,
  required practical hours derived from the category (20/30/35/40)
- Lesson scheduling: instructor and vehicle double-booking is rejected, practical
  lessons require a vehicle, minimum duration 15 minutes, cancelling frees the slot
- Exams: theory and practical records with score bounds; pass/fail is computed
  automatically at a 70% threshold
- Reports: dashboard totals, per-trainee license-readiness report (hours + best
  exam scores + pass flags), CSV export of lessons and trainees (UTF-8, Excel-ready)

## Scheduling decisions

Overlap is validated server-side in `clean()` for both instructor and vehicle, and
excludes cancelled lessons. Cross-branch assignments (trainee, instructor, vehicle
from different branches) are rejected. Readiness = completed practical hours met +
best theory and practical exam attempts passed (see `DECISIONS.md`).

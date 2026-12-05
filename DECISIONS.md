# Decisions

1. **Required practical hours per category are domain constants** (A:20, B:30,
   C:35, D:40) enforced by model validation, not free-form input.
2. **Scheduling conflicts are rejected, not warned:** an overlapping lesson for the
   same instructor or vehicle is a validation error (400). Cancelled lessons free
   their slots.
3. **Branch consistency is enforced:** trainee, instructor and vehicle on one
   lesson must belong to the same branch.
4. **Exam pass/fail is derived** (score/max_score >= 70%), never stored as input.
5. **Readiness is computed, not stored:** hours completed + best passed theory and
   practical exam determine `ready_for_license`.
6. **Pagination is on** (20/page) for every list endpoint.

<template>
  <AppShell>
    <div class="page-head">
      <h2>{{ $t("dashboard.title") }}</h2>
    </div>
    <p v-if="pending" class="loading">{{ $t("common.loading") }}</p>
    <p v-else-if="failed" class="flash err">{{ $t("common.loadError") }}</p>
    <template v-else-if="data">
      <div class="cards">
        <div class="stat-card">
          <h3>{{ $t("dashboard.traineesTotal") }}</h3>
          <p class="amount">{{ data.trainees_total }}</p>
        </div>
        <div class="stat-card">
          <h3>{{ $t("dashboard.instructorsActive") }}</h3>
          <p class="amount">{{ data.instructors_active }}</p>
        </div>
        <div class="stat-card">
          <h3>{{ $t("dashboard.vehiclesActive") }}</h3>
          <p class="amount">{{ data.vehicles_active }}</p>
        </div>
        <div class="stat-card">
          <h3>{{ $t("dashboard.lessonsToday") }}</h3>
          <p class="amount">{{ data.lessons_today }}</p>
        </div>
        <div class="stat-card">
          <h3>{{ $t("dashboard.lessonsWeek") }}</h3>
          <p class="amount">{{ data.lessons_this_week }}</p>
        </div>
        <div class="stat-card">
          <h3>{{ $t("dashboard.practicalHours") }}</h3>
          <p class="amount">{{ data.practical_hours_this_month }}</p>
        </div>
        <div class="stat-card">
          <h3>{{ $t("dashboard.passRate") }}</h3>
          <p class="amount">{{ passRateLabel }}</p>
        </div>
      </div>

      <div class="panel">
        <h3>{{ $t("dashboard.byStatus") }}</h3>
        <p class="muted">{{ statusSummary }}</p>
      </div>

      <div class="panel">
        <h3>{{ $t("dashboard.upcoming") }}</h3>
        <p v-if="!data.upcoming_lessons.length" class="empty">{{ $t("dashboard.empty") }}</p>
        <div v-else class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>{{ $t("dashboard.time") }}</th>
                <th>{{ $t("dashboard.trainee") }}</th>
                <th>{{ $t("dashboard.instructor") }}</th>
                <th>{{ $t("dashboard.vehicle") }}</th>
                <th>{{ $t("dashboard.kind") }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="l in data.upcoming_lessons" :key="l.id">
                <td>{{ formatTime(l.scheduled_start) }}</td>
                <td>{{ l.trainee }}</td>
                <td>{{ l.instructor }}</td>
                <td>{{ l.vehicle || "—" }}</td>
                <td>{{ kindLabel(l.kind) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>
  </AppShell>
</template>

<script setup lang="ts">
const { request } = useApi();
const { t } = useI18n();

const data = ref<any>(null);
const pending = ref(true);
const failed = ref(false);

const passRateLabel = computed(() => {
  if (!data.value) return "—";
  return data.value.exam_pass_rate_30d == null ? "—" : `${Math.round(data.value.exam_pass_rate_30d * 100)}%`;
});

const statusSummary = computed(() => {
  if (!data.value) return "";
  const parts = Object.entries(data.value.trainees_by_status || {}).map(([k, v]) => `${k}: ${v}`);
  return parts.length ? parts.join(" · ") : t("dashboard.empty");
});

function formatTime(iso: string) {
  return new Date(iso).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}

function kindLabel(kind: string) {
  return kind === "theory" ? t("lessons.kindTheory") : t("lessons.kindPractical");
}

onMounted(async () => {
  try {
    data.value = await request("/reports/dashboard");
  } catch {
    failed.value = true;
  } finally {
    pending.value = false;
  }
});
</script>

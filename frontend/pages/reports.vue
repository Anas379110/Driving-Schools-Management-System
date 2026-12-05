<template>
  <AppShell>
    <div class="page-head">
      <h2>{{ $t("reports.title") }}</h2>
    </div>

    <div class="panel">
      <h3>{{ $t("reports.readiness") }}</h3>
      <p v-if="!rows.length" class="empty">{{ $t("reports.empty") }}</p>
      <div v-else class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>{{ $t("reports.trainee") }}</th>
              <th>{{ $t("reports.category") }}</th>
              <th>{{ $t("reports.hours") }}</th>
              <th>{{ $t("reports.theory") }}</th>
              <th>{{ $t("reports.practical") }}</th>
              <th>{{ $t("reports.ready") }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in rows" :key="r.trainee_id">
              <td>{{ r.trainee_name }}</td>
              <td>{{ r.license_category }}</td>
              <td>{{ r.completed_practical_hours }} / {{ r.required_practical_hours }}</td>
              <td>{{ examLabel(r.best_theory) }}</td>
              <td>{{ examLabel(r.best_practical) }}</td>
              <td>
                <span class="badge">{{ r.ready_for_license ? $t("reports.readyYes") : $t("reports.readyNo") }}</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="panel">
      <h3>{{ $t("reports.downloads") }}</h3>
      <div class="form-row">
        <button class="btn" @click="download('/reports/lessons.csv', 'lessons.csv')">{{ $t("reports.lessonsCsv") }}</button>
        <button class="btn" @click="download('/reports/trainees.csv', 'trainees.csv')">{{ $t("reports.traineesCsv") }}</button>
      </div>
    </div>
  </AppShell>
</template>

<script setup lang="ts">
const { request, download } = useApi();
const { t } = useI18n();

const rows = ref<any[]>([]);

function examLabel(exam: any) {
  if (!exam) return t("reports.none");
  const result = exam.passed ? t("reports.passed") : t("reports.failed");
  return `${exam.score}/${exam.max_score} · ${result}`;
}

onMounted(async () => {
  const data = await request("/reports/readiness");
  rows.value = data.results ?? [];
});
</script>

<template>
  <AppShell>
    <div class="page-head">
      <h2>{{ $t("exams.title") }}</h2>
    </div>

    <div class="panel">
      <h3>{{ $t("exams.add") }}</h3>
      <form @submit.prevent="save">
        <div class="form-row">
          <label class="field">
            <span>{{ $t("exams.branch") }}</span>
            <select v-model="form.branch" required @change="loadTrainees">
              <option v-for="b in branches" :key="b.id" :value="b.id">{{ b.name }}</option>
            </select>
          </label>
          <label class="field">
            <span>{{ $t("exams.trainee") }}</span>
            <select v-model="form.trainee" required>
              <option v-for="t in trainees" :key="t.id" :value="t.id">{{ t.full_name }}</option>
            </select>
          </label>
          <label class="field">
            <span>{{ $t("exams.kind") }}</span>
            <select v-model="form.kind">
              <option value="theory">{{ $t("exams.kindTheory") }}</option>
              <option value="practical">{{ $t("exams.kindPractical") }}</option>
            </select>
          </label>
        </div>
        <div class="form-row">
          <label class="field">
            <span>{{ $t("exams.date") }}</span>
            <input v-model="form.taken_at" type="date" required />
          </label>
          <label class="field">
            <span>{{ $t("exams.score") }}</span>
            <input v-model.number="form.score" type="number" min="0" step="0.01" required />
          </label>
          <label class="field">
            <span>{{ $t("exams.maxScore") }}</span>
            <input v-model.number="form.max_score" type="number" min="1" step="0.01" required />
          </label>
          <label class="field">
            <span>{{ $t("exams.examiner") }}</span>
            <input v-model="form.examiner_name" />
          </label>
          <div class="form-actions">
            <button class="btn" type="submit" :disabled="saving">
              {{ saving ? $t("common.saving") : $t("common.save") }}
            </button>
          </div>
        </div>
      </form>
      <p v-if="flash" class="flash err">{{ flash }}</p>
    </div>

    <div class="panel">
      <p v-if="!rows.length" class="empty">{{ $t("exams.empty") }}</p>
      <div v-else class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>{{ $t("exams.date") }}</th>
              <th>{{ $t("exams.trainee") }}</th>
              <th>{{ $t("exams.kind") }}</th>
              <th>{{ $t("exams.score") }}</th>
              <th>{{ $t("exams.result") }}</th>
              <th>{{ $t("exams.examiner") }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="e in rows" :key="e.id">
              <td>{{ e.taken_at }}</td>
              <td>{{ e.trainee_name }}</td>
              <td>{{ e.kind === "theory" ? $t("exams.kindTheory") : $t("exams.kindPractical") }}</td>
              <td>{{ e.score }} / {{ e.max_score }}</td>
              <td><span class="badge">{{ e.passed ? $t("exams.passed") : $t("exams.failed") }}</span></td>
              <td>{{ e.examiner_name || "—" }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </AppShell>
</template>

<script setup lang="ts">
const { request } = useApi();
const { t } = useI18n();

const rows = ref<any[]>([]);
const branches = ref<any[]>([]);
const trainees = ref<any[]>([]);
const saving = ref(false);
const flash = ref("");
const form = reactive({
  branch: null as number | null,
  trainee: null as number | null,
  kind: "theory",
  taken_at: new Date().toISOString().slice(0, 10),
  score: 0,
  max_score: 100,
  examiner_name: "",
});

async function loadTrainees() {
  if (!form.branch) return;
  const data = await request(`/trainees?branch=${form.branch}`);
  trainees.value = data.results ?? data;
  form.trainee = trainees.value[0]?.id ?? null;
}

async function load() {
  const data = await request("/exams");
  rows.value = data.results ?? data;
}

async function save() {
  saving.value = true;
  flash.value = "";
  try {
    await request("/exams", { method: "POST", body: JSON.stringify(form) });
    await load();
  } catch {
    flash.value = t("common.error");
  } finally {
    saving.value = false;
  }
}

onMounted(async () => {
  const b = await request("/branches");
  branches.value = b.results ?? b;
  form.branch = branches.value[0]?.id ?? null;
  await loadTrainees();
  await load();
});
</script>

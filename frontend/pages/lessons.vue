<template>
  <AppShell>
    <div class="page-head">
      <h2>{{ $t("lessons.title") }}</h2>
    </div>

    <div class="panel">
      <h3>{{ $t("lessons.add") }}</h3>
      <form @submit.prevent="save">
        <div class="form-row">
          <label class="field">
            <span>{{ $t("lessons.branch") }}</span>
            <select v-model="form.branch" required @change="loadScoped">
              <option v-for="b in branches" :key="b.id" :value="b.id">{{ b.name }}</option>
            </select>
          </label>
          <label class="field">
            <span>{{ $t("lessons.trainee") }}</span>
            <select v-model="form.trainee" required>
              <option v-for="t in trainees" :key="t.id" :value="t.id">{{ t.full_name }}</option>
            </select>
          </label>
          <label class="field">
            <span>{{ $t("lessons.instructor") }}</span>
            <select v-model="form.instructor" required>
              <option v-for="i in instructors" :key="i.id" :value="i.id">{{ i.full_name }}</option>
            </select>
          </label>
        </div>
        <div class="form-row">
          <label class="field">
            <span>{{ $t("lessons.kind") }}</span>
            <select v-model="form.kind">
              <option value="practical">{{ $t("lessons.kindPractical") }}</option>
              <option value="theory">{{ $t("lessons.kindTheory") }}</option>
            </select>
          </label>
          <label class="field" v-if="form.kind === 'practical'">
            <span>{{ $t("lessons.vehicle") }}</span>
            <select v-model="form.vehicle" required>
              <option v-for="v in vehicles" :key="v.id" :value="v.id">{{ v.plate_number }}</option>
            </select>
          </label>
          <label class="field">
            <span>{{ $t("lessons.start") }}</span>
            <input v-model="form.scheduled_start" type="datetime-local" required />
          </label>
          <label class="field">
            <span>{{ $t("lessons.duration") }}</span>
            <input v-model.number="form.duration_minutes" type="number" min="15" step="15" required />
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

    <div class="toolbar">
      <select v-model="statusFilter" @change="load">
        <option value="">{{ $t("lessons.all") }}</option>
        <option value="scheduled">{{ $t("lessons.scheduled") }}</option>
        <option value="completed">{{ $t("lessons.completed") }}</option>
        <option value="cancelled">{{ $t("lessons.cancelled") }}</option>
        <option value="no_show">{{ $t("lessons.noShow") }}</option>
      </select>
      <label class="field" style="flex-direction: row; align-items: center; gap: 6px;">
        <input v-model="upcomingOnly" type="checkbox" @change="load" />
        <span>{{ $t("lessons.upcomingOnly") }}</span>
      </label>
    </div>

    <div class="panel">
      <p v-if="!rows.length" class="empty">{{ $t("lessons.empty") }}</p>
      <div v-else class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>{{ $t("lessons.start") }}</th>
              <th>{{ $t("lessons.trainee") }}</th>
              <th>{{ $t("lessons.instructor") }}</th>
              <th>{{ $t("lessons.vehicle") }}</th>
              <th>{{ $t("lessons.kind") }}</th>
              <th>{{ $t("lessons.duration") }}</th>
              <th>{{ $t("lessons.status") }}</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="l in rows" :key="l.id">
              <td>{{ formatTime(l.scheduled_start) }}</td>
              <td>{{ l.trainee_name }}</td>
              <td>{{ l.instructor_name }}</td>
              <td>{{ l.vehicle_plate || "—" }}</td>
              <td>{{ l.kind === "theory" ? $t("lessons.kindTheory") : $t("lessons.kindPractical") }}</td>
              <td>{{ l.duration_minutes }}</td>
              <td><span class="badge">{{ statusLabel(l.status) }}</span></td>
              <td>
                <button v-if="l.status === 'scheduled'" class="btn" @click="setStatus(l, 'completed')">
                  {{ $t("lessons.markCompleted") }}
                </button>
                <button v-if="l.status === 'scheduled'" class="btn" @click="setStatus(l, 'cancelled')">
                  {{ $t("lessons.markCancelled") }}
                </button>
              </td>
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
const instructors = ref<any[]>([]);
const vehicles = ref<any[]>([]);
const statusFilter = ref("");
const upcomingOnly = ref(false);
const saving = ref(false);
const flash = ref("");
const form = reactive({
  branch: null as number | null,
  trainee: null as number | null,
  instructor: null as number | null,
  vehicle: null as number | null,
  kind: "practical",
  scheduled_start: "",
  duration_minutes: 60,
});

function statusLabel(s: string) {
  const map: Record<string, string> = {
    scheduled: t("lessons.scheduled"),
    completed: t("lessons.completed"),
    cancelled: t("lessons.cancelled"),
    no_show: t("lessons.noShow"),
  };
  return map[s] || s;
}

function formatTime(iso: string) {
  return new Date(iso).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}

async function loadScoped() {
  if (!form.branch) return;
  const [tr, ins, ve] = await Promise.all([
    request(`/trainees?branch=${form.branch}&status=active`),
    request(`/instructors?branch=${form.branch}&active=true`),
    request(`/vehicles?branch=${form.branch}&active=true`),
  ]);
  trainees.value = tr.results ?? tr;
  instructors.value = ins.results ?? ins;
  vehicles.value = ve.results ?? ve;
  form.trainee = trainees.value[0]?.id ?? null;
  form.instructor = instructors.value[0]?.id ?? null;
  form.vehicle = vehicles.value[0]?.id ?? null;
}

async function load() {
  const params = new URLSearchParams();
  if (statusFilter.value) params.set("status", statusFilter.value);
  if (upcomingOnly.value) params.set("upcoming", "true");
  const data = await request(`/lessons?${params}`);
  rows.value = data.results ?? data;
}

async function save() {
  saving.value = true;
  flash.value = "";
  try {
    const body: any = { ...form, scheduled_start: new Date(form.scheduled_start).toISOString() };
    if (form.kind === "theory") body.vehicle = null;
    await request("/lessons", { method: "POST", body: JSON.stringify(body) });
    await load();
  } catch (e: any) {
    flash.value = e?.status === 400 ? t("lessons.conflict") : t("common.error");
  } finally {
    saving.value = false;
  }
}

async function setStatus(lesson: any, status: string) {
  await request(`/lessons/${lesson.id}`, { method: "PATCH", body: JSON.stringify({ status }) });
  await load();
}

onMounted(async () => {
  const b = await request("/branches");
  branches.value = b.results ?? b;
  form.branch = branches.value[0]?.id ?? null;
  await loadScoped();
  await load();
});
</script>

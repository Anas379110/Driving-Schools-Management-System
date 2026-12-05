<template>
  <AppShell>
    <div class="page-head">
      <h2>{{ $t("trainees.title") }}</h2>
    </div>

    <div class="panel">
      <h3>{{ $t("trainees.add") }}</h3>
      <form @submit.prevent="save">
        <div class="form-row">
          <label class="field">
            <span>{{ $t("trainees.name") }}</span>
            <input v-model="form.full_name" required />
          </label>
          <label class="field">
            <span>{{ $t("trainees.phone") }}</span>
            <input v-model="form.phone" />
          </label>
          <label class="field">
            <span>{{ $t("trainees.nationalId") }}</span>
            <input v-model="form.national_id" required />
          </label>
        </div>
        <div class="form-row">
          <label class="field">
            <span>{{ $t("trainees.branch") }}</span>
            <select v-model="form.branch" required>
              <option v-for="b in branches" :key="b.id" :value="b.id">{{ b.name }}</option>
            </select>
          </label>
          <label class="field">
            <span>{{ $t("trainees.category") }}</span>
            <select v-model="form.license_category">
              <option value="A">A</option>
              <option value="B">B</option>
              <option value="C">C</option>
              <option value="D">D</option>
            </select>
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
      <input v-model="search" :placeholder="$t('trainees.search')" @input="load" />
      <select v-model="status" @change="load">
        <option value="">{{ $t("trainees.all") }}</option>
        <option value="active">active</option>
        <option value="suspended">suspended</option>
        <option value="graduated">graduated</option>
        <option value="withdrawn">withdrawn</option>
      </select>
      <select v-model="branchFilter" @change="load">
        <option value="">{{ $t("trainees.all") }} — {{ $t("trainees.branch") }}</option>
        <option v-for="b in branches" :key="b.id" :value="String(b.id)">{{ b.name }}</option>
      </select>
    </div>

    <div class="panel">
      <p v-if="!rows.length" class="empty">{{ $t("trainees.empty") }}</p>
      <div v-else class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>{{ $t("trainees.name") }}</th>
              <th>{{ $t("trainees.branch") }}</th>
              <th>{{ $t("trainees.phone") }}</th>
              <th>{{ $t("trainees.nationalId") }}</th>
              <th>{{ $t("trainees.category") }}</th>
              <th>{{ $t("trainees.status") }}</th>
              <th>{{ $t("trainees.requiredHours") }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="t in rows" :key="t.id">
              <td>{{ t.full_name }}</td>
              <td>{{ t.branch_name }}</td>
              <td>{{ t.phone }}</td>
              <td>{{ t.national_id }}</td>
              <td>{{ t.license_category }}</td>
              <td><span class="badge">{{ t.status }}</span></td>
              <td>{{ t.required_practical_hours }}</td>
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
const search = ref("");
const status = ref("");
const branchFilter = ref("");
const saving = ref(false);
const flash = ref("");
const form = reactive({ full_name: "", phone: "", national_id: "", branch: null as number | null, license_category: "B" });

async function load() {
  const params = new URLSearchParams();
  if (search.value) params.set("search", search.value);
  if (status.value) params.set("status", status.value);
  if (branchFilter.value) params.set("branch", branchFilter.value);
  const data = await request(`/trainees?${params}`);
  rows.value = data.results ?? data;
}

async function save() {
  saving.value = true;
  flash.value = "";
  try {
    await request("/trainees", { method: "POST", body: JSON.stringify(form) });
    form.full_name = "";
    form.phone = "";
    form.national_id = "";
    await load();
  } catch (e: any) {
    flash.value = t("common.error");
  } finally {
    saving.value = false;
  }
}

onMounted(async () => {
  const b = await request("/branches");
  branches.value = b.results ?? b;
  form.branch = branches.value[0]?.id ?? null;
  await load();
});
</script>

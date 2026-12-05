<template>
  <AppShell>
    <div class="page-head">
      <h2>{{ $t("school.title") }}</h2>
    </div>

    <div class="panel">
      <h3>{{ $t("school.branches") }}</h3>
      <form @submit.prevent="saveBranch">
        <div class="form-row">
          <label class="field"><span>{{ $t("school.name") }}</span><input v-model="branchForm.name" required /></label>
          <label class="field"><span>{{ $t("school.city") }}</span><input v-model="branchForm.city" /></label>
          <label class="field"><span>{{ $t("school.phone") }}</span><input v-model="branchForm.phone" /></label>
          <div class="form-actions">
            <button class="btn" type="submit">{{ $t("school.addBranch") }}</button>
          </div>
        </div>
      </form>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>{{ $t("school.name") }}</th><th>{{ $t("school.city") }}</th><th>{{ $t("school.phone") }}</th><th>{{ $t("school.active") }}</th></tr>
          </thead>
          <tbody>
            <tr v-for="b in branches" :key="b.id">
              <td>{{ b.name }}</td><td>{{ b.city }}</td><td>{{ b.phone }}</td>
              <td><span class="badge">{{ b.is_active ? "✓" : "—" }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="panel">
      <h3>{{ $t("school.instructors") }}</h3>
      <form @submit.prevent="saveInstructor">
        <div class="form-row">
          <label class="field"><span>{{ $t("school.name") }}</span><input v-model="instructorForm.full_name" required /></label>
          <label class="field"><span>{{ $t("school.phone") }}</span><input v-model="instructorForm.phone" /></label>
          <label class="field">
            <span>{{ $t("school.branch") }}</span>
            <select v-model="instructorForm.branch" required>
              <option v-for="b in branches" :key="b.id" :value="b.id">{{ b.name }}</option>
            </select>
          </label>
          <label class="field"><span>{{ $t("school.categories") }}</span><input v-model="instructorForm.license_categories" placeholder="B,A" /></label>
          <div class="form-actions">
            <button class="btn" type="submit">{{ $t("school.addInstructor") }}</button>
          </div>
        </div>
      </form>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>{{ $t("school.name") }}</th><th>{{ $t("school.branch") }}</th><th>{{ $t("school.phone") }}</th><th>{{ $t("school.categories") }}</th><th>{{ $t("school.active") }}</th></tr>
          </thead>
          <tbody>
            <tr v-for="i in instructors" :key="i.id">
              <td>{{ i.full_name }}</td><td>{{ i.branch_name }}</td><td>{{ i.phone }}</td><td>{{ i.license_categories }}</td>
              <td><span class="badge">{{ i.is_active ? "✓" : "—" }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="panel">
      <h3>{{ $t("school.vehicles") }}</h3>
      <form @submit.prevent="saveVehicle">
        <div class="form-row">
          <label class="field"><span>{{ $t("school.plate") }}</span><input v-model="vehicleForm.plate_number" required /></label>
          <label class="field"><span>{{ $t("school.model") }}</span><input v-model="vehicleForm.model" /></label>
          <label class="field">
            <span>{{ $t("school.transmission") }}</span>
            <select v-model="vehicleForm.transmission">
              <option value="manual">{{ $t("school.manual") }}</option>
              <option value="automatic">{{ $t("school.automatic") }}</option>
            </select>
          </label>
          <label class="field">
            <span>{{ $t("school.branch") }}</span>
            <select v-model="vehicleForm.branch" required>
              <option v-for="b in branches" :key="b.id" :value="b.id">{{ b.name }}</option>
            </select>
          </label>
          <div class="form-actions">
            <button class="btn" type="submit">{{ $t("school.addVehicle") }}</button>
          </div>
        </div>
      </form>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>{{ $t("school.plate") }}</th><th>{{ $t("school.model") }}</th><th>{{ $t("school.transmission") }}</th><th>{{ $t("school.branch") }}</th><th>{{ $t("school.active") }}</th></tr>
          </thead>
          <tbody>
            <tr v-for="v in vehicles" :key="v.id">
              <td>{{ v.plate_number }}</td><td>{{ v.model }}</td>
              <td>{{ v.transmission === "manual" ? $t("school.manual") : $t("school.automatic") }}</td>
              <td>{{ v.branch_name }}</td>
              <td><span class="badge">{{ v.is_active ? "✓" : "—" }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </AppShell>
</template>

<script setup lang="ts">
const { request } = useApi();

const branches = ref<any[]>([]);
const instructors = ref<any[]>([]);
const vehicles = ref<any[]>([]);
const branchForm = reactive({ name: "", city: "", phone: "" });
const instructorForm = reactive({ full_name: "", phone: "", branch: null as number | null, license_categories: "B" });
const vehicleForm = reactive({ plate_number: "", model: "", transmission: "manual", branch: null as number | null });

async function loadAll() {
  const [b, i, v] = await Promise.all([request("/branches"), request("/instructors"), request("/vehicles")]);
  branches.value = b.results ?? b;
  instructors.value = i.results ?? i;
  vehicles.value = v.results ?? v;
}

async function saveBranch() {
  await request("/branches", { method: "POST", body: JSON.stringify(branchForm) });
  branchForm.name = ""; branchForm.city = ""; branchForm.phone = "";
  await loadAll();
}

async function saveInstructor() {
  await request("/instructors", { method: "POST", body: JSON.stringify(instructorForm) });
  instructorForm.full_name = ""; instructorForm.phone = "";
  await loadAll();
}

async function saveVehicle() {
  await request("/vehicles", { method: "POST", body: JSON.stringify(vehicleForm) });
  vehicleForm.plate_number = ""; vehicleForm.model = "";
  await loadAll();
}

onMounted(async () => {
  await loadAll();
  instructorForm.branch = branches.value[0]?.id ?? null;
  vehicleForm.branch = branches.value[0]?.id ?? null;
});
</script>

import { defineStore } from "pinia";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    access: "" as string,
    refresh: "" as string,
    loaded: false,
  }),
  getters: {
    isAuthenticated: (s) => Boolean(s.access),
  },
  actions: {
    load() {
      if (this.loaded) return;
      if (import.meta.client) {
        this.access = localStorage.getItem("drivschool_access") || "";
        this.refresh = localStorage.getItem("drivschool_refresh") || "";
      }
      this.loaded = true;
    },
    setTokens(access: string, refresh: string) {
      this.access = access;
      this.refresh = refresh;
      if (import.meta.client) {
        localStorage.setItem("drivschool_access", access);
        localStorage.setItem("drivschool_refresh", refresh);
      }
    },
    clear() {
      this.access = "";
      this.refresh = "";
      if (import.meta.client) {
        localStorage.removeItem("drivschool_access");
        localStorage.removeItem("drivschool_refresh");
      }
    },
  },
});

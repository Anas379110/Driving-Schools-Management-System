export default defineNuxtConfig({
  compatibilityDate: "2026-01-01",
  devtools: { enabled: false },

  modules: ["@pinia/nuxt", "@nuxtjs/i18n"],

  i18n: {
    locales: [
      { code: "ar", iso: "ar-SY", name: "العربية", dir: "rtl", file: "ar.json" },
      { code: "en", iso: "en-US", name: "English", dir: "ltr", file: "en.json" },
    ],
    langDir: "locales/",
    defaultLocale: "ar",
    strategy: "no_prefix",
    detectBrowserLanguage: {
      useCookie: true,
      cookieKey: "drivschool_i18n",
      redirectOn: "root",
    },
  },

  css: ["~/assets/css/main.css"],

  app: {
    head: {
      title: "Driving Schools — نظام إدارة مدارس القيادة",
      meta: [
        { name: "theme-color", content: "#16324F" },
        { name: "description", content: "نظام إدارة مدارس تعليم القيادة: متدربون ومدربون وجدولة دروس واختبارات وتقارير جاهزية." },
      ],
    },
  },

  runtimeConfig: {
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api/v1",
    },
  },
})

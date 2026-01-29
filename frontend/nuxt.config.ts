// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2024-11-01',
  devtools: { enabled: true },

  modules: [
    '@nuxtjs/tailwindcss',
  ],

  runtimeConfig: {
    public: {
      apiBase: process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:8000/api/v1',
    },
  },

  app: {
    head: {
      title: 'Dandy - AI Dungeon Master',
      meta: [
        { name: 'description', content: 'AI-powered D&D module parser and dungeon mapper' },
      ],
    },
  },

  typescript: {
    strict: true,
  },
})

import type { Config } from 'tailwindcss'

export default {
  content: [
    './components/**/*.{js,vue,ts}',
    './layouts/**/*.vue',
    './pages/**/*.vue',
    './plugins/**/*.{js,ts}',
    './app.vue',
  ],
  theme: {
    extend: {
      colors: {
        // D&D inspired color palette
        parchment: '#f4e4bc',
        ink: '#2c1810',
        gold: '#d4a84b',
        blood: '#8b0000',
        dungeon: '#1a1a2e',
        stone: '#4a4a4a',
      },
    },
  },
  plugins: [],
} satisfies Config

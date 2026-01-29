<template>
  <div class="min-h-screen bg-dungeon text-gray-100">
    <!-- Navigation -->
    <nav class="bg-dungeon/90 border-b border-gold/30 sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-16">
          <NuxtLink to="/" class="flex items-center gap-3">
            <span class="text-3xl">🐉</span>
            <span class="text-xl font-bold text-gold">Dandy</span>
          </NuxtLink>

          <div class="flex items-center gap-6">
            <NuxtLink
              to="/campaigns"
              class="text-gray-300 hover:text-gold transition-colors"
            >
              Campaigns
            </NuxtLink>
            <NuxtLink
              to="/campaigns/new"
              class="bg-gold/20 text-gold px-4 py-2 rounded-lg hover:bg-gold/30 transition-colors"
            >
              + New Campaign
            </NuxtLink>
          </div>
        </div>
      </div>
    </nav>

    <!-- Main Content -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <slot />
    </main>

    <!-- Footer -->
    <footer class="border-t border-gold/20 mt-auto">
      <div class="max-w-7xl mx-auto px-4 py-6 text-center text-gray-500 text-sm">
        AI Dungeon Master - Parse your D&D modules into explorable maps
      </div>
    </footer>
  </div>
</template>

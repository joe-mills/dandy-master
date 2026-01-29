<template>
  <div class="space-y-12">
    <!-- Hero Section -->
    <section class="text-center py-16">
      <h1 class="text-5xl font-bold mb-4">
        <span class="text-gold">AI Dungeon Master</span>
      </h1>
      <p class="text-xl text-gray-400 max-w-2xl mx-auto mb-8">
        Upload your D&D module PDFs and transform them into interactive, explorable dungeon maps.
        Our AI parses locations, connections, monsters, and treasure automatically.
      </p>
      <NuxtLink
        to="/campaigns/new"
        class="inline-flex items-center gap-2 bg-gold text-dungeon px-8 py-4 rounded-lg text-lg font-semibold hover:bg-gold/90 transition-colors"
      >
        <span>Create Your First Campaign</span>
        <span>→</span>
      </NuxtLink>
    </section>

    <!-- Features -->
    <section class="grid md:grid-cols-3 gap-8">
      <div class="bg-dungeon/50 border border-gold/20 rounded-xl p-6">
        <div class="text-4xl mb-4">📜</div>
        <h3 class="text-xl font-semibold text-gold mb-2">PDF Parsing</h3>
        <p class="text-gray-400">
          Upload any D&D module PDF. Our AI extracts rooms, descriptions, and connections automatically.
        </p>
      </div>

      <div class="bg-dungeon/50 border border-gold/20 rounded-xl p-6">
        <div class="text-4xl mb-4">🗺️</div>
        <h3 class="text-xl font-semibold text-gold mb-2">Graph Visualization</h3>
        <p class="text-gray-400">
          See your dungeon as an interactive node graph. Click locations to view details.
        </p>
      </div>

      <div class="bg-dungeon/50 border border-gold/20 rounded-xl p-6">
        <div class="text-4xl mb-4">🎯</div>
        <h3 class="text-xl font-semibold text-gold mb-2">Path Finding</h3>
        <p class="text-gray-400">
          Find the shortest path between any two locations. Track party movement easily.
        </p>
      </div>
    </section>

    <!-- Recent Campaigns -->
    <section v-if="campaigns.length > 0">
      <h2 class="text-2xl font-bold text-gold mb-6">Recent Campaigns</h2>
      <div class="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
        <NuxtLink
          v-for="campaign in campaigns.slice(0, 6)"
          :key="campaign.id"
          :to="`/campaigns/${campaign.id}`"
          class="bg-dungeon/50 border border-gold/20 rounded-lg p-4 hover:border-gold/50 transition-colors"
        >
          <h3 class="font-semibold text-lg">{{ campaign.name }}</h3>
          <p class="text-gray-400 text-sm mt-1">{{ campaign.system }}</p>
        </NuxtLink>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
const api = useApi()

const campaigns = ref<any[]>([])

onMounted(async () => {
  try {
    campaigns.value = await api.getCampaigns()
  } catch (e) {
    // API might not be running
    console.warn('Could not fetch campaigns:', e)
  }
})
</script>

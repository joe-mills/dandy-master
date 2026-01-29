<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <h1 class="text-3xl font-bold text-gold">Campaigns</h1>
      <NuxtLink
        to="/campaigns/new"
        class="bg-gold text-dungeon px-4 py-2 rounded-lg font-semibold hover:bg-gold/90 transition-colors"
      >
        + New Campaign
      </NuxtLink>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="text-center py-12">
      <div class="animate-spin text-4xl">⚔️</div>
      <p class="text-gray-400 mt-4">Loading campaigns...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="bg-blood/20 border border-blood/50 rounded-lg p-6 text-center">
      <p class="text-red-400">{{ error }}</p>
      <button
        class="mt-4 text-gold hover:underline"
        @click="loadCampaigns"
      >
        Try again
      </button>
    </div>

    <!-- Empty State -->
    <div v-else-if="campaigns.length === 0" class="text-center py-16">
      <div class="text-6xl mb-4">🏰</div>
      <h2 class="text-xl font-semibold mb-2">No campaigns yet</h2>
      <p class="text-gray-400 mb-6">Create your first campaign to get started</p>
      <NuxtLink
        to="/campaigns/new"
        class="inline-flex items-center gap-2 bg-gold text-dungeon px-6 py-3 rounded-lg font-semibold"
      >
        Create Campaign
      </NuxtLink>
    </div>

    <!-- Campaign List -->
    <div v-else class="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
      <NuxtLink
        v-for="campaign in campaigns"
        :key="campaign.id"
        :to="`/campaigns/${campaign.id}`"
        class="bg-dungeon/50 border border-gold/20 rounded-xl p-6 hover:border-gold/50 transition-all hover:transform hover:scale-[1.02]"
      >
        <div class="flex items-start justify-between">
          <div>
            <h3 class="text-xl font-semibold text-gold">{{ campaign.name }}</h3>
            <p class="text-gray-400 text-sm mt-1">{{ campaign.system }}</p>
          </div>
          <span class="text-2xl">📖</span>
        </div>

        <p v-if="campaign.description" class="text-gray-300 mt-4 line-clamp-2">
          {{ campaign.description }}
        </p>

        <div class="mt-4 text-sm text-gray-500">
          Created {{ formatDate(campaign.created_at) }}
        </div>
      </NuxtLink>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { Campaign } from '~/composables/useApi'

const api = useApi()

const campaigns = ref<Campaign[]>([])
const loading = ref(true)
const error = ref<string | null>(null)

async function loadCampaigns() {
  loading.value = true
  error.value = null
  try {
    campaigns.value = await api.getCampaigns()
  } catch (e: any) {
    error.value = e.message || 'Failed to load campaigns'
  } finally {
    loading.value = false
  }
}

function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleDateString()
}

onMounted(loadCampaigns)
</script>

<template>
  <div class="max-w-2xl mx-auto">
    <h1 class="text-3xl font-bold text-gold mb-8">Create New Campaign</h1>

    <form class="space-y-6" @submit.prevent="createCampaign">
      <!-- Campaign Name -->
      <div>
        <label for="name" class="block text-sm font-medium text-gray-300 mb-2">
          Campaign Name *
        </label>
        <input
          id="name"
          v-model="form.name"
          type="text"
          required
          placeholder="e.g., Curse of Strahd"
          class="w-full bg-dungeon border border-gold/30 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:border-gold focus:outline-none focus:ring-1 focus:ring-gold"
        />
      </div>

      <!-- Description -->
      <div>
        <label for="description" class="block text-sm font-medium text-gray-300 mb-2">
          Description
        </label>
        <textarea
          id="description"
          v-model="form.description"
          rows="3"
          placeholder="Brief description of the campaign..."
          class="w-full bg-dungeon border border-gold/30 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:border-gold focus:outline-none focus:ring-1 focus:ring-gold"
        />
      </div>

      <!-- Game System -->
      <div>
        <label for="system" class="block text-sm font-medium text-gray-300 mb-2">
          Game System
        </label>
        <select
          id="system"
          v-model="form.system"
          class="w-full bg-dungeon border border-gold/30 rounded-lg px-4 py-3 text-white focus:border-gold focus:outline-none focus:ring-1 focus:ring-gold"
        >
          <option value="D&D 5e">D&D 5th Edition</option>
          <option value="D&D 3.5">D&D 3.5</option>
          <option value="Pathfinder 2e">Pathfinder 2e</option>
          <option value="Pathfinder 1e">Pathfinder 1e</option>
          <option value="OSR">OSR</option>
          <option value="Other">Other</option>
        </select>
      </div>

      <!-- Error Message -->
      <div v-if="error" class="bg-blood/20 border border-blood/50 rounded-lg p-4">
        <p class="text-red-400">{{ error }}</p>
      </div>

      <!-- Submit Button -->
      <div class="flex gap-4">
        <NuxtLink
          to="/campaigns"
          class="px-6 py-3 border border-gold/30 rounded-lg text-gray-300 hover:border-gold/50 transition-colors"
        >
          Cancel
        </NuxtLink>
        <button
          type="submit"
          :disabled="submitting || !form.name"
          class="flex-1 bg-gold text-dungeon px-6 py-3 rounded-lg font-semibold hover:bg-gold/90 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <span v-if="submitting">Creating...</span>
          <span v-else>Create Campaign</span>
        </button>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
const api = useApi()
const router = useRouter()

const form = reactive({
  name: '',
  description: '',
  system: 'D&D 5e',
})

const submitting = ref(false)
const error = ref<string | null>(null)

async function createCampaign() {
  submitting.value = true
  error.value = null

  try {
    const campaign = await api.createCampaign({
      name: form.name,
      description: form.description || undefined,
      system: form.system,
    })

    // Redirect to campaign page
    router.push(`/campaigns/${campaign.id}`)
  } catch (e: any) {
    error.value = e.message || 'Failed to create campaign'
  } finally {
    submitting.value = false
  }
}
</script>

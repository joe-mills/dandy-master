<template>
  <div class="space-y-8">
    <!-- Loading -->
    <div v-if="loading" class="text-center py-12">
      <div class="animate-spin text-4xl">⚔️</div>
    </div>

    <!-- Error -->
    <div v-else-if="error" class="bg-blood/20 border border-blood/50 rounded-lg p-6 text-center">
      <p class="text-red-400">{{ error }}</p>
      <NuxtLink to="/campaigns" class="mt-4 text-gold hover:underline">
        Back to campaigns
      </NuxtLink>
    </div>

    <!-- Campaign Content -->
    <template v-else-if="campaign">
      <!-- Header -->
      <div class="flex items-start justify-between">
        <div>
          <NuxtLink to="/campaigns" class="text-gray-400 hover:text-gold text-sm mb-2 inline-block">
            ← Back to Campaigns
          </NuxtLink>
          <h1 class="text-3xl font-bold text-gold">{{ campaign.name }}</h1>
          <p class="text-gray-400 mt-1">{{ campaign.system }}</p>
          <p v-if="campaign.description" class="text-gray-300 mt-2">
            {{ campaign.description }}
          </p>
        </div>
      </div>

      <!-- Add Module Section -->
      <section class="bg-dungeon/50 border border-gold/20 rounded-xl p-6">
        <h2 class="text-xl font-semibold text-gold mb-4">Add Adventure Module</h2>

        <form class="space-y-4" @submit.prevent="addModule">
          <div class="grid md:grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">
                Module Name *
              </label>
              <input
                v-model="moduleForm.name"
                type="text"
                required
                placeholder="e.g., Death House"
                class="w-full bg-dungeon border border-gold/30 rounded-lg px-4 py-2 text-white placeholder-gray-500 focus:border-gold focus:outline-none"
              />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">
                PDF File *
              </label>
              <input
                type="file"
                accept=".pdf"
                required
                class="w-full bg-dungeon border border-gold/30 rounded-lg px-4 py-2 text-white file:mr-4 file:py-1 file:px-4 file:rounded file:border-0 file:bg-gold/20 file:text-gold hover:file:bg-gold/30"
                @change="handleFileSelect"
              />
            </div>
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-300 mb-2">
              Description (optional)
            </label>
            <input
              v-model="moduleForm.description"
              type="text"
              placeholder="Brief description..."
              class="w-full bg-dungeon border border-gold/30 rounded-lg px-4 py-2 text-white placeholder-gray-500 focus:border-gold focus:outline-none"
            />
          </div>

          <div v-if="uploadError" class="text-red-400 text-sm">
            {{ uploadError }}
          </div>

          <button
            type="submit"
            :disabled="uploading || !moduleForm.name || !moduleForm.file"
            class="bg-gold text-dungeon px-6 py-2 rounded-lg font-semibold hover:bg-gold/90 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <span v-if="uploading">Uploading & Parsing...</span>
            <span v-else>Upload & Parse Module</span>
          </button>
        </form>
      </section>

      <!-- Modules List -->
      <section>
        <h2 class="text-xl font-semibold text-gold mb-4">Modules</h2>

        <div v-if="modules.length === 0" class="text-gray-400 text-center py-8">
          No modules yet. Upload your first PDF above.
        </div>

        <div v-else class="grid md:grid-cols-2 gap-4">
          <div
            v-for="mod in modules"
            :key="mod.id"
            class="bg-dungeon/50 border border-gold/20 rounded-lg p-4"
          >
            <div class="flex items-start justify-between">
              <div>
                <h3 class="font-semibold text-lg">{{ mod.name }}</h3>
                <p v-if="mod.description" class="text-gray-400 text-sm mt-1">
                  {{ mod.description }}
                </p>
              </div>
              <StatusBadge :status="mod.parse_status" />
            </div>

            <div v-if="mod.parse_status === 'completed'" class="mt-4 flex items-center gap-4 text-sm text-gray-400">
              <span>📍 {{ mod.location_count }} locations</span>
              <span>🚪 {{ mod.connection_count }} connections</span>
            </div>

            <div class="mt-4 flex gap-2">
              <NuxtLink
                v-if="mod.parse_status === 'completed'"
                :to="`/modules/${mod.id}`"
                class="bg-gold/20 text-gold px-4 py-2 rounded-lg text-sm hover:bg-gold/30 transition-colors"
              >
                View Map
              </NuxtLink>
              <button
                v-if="mod.parse_status === 'processing'"
                class="text-gray-400 text-sm"
                @click="refreshModule(mod.id)"
              >
                Refresh status
              </button>
            </div>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup lang="ts">
import type { Campaign, Module } from '~/composables/useApi'

const route = useRoute()
const api = useApi()

const campaignId = route.params.id as string

const campaign = ref<Campaign | null>(null)
const modules = ref<Module[]>([])
const loading = ref(true)
const error = ref<string | null>(null)

const moduleForm = reactive({
  name: '',
  description: '',
  file: null as File | null,
})
const uploading = ref(false)
const uploadError = ref<string | null>(null)

async function loadCampaign() {
  loading.value = true
  error.value = null
  try {
    campaign.value = await api.getCampaign(campaignId)
    // TODO: Add endpoint to get modules for a campaign
    // For now, modules are managed client-side after creation
  } catch (e: any) {
    error.value = e.message || 'Failed to load campaign'
  } finally {
    loading.value = false
  }
}

function handleFileSelect(event: Event) {
  const input = event.target as HTMLInputElement
  if (input.files && input.files[0]) {
    moduleForm.file = input.files[0]
  }
}

async function addModule() {
  if (!moduleForm.name || !moduleForm.file) return

  uploading.value = true
  uploadError.value = null

  try {
    // 1. Create the module
    const newModule = await api.createModule(campaignId, {
      name: moduleForm.name,
      description: moduleForm.description || undefined,
    })

    // 2. Upload the PDF
    await api.uploadModulePdf(newModule.id, moduleForm.file)

    // 3. Add to list with processing status
    modules.value.push({
      ...newModule,
      parse_status: 'processing',
      location_count: 0,
      connection_count: 0,
    })

    // 4. Clear form
    moduleForm.name = ''
    moduleForm.description = ''
    moduleForm.file = null

    // 5. Start polling for status
    pollModuleStatus(newModule.id)
  } catch (e: any) {
    uploadError.value = e.message || 'Failed to upload module'
  } finally {
    uploading.value = false
  }
}

async function refreshModule(moduleId: string) {
  try {
    const updated = await api.getModule(moduleId)
    const index = modules.value.findIndex(m => m.id === moduleId)
    if (index !== -1) {
      modules.value[index] = updated as Module
    }
  } catch (e) {
    console.error('Failed to refresh module:', e)
  }
}

async function pollModuleStatus(moduleId: string) {
  const maxAttempts = 60 // 5 minutes max
  let attempts = 0

  const poll = async () => {
    if (attempts >= maxAttempts) return

    attempts++
    try {
      const updated = await api.getModule(moduleId)
      const index = modules.value.findIndex(m => m.id === moduleId)
      if (index !== -1) {
        modules.value[index] = updated as Module
      }

      if (updated.parse_status === 'processing') {
        setTimeout(poll, 5000) // Poll every 5 seconds
      }
    } catch (e) {
      console.error('Polling error:', e)
    }
  }

  setTimeout(poll, 3000) // Start after 3 seconds
}

onMounted(loadCampaign)
</script>

<template>
  <div class="h-[calc(100vh-12rem)]">
    <!-- Loading -->
    <div v-if="loading" class="text-center py-12">
      <div class="animate-spin text-4xl">⚔️</div>
      <p class="text-gray-400 mt-4">Loading dungeon map...</p>
    </div>

    <!-- Error -->
    <div v-else-if="error" class="bg-blood/20 border border-blood/50 rounded-lg p-6 text-center">
      <p class="text-red-400">{{ error }}</p>
    </div>

    <!-- Content -->
    <template v-else>
      <!-- Header -->
      <div class="flex items-center justify-between mb-4">
        <div>
          <button class="text-gray-400 hover:text-gold text-sm mb-1" @click="$router.back()">
            ← Back
          </button>
          <h1 class="text-2xl font-bold text-gold">{{ module?.name }}</h1>
          <p class="text-gray-400 text-sm">
            {{ graph.nodes.length }} locations · {{ graph.edges.length }} connections
          </p>
        </div>

        <div class="flex gap-2">
          <button
            :class="[
              'px-4 py-2 rounded-lg text-sm transition-colors',
              viewMode === 'graph' ? 'bg-gold text-dungeon' : 'bg-dungeon border border-gold/30 text-gold'
            ]"
            @click="viewMode = 'graph'"
          >
            Graph View
          </button>
          <button
            :class="[
              'px-4 py-2 rounded-lg text-sm transition-colors',
              viewMode === 'list' ? 'bg-gold text-dungeon' : 'bg-dungeon border border-gold/30 text-gold'
            ]"
            @click="viewMode = 'list'"
          >
            List View
          </button>
        </div>
      </div>

      <div class="flex gap-4 h-[calc(100%-4rem)]">
        <!-- Graph View -->
        <div
          v-show="viewMode === 'graph'"
          class="flex-1 bg-dungeon/50 border border-gold/20 rounded-xl overflow-hidden"
        >
          <DungeonGraph
            :nodes="graph.nodes"
            :edges="graph.edges"
            @node-click="selectLocation"
          />
        </div>

        <!-- List View -->
        <div
          v-show="viewMode === 'list'"
          class="flex-1 bg-dungeon/50 border border-gold/20 rounded-xl overflow-auto p-4"
        >
          <div class="space-y-2">
            <div
              v-for="location in locations"
              :key="location.id"
              class="p-3 rounded-lg cursor-pointer transition-colors"
              :class="selectedLocation?.id === location.id ? 'bg-gold/20 border border-gold/50' : 'hover:bg-gold/10 border border-transparent'"
              @click="selectLocationById(location.id)"
            >
              <div class="flex items-center gap-2">
                <span class="font-semibold text-gold">{{ location.number || '#' }}</span>
                <span>{{ location.name }}</span>
              </div>
              <div class="flex gap-3 mt-1 text-xs text-gray-400">
                <span v-if="location.monsters.length">👹 {{ location.monsters.length }}</span>
                <span v-if="location.treasure.length">💰 {{ location.treasure.length }}</span>
                <span v-if="location.traps.length">⚠️ {{ location.traps.length }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Location Detail Panel -->
        <div
          v-if="selectedLocation"
          class="w-96 bg-dungeon/50 border border-gold/20 rounded-xl overflow-auto"
        >
          <div class="p-4 border-b border-gold/20">
            <div class="flex items-start justify-between">
              <div>
                <span v-if="selectedLocation.number" class="text-gold text-sm">
                  #{{ selectedLocation.number }}
                </span>
                <h2 class="text-xl font-bold">{{ selectedLocation.name }}</h2>
              </div>
              <button
                class="text-gray-400 hover:text-white"
                @click="selectedLocation = null"
              >
                ✕
              </button>
            </div>
          </div>

          <div class="p-4 space-y-4">
            <!-- Read Aloud Text -->
            <div v-if="selectedLocation.read_aloud_text" class="bg-parchment/10 border-l-4 border-gold p-3 rounded-r">
              <p class="text-sm italic text-parchment">
                "{{ selectedLocation.read_aloud_text }}"
              </p>
            </div>

            <!-- Description -->
            <div>
              <h3 class="text-sm font-semibold text-gold mb-1">Description</h3>
              <p class="text-gray-300 text-sm">{{ selectedLocation.description }}</p>
            </div>

            <!-- Features -->
            <div v-if="selectedLocation.features.length > 0">
              <h3 class="text-sm font-semibold text-gold mb-1">Features</h3>
              <ul class="text-sm text-gray-300 list-disc list-inside">
                <li v-for="feature in selectedLocation.features" :key="feature">
                  {{ feature }}
                </li>
              </ul>
            </div>

            <!-- Monsters -->
            <div v-if="selectedLocation.monsters.length > 0">
              <h3 class="text-sm font-semibold text-red-400 mb-1">👹 Monsters</h3>
              <ul class="text-sm text-gray-300 list-disc list-inside">
                <li v-for="monster in selectedLocation.monsters" :key="monster">
                  {{ monster }}
                </li>
              </ul>
            </div>

            <!-- Treasure -->
            <div v-if="selectedLocation.treasure.length > 0">
              <h3 class="text-sm font-semibold text-yellow-400 mb-1">💰 Treasure</h3>
              <ul class="text-sm text-gray-300 list-disc list-inside">
                <li v-for="item in selectedLocation.treasure" :key="item">
                  {{ item }}
                </li>
              </ul>
            </div>

            <!-- Traps -->
            <div v-if="selectedLocation.traps.length > 0">
              <h3 class="text-sm font-semibold text-purple-400 mb-1">⚠️ Traps</h3>
              <ul class="text-sm text-gray-300 list-disc list-inside">
                <li v-for="trap in selectedLocation.traps" :key="trap">
                  {{ trap }}
                </li>
              </ul>
            </div>

            <!-- NPCs -->
            <div v-if="selectedLocation.npcs.length > 0">
              <h3 class="text-sm font-semibold text-blue-400 mb-1">👤 NPCs</h3>
              <ul class="text-sm text-gray-300 list-disc list-inside">
                <li v-for="npc in selectedLocation.npcs" :key="npc">
                  {{ npc }}
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import type { Module, Location, ModuleGraph, GraphNode } from '~/composables/useApi'

const route = useRoute()
const api = useApi()

const moduleId = route.params.id as string

const module = ref<Module | null>(null)
const locations = ref<Location[]>([])
const graph = ref<ModuleGraph>({ nodes: [], edges: [] })
const loading = ref(true)
const error = ref<string | null>(null)

const viewMode = ref<'graph' | 'list'>('graph')
const selectedLocation = ref<Location | null>(null)

async function loadModule() {
  loading.value = true
  error.value = null

  try {
    const [moduleData, locationsData, graphData] = await Promise.all([
      api.getModule(moduleId),
      api.getModuleLocations(moduleId),
      api.getModuleGraph(moduleId),
    ])

    module.value = moduleData as Module
    locations.value = locationsData as Location[]
    graph.value = graphData
  } catch (e: any) {
    error.value = e.message || 'Failed to load module'
  } finally {
    loading.value = false
  }
}

function selectLocation(node: GraphNode) {
  const location = locations.value.find(l => l.id === node.id)
  if (location) {
    selectedLocation.value = location
  }
}

function selectLocationById(id: string) {
  const location = locations.value.find(l => l.id === id)
  if (location) {
    selectedLocation.value = location
  }
}

onMounted(loadModule)
</script>

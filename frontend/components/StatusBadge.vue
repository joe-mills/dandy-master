<template>
  <span
    class="px-2 py-1 rounded-full text-xs font-medium"
    :class="statusClasses"
  >
    {{ statusText }}
  </span>
</template>

<script setup lang="ts">
const props = defineProps<{
  status: string
}>()

const statusClasses = computed(() => {
  switch (props.status) {
    case 'completed':
      return 'bg-green-500/20 text-green-400'
    case 'processing':
      return 'bg-yellow-500/20 text-yellow-400 animate-pulse'
    case 'failed':
      return 'bg-red-500/20 text-red-400'
    default:
      return 'bg-gray-500/20 text-gray-400'
  }
})

const statusText = computed(() => {
  switch (props.status) {
    case 'completed':
      return 'Ready'
    case 'processing':
      return 'Parsing...'
    case 'failed':
      return 'Failed'
    default:
      return 'Pending'
  }
})
</script>

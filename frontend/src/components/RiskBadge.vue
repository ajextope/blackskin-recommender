<template>
  <span :class="badgeClass" class="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold uppercase tracking-wide">
    <span>{{ icon }}</span>
    {{ level }}
  </span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  level: { type: String, required: true }  // critical | high | medium | low
})

const config = {
  critical: { class: 'bg-red-100 text-red-800',      icon: '🚨' },
  high:     { class: 'bg-orange-100 text-orange-800', icon: '⚠️' },
  medium:   { class: 'bg-yellow-100 text-yellow-700', icon: '⚡' },
  low:      { class: 'bg-green-100 text-green-800',   icon: '✅' },
  safe:     { class: 'bg-emerald-100 text-emerald-800', icon: '✅' },
  sensitive:{ class: 'bg-red-100 text-red-800',       icon: '⚠️' },
}

const badgeClass = computed(() => config[props.level?.toLowerCase()]?.class || 'bg-gray-100 text-gray-600')
const icon = computed(() => config[props.level?.toLowerCase()]?.icon || '❓')
</script>

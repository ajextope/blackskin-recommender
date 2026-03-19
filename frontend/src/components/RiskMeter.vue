<template>
  <div class="flex flex-col items-center gap-2">
    <div class="relative w-36 h-36">
      <svg viewBox="0 0 120 120" class="w-full h-full -rotate-90">
        <!-- Background arc -->
        <circle cx="60" cy="60" r="50" fill="none" stroke="#f3f4f6"
          stroke-width="12" stroke-dasharray="251.3" stroke-dashoffset="0"
          stroke-linecap="round" />
        <!-- Progress arc -->
        <circle cx="60" cy="60" r="50" fill="none" :stroke="color"
          stroke-width="12"
          :stroke-dasharray="circumference"
          :stroke-dashoffset="dashOffset"
          stroke-linecap="round"
          style="transition: stroke-dashoffset 0.8s ease" />
      </svg>
      <div class="absolute inset-0 flex flex-col items-center justify-center rotate-0">
        <span class="text-2xl font-black text-gray-900">{{ Math.round(score) }}</span>
        <span class="text-xs text-gray-400 font-medium">/ 100</span>
      </div>
    </div>
    <div class="text-center">
      <div class="text-xs text-gray-500 font-medium">Risk Score</div>
      <RiskBadge :level="level" />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import RiskBadge from './RiskBadge.vue'

const props = defineProps({
  score: { type: Number, default: 0 },
  level: { type: String, default: 'low' }
})

const circumference = 251.3
const dashOffset = computed(() => circumference - (props.score / 100) * circumference)

const color = computed(() => {
  if (props.score >= 85) return '#dc2626'
  if (props.score >= 65) return '#ea580c'
  if (props.score >= 40) return '#ca8a04'
  return '#16a34a'
})
</script>

<template>
  <div class="card border-l-4" :class="borderColor">
    <div class="flex flex-col sm:flex-row sm:items-start gap-6">

      <!-- Risk Meter -->
      <div class="flex-shrink-0 flex justify-center">
        <RiskMeter :score="result.risk_score" :level="result.risk_level" />
      </div>

      <!-- Details -->
      <div class="flex-1 min-w-0">
        <div class="flex flex-wrap items-center gap-2 mb-3">
          <h3 class="text-lg font-bold text-gray-900 truncate">{{ result.ingredient_name }}</h3>
          <RiskBadge :level="result.prediction" />
          <RiskBadge :level="result.risk_level" />
          <span v-if="result.from_cache" class="text-xs text-gray-400 bg-gray-100 px-2 py-0.5 rounded-full">cached</span>
        </div>

        <!-- Confidence bar -->
        <div class="mb-4">
          <div class="flex justify-between text-xs text-gray-500 mb-1">
            <span>Model Confidence</span>
            <span class="font-semibold">{{ (result.confidence * 100).toFixed(1) }}%</span>
          </div>
          <div class="w-full bg-gray-100 rounded-full h-2">
            <div class="h-2 rounded-full transition-all duration-700"
              :class="confidenceBarColor"
              :style="{ width: (result.confidence * 100) + '%' }" />
          </div>
        </div>

        <!-- Risk factors -->
        <div v-if="result.top_risk_factors?.length" class="mb-4">
          <div class="text-xs font-semibold text-gray-600 mb-2 uppercase tracking-wide">Risk Factors</div>
          <ul class="space-y-1.5">
            <li v-for="(factor, i) in result.top_risk_factors" :key="i"
              class="flex gap-2 text-sm text-gray-700">
              <span class="text-orange-500 flex-shrink-0 mt-0.5">⚠</span>
              {{ factor }}
            </li>
          </ul>
        </div>

        <!-- Recommendation -->
        <div class="rounded-xl p-3.5" :class="recoBg">
          <div class="text-xs font-bold uppercase tracking-wide mb-1" :class="recoText">
            Black Skin Recommendation
          </div>
          <p class="text-sm" :class="recoText">{{ result.black_skin_recommendation }}</p>
        </div>

        <div class="mt-3 text-xs text-gray-400">
          Model: {{ result.model_used }}
          <span v-if="result.timestamp"> · {{ formatTime(result.timestamp) }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import RiskBadge from './RiskBadge.vue'
import RiskMeter from './RiskMeter.vue'

const props = defineProps({ result: { type: Object, required: true } })

const borderColor = computed(() => ({
  critical: 'border-l-red-500',
  high:     'border-l-orange-500',
  medium:   'border-l-yellow-400',
  low:      'border-l-green-500',
}[props.result.risk_level] || 'border-l-gray-300'))

const confidenceBarColor = computed(() => ({
  critical: 'bg-red-500',
  high:     'bg-orange-500',
  medium:   'bg-yellow-400',
  low:      'bg-green-500',
}[props.result.risk_level] || 'bg-blue-500'))

const recoBg = computed(() => ({
  critical: 'bg-red-50',
  high:     'bg-orange-50',
  medium:   'bg-yellow-50',
  low:      'bg-green-50',
}[props.result.risk_level] || 'bg-gray-50'))

const recoText = computed(() => ({
  critical: 'text-red-800',
  high:     'text-orange-800',
  medium:   'text-yellow-800',
  low:      'text-green-800',
}[props.result.risk_level] || 'text-gray-700'))

function formatTime(ts) {
  return new Date(ts).toLocaleTimeString()
}
</script>

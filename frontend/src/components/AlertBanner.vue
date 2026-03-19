<template>
  <div v-if="message" :class="wrapClass" class="rounded-xl px-4 py-3 flex items-start gap-3 text-sm">
    <span class="flex-shrink-0 mt-0.5">{{ icon }}</span>
    <span class="flex-1">{{ message }}</span>
    <button v-if="dismissible" @click="$emit('dismiss')" class="flex-shrink-0 opacity-60 hover:opacity-100">✕</button>
  </div>
</template>

<script setup>
import { computed } from 'vue'
defineEmits(['dismiss'])
const props = defineProps({
  message: String,
  type: { type: String, default: 'error' }, // error | warning | success | info
  dismissible: { type: Boolean, default: true }
})
const config = {
  error:   { class: 'bg-red-50 text-red-800 border border-red-200',     icon: '🚨' },
  warning: { class: 'bg-yellow-50 text-yellow-800 border border-yellow-200', icon: '⚠️' },
  success: { class: 'bg-green-50 text-green-800 border border-green-200',  icon: '✅' },
  info:    { class: 'bg-blue-50 text-blue-800 border border-blue-200',    icon: 'ℹ️' },
}
const wrapClass = computed(() => config[props.type]?.class || config.info.class)
const icon = computed(() => config[props.type]?.icon || 'ℹ️')
</script>

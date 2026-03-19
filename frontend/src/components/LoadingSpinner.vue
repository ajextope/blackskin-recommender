<template>
  <div class="flex flex-col items-center justify-center gap-3 py-12">
    <div class="relative w-12 h-12">
      <div class="absolute inset-0 rounded-full border-4 border-brand-100"></div>
      <div class="absolute inset-0 rounded-full border-4 border-brand-600 border-t-transparent animate-spin"></div>
    </div>
    <p class="text-sm text-gray-500 font-medium">{{ message }}</p>
  </div>
</template>

<script setup>
defineProps({
  message: { type: String, default: 'Analysing...' }
})
</script>

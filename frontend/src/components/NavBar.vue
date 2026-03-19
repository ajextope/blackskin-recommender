<template>
  <header class="sticky top-0 z-50 bg-white border-b border-gray-100 shadow-sm">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex items-center justify-between h-16">

        <!-- Logo -->
        <RouterLink to="/" class="flex items-center gap-2.5 group">
          <div class="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-brand-800 flex items-center justify-center shadow">
            <span class="text-white font-black text-sm">BS</span>
          </div>
          <div class="leading-tight">
            <div class="font-bold text-gray-900 text-sm group-hover:text-brand-600 transition-colors">BlackSkin ML</div>
            <div class="text-xs text-gray-400 hidden sm:block">Makeup Safety Predictor</div>
          </div>
        </RouterLink>

        <!-- Desktop nav -->
        <nav class="hidden md:flex items-center gap-1">
          <RouterLink
            v-for="link in navLinks"
            :key="link.to"
            :to="link.to"
            class="flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-sm font-medium text-gray-600
                   hover:text-brand-700 hover:bg-brand-50 transition-all duration-150"
            active-class="!text-brand-700 !bg-brand-50"
          >
            <span>{{ link.icon }}</span>
            {{ link.label }}
          </RouterLink>
        </nav>

        <!-- Mobile menu button -->
        <button
          class="md:hidden p-2 rounded-lg text-gray-500 hover:bg-gray-100"
          @click="mobileOpen = !mobileOpen"
          aria-label="Toggle menu"
        >
          <span class="text-lg">{{ mobileOpen ? '✕' : '☰' }}</span>
        </button>
      </div>
    </div>

    <!-- Mobile menu -->
    <Transition name="slide-down">
      <div v-if="mobileOpen" class="md:hidden border-t border-gray-100 bg-white">
        <div class="px-4 py-3 space-y-1">
          <RouterLink
            v-for="link in navLinks"
            :key="link.to"
            :to="link.to"
            class="flex items-center gap-2 px-3 py-2.5 rounded-lg text-sm font-medium text-gray-700
                   hover:bg-brand-50 hover:text-brand-700 transition-colors"
            active-class="!bg-brand-50 !text-brand-700"
            @click="mobileOpen = false"
          >
            <span>{{ link.icon }}</span>
            {{ link.label }}
          </RouterLink>
        </div>
      </div>
    </Transition>
  </header>
</template>

<script setup>
import { ref } from 'vue'

const mobileOpen = ref(false)
const navLinks = [
  { to: '/',            icon: '🏠', label: 'Home'        },
  { to: '/predict',     icon: '🔬', label: 'Check Ingredient' },
  { to: '/recommend',   icon: '💡', label: 'Recommender' },
  { to: '/ingredients', icon: '📋', label: 'Database'    },
  { to: '/dashboard',   icon: '📊', label: 'Dashboard'   },
]
</script>

<style scoped>
.slide-down-enter-active, .slide-down-leave-active { transition: all 0.2s ease; }
.slide-down-enter-from, .slide-down-leave-to { opacity: 0; transform: translateY(-8px); }
</style>

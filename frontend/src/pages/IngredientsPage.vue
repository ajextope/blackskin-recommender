<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">

    <div class="mb-8">
      <h1 class="text-3xl font-black text-gray-900 mb-2">📋 Ingredient Safety Database</h1>
      <p class="text-gray-500 max-w-2xl">
        Browse the curated database of makeup ingredients with molecular descriptors, EWG hazard scores,
        and Black-skin-specific safety notes.
      </p>
    </div>

    <!-- Filters -->
    <div class="card mb-6">
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div>
          <label class="label">Search</label>
          <input v-model="search" class="input-field" placeholder="Search ingredient name..." />
        </div>
        <div>
          <label class="label">Category</label>
          <select v-model="selectedCategory" class="input-field">
            <option value="">All Categories</option>
            <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
          </select>
        </div>
        <div>
          <label class="label">Risk Filter</label>
          <select v-model="sensitiveFilter" class="input-field">
            <option value="">All</option>
            <option value="0">✅ Safe Only</option>
            <option value="1">⚠️ Sensitive Only</option>
          </select>
        </div>
      </div>
    </div>

    <!-- Stats row -->
    <div class="grid grid-cols-3 gap-4 mb-6">
      <div class="card text-center !py-4">
        <div class="text-xl font-black text-gray-900">{{ filtered.length }}</div>
        <div class="text-xs text-gray-500">Showing</div>
      </div>
      <div class="card text-center !py-4 bg-red-50">
        <div class="text-xl font-black text-red-600">{{ sensitiveInFiltered }}</div>
        <div class="text-xs text-gray-500">Sensitive</div>
      </div>
      <div class="card text-center !py-4 bg-green-50">
        <div class="text-xl font-black text-green-600">{{ safeInFiltered }}</div>
        <div class="text-xs text-gray-500">Safe</div>
      </div>
    </div>

    <!-- Loading -->
    <LoadingSpinner v-if="loading" message="Loading ingredient database..." />

    <!-- Table -->
    <div v-else class="card !p-0 overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead class="bg-gray-50 border-b border-gray-100">
            <tr>
              <th v-for="col in columns" :key="col.key"
                class="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide whitespace-nowrap">
                {{ col.label }}
              </th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="ing in paginated" :key="ing.ingredient_id"
              class="border-b border-gray-50 hover:bg-gray-50 transition-colors cursor-pointer"
              @click="selected = selected?.ingredient_id === ing.ingredient_id ? null : ing">
              <td class="px-4 py-3 font-medium text-gray-900 max-w-xs">
                <div class="truncate">{{ ing.ingredient_name }}</div>
              </td>
              <td class="px-4 py-3 text-gray-500 whitespace-nowrap">{{ ing.category }}</td>
              <td class="px-4 py-3">
                <RiskBadge :level="ing.sensitive_label ? 'sensitive' : 'safe'" />
              </td>
              <td class="px-4 py-3">
                <div class="flex items-center gap-1.5">
                  <div class="w-16 bg-gray-200 rounded-full h-1.5">
                    <div class="h-1.5 rounded-full"
                      :class="ing.ewg_score >= 7 ? 'bg-red-500' : ing.ewg_score >= 4 ? 'bg-yellow-400' : 'bg-green-500'"
                      :style="{ width: (ing.ewg_score / 10 * 100) + '%' }" />
                  </div>
                  <span class="text-xs font-semibold text-gray-600">{{ ing.ewg_score }}</span>
                </div>
              </td>
              <td class="px-4 py-3 text-center">
                <span v-if="ing.known_irritant" class="text-orange-500" title="Known Irritant">⚠️</span>
                <span v-else class="text-gray-300">—</span>
              </td>
              <td class="px-4 py-3 text-center">
                <span v-if="ing.known_sensitizer" class="text-red-500" title="Known Sensitizer">🔴</span>
                <span v-else class="text-gray-300">—</span>
              </td>
              <td class="px-4 py-3 text-center">
                <span v-if="ing.hyperpigmentation_risk" class="text-purple-500" title="Hyperpig Risk">🟣</span>
                <span v-else class="text-gray-300">—</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <div class="px-4 py-3 flex items-center justify-between border-t border-gray-100 bg-gray-50">
        <span class="text-xs text-gray-500">Page {{ page }} of {{ totalPages }}</span>
        <div class="flex gap-2">
          <button @click="page--" :disabled="page === 1" class="btn-secondary !px-3 !py-1.5 !text-xs disabled:opacity-40">← Prev</button>
          <button @click="page++" :disabled="page >= totalPages" class="btn-secondary !px-3 !py-1.5 !text-xs disabled:opacity-40">Next →</button>
        </div>
      </div>
    </div>

    <!-- Side drawer detail -->
    <Transition name="slide-up">
      <div v-if="selected" class="fixed bottom-0 left-0 right-0 bg-white shadow-2xl border-t border-gray-200 z-40 p-6 max-h-64 overflow-y-auto">
        <div class="max-w-4xl mx-auto">
          <div class="flex justify-between items-start mb-3">
            <h3 class="font-bold text-lg text-gray-900">{{ selected.ingredient_name }}</h3>
            <button @click="selected = null" class="text-gray-400 hover:text-gray-700 text-xl leading-none">✕</button>
          </div>
          <p class="text-sm text-gray-600 leading-relaxed">{{ selected.black_skin_note }}</p>
          <div class="flex flex-wrap gap-2 mt-3">
            <span class="text-xs bg-gray-100 text-gray-600 rounded-full px-3 py-1">MW: {{ selected.molecular_weight }}</span>
            <span class="text-xs bg-gray-100 text-gray-600 rounded-full px-3 py-1">LogP: {{ selected.logp }}</span>
            <span class="text-xs bg-gray-100 text-gray-600 rounded-full px-3 py-1">TPSA: {{ selected.tpsa }}</span>
            <span class="text-xs bg-gray-100 text-gray-600 rounded-full px-3 py-1">EWG: {{ selected.ewg_score }}/10</span>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '@/services/api'
import RiskBadge from '@/components/RiskBadge.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'

const ingredients = ref([])
const categories = ref([])
const loading = ref(false)
const search = ref('')
const selectedCategory = ref('')
const sensitiveFilter = ref('')
const selected = ref(null)
const page = ref(1)
const pageSize = 15

const columns = [
  { key: 'ingredient_name', label: 'Ingredient' },
  { key: 'category',        label: 'Category' },
  { key: 'sensitive_label', label: 'Status' },
  { key: 'ewg_score',       label: 'EWG Score' },
  { key: 'known_irritant',  label: 'Irritant' },
  { key: 'known_sensitizer', label: 'Sensitizer' },
  { key: 'hyperpigmentation_risk', label: 'Hyperpig.' },
]

const filtered = computed(() => {
  let list = ingredients.value
  if (search.value) list = list.filter(i => i.ingredient_name.toLowerCase().includes(search.value.toLowerCase()))
  if (selectedCategory.value) list = list.filter(i => i.category === selectedCategory.value)
  if (sensitiveFilter.value !== '') list = list.filter(i => String(i.sensitive_label) === sensitiveFilter.value)
  return list
})

const totalPages = computed(() => Math.ceil(filtered.value.length / pageSize) || 1)
const paginated = computed(() => filtered.value.slice((page.value - 1) * pageSize, page.value * pageSize))
const sensitiveInFiltered = computed(() => filtered.value.filter(i => i.sensitive_label === 1).length)
const safeInFiltered = computed(() => filtered.value.filter(i => i.sensitive_label === 0).length)

onMounted(async () => {
  loading.value = true
  try {
    const [ingRes, catRes] = await Promise.all([
      api.listIngredients({ page_size: 100 }),
      api.getIngredientCategories()
    ])
    ingredients.value = ingRes.results
    categories.value = catRes.categories
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.slide-up-enter-active, .slide-up-leave-active { transition: transform 0.25s ease, opacity 0.25s ease; }
.slide-up-enter-from, .slide-up-leave-to { transform: translateY(100%); opacity: 0; }
</style>

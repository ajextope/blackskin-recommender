<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">

    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-3xl font-black text-gray-900 mb-2">🔬 Ingredient Sensitivity Checker</h1>
      <p class="text-gray-500 max-w-2xl">
        Enter a makeup ingredient's details to predict its sensitivity risk for Black skin (Fitzpatrick IV–VI).
        Use the <strong>Batch mode</strong> to analyse an entire product's ingredient list at once.
      </p>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-5 gap-8">

      <!-- Form panel -->
      <div class="lg:col-span-2 space-y-5">

        <!-- Mode toggle -->
        <div class="card !p-1.5 flex gap-1">
          <button
            v-for="m in modes" :key="m.key"
            class="flex-1 py-2 text-sm font-semibold rounded-lg transition-all"
            :class="mode === m.key ? 'bg-brand-600 text-white shadow' : 'text-gray-500 hover:text-gray-700'"
            @click="mode = m.key">
            {{ m.label }}
          </button>
        </div>

        <!-- Single mode form -->
        <div v-if="mode === 'single'" class="card space-y-4">
          <div>
            <label class="label">Ingredient Name <span class="text-red-500">*</span></label>
            <input v-model="form.ingredient_name" class="input-field"
              placeholder="e.g. Sodium Lauryl Sulfate" />
          </div>

          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="label">Molecular Weight</label>
              <input v-model.number="form.molecular_weight" type="number" class="input-field" placeholder="e.g. 288.4" />
            </div>
            <div>
              <label class="label">LogP</label>
              <input v-model.number="form.logp" type="number" step="0.01" class="input-field" placeholder="e.g. 1.6" />
            </div>
            <div>
              <label class="label">TPSA</label>
              <input v-model.number="form.tpsa" type="number" step="0.1" class="input-field" placeholder="e.g. 81.3" />
            </div>
            <div>
              <label class="label">EWG Score (1–10)</label>
              <input v-model.number="form.ewg_score" type="number" min="1" max="10" class="input-field" placeholder="e.g. 6" />
            </div>
          </div>

          <div class="space-y-2.5">
            <label class="label">Risk Flags</label>
            <label v-for="flag in riskFlags" :key="flag.key" class="flex items-center gap-2.5 cursor-pointer group">
              <input type="checkbox" v-model="form[flag.key]"
                class="w-4 h-4 rounded border-gray-300 text-brand-600 focus:ring-brand-400" />
              <span class="text-sm text-gray-700 group-hover:text-gray-900">{{ flag.label }}</span>
            </label>
          </div>

          <button @click="runPredict" :disabled="!form.ingredient_name || store.loading"
            class="btn-primary w-full justify-center">
            <span v-if="store.loading">⏳ Analysing...</span>
            <span v-else>🔬 Predict Sensitivity</span>
          </button>

          <button @click="loadExample" class="btn-secondary w-full justify-center text-xs">
            Load Example: SLS
          </button>
        </div>

        <!-- Batch mode form -->
        <div v-else class="card space-y-4">
          <div>
            <label class="label">Ingredient List (one per line) <span class="text-red-500">*</span></label>
            <textarea v-model="batchText" rows="10" class="input-field resize-none font-mono text-xs"
              placeholder="Water&#10;Glycerin&#10;Sodium Lauryl Sulfate&#10;Niacinamide&#10;..." />
            <p class="text-xs text-gray-400 mt-1">{{ batchLines.length }} ingredients detected</p>
          </div>
          <button @click="runBatch" :disabled="batchLines.length === 0 || store.loading"
            class="btn-primary w-full justify-center">
            <span v-if="store.loading">⏳ Analysing {{ batchLines.length }} ingredients...</span>
            <span v-else>🔬 Analyse All Ingredients</span>
          </button>
          <button @click="loadBatchExample" class="btn-secondary w-full justify-center text-xs">
            Load Example Product
          </button>
        </div>

        <AlertBanner :message="store.error" type="error" @dismiss="store.error = null" />
      </div>

      <!-- Results panel -->
      <div class="lg:col-span-3 space-y-5">

        <!-- Batch summary -->
        <div v-if="mode === 'batch' && store.lastBatchResult" class="card">
          <h3 class="font-bold text-gray-900 mb-4">Product Analysis Summary</h3>
          <div class="grid grid-cols-3 gap-4 mb-4">
            <div class="text-center bg-gray-50 rounded-xl p-3">
              <div class="text-2xl font-black text-gray-900">{{ store.lastBatchResult.total_ingredients }}</div>
              <div class="text-xs text-gray-500">Total</div>
            </div>
            <div class="text-center bg-red-50 rounded-xl p-3">
              <div class="text-2xl font-black text-red-600">{{ store.lastBatchResult.sensitive_count }}</div>
              <div class="text-xs text-gray-500">Sensitive</div>
            </div>
            <div class="text-center bg-green-50 rounded-xl p-3">
              <div class="text-2xl font-black text-green-600">{{ store.lastBatchResult.safe_count }}</div>
              <div class="text-xs text-gray-500">Safe</div>
            </div>
          </div>
          <div class="text-sm font-medium rounded-xl p-3 bg-gray-50 text-gray-700">
            {{ store.lastBatchResult.overall_product_risk }}
          </div>
        </div>

        <!-- Loading -->
        <LoadingSpinner v-if="store.loading" message="Running ML prediction..." />

        <!-- Results list -->
        <template v-else-if="displayResults.length">
          <div class="flex items-center justify-between mb-2">
            <span class="text-sm font-semibold text-gray-600">{{ displayResults.length }} result(s)</span>
            <button @click="store.clearHistory()" class="text-xs text-gray-400 hover:text-red-500 transition-colors">
              Clear All
            </button>
          </div>
          <PredictionResultCard
            v-for="(r, i) in displayResults"
            :key="i"
            :result="r" />
        </template>

        <!-- Empty state -->
        <div v-else class="card text-center py-16 text-gray-400">
          <div class="text-5xl mb-4">🔬</div>
          <p class="font-medium">Enter an ingredient above to see the prediction results here.</p>
          <p class="text-sm mt-1">Results include risk level, confidence score, and tailored Black skin advice.</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { usePredictionStore } from '@/stores'
import PredictionResultCard from '@/components/PredictionResultCard.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import AlertBanner from '@/components/AlertBanner.vue'

const store = usePredictionStore()
const mode = ref('single')
const modes = [{ key: 'single', label: '🔬 Single Ingredient' }, { key: 'batch', label: '📋 Full Product' }]

const form = ref({
  ingredient_name: '',
  molecular_weight: null, logp: null, tpsa: null,
  ewg_score: null, known_irritant: false,
  known_sensitizer: false, hyperpigmentation_risk: false,
})

const riskFlags = [
  { key: 'known_irritant', label: '⚠️ Known Skin Irritant' },
  { key: 'known_sensitizer', label: '🔴 Known Sensitizer / Allergen' },
  { key: 'hyperpigmentation_risk', label: '🟠 Hyperpigmentation Risk (Black Skin)' },
]

const batchText = ref('')
const batchLines = computed(() =>
  batchText.value.split('\n').map(l => l.trim()).filter(Boolean)
)

const displayResults = computed(() =>
  mode.value === 'batch' && store.lastBatchResult
    ? store.lastBatchResult.results
    : store.history.slice(0, 10)
)

async function runPredict() {
  if (!form.value.ingredient_name) return
  try {
    await store.predict({ ...form.value })
  } catch {}
}

async function runBatch() {
  const ingredients = batchLines.value.map(name => ({ ingredient_name: name }))
  try { await store.batchPredict(ingredients) } catch {}
}

function loadExample() {
  form.value = {
    ingredient_name: 'Sodium Lauryl Sulfate (SLS)',
    molecular_weight: 288.4, logp: 1.6, tpsa: 81.3,
    ewg_score: 6, known_irritant: true,
    known_sensitizer: true, hyperpigmentation_risk: false,
  }
}

function loadBatchExample() {
  batchText.value = `Water\nGlycerol\nNiacinamide\nSodium Lauryl Sulfate (SLS)\nBenzoyl Peroxide\nArtificial Fragrance (Mixed)\nHydroquinone\nZinc Oxide\nAloe Vera Extract\nCeramide NP`
}
</script>

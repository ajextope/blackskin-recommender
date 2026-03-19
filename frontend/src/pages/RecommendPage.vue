<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">

    <div class="mb-8">
      <h1 class="text-3xl font-black text-gray-900 mb-2">💡 Product Recommender</h1>
      <p class="text-gray-500 max-w-2xl">
        Paste your makeup product's ingredient list. Our content-based filtering engine will
        identify high-risk ingredients and recommend safer alternatives tailored for Black skin.
      </p>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-5 gap-8">

      <!-- Input panel -->
      <div class="lg:col-span-2 space-y-5">
        <div class="card space-y-4">
          <div>
            <label class="label">Product Ingredients (one per line) <span class="text-red-500">*</span></label>
            <textarea v-model="ingredientText" rows="12"
              class="input-field resize-none font-mono text-xs"
              placeholder="Water&#10;Glycerin&#10;Sodium Lauryl Sulfate&#10;Artificial Fragrance (Mixed)&#10;Methylisothiazolinone (MIT)&#10;..." />
            <p class="text-xs text-gray-400 mt-1">{{ lines.length }} ingredients entered</p>
          </div>

          <div>
            <label class="label">Number of Recommendations</label>
            <input v-model.number="topN" type="number" min="1" max="15" class="input-field" />
          </div>

          <button @click="runRecommend" :disabled="lines.length === 0 || store.loading"
            class="btn-primary w-full justify-center">
            <span v-if="store.loading">⏳ Finding safer alternatives...</span>
            <span v-else>💡 Get Recommendations</span>
          </button>

          <button @click="loadExample" class="btn-secondary w-full justify-center text-xs">
            Load High-Risk Example
          </button>
        </div>

        <AlertBanner :message="store.error" type="error" @dismiss="store.error = null" />

        <!-- Quick tip -->
        <div class="card bg-brand-50 border-brand-200 text-sm text-brand-900 space-y-1">
          <div class="font-bold">💡 How to use</div>
          <p>Copy the ingredient list from the back of your product's packaging or from the brand's website, paste it here, and get instant safety analysis.</p>
        </div>
      </div>

      <!-- Results panel -->
      <div class="lg:col-span-3 space-y-5">

        <LoadingSpinner v-if="store.loading" message="Analysing ingredients and finding alternatives..." />

        <template v-else-if="store.results">

          <!-- Summary banner -->
          <div class="card" :class="summaryBg">
            <p class="font-semibold text-gray-800">{{ store.results.recommendation_summary }}</p>
          </div>

          <!-- Flagged ingredients -->
          <div v-if="store.results.flagged_ingredients?.length" class="card border-orange-200">
            <h3 class="font-bold text-orange-800 mb-3 flex items-center gap-2">
              <span>⚠️</span> High-Risk Ingredients Detected
            </h3>
            <div class="flex flex-wrap gap-2">
              <span v-for="ing in store.results.flagged_ingredients" :key="ing"
                class="px-3 py-1 bg-red-100 text-red-800 rounded-full text-xs font-semibold">
                {{ ing }}
              </span>
            </div>
          </div>

          <!-- Safe alternatives -->
          <div v-if="store.results.safe_alternatives?.length">
            <h3 class="font-bold text-gray-900 mb-4 flex items-center gap-2">
              <span>✅</span> Safer Alternatives
            </h3>
            <div class="space-y-4">
              <div v-for="(prod, i) in store.results.safe_alternatives" :key="prod.product_id"
                class="card hover:shadow-md transition-shadow border-l-4"
                :class="i === 0 ? 'border-l-green-500' : 'border-l-gray-200'">

                <div class="flex items-start justify-between gap-4 mb-3">
                  <div>
                    <div class="flex items-center gap-2 flex-wrap">
                      <span v-if="i === 0"
                        class="text-xs bg-green-100 text-green-800 font-bold px-2 py-0.5 rounded-full">
                        🏆 Top Pick
                      </span>
                      <span class="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full">{{ prod.category }}</span>
                    </div>
                    <h4 class="font-bold text-gray-900 mt-1">{{ prod.product_name }}</h4>
                    <p class="text-xs text-gray-500">{{ prod.brand }}</p>
                  </div>
                  <div class="text-right flex-shrink-0">
                    <div class="text-lg font-black text-brand-700">${{ prod.price_usd.toFixed(2) }}</div>
                    <RiskBadge :level="riskLevel(prod.overall_risk_score)" />
                  </div>
                </div>

                <!-- Risk bar -->
                <div class="mb-3">
                  <div class="flex justify-between text-xs text-gray-500 mb-1">
                    <span>Overall Risk Score</span>
                    <span class="font-semibold">{{ prod.overall_risk_score.toFixed(0) }} / 100</span>
                  </div>
                  <div class="w-full bg-gray-100 rounded-full h-2">
                    <div class="h-2 rounded-full transition-all duration-700"
                      :class="riskBarColor(prod.overall_risk_score)"
                      :style="{ width: prod.overall_risk_score + '%' }" />
                  </div>
                </div>

                <!-- Ingredient counts -->
                <div class="flex gap-4 text-xs mb-3">
                  <span class="text-green-700 font-semibold">✅ {{ prod.safe_ingredient_count }} safe</span>
                  <span v-if="prod.risk_ingredient_count > 0" class="text-red-600 font-semibold">
                    ⚠️ {{ prod.risk_ingredient_count }} risky
                  </span>
                </div>

                <p class="text-sm text-gray-600 italic">{{ prod.why_recommended }}</p>
              </div>
            </div>
          </div>

        </template>

        <!-- Empty state -->
        <div v-else class="card text-center py-16 text-gray-400">
          <div class="text-5xl mb-4">💡</div>
          <p class="font-medium">Enter your product's ingredient list to receive safer recommendations.</p>
          <p class="text-sm mt-1">We compare against our catalog to find the lowest-risk alternatives for Black skin.</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRecommendStore } from '@/stores'
import RiskBadge from '@/components/RiskBadge.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import AlertBanner from '@/components/AlertBanner.vue'

const store = useRecommendStore()
const ingredientText = ref('')
const topN = ref(5)

const lines = computed(() =>
  ingredientText.value.split('\n').map(l => l.trim()).filter(Boolean)
)

const summaryBg = computed(() => {
  const s = store.results?.recommendation_summary || ''
  if (s.includes('HIGH RISK')) return 'bg-red-50 border-red-200'
  if (s.includes('MODERATE')) return 'bg-orange-50 border-orange-200'
  if (s.includes('no detected')) return 'bg-green-50 border-green-200'
  return 'bg-yellow-50 border-yellow-200'
})

function riskLevel(score) {
  if (score >= 65) return 'high'
  if (score >= 40) return 'medium'
  return 'low'
}

function riskBarColor(score) {
  if (score >= 65) return 'bg-orange-500'
  if (score >= 40) return 'bg-yellow-400'
  return 'bg-green-500'
}

async function runRecommend() {
  try { await store.recommend(lines.value, topN.value) } catch {}
}

function loadExample() {
  ingredientText.value = [
    'Water', 'Mineral Oil (Unrefined)', 'Sodium Lauryl Sulfate (SLS)',
    'Artificial Fragrance (Mixed)', 'Methylisothiazolinone (MIT)',
    'Hydroquinone', 'Benzoyl Peroxide', 'Parabens (Methylparaben)',
    'DMDM Hydantoin', 'Talc (Uncoated)',
  ].join('\n')
}
</script>

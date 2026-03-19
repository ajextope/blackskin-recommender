<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
    <div class="mb-8">
      <h1 class="text-3xl font-black text-gray-900 mb-2">📊 Model Dashboard</h1>
      <p class="text-gray-500">System statistics, model performance metrics, and prediction history.</p>
    </div>

    <LoadingSpinner v-if="statsStore.loading" message="Loading dashboard..." />

    <div v-else class="space-y-8">

      <!-- KPI cards -->
      <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div v-for="kpi in kpis" :key="kpi.label"
          class="card text-center hover:shadow-md transition-shadow"
          :class="kpi.bg || ''">
          <div class="text-3xl font-black mb-1" :class="kpi.color">{{ kpi.value }}</div>
          <div class="text-xs font-semibold text-gray-500 uppercase tracking-wide">{{ kpi.label }}</div>
          <div v-if="kpi.sub" class="text-xs text-gray-400 mt-0.5">{{ kpi.sub }}</div>
        </div>
      </div>

      <!-- Model metrics -->
      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">

        <div class="card">
          <h3 class="font-bold text-gray-900 mb-5 flex items-center gap-2">
            🤖 Best Model Performance
            <span class="text-xs bg-brand-100 text-brand-700 rounded-full px-2 py-0.5 font-semibold">
              {{ modelInfo.best_model }}
            </span>
          </h3>
          <div class="space-y-4">
            <div v-for="metric in modelMetrics" :key="metric.label">
              <div class="flex justify-between text-sm mb-1">
                <span class="text-gray-600 font-medium">{{ metric.label }}</span>
                <span class="font-bold" :class="metric.color">{{ metric.value }}</span>
              </div>
              <div class="w-full bg-gray-100 rounded-full h-2.5">
                <div class="h-2.5 rounded-full transition-all duration-700"
                  :class="metric.barColor"
                  :style="{ width: (parseFloat(metric.value) * 100) + '%' }" />
              </div>
            </div>
          </div>
        </div>

        <div class="card">
          <h3 class="font-bold text-gray-900 mb-5">📈 Dataset Distribution</h3>
          <div class="space-y-4">
            <div>
              <div class="flex justify-between text-sm mb-1.5">
                <span class="flex items-center gap-1.5"><span class="w-3 h-3 rounded-full bg-red-400 inline-block"></span> Sensitive Ingredients</span>
                <span class="font-bold text-red-600">{{ stats?.dataset?.sensitive_ingredients || 48 }}</span>
              </div>
              <div class="w-full bg-gray-100 rounded-full h-3">
                <div class="h-3 rounded-full bg-red-400 transition-all duration-700"
                  :style="{ width: sensitivePercent + '%' }" />
              </div>
            </div>
            <div>
              <div class="flex justify-between text-sm mb-1.5">
                <span class="flex items-center gap-1.5"><span class="w-3 h-3 rounded-full bg-green-400 inline-block"></span> Safe Ingredients</span>
                <span class="font-bold text-green-600">{{ stats?.dataset?.safe_ingredients || 33 }}</span>
              </div>
              <div class="w-full bg-gray-100 rounded-full h-3">
                <div class="h-3 rounded-full bg-green-400 transition-all duration-700"
                  :style="{ width: (100 - sensitivePercent) + '%' }" />
              </div>
            </div>
          </div>

          <div class="mt-6 grid grid-cols-2 gap-3">
            <div class="bg-gray-50 rounded-xl p-3 text-center">
              <div class="text-lg font-black text-gray-800">{{ stats?.dataset?.categories || 15 }}</div>
              <div class="text-xs text-gray-500">Ingredient Categories</div>
            </div>
            <div class="bg-gray-50 rounded-xl p-3 text-center">
              <div class="text-lg font-black text-gray-800">{{ (stats?.dataset?.avg_ewg_score || 4.8).toFixed(1) }}</div>
              <div class="text-xs text-gray-500">Avg. EWG Score</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Top feature importances -->
      <div class="card">
        <h3 class="font-bold text-gray-900 mb-5">🔑 Top Feature Importances (Random Forest)</h3>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-x-8 gap-y-3">
          <div v-for="feat in topFeatures" :key="feat.name">
            <div class="flex justify-between text-sm mb-1">
              <span class="text-gray-700 font-medium">{{ feat.label }}</span>
              <span class="font-bold text-brand-700">{{ (feat.value * 100).toFixed(1) }}%</span>
            </div>
            <div class="w-full bg-gray-100 rounded-full h-2">
              <div class="h-2 rounded-full bg-gradient-to-r from-brand-400 to-brand-600 transition-all duration-700"
                :style="{ width: (feat.value / maxFeatureImportance * 100) + '%' }" />
            </div>
          </div>
        </div>
      </div>

      <!-- Session prediction history -->
      <div class="card">
        <div class="flex justify-between items-center mb-5">
          <h3 class="font-bold text-gray-900">🕑 Session Prediction History</h3>
          <span class="text-xs text-gray-400">{{ predStore.totalPredictions }} predictions this session</span>
        </div>
        <div v-if="predStore.history.length === 0" class="text-center py-8 text-gray-400 text-sm">
          No predictions yet in this session. <RouterLink to="/predict" class="text-brand-600 font-semibold">Make a prediction →</RouterLink>
        </div>
        <div v-else class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead class="text-xs text-gray-500 uppercase tracking-wide">
              <tr>
                <th class="text-left pb-2">Ingredient</th>
                <th class="text-left pb-2">Prediction</th>
                <th class="text-left pb-2">Risk Level</th>
                <th class="text-left pb-2">Score</th>
                <th class="text-left pb-2">Confidence</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-50">
              <tr v-for="p in predStore.history.slice(0, 10)" :key="p.ingredient_name + p.timestamp"
                class="hover:bg-gray-50">
                <td class="py-2.5 font-medium text-gray-900 max-w-xs truncate pr-4">{{ p.ingredient_name }}</td>
                <td class="py-2.5"><RiskBadge :level="p.prediction" /></td>
                <td class="py-2.5"><RiskBadge :level="p.risk_level" /></td>
                <td class="py-2.5 font-mono text-gray-600">{{ p.risk_score }}</td>
                <td class="py-2.5 text-gray-600">{{ (p.confidence * 100).toFixed(1) }}%</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Data sources -->
      <div class="card">
        <h3 class="font-bold text-gray-900 mb-5">📚 Data Sources</h3>
        <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
          <div v-for="source in dataSources" :key="source.name"
            class="bg-gray-50 rounded-xl p-4 hover:bg-brand-50 transition-colors">
            <div class="text-2xl mb-2">{{ source.icon }}</div>
            <div class="font-semibold text-gray-900 text-sm">{{ source.name }}</div>
            <div class="text-xs text-gray-500 mt-1">{{ source.desc }}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useStatsStore, usePredictionStore } from '@/stores'
import RiskBadge from '@/components/RiskBadge.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'

const statsStore = useStatsStore()
const predStore = usePredictionStore()

const stats = computed(() => statsStore.stats)
const modelInfo = computed(() => stats.value?.model || {})

const kpis = computed(() => [
  { label: 'Total Ingredients', value: stats.value?.dataset?.total_ingredients || 81, color: 'text-gray-900' },
  { label: 'Sensitive (Black Skin)', value: stats.value?.dataset?.sensitive_ingredients || 48, color: 'text-red-600', bg: 'bg-red-50' },
  { label: 'Safe Ingredients', value: stats.value?.dataset?.safe_ingredients || 33, color: 'text-green-600', bg: 'bg-green-50' },
  { label: 'Products Catalogued', value: stats.value?.products?.total || 15, color: 'text-brand-700' },
])

const sensitivePercent = computed(() => {
  const s = stats.value?.dataset?.sensitive_ingredients || 48
  const t = stats.value?.dataset?.total_ingredients || 81
  return Math.round((s / t) * 100)
})

const modelMetrics = computed(() => {
  const m = modelInfo.value
  return [
    { label: 'F1-Score',  value: (m.f1_score  || 0.97).toFixed(2), color: 'text-brand-700', barColor: 'bg-brand-500' },
    { label: 'Accuracy',  value: (m.accuracy  || 0.97).toFixed(2), color: 'text-blue-600',  barColor: 'bg-blue-400' },
    { label: 'ROC-AUC',   value: (m.roc_auc   || 0.99).toFixed(2), color: 'text-purple-600',barColor: 'bg-purple-400' },
    { label: 'CV F1 Mean',value: (m.cv_f1_mean|| 0.96).toFixed(2), color: 'text-green-600', barColor: 'bg-green-400' },
  ]
})

const topFeatures = computed(() => {
  const imp = modelInfo.value?.feature_importance || {}
  const entries = Object.entries(imp).sort((a, b) => b[1] - a[1]).slice(0, 8)
  const labels = {
    ewg_score: 'EWG Hazard Score', dual_risk_flag: 'Dual Risk (Irritant + Sensitizer)',
    high_ewg_flag: 'High EWG Flag (≥7)', known_sensitizer: 'Known Sensitizer',
    known_irritant: 'Known Irritant', hyperpigmentation_risk: 'Hyperpigmentation Risk',
    logp: 'LogP (Lipophilicity)', molecular_weight: 'Molecular Weight',
    tpsa: 'TPSA', lipophilicity_flag: 'High Lipophilicity Flag',
  }
  return entries.map(([name, value]) => ({ name, value, label: labels[name] || name }))
})

const maxFeatureImportance = computed(() =>
  Math.max(...topFeatures.value.map(f => f.value), 0.01)
)

const dataSources = [
  { icon: '🌿', name: 'EWG Skin Deep', desc: 'Hazard scores and irritation flags for thousands of cosmetic ingredients' },
  { icon: '🇪🇺', name: 'CosIng (EU)', desc: 'Official EU repository with functions and safety restrictions' },
  { icon: '🔬', name: 'CIR Safety Assessments', desc: 'Expert-reviewed irritation and sensitization potential reports' },
  { icon: '🧪', name: 'NICEATM / NTP', desc: 'Human predictive patch test sensitization results' },
  { icon: '⚗️', name: 'RDKit Descriptors', desc: 'Computed molecular descriptors from SMILES (MW, LogP, TPSA, H-bonds)' },
  { icon: '📖', name: 'Literature (2020–2025)', desc: 'QSAR datasets and studies on darker skin tone ingredient reactions' },
]

onMounted(() => statsStore.fetchStats())
</script>

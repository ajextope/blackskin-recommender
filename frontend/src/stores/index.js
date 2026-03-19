import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/services/api'

export const usePredictionStore = defineStore('prediction', () => {
  const history = ref([])
  const loading = ref(false)
  const error = ref(null)
  const lastBatchResult = ref(null)

  const totalPredictions = computed(() => history.value.length)
  const sensitiveCount = computed(() =>
    history.value.filter(p => p.prediction === 'sensitive').length
  )

  async function predict(ingredientData) {
    loading.value = true
    error.value = null
    try {
      const result = await api.predictIngredient(ingredientData)
      history.value.unshift({ ...result, timestamp: new Date().toISOString() })
      return result
    } catch (e) {
      error.value = e.message
      throw e
    } finally {
      loading.value = false
    }
  }

  async function batchPredict(ingredients) {
    loading.value = true
    error.value = null
    try {
      const result = await api.batchPredict(ingredients)
      lastBatchResult.value = result
      result.results.forEach(r => {
        history.value.unshift({ ...r, timestamp: new Date().toISOString() })
      })
      return result
    } catch (e) {
      error.value = e.message
      throw e
    } finally {
      loading.value = false
    }
  }

  function clearHistory() {
    history.value = []
    lastBatchResult.value = null
  }

  return { history, loading, error, lastBatchResult, totalPredictions, sensitiveCount, predict, batchPredict, clearHistory }
})

export const useRecommendStore = defineStore('recommend', () => {
  const results = ref(null)
  const loading = ref(false)
  const error = ref(null)

  async function recommend(ingredients, topN = 5) {
    loading.value = true
    error.value = null
    try {
      results.value = await api.recommend(ingredients, topN)
      return results.value
    } catch (e) {
      error.value = e.message
      throw e
    } finally {
      loading.value = false
    }
  }

  return { results, loading, error, recommend }
})

export const useStatsStore = defineStore('stats', () => {
  const stats = ref(null)
  const loading = ref(false)

  async function fetchStats() {
    loading.value = true
    try {
      stats.value = await api.getStats()
    } finally {
      loading.value = false
    }
  }

  return { stats, loading, fetchStats }
})

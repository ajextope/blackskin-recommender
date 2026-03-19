import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api/v1',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
})

// Request interceptor — attach auth token if present
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Response interceptor — normalize errors
api.interceptors.response.use(
  (res) => res.data,
  (err) => {
    const message = err.response?.data?.detail || err.message || 'Request failed'
    return Promise.reject(new Error(message))
  }
)

export default {
  // ── Prediction ────────────────────────────────────────────
  predictIngredient: (data) => api.post('/predict', data),

  batchPredict: (ingredients) =>
    api.post('/predict/batch', { ingredients }),

  // ── Recommendation ────────────────────────────────────────
  recommend: (productIngredients, topN = 5) =>
    api.post('/recommend', {
      product_ingredients: productIngredients,
      top_n: topN,
    }),

  // ── Ingredients catalog ───────────────────────────────────
  listIngredients: (params = {}) =>
    api.get('/ingredients', { params }),

  getIngredientCategories: () =>
    api.get('/ingredients/categories'),

  getRiskyIngredients: () =>
    api.get('/ingredients/risky'),

  getIngredient: (id) =>
    api.get(`/ingredients/${id}`),

  // ── Products catalog ──────────────────────────────────────
  listProducts: (params = {}) =>
    api.get('/products', { params }),

  getProduct: (id) =>
    api.get(`/products/${id}`),

  // ── System ────────────────────────────────────────────────
  getHealth: () => api.get('/health'),
  getStats:  () => api.get('/stats'),
}

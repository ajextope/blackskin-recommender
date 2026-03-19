<template>
  <div>
    <!-- Hero -->
    <section class="bg-gradient-to-br from-brand-800 via-brand-700 to-skin-dark text-white">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 md:py-28">
        <div class="max-w-3xl">
          <div class="inline-flex items-center gap-2 bg-white/10 backdrop-blur rounded-full px-4 py-1.5 text-sm font-medium mb-6">
            <span>🎓</span> Final Year Project — Federal Polytechnic
          </div>
          <h1 class="text-4xl md:text-5xl font-black leading-tight mb-5">
            Makeup Safety<br/>
            <span class="text-brand-200">for Black Skin</span>
          </h1>
          <p class="text-lg text-brand-100 leading-relaxed mb-8 max-w-2xl">
            Machine learning system that predicts makeup ingredient sensitivity for
            <strong class="text-white">Fitzpatrick IV–VI</strong> skin types and recommends
            safer alternatives. Addressing racial inequity in cosmetic AI.
          </p>
          <div class="flex flex-wrap gap-3">
            <RouterLink to="/predict" class="btn-primary bg-white !text-brand-800 hover:bg-brand-50 shadow-lg">
              🔬 Check an Ingredient
            </RouterLink>
            <RouterLink to="/recommend" class="btn-secondary !border-white/30 !text-white hover:!bg-white/10">
              💡 Get Safer Alternatives
            </RouterLink>
          </div>
        </div>
      </div>
    </section>

    <!-- Stats bar -->
    <section class="bg-white border-b border-gray-100 shadow-sm">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div class="grid grid-cols-2 md:grid-cols-4 gap-6">
          <div v-for="stat in stats" :key="stat.label" class="text-center">
            <div class="text-2xl font-black text-brand-700">{{ stat.value }}</div>
            <div class="text-xs text-gray-500 font-medium mt-0.5">{{ stat.label }}</div>
          </div>
        </div>
      </div>
    </section>

    <!-- Features -->
    <section class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
      <h2 class="text-2xl font-bold text-gray-900 text-center mb-12">How It Works</h2>
      <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div v-for="feature in features" :key="feature.title" class="card hover:shadow-md transition-shadow">
          <div class="text-4xl mb-4">{{ feature.emoji }}</div>
          <h3 class="text-lg font-bold text-gray-900 mb-2">{{ feature.title }}</h3>
          <p class="text-gray-600 text-sm leading-relaxed">{{ feature.desc }}</p>
          <RouterLink :to="feature.link" class="mt-4 inline-flex items-center gap-1 text-brand-600 text-sm font-semibold hover:gap-2 transition-all">
            {{ feature.cta }} <span>→</span>
          </RouterLink>
        </div>
      </div>
    </section>

    <!-- Fitzpatrick Scale info -->
    <section class="bg-skin-dark/5 border-y border-skin-dark/10">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-14">
        <div class="max-w-3xl mx-auto text-center mb-10">
          <h2 class="text-2xl font-bold text-gray-900 mb-3">Why Black Skin Needs Specific Analysis</h2>
          <p class="text-gray-600 leading-relaxed">
            Darker skin tones have unique biological characteristics — higher melanin content,
            distinct stratum corneum properties, and a greater predisposition to hyperpigmentation
            and post-inflammatory reactions. Most ML models ignore this.
          </p>
        </div>
        <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div v-for="tone in fitzpatrickTypes" :key="tone.type"
            class="rounded-2xl p-4 text-center border-2 transition-shadow hover:shadow-md"
            :class="[tone.bg, tone.type > 3 ? 'border-brand-300 ring-2 ring-brand-200' : 'border-gray-200']">
            <div class="w-10 h-10 rounded-full mx-auto mb-2 shadow-md" :style="{ background: tone.color }"></div>
            <div class="text-xs font-bold text-gray-700">Type {{ tone.type }}</div>
            <div class="text-xs text-gray-500">{{ tone.label }}</div>
            <div v-if="tone.type > 3"
              class="mt-1.5 text-xs font-bold text-brand-700 bg-brand-100 rounded-full px-2 py-0.5">
              This System
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Tech stack -->
    <section class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
      <h2 class="text-2xl font-bold text-gray-900 text-center mb-10">Technology Stack</h2>
      <div class="flex flex-wrap justify-center gap-3">
        <span v-for="tech in techStack" :key="tech"
          class="px-4 py-2 bg-gray-100 rounded-full text-sm font-medium text-gray-700 hover:bg-brand-50 hover:text-brand-700 transition-colors">
          {{ tech }}
        </span>
      </div>
    </section>
  </div>
</template>

<script setup>
const stats = [
  { value: '81+', label: 'Ingredients Analysed' },
  { value: '3',   label: 'ML Models Trained' },
  { value: '15+', label: 'Products Catalogued' },
  { value: 'IV–VI', label: 'Fitzpatrick Focus' },
]

const features = [
  {
    emoji: '🔬',
    title: 'Ingredient Sensitivity Prediction',
    desc: 'Enter any makeup ingredient and our Random Forest model predicts whether it will cause a sensitivity reaction in Black skin, with confidence scores and risk factors.',
    link: '/predict',
    cta: 'Check an Ingredient',
  },
  {
    emoji: '💡',
    title: 'Smart Product Recommender',
    desc: 'Paste your product\'s ingredient list and get safer alternatives recommended via content-based filtering — ranked by lowest risk for Fitzpatrick IV–VI skin types.',
    link: '/recommend',
    cta: 'Find Safer Products',
  },
  {
    emoji: '📋',
    title: 'Ingredient Safety Database',
    desc: 'Browse the curated database of 81+ ingredients with molecular descriptors, EWG hazard scores, irritant/sensitizer flags, and Black-skin-specific safety notes.',
    link: '/ingredients',
    cta: 'Browse Database',
  },
]

const fitzpatrickTypes = [
  { type: 1, label: 'Very Fair', color: '#FDDBB4', bg: 'bg-orange-50' },
  { type: 2, label: 'Fair', color: '#EDBA8A', bg: 'bg-orange-50' },
  { type: 3, label: 'Medium', color: '#C68642', bg: 'bg-orange-50' },
  { type: 4, label: 'Olive/Light Brown', color: '#8D5524', bg: 'bg-brand-50' },
  { type: 5, label: 'Brown', color: '#5C3317', bg: 'bg-brand-50' },
  { type: 6, label: 'Deep Brown/Black', color: '#3B1E08', bg: 'bg-brand-50' },
]

const techStack = [
  'Python 3.11', 'FastAPI', 'Scikit-learn', 'Random Forest', 'SVM',
  'Gradient Boosting', 'RDKit', 'Vue.js 3', 'Pinia', 'Tailwind CSS',
  'PostgreSQL', 'Redis', 'Docker', 'Content-Based Filtering',
]
</script>

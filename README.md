# BlackSkin ML System

> **Prediction and Recommender System for Black Skin Sensitivity to Makeup Ingredients Using Machine Learning**

A full-stack machine learning application that predicts whether makeup ingredients will cause sensitivity reactions in **Black skin (Fitzpatrick IV–VI)** and recommends safer product alternatives using content-based filtering.

**Author:** Nwagbo Chukwukanyima Peace (22/SCI01/107)  
**Supervisor:** Dr. Adebusola Tope-Oke  
**Institution:** Federal Polytechnic  

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Docker Network                          │
│                                                             │
│  ┌──────────────┐    ┌───────────────┐    ┌─────────────┐  │
│  │  Vue.js 3    │───▶│  FastAPI      │───▶│ PostgreSQL  │  │
│  │  + Nginx     │    │  Backend      │    │             │  │
│  │  Port: 80    │    │  Port: 8000   │───▶│ Redis Cache │  │
│  └──────────────┘    └───────┬───────┘    └─────────────┘  │
│                              │                             │
│                     ┌────────▼────────┐                    │
│                     │   ML Pipeline   │                    │
│                     │  ┌───────────┐  │                    │
│                     │  │RandomForest│  │                    │
│                     │  │SVM / GBM  │  │                    │
│                     │  │Recommender│  │                    │
│                     │  └───────────┘  │                    │
│                     └─────────────────┘                    │
└─────────────────────────────────────────────────────────────┘
```

---

## Quick Start

### Prerequisites
- Docker Desktop (or Docker Engine + Docker Compose)
- 4 GB RAM minimum

### 1. Clone and configure
```bash
git clone <repo-url>
cd blackskin-ml-system
cp .env.example .env
```

### 2. Start the full stack
```bash
docker compose up --build
```

This will:
1. Build and start PostgreSQL + Redis
2. Build the backend — generates dataset + trains 3 ML models automatically
3. Build and serve the Vue.js frontend through Nginx

### 3. Access the application

| Service | URL |
|---------|-----|
| Frontend | http://localhost |
| API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |

---

## Project Structure

```
blackskin-ml-system/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── __init__.py             # Router aggregator
│   │   │   └── routes/
│   │   │       ├── predict.py          # POST /predict, /predict/batch
│   │   │       ├── recommend.py        # POST /recommend
│   │   │       ├── catalog.py          # GET /ingredients, /products
│   │   │       └── health.py           # GET /health, /stats
│   │   ├── core/
│   │   │   ├── config.py               # Settings from env vars
│   │   │   ├── database.py             # Async SQLAlchemy
│   │   │   ├── cache.py                # Redis utility
│   │   │   └── security.py             # JWT + bcrypt
│   │   ├── ml/
│   │   │   ├── inference.py            # ML inference service (singleton)
│   │   │   └── recommender.py          # Content-based recommender (singleton)
│   │   ├── models/
│   │   │   └── __init__.py             # SQLAlchemy ORM models
│   │   ├── schemas/
│   │   │   └── __init__.py             # Pydantic request/response schemas
│   │   └── main.py                     # FastAPI app factory + lifespan
│   │
│   ├── data/
│   │   ├── processed/
│   │   │   ├── ingredients_curated.csv # 81 curated ingredients
│   │   │   └── products_catalog.csv    # 15 makeup products
│   │   └── scripts/
│   │       ├── generate_dataset.py     # Builds both CSV datasets
│   │       └── train_model.py          # Trains + saves all models
│   │
│   ├── ml_models/
│   │   ├── best_model.pkl              # Trained best model (RandomForest)
│   │   ├── randomforest_model.pkl
│   │   ├── svm_model.pkl
│   │   ├── gradientboosting_model.pkl
│   │   ├── feature_columns.pkl
│   │   └── training_results.json       # Metrics for all models
│   │
│   ├── tests/
│   │   ├── conftest.py
│   │   └── test_api.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── NavBar.vue
│   │   │   ├── AppFooter.vue
│   │   │   ├── RiskBadge.vue           # Colour-coded risk label
│   │   │   ├── RiskMeter.vue           # SVG circular gauge
│   │   │   ├── PredictionResultCard.vue
│   │   │   ├── LoadingSpinner.vue
│   │   │   └── AlertBanner.vue
│   │   ├── pages/
│   │   │   ├── HomePage.vue            # Landing page
│   │   │   ├── PredictPage.vue         # Ingredient checker (single + batch)
│   │   │   ├── RecommendPage.vue       # Product recommender
│   │   │   ├── IngredientsPage.vue     # Searchable database table
│   │   │   └── DashboardPage.vue       # Model metrics + stats
│   │   ├── services/
│   │   │   └── api.js                  # Axios API client
│   │   ├── stores/
│   │   │   └── index.js                # Pinia stores
│   │   ├── router/
│   │   │   └── index.js                # Vue Router
│   │   ├── App.vue
│   │   ├── main.js
│   │   └── style.css
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── package.json
│
├── notebooks/
│   └── 01_eda_and_training.ipynb       # Full EDA + training walkthrough
│
├── docker-compose.yml                  # Development stack
├── docker-compose.prod.yml             # Production overrides
├── .env.example
├── README.md
└── TASK.md
```

---

## API Reference

### `POST /api/v1/predict`
Predict sensitivity for a single ingredient.

**Request:**
```json
{
  "ingredient_name": "Sodium Lauryl Sulfate (SLS)",
  "molecular_weight": 288.4,
  "logp": 1.6,
  "tpsa": 81.3,
  "ewg_score": 6,
  "known_irritant": true,
  "known_sensitizer": true,
  "hyperpigmentation_risk": false
}
```

**Response:**
```json
{
  "ingredient_name": "Sodium Lauryl Sulfate (SLS)",
  "prediction": "sensitive",
  "confidence": 0.97,
  "risk_level": "high",
  "risk_score": 78.5,
  "top_risk_factors": [
    "Known skin irritant — may cause inflammation which leads to PIH in darker skin tones.",
    "Skin sensitizer — repeated exposure may cause allergic contact dermatitis."
  ],
  "black_skin_recommendation": "Use with extreme caution. This ingredient has a high sensitivity profile for Fitzpatrick IV-VI skin types. Consult a dermatologist before use.",
  "model_used": "RandomForest",
  "from_cache": false
}
```

---

### `POST /api/v1/predict/batch`
Analyse a full product ingredient list.

**Request:**
```json
{
  "ingredients": [
    { "ingredient_name": "Water" },
    { "ingredient_name": "Niacinamide", "ewg_score": 1 },
    { "ingredient_name": "Hydroquinone", "ewg_score": 8, "known_irritant": true, "hyperpigmentation_risk": true }
  ]
}
```

**Response:**
```json
{
  "results": [ ... ],
  "total_ingredients": 3,
  "sensitive_count": 1,
  "safe_count": 2,
  "overall_product_risk": "LOW-MODERATE RISK — a few ingredients may cause issues for darker skin tones"
}
```

---

### `POST /api/v1/recommend`
Get safer product alternatives.

**Request:**
```json
{
  "product_ingredients": [
    "Water", "Hydroquinone", "Sodium Lauryl Sulfate (SLS)", "Artificial Fragrance (Mixed)"
  ],
  "top_n": 5
}
```

**Response:**
```json
{
  "flagged_ingredients": ["Hydroquinone", "Sodium Lauryl Sulfate (SLS)", "Artificial Fragrance (Mixed)"],
  "safe_alternatives": [
    {
      "product_id": "PROD009",
      "product_name": "Mineral Sunscreen SPF50",
      "category": "Sunscreen",
      "brand": "SunShield",
      "price_usd": 19.99,
      "similarity_score": 0.9823,
      "safe_ingredient_count": 8,
      "risk_ingredient_count": 0,
      "overall_risk_score": 9.0,
      "why_recommended": "Mineral Sunscreen SPF50 contains no detected high-risk ingredients — excellent choice for Black skin."
    }
  ],
  "recommendation_summary": "3 ingredients flagged — this product has a high risk profile for Black skin."
}
```

---

## Machine Learning Pipeline

### Feature Engineering
| Feature | Description |
|---------|-------------|
| `molecular_weight` | Molecular mass (Da) |
| `logp` | Lipophilicity — lipid-water partition coefficient |
| `tpsa` | Topological polar surface area |
| `h_donors` | Hydrogen bond donors |
| `h_acceptors` | Hydrogen bond acceptors |
| `rotatable_bonds` | Molecular flexibility |
| `ewg_score` | EWG Skin Deep hazard score (1–10) |
| `known_irritant` | Binary — confirmed skin irritant |
| `known_sensitizer` | Binary — confirmed sensitizer/allergen |
| `hyperpigmentation_risk` | Binary — risk specific to Fitzpatrick IV–VI |
| `lipophilicity_flag` | LogP > 4.0 → enhanced skin penetration |
| `high_ewg_flag` | EWG score ≥ 7 |
| `dual_risk_flag` | Both irritant AND sensitizer |
| `molecular_complexity` | H-donors + H-acceptors + rotatable bonds |

### Models Trained
1. **Random Forest** (primary) — `n_estimators=200`, `class_weight=balanced`, `max_depth=8`
2. **SVM RBF** — `C=10`, `gamma=scale`, `class_weight=balanced`
3. **Gradient Boosting** — `n_estimators=150`, `learning_rate=0.1`

All wrapped in a Pipeline: `StandardScaler → SelectKBest(k=12) → Classifier`

### To retrain models manually
```bash
cd backend
python data/scripts/generate_dataset.py
python data/scripts/train_model.py
```

---

## Dataset Sources

| Source | Type | Used For |
|--------|------|----------|
| EWG Skin Deep | Public database | Hazard scores, irritant flags |
| CosIng (EU) | Regulatory database | Functions, restrictions |
| CIR Safety Assessments | Expert reviews | Sensitization potential |
| NICEATM / NTP | Patch test data | Human sensitization results |
| RDKit | Cheminformatics | Molecular descriptor computation |
| Literature 2020–2025 | QSAR studies | Dark skin tone sensitivity proxies |

---

## Local Development (without Docker)

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python data/scripts/generate_dataset.py
python data/scripts/train_model.py
uvicorn app.main:app --reload --port 8000

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

> **Note:** Without Docker, Redis and PostgreSQL are not used. The app falls back to in-memory data loading.

---

## Production Deployment

```bash
cp .env.example .env
# Edit .env with production SECRET_KEY and POSTGRES_PASSWORD

docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

---

## Running Tests

```bash
cd backend
pip install pytest pytest-asyncio httpx
pytest tests/ -v
```

---

## Disclaimer

This system is for **informational and educational purposes only**. It does not substitute for professional dermatological advice or clinical medical testing. Always consult a dermatologist for personal skin concerns.

---

## References

- Aggarwal, P. (2021). Performance of AI Imaging Models in Detecting Dermatological Manifestations in Higher Fitzpatrick Skin Color Classifications.
- Alexis, A. F. et al. (2021). Racial/Ethnic Variations in Skin Barrier: Implications for Skin Care Recommendations in Skin of Color.
- Duy, H. A., & Srisongkram, T. (2025). Protecting your skin: a highly accurate LSTM network integrating conjoint features for predicting chemical-induced skin irritation.
- Ware, O. R. et al. (2020). Racial Limitations of Fitzpatrick Skin Type.

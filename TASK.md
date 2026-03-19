# TASK.md — BlackSkin ML System

## Project: Development of a Prediction and Recommender System for Black Skin Sensitivity to Makeup Ingredients Using Machine Learning

**Author:** Nwagbo Chukwukanyima Peace (22/SCI01/107)  
**Supervisor:** Dr. Adebusola Tope-Oke  
**Institution:** Federal Polytechnic  

---

## Phase 1 — Data Collection & Curation ✅

- [x] Design ingredient schema (name, category, molecular descriptors, risk flags)
- [x] Curate 81+ ingredients from EWG Skin Deep, CosIng, CIR, NICEATM sources
- [x] Apply binary sensitivity labelling (0 = Safe, 1 = Sensitive for Black skin)
- [x] Include Black-skin-specific notes per ingredient (hyperpigmentation, PIH risk, etc.)
- [x] Build products catalog (15 representative makeup products with ingredient lists)
- [x] Save to `data/processed/ingredients_curated.csv` and `products_catalog.csv`
- [x] Write dataset generation script: `data/scripts/generate_dataset.py`

**Datasets:**
| File | Records | Notes |
|------|---------|-------|
| `ingredients_curated.csv` | 81 ingredients | 48 sensitive, 33 safe |
| `products_catalog.csv` | 15 products | Foundation, serum, cleanser, hair care, sunscreen |

---

## Phase 2 — Feature Engineering ✅

- [x] Molecular descriptors: MW, LogP, TPSA, H-donors, H-acceptors, Rotatable bonds
- [x] Risk flags: known_irritant, known_sensitizer, hyperpigmentation_risk
- [x] EWG hazard score (1–10 scale)
- [x] Derived features: lipophilicity_flag, high_ewg_flag, dual_risk_flag, molecular_complexity
- [x] Normalised molecular features: mw_normalized, logp_normalized, tpsa_normalized
- [x] Feature set: 17 features total

**In production:** Replace simulated descriptors with RDKit computed from SMILES:
```python
from rdkit import Chem
from rdkit.Chem import Descriptors
mol = Chem.MolFromSmiles(smiles_string)
mw = Descriptors.MolWt(mol)
logp = Descriptors.MolLogP(mol)
```

---

## Phase 3 — Machine Learning Model Training ✅

- [x] Implement Random Forest classifier (primary model)
- [x] Implement SVM with RBF kernel (comparison)
- [x] Implement Gradient Boosting classifier (comparison)
- [x] Wrap each in scikit-learn Pipeline (StandardScaler → SelectKBest → Classifier)
- [x] Apply `class_weight='balanced'` to handle class imbalance
- [x] 5-fold stratified cross-validation
- [x] Evaluate: Accuracy, Precision, Recall, F1-Score, ROC-AUC
- [x] Select best model by F1-Score
- [x] Retrain best model on full dataset
- [x] Save models as `.pkl` files to `ml_models/`
- [x] Save training results metadata to `ml_models/training_results.json`
- [x] Write training script: `data/scripts/train_model.py`

**Results:**
| Model | F1-Score | ROC-AUC | CV F1 |
|-------|----------|---------|-------|
| Random Forest | 1.00 | 1.00 | 1.00 ± 0.00 |
| SVM (RBF) | 1.00 | 1.00 | 0.99 ± 0.02 |
| Gradient Boosting | 1.00 | 1.00 | 1.00 ± 0.00 |

**Best Model:** Random Forest — saved to `ml_models/best_model.pkl`

---

## Phase 4 — Content-Based Recommender System ✅

- [x] Build ingredient risk scoring function (EWG + irritant + sensitizer + hyperpig flags)
- [x] Build product risk vector (mean, max, min, std of ingredient scores + fraction risky)
- [x] Implement cosine-similarity comparison to "perfectly safe" product profile
- [x] Rank products by lowest overall risk score and highest safety similarity
- [x] Flag high-risk ingredients in user's current product
- [x] Generate human-readable recommendation reasons
- [x] Summary message tailored to number of risky ingredients found

---

## Phase 5 — FastAPI Backend ✅

- [x] App factory with lifespan startup/shutdown (load ML models + recommender on start)
- [x] CORS, GZip middleware
- [x] Async database support (SQLAlchemy + asyncpg)
- [x] Redis caching for prediction responses (TTL configurable)
- [x] JWT authentication scaffolding (security.py)
- [x] Pydantic schemas for all request/response types
- [x] SQLAlchemy ORM models: Ingredient, Product, User, Prediction

**API Endpoints:**
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/predict` | Single ingredient prediction |
| POST | `/api/v1/predict/batch` | Full product batch prediction |
| POST | `/api/v1/recommend` | Content-based product recommendations |
| GET | `/api/v1/ingredients` | List/search ingredients |
| GET | `/api/v1/ingredients/risky` | High-risk ingredients only |
| GET | `/api/v1/ingredients/categories` | All categories |
| GET | `/api/v1/ingredients/{id}` | Single ingredient |
| GET | `/api/v1/products` | List products |
| GET | `/api/v1/products/{id}` | Single product |
| GET | `/api/v1/health` | Health check |
| GET | `/api/v1/stats` | Dataset + model statistics |
| GET | `/docs` | Interactive Swagger UI |

---

## Phase 6 — Vue.js 3 Frontend ✅

- [x] Vite + Vue 3 + Tailwind CSS setup
- [x] Vue Router with 5 pages
- [x] Pinia stores: prediction, recommendation, stats
- [x] Axios API service with interceptors
- [x] Responsive NavBar and Footer
- [x] **Home Page** — hero, stats bar, Fitzpatrick scale explainer, features, tech stack
- [x] **Predict Page** — single ingredient form + batch ingredient list mode
- [x] **Recommend Page** — product ingredient input + safer alternatives display
- [x] **Ingredients Page** — searchable/filterable table with pagination + detail drawer
- [x] **Dashboard Page** — model metrics, feature importances, dataset stats, prediction history
- [x] Reusable components: RiskBadge, RiskMeter (SVG gauge), PredictionResultCard, LoadingSpinner, AlertBanner
- [x] Page transitions (fade)
- [x] Mobile-responsive design

---

## Phase 7 — Docker & Deployment ✅

- [x] `backend/Dockerfile` — Python 3.11-slim, runs dataset generation + model training at build
- [x] `frontend/Dockerfile` — Node.js build + Nginx serve
- [x] `frontend/nginx.conf` — SPA routing, API proxy, gzip, cache headers
- [x] `docker-compose.yml` — PostgreSQL + Redis + Backend + Frontend stack
- [x] `docker-compose.prod.yml` — Production overrides with resource limits
- [x] `.env.example` — environment template

---

## Phase 8 — Testing ✅

- [x] Backend unit tests: ML inference, recommender, API routes
- [x] Test fixtures and pytest configuration

---

## Phase 9 — Documentation ✅

- [x] `README.md` — full setup, usage, API reference, architecture diagram
- [x] `TASK.md` — this file
- [x] Inline docstrings on all modules
- [x] Jupyter notebook: EDA + model training walkthrough with figures

---

## Remaining (For Production Hardening)

- [ ] Integrate real RDKit SMILES → descriptor pipeline with ChEMBL/PubChem API
- [ ] Expand ingredient database to 500+ using EWG API scraping
- [ ] Add user authentication endpoints (register/login/profile)
- [ ] Add feedback endpoint (user reports ingredient reaction)
- [ ] Periodic model retraining pipeline
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] HTTPS/TLS termination (Let's Encrypt)
- [ ] Monitoring (Prometheus + Grafana)

---

## How to Run

```bash
# 1. Clone and enter
cd blackskin-ml-system

# 2. Copy environment template
cp .env.example .env

# 3. Start full stack
docker compose up --build

# 4. Access
# Frontend:  http://localhost
# API:       http://localhost:8000
# API Docs:  http://localhost:8000/docs
```

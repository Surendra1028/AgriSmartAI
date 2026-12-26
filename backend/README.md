# Smart Agriculture AI Platform — Backend (Django)

Full-stack educational agricultural decision-support platform built with **React + Tailwind** (`../frontend`), **Django + Django REST Framework**, **Scikit-learn**, **TensorFlow/Keras & TFLite**, and **SQLite / MySQL**.

## Root Project Layout

```
smart-agriculture-ai/
├── backend/                        # Django API, DB schema, ML/DL models, datasets, docs & tests
└── frontend/                       # React + Vite + Tailwind web application & docs
```

## Backend Architecture (Django)

```
backend/
├── manage.py                       # Django CLI entry point
├── config/                         # Project settings, URLs, WSGI/ASGI, exception handler
│   ├── settings.py
│   ├── urls.py
│   ├── exceptions.py
│   ├── asgi.py
│   └── wsgi.py
├── apps/
│   ├── core/                       # /, /health, /docs, /api/v1/modules
│   ├── accounts/                   # FarmerUser model (users table), scrypt auth, HS256 JWT, DRF auth
│   └── predictions/                # Prediction model (predictions table), API views, ML/DL stack
│       ├── services/               # Cached ML/DL inference & validation services
│       ├── ml/                     # Reusable training scripts (crop, fertilizer, disease CNN)
│       └── management/commands/    # manage.py train_crop, train_fertilizer, train_disease, init_disease_model
├── artifacts/                      # Trained ML/DL model artifacts & evaluation metrics
├── data/                           # Datasets (crop_recommendation.csv)
├── database/                       # MySQL reference schema (schema.sql)
├── docs/                           # Backend, dataset, validation, and build guides
├── uploads/                        # Upload staging directory
└── tests/                          # Comprehensive pytest suite for API, auth, DB, ML & DL
```

## Farmer Accounts & Privacy
- Register: `POST /api/v1/auth/register` (`full_name`, `email`, `password` min 8 chars)
- Login: `POST /api/v1/auth/login` (`email`, `password`)
- Current account: `GET /api/v1/auth/me` with `Authorization: Bearer <access_token>`
- Prediction endpoints and history require authentication and are isolated per farmer account.
- Passwords are stored as salted `scrypt` hashes and tokens are signed HS256 JWTs.

## Setup

### Backend (Django)
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Optional for deep learning leaf/fruit disease models:
pip install -r requirements-ml.txt

cp .env.example .env
# Apply migrations (use --fake-initial if attaching to a pre-existing smart_agriculture.db):
python manage.py migrate
python manage.py runserver 8000
```

- API root: http://127.0.0.1:8000/
- Health & model readiness: http://127.0.0.1:8000/health
- Models status & metrics: http://127.0.0.1:8000/api/v1/models/status
- API catalog: http://127.0.0.1:8000/docs
- Django Admin: http://127.0.0.1:8000/admin/

For MySQL, create the database using `backend/database/schema.sql` and set `DATABASE_URL=mysql+pymysql://...` in `backend/.env`. For local development, `DATABASE_URL=sqlite:///./smart_agriculture.db` works out of the box.

### Frontend
See `../frontend/README.md`:
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
Open http://localhost:5173

## ML & DL Model Training (Django Management Commands)

From `backend/`:

```bash
# Train Random Forest crop recommendation model
python manage.py train_crop

# Train Random Forest fertilizer NPK regressor & soil suitability classifier
python manage.py train_fertilizer

# Train MobileNetV2 CNN for leaf disease detection (requires TensorFlow + image dataset)
python manage.py train_disease --data-dir <path-to-plantvillage> --epochs 8

# Initialize leaf disease CNN architecture & class JSON (preserves existing trained weights)
python manage.py init_disease_model
```

## API Endpoints
- `GET /` — Platform status
- `GET /health` — Database & ML/DL model readiness
- `GET /docs` — API endpoint catalog
- `GET /api/v1/modules` — AI modules summary
- `GET /api/v1/models/status` — Detailed ML/DL artifact status, sizes, class counts & metrics
- `POST /api/v1/auth/register` — Create farmer account
- `POST /api/v1/auth/login` — Authenticate and receive bearer token
- `GET /api/v1/auth/me` — Get current farmer profile
- `POST /api/v1/predict/crop` — Crop recommendation (Random Forest Classifier)
- `GET /api/v1/fertilizer/crops` — List crops supported by the trained fertilizer model
- `POST /api/v1/predict/fertilizer` — Fertilizer NPK target & multilingual guidance
- `POST /api/v1/predict/disease` — Leaf (Keras CNN) & fruit (TFLite) disease detection
- `GET /api/v1/history` — Private prediction history for the authenticated farmer

## Running Tests
From `backend/`:
```bash
pytest -q
```

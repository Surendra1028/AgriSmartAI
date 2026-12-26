# Build and Run Guide (Django Backend)

## 1. Backend Setup (Ubuntu / Linux)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-ml.txt   # Required for TensorFlow leaf/fruit disease models
cp .env.example .env
```

For a quick local run with SQLite, set in `backend/.env`:

```env
DATABASE_URL=sqlite:///./smart_agriculture.db
DJANGO_DEBUG=true
ALLOWED_HOSTS=localhost,127.0.0.1,testserver
FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Run database migrations:

```bash
python manage.py migrate
# If attaching to the pre-existing SQLite database that already has `users` and `predictions`:
# python manage.py migrate --fake-initial
```

Start the Django development server:

```bash
python manage.py runserver 8000
```

Useful URLs:
- `http://127.0.0.1:8000/health` — Health & model readiness
- `http://127.0.0.1:8000/docs` — API endpoint catalog
- `http://127.0.0.1:8000/api/v1/models/status` — ML/DL model status & metrics
- `http://127.0.0.1:8000/admin/` — Django Admin panel

## 2. Frontend Setup

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Open `http://localhost:5173`. For a production build, run `npm run build`.

## 3. MySQL Option

Create the database using `backend/database/schema.sql`, then set `DATABASE_URL` in `backend/.env`:

```env
DATABASE_URL=mysql+pymysql://agri_user:YOUR_PASSWORD@localhost:3306/smart_agriculture
```

Run `python manage.py migrate` (or `--fake-initial` if tables already exist from `schema.sql`).

## 4. ML & DL Model Training

From `backend`:

```bash
# Crop Recommendation (Random Forest Classifier)
python manage.py train_crop

# Fertilizer Guidance (Random Forest Regressor & Classifier)
python manage.py train_fertilizer

# Leaf Disease Detection (MobileNetV2 CNN)
python manage.py train_disease --data-dir <path-to-plantvillage> --epochs 8

# Initialize CNN architecture & classes without overwriting trained weights
python manage.py init_disease_model
```

## 5. Verification & Tests

```bash
cd backend
python manage.py check
pytest -q
```

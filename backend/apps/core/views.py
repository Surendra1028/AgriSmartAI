"""Core platform views: home, health, modules, and API docs overview."""
from django.db import connection
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.predictions.services.model_status import get_models_status


@api_view(["GET"])
@permission_classes([AllowAny])
def home(request):
    return Response(
        {
            "project": "Smart Agriculture AI Platform",
            "framework": "Django REST Framework",
            "status": "running",
            "docs": "/docs",
            "admin": "/admin/",
        }
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def health(request):
    db_ok = True
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        db_ok = False

    models_status = get_models_status()
    return Response(
        {
            "status": "healthy" if db_ok else "degraded",
            "framework": "django",
            "database": "connected" if db_ok else "error",
            "models_ready": {k: v["ready"] for k, v in models_status.items()},
        },
        status=200 if db_ok else 503,
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def modules(request):
    return Response(
        {
            "modules": [
                {
                    "id": "disease",
                    "name": "Crop & Fruit Disease Detection",
                    "method": "Trained CNN / TFLite (TensorFlow)",
                },
                {
                    "id": "crop",
                    "name": "Crop Recommendation",
                    "method": "Trained Random Forest (Scikit-learn)",
                },
                {
                    "id": "fertilizer",
                    "name": "Fertilizer Guidance",
                    "method": "Trained Random Forest Regressor & Classifier (Scikit-learn)",
                },
            ]
        }
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def api_docs(request):
    return Response(
        {
            "title": "Smart Agriculture AI Platform API",
            "version": "2.0.0",
            "framework": "Django + Django REST Framework",
            "authentication": "Bearer <access_token> (HS256 JWT)",
            "endpoints": [
                {"method": "GET", "path": "/", "auth": False, "description": "Platform status"},
                {"method": "GET", "path": "/health", "auth": False, "description": "Health and model readiness"},
                {"method": "GET", "path": "/api/v1/modules", "auth": False, "description": "List AI modules"},
                {"method": "GET", "path": "/api/v1/models/status", "auth": False, "description": "ML/DL artifact status and metrics"},
                {"method": "POST", "path": "/api/v1/auth/register", "auth": False, "description": "Register farmer account"},
                {"method": "POST", "path": "/api/v1/auth/login", "auth": False, "description": "Log in and receive bearer token"},
                {"method": "GET", "path": "/api/v1/auth/me", "auth": True, "description": "Current authenticated farmer profile"},
                {"method": "GET", "path": "/api/v1/farmer/options", "auth": False, "description": "Localized simple input options (English & Telugu)"},
                {"method": "POST", "path": "/api/v1/farmer/predict/crop", "auth": True, "description": "Farmer-friendly crop recommendation (no soil report needed; runs trained RF model)"},
                {"method": "POST", "path": "/api/v1/farmer/predict/fertilizer", "auth": True, "description": "Farmer-friendly fertilizer plan in acres (runs trained fertilizer ML model)"},
                {"method": "POST", "path": "/api/v1/farmer/screen/symptoms", "auth": True, "description": "Quick visible-symptom screening guidance (English & Telugu)"},
                {"method": "POST", "path": "/api/v1/predict/crop", "auth": True, "description": "Predict optimal crop (Random Forest, lab soil report inputs)"},
                {"method": "GET", "path": "/api/v1/fertilizer/crops", "auth": False, "description": "List supported fertilizer crops"},
                {"method": "POST", "path": "/api/v1/predict/fertilizer", "auth": True, "description": "NPK target & fertilizer guidance"},
                {"method": "POST", "path": "/api/v1/predict/disease", "auth": True, "description": "Detect leaf/fruit disease (CNN & TFLite)"},
                {"method": "GET", "path": "/api/v1/history", "auth": True, "description": "Authenticated farmer prediction history"},
            ],
            "management_commands": [
                "python manage.py train_crop",
                "python manage.py train_fertilizer",
                "python manage.py train_disease --data-dir <path>",
                "python manage.py init_disease_model",
            ],
        }
    )

"""Django settings for Smart Agriculture AI Platform."""
import os
from pathlib import Path
from urllib.parse import unquote, urlparse

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _resolve_path(raw_path: str) -> str:
    path = Path(raw_path)
    return str(path if path.is_absolute() else (BASE_DIR / path))


def _parse_database_url(database_url: str) -> dict:
    """Parse sqlite:// or mysql(+pymysql):// DATABASE_URL into a Django DATABASES entry."""
    if not database_url:
        return {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "smart_agriculture.db",
        }

    parsed = urlparse(database_url)
    scheme = parsed.scheme.lower()

    if scheme.startswith("sqlite"):
        raw_path = unquote(parsed.path or "")
        # Handle sqlite:///./file.db, sqlite:///relative/file.db, sqlite:////abs/file.db
        if database_url.startswith("sqlite:////"):
            db_name = "/" + raw_path.lstrip("/")
        elif raw_path in {"", "/:memory:", ":memory:"}:
            db_name = ":memory:"
        else:
            rel = raw_path.lstrip("/")
            if rel.startswith("./"):
                rel = rel[2:]
            db_path = Path(rel)
            db_name = str(db_path if db_path.is_absolute() else (BASE_DIR / db_path))
        return {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": db_name,
        }

    if scheme.startswith("mysql"):
        import pymysql

        pymysql.install_as_MySQLdb()
        return {
            "ENGINE": "django.db.backends.mysql",
            "NAME": unquote(parsed.path.lstrip("/")),
            "USER": unquote(parsed.username or ""),
            "PASSWORD": unquote(parsed.password or ""),
            "HOST": parsed.hostname or "localhost",
            "PORT": str(parsed.port or 3306),
            "OPTIONS": {
                "charset": "utf8mb4",
                "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
            },
        }

    raise ValueError(
        f"Unsupported DATABASE_URL scheme '{scheme}'. Use sqlite:/// or mysql+pymysql://."
    )


# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-this-secret-before-deployment")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))

DEBUG = os.getenv("DJANGO_DEBUG", "true").strip().lower() in {"1", "true", "yes", "on"}

_env_hosts = os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1,testserver")
ALLOWED_HOSTS = [h.strip() for h in _env_hosts.split(",") if h.strip()]

# Application definition
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third-party apps
    "corsheaders",
    "rest_framework",
    # Project apps
    "apps.core",
    "apps.accounts",
    "apps.predictions",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
APPEND_SLASH = False

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# Database configuration (supports both SQLite and MySQL via DATABASE_URL)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./smart_agriculture.db")
DATABASES = {
    "default": _parse_database_url(DATABASE_URL),
}

# Password validation (for Django admin auth users)
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Internationalization
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# File upload limit (slightly above 8 MB so our view returns a clean 413 JSON response)
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# CORS configuration
FRONTEND_ORIGINS = [
    x.strip()
    for x in os.getenv(
        "FRONTEND_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if x.strip()
]
CORS_ALLOWED_ORIGINS = FRONTEND_ORIGINS
CORS_ALLOW_CREDENTIALS = True

# Django REST Framework configuration
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "apps.accounts.authentication.BearerTokenAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny",
    ],
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
    ],
    "EXCEPTION_HANDLER": "config.exceptions.api_exception_handler",
    "UNAUTHENTICATED_USER": None,
}

# ML & DL Artifact and Dataset Paths
ARTIFACTS_DIR = BASE_DIR / "artifacts"
DATA_DIR = BASE_DIR / "data"
CROP_DATASET_PATH = _resolve_path(
    os.getenv("CROP_DATASET_PATH", "data/crop_recommendation.csv")
)
DISEASE_MODEL_PATH = _resolve_path(
    os.getenv("DISEASE_MODEL_PATH", "artifacts/disease_model.keras")
)
DISEASE_CLASSES_PATH = _resolve_path(
    os.getenv("DISEASE_CLASSES_PATH", "artifacts/disease_classes.json")
)
FRUIT_DISEASE_MODEL_PATH = _resolve_path(
    os.getenv("FRUIT_DISEASE_MODEL_PATH", "artifacts/fruit_disease_model.tflite")
)
FRUIT_DISEASE_CLASSES_PATH = _resolve_path(
    os.getenv("FRUIT_DISEASE_CLASSES_PATH", "artifacts/fruit_disease_classes.json")
)
CROP_MODEL_PATH = _resolve_path(
    os.getenv("CROP_MODEL_PATH", "artifacts/crop_recommendation.joblib")
)
CROP_METRICS_PATH = _resolve_path(
    os.getenv("CROP_METRICS_PATH", "artifacts/crop_metrics.json")
)
FERTILIZER_MODEL_PATH = _resolve_path(
    os.getenv("FERTILIZER_MODEL_PATH", "artifacts/fertilizer_model.joblib")
)
FERTILIZER_METRICS_PATH = _resolve_path(
    os.getenv("FERTILIZER_METRICS_PATH", "artifacts/fertilizer_metrics.json")
)

MAX_IMAGE_UPLOAD_BYTES = 8 * 1024 * 1024
ALLOWED_IMAGE_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}

"""Comprehensive Django + DRF + ML/DL test suite for Smart Agriculture AI Platform."""
import io
import json
import os
import sys
import uuid
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

# Use an isolated SQLite database for API tests
TEST_DB_PATH = f"/tmp/smart_agriculture_django_pytest_{uuid.uuid4().hex}.db"
os.environ["DATABASE_URL"] = f"sqlite:////{TEST_DB_PATH.lstrip('/')}"
os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"

import django

django.setup()

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from rest_framework.test import APIClient

call_command("migrate", verbosity=0)


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture(scope="session", autouse=True)
def cleanup_test_db():
    yield
    p = Path(TEST_DB_PATH)
    if p.exists():
        p.unlink()


def register_and_login(client: APIClient, email: str = "farmer@example.com") -> dict:
    response = client.post(
        "/api/v1/auth/register",
        data={
            "full_name": "Test Farmer",
            "email": email,
            "password": "StrongPass123",
        },
        format="json",
    )
    assert response.status_code == 201, response.content
    token = response.json()["access_token"]
    return {"HTTP_AUTHORIZATION": f"Bearer {token}"}


def test_home_health_docs_modules_and_model_status(client):
    home = client.get("/")
    assert home.status_code == 200
    assert home.json()["framework"] == "Django REST Framework"

    health = client.get("/health")
    assert health.status_code == 200
    body = health.json()
    assert body["status"] == "healthy"
    assert body["database"] == "connected"
    assert body["models_ready"] == {
        "crop_recommendation": True,
        "fertilizer_guidance": True,
        "leaf_disease": True,
        "fruit_disease": True,
    }

    docs = client.get("/docs")
    assert docs.status_code == 200
    assert len(docs.json()["endpoints"]) >= 10

    modules = client.get("/api/v1/modules")
    assert modules.status_code == 200
    assert {item["id"] for item in modules.json()["modules"]} == {
        "crop",
        "disease",
        "fertilizer",
    }

    models_status = client.get("/api/v1/models/status")
    assert models_status.status_code == 200
    models_data = models_status.json()["models"]
    assert models_data["leaf_disease"]["classes_count"] == 38
    assert models_data["fruit_disease"]["classes_count"] == 17
    assert models_data["crop_recommendation"]["ready"] is True
    assert models_data["fertilizer_guidance"]["ready"] is True


def test_registration_login_and_me(client):
    headers = register_and_login(client, "auth@example.com")
    me = client.get("/api/v1/auth/me", **headers)
    assert me.status_code == 200
    assert me.json()["email"] == "auth@example.com"

    login = client.post(
        "/api/v1/auth/login",
        data={"email": "AUTH@example.com", "password": "StrongPass123"},
        format="json",
    )
    assert login.status_code == 200
    assert "access_token" in login.json()

    bad = client.post(
        "/api/v1/auth/login",
        data={"email": "auth@example.com", "password": "wrong-password"},
        format="json",
    )
    assert bad.status_code == 401
    assert "detail" in bad.json()


def test_duplicate_and_invalid_registration_rejected(client):
    register_and_login(client, "duplicate@example.com")
    dup = client.post(
        "/api/v1/auth/register",
        data={
            "full_name": "Another Farmer",
            "email": "duplicate@example.com",
            "password": "StrongPass123",
        },
        format="json",
    )
    assert dup.status_code == 409

    bad_email = client.post(
        "/api/v1/auth/register",
        data={
            "full_name": "Bad Email",
            "email": "not-an-email",
            "password": "StrongPass123",
        },
        format="json",
    )
    assert bad_email.status_code == 422
    assert "detail" in bad_email.json()

    short_pw = client.post(
        "/api/v1/auth/register",
        data={
            "full_name": "Short Pw",
            "email": "shortpw@example.com",
            "password": "123",
        },
        format="json",
    )
    assert short_pw.status_code == 422
    assert "detail" in short_pw.json()


def test_rule_based_endpoints_removed(client):
    headers = register_and_login(client, "no_rules@example.com")
    basic = client.post(
        "/api/v1/recommend/basic",
        data={"location": "Nellore", "land_acres": 2},
        format="json",
        **headers,
    )
    assert basic.status_code == 404


def test_trained_fertilizer_guidance_and_crops(client):
    crops_resp = client.get("/api/v1/fertilizer/crops")
    assert crops_resp.status_code == 200
    crops = crops_resp.json()["crops"]
    assert "rice" in crops
    assert len(crops) == 22

    headers = register_and_login(client, "fertilizer@example.com")
    res_json = client.post(
        "/api/v1/predict/fertilizer",
        data={"crop": "Rice", "nitrogen": 40.0, "phosphorus": 20.0, "potassium": 30.0},
        format="json",
        **headers,
    )
    assert res_json.status_code == 200
    body = res_json.json()
    assert body["mode"] == "trained_model"
    assert body["model_used"] == "fertilizer_model.joblib"
    assert body["crop_key"] == "rice"
    assert body["lowest_reported_nutrient"] == "P"
    assert "target_npk" in body
    assert "dataset_iqr_npk" in body
    assert "soil_suitability_percent" in body
    assert {"en", "te", "hi"} <= set(body["advisory"].keys())

    # Query parameter backward compatibility
    res_query = client.post(
        "/api/v1/predict/fertilizer?crop=maize&nitrogen=15.0&phosphorus=30.0&potassium=40.0",
        **headers,
    )
    assert res_query.status_code == 200
    assert res_query.json()["mode"] == "trained_model"
    assert res_query.json()["lowest_reported_nutrient"] == "N"

    # Untrained crop rejected
    res_invalid = client.post(
        "/api/v1/predict/fertilizer",
        data={
            "crop": "untrained_crop_xyz",
            "nitrogen": 20.0,
            "phosphorus": 20.0,
            "potassium": 20.0,
        },
        format="json",
        **headers,
    )
    assert res_invalid.status_code == 422


def test_crop_validation_and_trained_prediction(client):
    headers = register_and_login(client, "crop_ml@example.com")
    bad = client.post(
        "/api/v1/predict/crop",
        data={
            "N": -1,
            "P": 42,
            "K": 43,
            "temperature": 20.8,
            "humidity": 82,
            "ph": 6.5,
            "rainfall": 202,
        },
        format="json",
        **headers,
    )
    assert bad.status_code == 422
    assert "detail" in bad.json()

    good = client.post(
        "/api/v1/predict/crop",
        data={
            "N": 90,
            "P": 42,
            "K": 43,
            "temperature": 20.8,
            "humidity": 82,
            "ph": 6.5,
            "rainfall": 202,
        },
        format="json",
        **headers,
    )
    assert good.status_code == 200
    body = good.json()
    assert body["mode"] == "trained_model"
    assert body["model_used"] == "crop_recommendation.joblib"
    assert body["prediction"] is not None
    assert body["confidence_percent"] is not None
    assert "history_id" in body


def _make_image_upload(name: str, color: tuple, fmt: str = "JPEG", content_type: str = "image/jpeg"):
    img = Image.new("RGB", (224, 224), color=color)
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return SimpleUploadedFile(name, buf.getvalue(), content_type=content_type)


def test_disease_validation_errors(client):
    headers = register_and_login(client, "disease_val@example.com")

    # Missing file
    missing = client.post("/api/v1/predict/disease", data={"scan_type": "auto"}, format="multipart", **headers)
    assert missing.status_code == 422

    # Wrong MIME type
    txt_file = SimpleUploadedFile("leaf.txt", b"not image", content_type="text/plain")
    wrong_mime = client.post("/api/v1/predict/disease", data={"file": txt_file}, format="multipart", **headers)
    assert wrong_mime.status_code == 415

    # Invalid scan type
    bad_scan = client.post(
        "/api/v1/predict/disease",
        data={"scan_type": "vegetable", "file": _make_image_upload("leaf.jpg", (0, 128, 0))},
        format="multipart",
        **headers,
    )
    assert bad_scan.status_code == 422

    # Corrupted image bytes
    corrupt = SimpleUploadedFile("bad.jpg", b"not-valid-jpeg-bytes", content_type="image/jpeg")
    bad_img = client.post("/api/v1/predict/disease", data={"file": corrupt}, format="multipart", **headers)
    assert bad_img.status_code == 400

    # Oversized file (> 8 MB)
    huge = SimpleUploadedFile("huge.jpg", b"0" * (8 * 1024 * 1024 + 10), content_type="image/jpeg")
    too_big = client.post("/api/v1/predict/disease", data={"file": huge}, format="multipart", **headers)
    assert too_big.status_code == 413


def test_disease_dl_models_and_distinct_predictions(client):
    leaf_classes = set(json.loads(Path(settings.DISEASE_CLASSES_PATH).read_text()))
    fruit_classes = set(json.loads(Path(settings.FRUIT_DISEASE_CLASSES_PATH).read_text()))
    headers = register_and_login(client, "disease_dl@example.com")

    # Auto mode
    auto_res = client.post(
        "/api/v1/predict/disease",
        data={"file": _make_image_upload("leaf.jpg", (0, 128, 0))},
        format="multipart",
        **headers,
    )
    assert auto_res.status_code == 200
    auto_data = auto_res.json()
    assert auto_data["mode"] == "trained_model"
    assert auto_data["model_used"] in {"disease_model.keras", "fruit_disease_model.tflite"}
    assert auto_data["predicted_class"] in (leaf_classes | fruit_classes)
    assert {"en", "te", "hi"} <= set(auto_data["treatment"].keys())

    # Leaf CNN only
    leaf_res = client.post(
        "/api/v1/predict/disease",
        data={"scan_type": "leaf", "file": _make_image_upload("leaf_only.jpg", (0, 128, 0))},
        format="multipart",
        **headers,
    )
    assert leaf_res.status_code == 200
    leaf_data = leaf_res.json()
    assert leaf_data["organ_type"] == "Leaf"
    assert leaf_data["model_used"] == "disease_model.keras"
    assert leaf_data["predicted_class"] in leaf_classes

    # Fruit TFLite only
    fruit_res = client.post(
        "/api/v1/predict/disease",
        data={"scan_type": "fruit", "file": _make_image_upload("apple.jpg", (200, 30, 30))},
        format="multipart",
        **headers,
    )
    assert fruit_res.status_code == 200
    fruit_data = fruit_res.json()
    assert fruit_data["organ_type"] == "Fruit"
    assert fruit_data["model_used"] == "fruit_disease_model.tflite"
    assert fruit_data["predicted_class"] in fruit_classes
    assert {"en", "te", "hi"} <= set(fruit_data["treatment"].keys())

    # Distinct predictions on distinct images
    arr1 = np.full((224, 224, 3), (34, 139, 34), dtype=np.uint8)
    buf1 = io.BytesIO()
    Image.fromarray(arr1).save(buf1, format="JPEG")
    arr2 = np.full((224, 224, 3), (200, 30, 30), dtype=np.uint8)
    buf2 = io.BytesIO()
    Image.fromarray(arr2).save(buf2, format="JPEG")

    r1 = client.post(
        "/api/v1/predict/disease",
        data={"file": SimpleUploadedFile("l1.jpg", buf1.getvalue(), content_type="image/jpeg")},
        format="multipart",
        **headers,
    )
    r2 = client.post(
        "/api/v1/predict/disease",
        data={"file": SimpleUploadedFile("l2.jpg", buf2.getvalue(), content_type="image/jpeg")},
        format="multipart",
        **headers,
    )
    assert r1.status_code == 200 and r2.status_code == 200
    assert r1.json()["predicted_class"] != r2.json()["predicted_class"]


def test_disease_rejects_human_and_non_plant_images(client):
    headers = register_and_login(client, "nonplant@example.com")

    human = client.post(
        "/api/v1/predict/disease",
        data={"file": _make_image_upload("human.jpg", (220, 165, 140))},
        format="multipart",
        **headers,
    )
    assert human.status_code == 400
    assert "human" in human.json()["detail"].lower() or "irrelevant" in human.json()["detail"].lower()

    white = client.post(
        "/api/v1/predict/disease",
        data={"file": _make_image_upload("white.jpg", (255, 255, 255))},
        format="multipart",
        **headers,
    )
    assert white.status_code == 400
    assert "irrelevant" in white.json()["detail"].lower() or "crop leaf or fruit" in white.json()["detail"].lower()


def test_authentication_required_and_history_privacy(client):
    assert client.get("/api/v1/history").status_code == 401
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.post("/api/v1/predict/crop", data={}, format="json").status_code == 401
    assert client.post("/api/v1/predict/fertilizer", data={}, format="json").status_code == 401
    assert client.post("/api/v1/predict/disease", data={}, format="multipart").status_code == 401

    headers_a = register_and_login(client, "private-a@example.com")
    headers_b = register_and_login(client, "private-b@example.com")
    created = client.post(
        "/api/v1/predict/crop",
        data={
            "N": 90,
            "P": 42,
            "K": 43,
            "temperature": 20.8,
            "humidity": 82,
            "ph": 6.5,
            "rainfall": 202,
        },
        format="json",
        **headers_a,
    )
    assert created.status_code == 200
    history_a = client.get("/api/v1/history", **headers_a).json()
    history_b = client.get("/api/v1/history", **headers_b).json()
    assert any(row["id"] == created.json()["history_id"] for row in history_a)
    assert all(row["id"] != created.json()["history_id"] for row in history_b)


def test_ml_training_commands_produce_valid_artifacts(tmp_path):
    # Train crop model into isolated temp dir
    crop_out = tmp_path / "crop_artifacts"
    call_command(
        "train_crop",
        "--data-path",
        settings.CROP_DATASET_PATH,
        "--output-dir",
        str(crop_out),
        "--estimators",
        "50",
    )
    assert (crop_out / "crop_recommendation.joblib").exists()
    crop_metrics = json.loads((crop_out / "crop_metrics.json").read_text())
    assert crop_metrics["accuracy"] >= 0.90
    assert crop_metrics["crops_count"] == 22

    # Train fertilizer model into isolated temp dir
    fert_out = tmp_path / "fert_artifacts"
    call_command(
        "train_fertilizer",
        "--data-path",
        settings.CROP_DATASET_PATH,
        "--output-dir",
        str(fert_out),
        "--estimators",
        "50",
    )
    assert (fert_out / "fertilizer_model.joblib").exists()
    fert_metrics = json.loads((fert_out / "fertilizer_metrics.json").read_text())
    assert fert_metrics["crops_count"] == 22
    assert fert_metrics["npk_regressor_r2"]["K"] >= 0.90
    assert fert_metrics["npk_classifier_accuracy"] >= 0.60


def test_farmer_friendly_options_and_crop_mode(client):
    opts_resp = client.get("/api/v1/farmer/options")
    assert opts_resp.status_code == 200
    opts = opts_resp.json()
    assert len(opts["crops"]) == 22
    assert len(opts["soil_types"]) >= 6
    assert len(opts["land_conditions"]) >= 5
    assert len(opts["fertilizer_symptoms"]) >= 4
    assert len(opts["disease_symptoms"]) >= 5
    assert all("en" in c and "te" in c for c in opts["crops"])

    # Auth required
    assert client.post("/api/v1/farmer/predict/crop", data={}, format="json").status_code == 401

    headers = register_and_login(client, "easy_crop@example.com")
    res = client.post(
        "/api/v1/farmer/predict/crop",
        data={
            "soil_type": "alluvial",
            "land_condition": "healthy",
            "season": "kharif",
            "irrigation": "canal",
            "location": "Nellore",
            "climate_zone": "auto",
        },
        format="json",
        **headers,
    )
    assert res.status_code == 200
    body = res.json()
    assert body["mode"] == "trained_model_farmer_friendly"
    assert body["model_used"] == "crop_recommendation.joblib"
    assert body["resolved_climate_zone"] == "coastal"
    assert len(body["top_options"]) == 3
    assert {"en", "te"} <= set(body["friendly_summary"].keys())
    assert "en" in body["prediction_name"] and "te" in body["prediction_name"]
    assert "history_id" in body

    # Verify history saved under farmer account
    hist = client.get("/api/v1/history", **headers).json()
    assert any(h["module"] == "crop_farmer_mode" and h["id"] == body["history_id"] for h in hist)

    # Validation error for invalid soil type
    bad = client.post(
        "/api/v1/farmer/predict/crop",
        data={"soil_type": "mars_dust"},
        format="json",
        **headers,
    )
    assert bad.status_code == 422


def test_farmer_friendly_fertilizer_and_symptom_screening(client):
    assert client.post("/api/v1/farmer/predict/fertilizer", data={}, format="json").status_code == 401
    assert client.post("/api/v1/farmer/screen/symptoms", data={}, format="json").status_code == 401

    headers = register_and_login(client, "easy_fert@example.com")
    fert = client.post(
        "/api/v1/farmer/predict/fertilizer",
        data={
            "crop": "rice",
            "soil_type": "red",
            "land_condition": "weak",
            "season": "kharif",
            "location": "Guntur",
            "symptoms": ["yellow_leaves"],
            "land_acres": 2.0,
        },
        format="json",
        **headers,
    )
    assert fert.status_code == 200
    fbody = fert.json()
    assert fbody["mode"] == "trained_model_farmer_friendly"
    assert fbody["model_used"] == "fertilizer_model.joblib"
    assert fbody["land_acres"] == 2.0
    assert fbody["field_plan"]["urea_kg"] > 0
    assert {"en", "te"} <= set(fbody["friendly_summary"].keys())
    assert len(fbody["friendly_summary"]["te"]["simple_steps"]) == 3

    # Reject unknown crop
    bad_crop = client.post(
        "/api/v1/farmer/predict/fertilizer",
        data={"crop": "unknown_crop_abc", "soil_type": "red", "land_acres": 1},
        format="json",
        **headers,
    )
    assert bad_crop.status_code == 422

    # Symptom screening without photo
    sym = client.post(
        "/api/v1/farmer/screen/symptoms",
        data={"crop": "cotton", "symptoms": ["leaf_spots", "insect_damage"]},
        format="json",
        **headers,
    )
    assert sym.status_code == 200
    sbody = sym.json()
    assert sbody["mode"] == "symptom_screening"
    assert len(sbody["friendly_summary"]["en"]["findings"]) == 2
    assert len(sbody["friendly_summary"]["te"]["findings"]) == 2

    # Require at least one symptom
    bad_sym = client.post(
        "/api/v1/farmer/screen/symptoms",
        data={"crop": "cotton", "symptoms": []},
        format="json",
        **headers,
    )
    assert bad_sym.status_code == 422

    # Disease upload still works with optional farmer context fields
    img_res = client.post(
        "/api/v1/predict/disease",
        data={
            "scan_type": "leaf",
            "crop_hint": "corn",
            "symptoms": "leaf_spots",
            "file": _make_image_upload("leaf_ctx.jpg", (34, 139, 34)),
        },
        format="multipart",
        **headers,
    )
    assert img_res.status_code == 200
    assert img_res.json()["farmer_context"] == {
        "crop_hint": "corn",
        "symptoms": ["leaf_spots"],
    }

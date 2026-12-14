import io
import json
import os
import sys
import uuid
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Use an isolated SQLite file for API smoke tests.
os.environ["DATABASE_URL"] = f"sqlite:////tmp/smart_agriculture_pytest_{uuid.uuid4().hex}.db"
os.environ["FRONTEND_ORIGINS"] = "http://localhost:5173"

from fastapi.testclient import TestClient
from app.main import app
from app.core.config import DISEASE_CLASSES_PATH, FRUIT_DISEASE_CLASSES_PATH


def test_health_and_modules():
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        modules = client.get("/api/v1/modules")
        assert modules.status_code == 200
        assert {item["id"] for item in modules.json()["modules"]} == {"crop", "disease", "fertilizer"}


def register_and_login(client, email="farmer@example.com"):
    response = client.post(
        "/api/v1/auth/register",
        json={"full_name": "Test Farmer", "email": email, "password": "StrongPass123"},
    )
    assert response.status_code == 201
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_registration_login_and_me():
    with TestClient(app) as client:
        headers = register_and_login(client, "auth@example.com")
        me = client.get("/api/v1/auth/me", headers=headers)
        assert me.status_code == 200
        assert me.json()["email"] == "auth@example.com"
        login = client.post(
            "/api/v1/auth/login",
            json={"email": "AUTH@example.com", "password": "StrongPass123"},
        )
        assert login.status_code == 200
        bad = client.post(
            "/api/v1/auth/login",
            json={"email": "auth@example.com", "password": "wrong-password"},
        )
        assert bad.status_code == 401


def test_duplicate_registration_rejected():
    with TestClient(app) as client:
        register_and_login(client, "duplicate@example.com")
        response = client.post(
            "/api/v1/auth/register",
            json={
                "full_name": "Another Farmer",
                "email": "duplicate@example.com",
                "password": "StrongPass123",
            },
        )
        assert response.status_code == 409


def test_rule_based_endpoints_removed():
    with TestClient(app) as client:
        headers = register_and_login(client, "no_rules@example.com")
        basic = client.post(
            "/api/v1/recommend/basic",
            json={
                "location": "Nellore",
                "land_acres": 2,
                "season": "Kharif",
                "irrigation": "Canal",
                "soil_type": "Don't know",
            },
            headers=headers,
        )
        assert basic.status_code == 404


def test_trained_fertilizer_guidance_and_crops():
    with TestClient(app) as client:
        crops_resp = client.get("/api/v1/fertilizer/crops")
        assert crops_resp.status_code == 200
        crops = crops_resp.json()["crops"]
        assert "rice" in crops
        assert len(crops) == 22

        headers = register_and_login(client, "fertilizer@example.com")
        res_json = client.post(
            "/api/v1/predict/fertilizer",
            json={"crop": "Rice", "nitrogen": 40.0, "phosphorus": 20.0, "potassium": 30.0},
            headers=headers,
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

        # Query param backward compatibility
        res_query = client.post(
            "/api/v1/predict/fertilizer?crop=maize&nitrogen=15.0&phosphorus=30.0&potassium=40.0",
            headers=headers,
        )
        assert res_query.status_code == 200
        assert res_query.json()["mode"] == "trained_model"
        assert res_query.json()["lowest_reported_nutrient"] == "N"

        # Untrained crop must be rejected
        res_invalid = client.post(
            "/api/v1/predict/fertilizer",
            json={"crop": "untrained_crop_xyz", "nitrogen": 20.0, "phosphorus": 20.0, "potassium": 20.0},
            headers=headers,
        )
        assert res_invalid.status_code == 422


def test_crop_validation():
    with TestClient(app) as client:
        headers = register_and_login(client, "validation@example.com")
        response = client.post(
            "/api/v1/predict/crop",
            json={
                "N": -1,
                "P": 42,
                "K": 43,
                "temperature": 20.8,
                "humidity": 82,
                "ph": 6.5,
                "rainfall": 202,
            },
            headers=headers,
        )
        assert response.status_code == 422


def test_disease_rejects_wrong_mime_type():
    with TestClient(app) as client:
        headers = register_and_login(client, "disease@example.com")
        response = client.post(
            "/api/v1/predict/disease",
            files={"file": ("leaf.txt", b"not image", "text/plain")},
            headers=headers,
        )
        assert response.status_code == 415


def test_disease_rejects_invalid_scan_type():
    with TestClient(app) as client:
        headers = register_and_login(client, "scan_type@example.com")
        img = Image.new("RGB", (224, 224), color=(0, 128, 0))
        buf = io.BytesIO()
        img.save(buf, format="JPEG")
        response = client.post(
            "/api/v1/predict/disease",
            data={"scan_type": "vegetable"},
            files={"file": ("leaf.jpg", buf.getvalue(), "image/jpeg")},
            headers=headers,
        )
        assert response.status_code == 422


def test_disease_prediction_success():
    leaf_classes = set(json.loads(Path(DISEASE_CLASSES_PATH).read_text()))
    fruit_classes = set(json.loads(Path(FRUIT_DISEASE_CLASSES_PATH).read_text()))

    with TestClient(app) as client:
        headers = register_and_login(client, "disease_success@example.com")
        img = Image.new("RGB", (224, 224), color=(0, 128, 0))
        buf = io.BytesIO()
        img.save(buf, format="JPEG")
        response = client.post(
            "/api/v1/predict/disease",
            files={"file": ("leaf.jpg", buf.getvalue(), "image/jpeg")},
            headers=headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["mode"] == "trained_model"
        assert data["model_used"] in {"disease_model.keras", "fruit_disease_model.tflite"}
        assert data["predicted_class"] in (leaf_classes | fruit_classes)
        assert "confidence_percent" in data
        assert "treatment" in data
        assert "en" in data["treatment"]


def test_disease_leaf_model_only():
    leaf_classes = set(json.loads(Path(DISEASE_CLASSES_PATH).read_text()))
    with TestClient(app) as client:
        headers = register_and_login(client, "leaf_model@example.com")
        img = Image.new("RGB", (224, 224), color=(0, 128, 0))
        buf = io.BytesIO()
        img.save(buf, format="JPEG")
        response = client.post(
            "/api/v1/predict/disease",
            data={"scan_type": "leaf"},
            files={"file": ("leaf.jpg", buf.getvalue(), "image/jpeg")},
            headers=headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["organ_type"] == "Leaf"
        assert data["mode"] == "trained_model"
        assert data["model_used"] == "disease_model.keras"
        assert data["predicted_class"] in leaf_classes


def test_disease_fruit_model_only():
    fruit_classes = set(json.loads(Path(FRUIT_DISEASE_CLASSES_PATH).read_text()))
    with TestClient(app) as client:
        headers = register_and_login(client, "fruit_disease@example.com")
        img = Image.new("RGB", (224, 224), color=(200, 30, 30))
        buf = io.BytesIO()
        img.save(buf, format="JPEG")
        response = client.post(
            "/api/v1/predict/disease",
            data={"scan_type": "fruit"},
            files={"file": ("apple_fruit.jpg", buf.getvalue(), "image/jpeg")},
            headers=headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["organ_type"] == "Fruit"
        assert data["mode"] == "trained_model"
        assert data["model_used"] == "fruit_disease_model.tflite"
        assert data["predicted_class"] in fruit_classes
        assert "en" in data["treatment"]
        assert "te" in data["treatment"]
        assert "hi" in data["treatment"]


def test_disease_rejects_human_image():
    with TestClient(app) as client:
        headers = register_and_login(client, "human_test@example.com")
        img = Image.new("RGB", (224, 224), color=(220, 165, 140))
        buf = io.BytesIO()
        img.save(buf, format="JPEG")
        response = client.post(
            "/api/v1/predict/disease",
            files={"file": ("human_selfie.jpg", buf.getvalue(), "image/jpeg")},
            headers=headers,
        )
        assert response.status_code == 400
        detail = response.json()["detail"].lower()
        assert "human" in detail or "irrelevant" in detail


def test_disease_rejects_irrelevant_non_plant_image():
    with TestClient(app) as client:
        headers = register_and_login(client, "non_plant_test@example.com")
        img = Image.new("RGB", (224, 224), color=(255, 255, 255))
        buf = io.BytesIO()
        img.save(buf, format="JPEG")
        response = client.post(
            "/api/v1/predict/disease",
            files={"file": ("white_room.jpg", buf.getvalue(), "image/jpeg")},
            headers=headers,
        )
        assert response.status_code == 400
        detail = response.json()["detail"].lower()
        assert "irrelevant" in detail or "crop leaf or fruit" in detail


def test_disease_distinct_predictions():
    leaf_classes = set(json.loads(Path(DISEASE_CLASSES_PATH).read_text()))
    fruit_classes = set(json.loads(Path(FRUIT_DISEASE_CLASSES_PATH).read_text()))
    with TestClient(app) as client:
        headers = register_and_login(client, "distinct_test@example.com")
        arr1 = np.full((224, 224, 3), (34, 139, 34), dtype=np.uint8)
        buf1 = io.BytesIO()
        Image.fromarray(arr1).save(buf1, format="JPEG")

        arr2 = np.full((224, 224, 3), (200, 30, 30), dtype=np.uint8)
        buf2 = io.BytesIO()
        Image.fromarray(arr2).save(buf2, format="JPEG")

        resp1 = client.post(
            "/api/v1/predict/disease",
            files={"file": ("leaf1.jpg", buf1.getvalue(), "image/jpeg")},
            headers=headers,
        )
        resp2 = client.post(
            "/api/v1/predict/disease",
            files={"file": ("leaf2.jpg", buf2.getvalue(), "image/jpeg")},
            headers=headers,
        )

        assert resp1.status_code == 200
        assert resp2.status_code == 200
        assert resp1.json()["predicted_class"] in (leaf_classes | fruit_classes)
        assert resp2.json()["predicted_class"] in (leaf_classes | fruit_classes)
        assert resp1.json()["predicted_class"] != resp2.json()["predicted_class"]


def test_prediction_endpoints_require_authentication():
    with TestClient(app) as client:
        response = client.get("/api/v1/history")
        assert response.status_code == 401


def test_prediction_history_is_private_per_user():
    with TestClient(app) as client:
        headers_a = register_and_login(client, "private-a@example.com")
        headers_b = register_and_login(client, "private-b@example.com")
        payload = {
            "N": 90,
            "P": 42,
            "K": 43,
            "temperature": 20.8,
            "humidity": 82,
            "ph": 6.5,
            "rainfall": 202,
        }
        created = client.post("/api/v1/predict/crop", json=payload, headers=headers_a)
        assert created.status_code == 200
        history_a = client.get("/api/v1/history", headers=headers_a).json()
        history_b = client.get("/api/v1/history", headers=headers_b).json()
        assert any(row["id"] == created.json()["history_id"] for row in history_a)
        assert all(row["id"] != created.json()["history_id"] for row in history_b)


def test_trained_crop_model():
    with TestClient(app) as client:
        headers = register_and_login(client, "trained_models@example.com")
        res_crop = client.post(
            "/api/v1/predict/crop",
            json={
                "N": 90,
                "P": 42,
                "K": 43,
                "temperature": 20.8,
                "humidity": 82,
                "ph": 6.5,
                "rainfall": 202,
            },
            headers=headers,
        )
        assert res_crop.status_code == 200
        body = res_crop.json()
        assert body["mode"] == "trained_model"
        assert body["prediction"] is not None
        assert body["confidence_percent"] is not None

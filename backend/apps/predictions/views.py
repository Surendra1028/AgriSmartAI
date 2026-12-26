"""API views for ML/DL predictions, supported crops, model status, and history."""
import io
from pathlib import Path

from django.conf import settings
from PIL import Image, UnidentifiedImageError
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes, permission_classes
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import Prediction
from .serializers import (
    CropInputSerializer,
    FarmerCropInputSerializer,
    FarmerFertilizerInputSerializer,
    FarmerSymptomScreenSerializer,
    FertilizerInputSerializer,
)
from .services.crop_disease_service import predict_produce_disease
from .services.crop_service import predict_crop
from .services.farmer_service import (
    fertilizer_guidance_farmer_mode,
    get_farmer_options,
    recommend_crop_farmer_mode,
    screen_symptoms_farmer_mode,
)
from .services.fertilizer_service import (
    generate_fertilizer_guidance,
    get_supported_fertilizer_crops,
)
from .services.model_status import get_models_status


def _save_prediction(module: str, inputs: dict, result: dict, user_id: int) -> int:
    row = Prediction.objects.create(
        user_id=user_id,
        module=module,
        input_json=inputs,
        result_json=result,
    )
    return row.id


@api_view(["GET"])
@permission_classes([AllowAny])
def models_status(request):
    return Response({"models": get_models_status()}, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([AllowAny])
def farmer_options_view(request):
    return Response(get_farmer_options(), status=status.HTTP_200_OK)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def farmer_predict_crop_view(request):
    serializer = FarmerCropInputSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = dict(serializer.validated_data)

    result = recommend_crop_farmer_mode(
        soil_type=data["soil_type"],
        land_condition=data["land_condition"],
        season=data["season"],
        irrigation=data["irrigation"],
        location=data.get("location", ""),
        climate_zone=data.get("climate_zone", "auto"),
    )
    result["history_id"] = _save_prediction(
        "crop_farmer_mode", data, result, request.user.id
    )
    return Response(result, status=status.HTTP_200_OK)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def farmer_predict_fertilizer_view(request):
    serializer = FarmerFertilizerInputSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = dict(serializer.validated_data)

    try:
        result = fertilizer_guidance_farmer_mode(
            crop=data["crop"],
            soil_type=data["soil_type"],
            land_condition=data["land_condition"],
            symptoms=data.get("symptoms", []),
            location=data.get("location", ""),
            season=data.get("season", "kharif"),
            climate_zone=data.get("climate_zone", "auto"),
            land_acres=data.get("land_acres", 1.0),
        )
    except ValueError as exc:
        return Response({"detail": str(exc)}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

    result["history_id"] = _save_prediction(
        "fertilizer_farmer_mode", data, result, request.user.id
    )
    return Response(result, status=status.HTTP_200_OK)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def farmer_screen_symptoms_view(request):
    serializer = FarmerSymptomScreenSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = dict(serializer.validated_data)

    try:
        result = screen_symptoms_farmer_mode(
            crop=data.get("crop", ""),
            symptoms=data.get("symptoms", []),
        )
    except ValueError as exc:
        return Response({"detail": str(exc)}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

    result["history_id"] = _save_prediction(
        "symptom_screening", data, result, request.user.id
    )
    return Response(result, status=status.HTTP_200_OK)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def predict_crop_view(request):
    serializer = CropInputSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = dict(serializer.validated_data)

    result = predict_crop(data)
    result["history_id"] = _save_prediction(
        "crop_recommendation", data, result, request.user.id
    )
    return Response(result, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([AllowAny])
def fertilizer_crops_view(request):
    crops = get_supported_fertilizer_crops()
    return Response(
        {"crops": crops, "model_used": "fertilizer_model.joblib"},
        status=status.HTTP_200_OK,
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def predict_fertilizer_view(request):
    # Support both JSON request body and legacy query parameters
    raw_input = request.data if len(request.data) > 0 else request.query_params
    serializer = FertilizerInputSerializer(data=raw_input)
    serializer.is_valid(raise_exception=True)
    validated = serializer.validated_data

    data = {
        "crop": validated["crop"],
        "nitrogen": validated["nitrogen"],
        "phosphorus": validated["phosphorus"],
        "potassium": validated["potassium"],
        "temperature": validated.get("temperature"),
        "humidity": validated.get("humidity"),
        "ph": validated.get("ph"),
        "rainfall": validated.get("rainfall"),
    }
    try:
        result = generate_fertilizer_guidance(
            crop=data["crop"],
            n_val=data["nitrogen"],
            p_val=data["phosphorus"],
            k_val=data["potassium"],
            temperature=data["temperature"],
            humidity=data["humidity"],
            ph=data["ph"],
            rainfall=data["rainfall"],
        )
    except ValueError as exc:
        return Response({"detail": str(exc)}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)

    if result.get("mode") != "setup_required":
        lowest = result["lowest_reported_nutrient"]
        result["observation"] = (
            f"{lowest} is the lowest of the three entered NPK values relative to trained dataset crop requirements."
        )
        result["guidance"] = result["advisory"]["en"]["safety_disclaimer"]

    result["history_id"] = _save_prediction(
        "fertilizer_guidance", data, result, request.user.id
    )
    return Response(result, status=status.HTTP_200_OK)


@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
@permission_classes([IsAuthenticated])
def predict_disease_view(request):
    scan_type = request.data.get("scan_type", "auto")
    if scan_type not in {"auto", "leaf", "fruit"}:
        return Response(
            {"detail": "scan_type must be 'auto', 'leaf', or 'fruit'."},
            status=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )

    uploaded_file = request.FILES.get("file")
    if uploaded_file is None:
        return Response(
            {"detail": "Image file field 'file' is required."},
            status=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )

    if uploaded_file.content_type not in settings.ALLOWED_IMAGE_CONTENT_TYPES:
        return Response(
            {"detail": "Upload a JPEG, PNG or WebP image."},
            status=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
        )

    max_bytes = settings.MAX_IMAGE_UPLOAD_BYTES
    content = uploaded_file.read(max_bytes + 1)
    if len(content) > max_bytes:
        return Response(
            {"detail": "Image must be 8 MB or smaller."},
            status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
        )

    leaf_ready = (
        Path(settings.DISEASE_MODEL_PATH).exists()
        and Path(settings.DISEASE_CLASSES_PATH).exists()
    )
    fruit_ready = (
        Path(settings.FRUIT_DISEASE_MODEL_PATH).exists()
        and Path(settings.FRUIT_DISEASE_CLASSES_PATH).exists()
    )
    if scan_type == "leaf" and not leaf_ready:
        return Response(
            {
                "detail": "Leaf disease model not trained. Run `python manage.py train_disease --data-dir <path>`."
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    if scan_type == "fruit" and not fruit_ready:
        return Response(
            {"detail": "Fruit disease model not trained."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    if not leaf_ready and not fruit_ready:
        return Response(
            {
                "detail": "Disease model not trained. Run `python manage.py train_disease --data-dir <path>`."
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    try:
        try:
            with Image.open(io.BytesIO(content)) as check_image:
                check_image.verify()
            image = Image.open(io.BytesIO(content)).convert("RGB")
        except (UnidentifiedImageError, OSError, ValueError):
            return Response(
                {"detail": "The uploaded file is not a valid supported image."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            result = predict_produce_disease(image, scan_type=scan_type)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        # Attach optional farmer context (crop hint / visible symptoms) without altering DL prediction
        crop_hint = str(request.data.get("crop_hint", "")).strip()
        raw_symptoms = request.data.get("symptoms", "")
        if isinstance(raw_symptoms, str) and raw_symptoms.strip():
            symptom_notes = [s.strip() for s in raw_symptoms.split(",") if s.strip()]
        else:
            symptom_notes = []
        if crop_hint or symptom_notes:
            result["farmer_context"] = {
                "crop_hint": crop_hint or None,
                "symptoms": symptom_notes,
            }

        result["history_id"] = _save_prediction(
            "crop_disease",
            {
                "filename": uploaded_file.name,
                "scan_type": scan_type,
                **({"crop_hint": crop_hint} if crop_hint else {}),
                **({"symptoms": symptom_notes} if symptom_notes else {}),
            },
            result,
            request.user.id,
        )
        return Response(result, status=status.HTTP_200_OK)
    except ImportError:
        return Response(
            {
                "detail": "TensorFlow is not installed in this environment. Install the optional disease-model dependencies."
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    except Exception as exc:
        return Response(
            {"detail": f"Image processing failed: {exc}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def history_view(request):
    raw_limit = request.query_params.get("limit", "50")
    try:
        limit = int(raw_limit)
    except ValueError:
        return Response(
            {"detail": "Query parameter 'limit' must be an integer."},
            status=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )
    limit = min(max(limit, 1), 200)
    rows = (
        Prediction.objects.filter(user_id=request.user.id)
        .order_by("-created_at", "-id")[:limit]
    )
    return Response([row.to_history_dict() for row in rows], status=status.HTTP_200_OK)

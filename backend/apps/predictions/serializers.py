"""DRF serializers for crop, fertilizer, and disease prediction endpoints."""
from rest_framework import serializers


class CropInputSerializer(serializers.Serializer):
    N = serializers.FloatField(min_value=0, max_value=300)
    P = serializers.FloatField(min_value=0, max_value=300)
    K = serializers.FloatField(min_value=0, max_value=300)
    temperature = serializers.FloatField(min_value=-10, max_value=60)
    humidity = serializers.FloatField(min_value=0, max_value=100)
    ph = serializers.FloatField(min_value=0, max_value=14)
    rainfall = serializers.FloatField(min_value=0, max_value=1000)


class FertilizerInputSerializer(serializers.Serializer):
    crop = serializers.CharField(min_length=1, max_length=100)
    nitrogen = serializers.FloatField(min_value=0, max_value=1000)
    phosphorus = serializers.FloatField(min_value=0, max_value=1000)
    potassium = serializers.FloatField(min_value=0, max_value=1000)
    temperature = serializers.FloatField(min_value=-10, max_value=60, required=False, allow_null=True, default=None)
    humidity = serializers.FloatField(min_value=0, max_value=100, required=False, allow_null=True, default=None)
    ph = serializers.FloatField(min_value=0, max_value=14, required=False, allow_null=True, default=None)
    rainfall = serializers.FloatField(min_value=0, max_value=1000, required=False, allow_null=True, default=None)


class FarmerCropInputSerializer(serializers.Serializer):
    soil_type = serializers.ChoiceField(
        choices=["black", "red", "alluvial", "sandy", "clay", "laterite", "unknown"],
        default="unknown",
    )
    land_condition = serializers.ChoiceField(
        choices=["healthy", "dry", "wet", "weak", "salty", "recent_fertilizer"],
        default="healthy",
    )
    season = serializers.ChoiceField(
        choices=["kharif", "rabi", "summer"],
        default="kharif",
    )
    irrigation = serializers.ChoiceField(
        choices=["rainfed", "borewell", "canal", "drip"],
        default="borewell",
    )
    location = serializers.CharField(max_length=120, required=False, allow_blank=True, default="")
    climate_zone = serializers.ChoiceField(
        choices=["auto", "coastal", "dry_plains", "north_plains", "high_rain", "hills"],
        default="auto",
    )


class FarmerFertilizerInputSerializer(serializers.Serializer):
    crop = serializers.CharField(min_length=1, max_length=100)
    soil_type = serializers.ChoiceField(
        choices=["black", "red", "alluvial", "sandy", "clay", "laterite", "unknown"],
        default="unknown",
    )
    land_condition = serializers.ChoiceField(
        choices=["healthy", "dry", "wet", "weak", "salty", "recent_fertilizer"],
        default="healthy",
    )
    season = serializers.ChoiceField(
        choices=["kharif", "rabi", "summer"],
        default="kharif",
    )
    location = serializers.CharField(max_length=120, required=False, allow_blank=True, default="")
    climate_zone = serializers.ChoiceField(
        choices=["auto", "coastal", "dry_plains", "north_plains", "high_rain", "hills"],
        default="auto",
    )
    symptoms = serializers.ListField(
        child=serializers.ChoiceField(
            choices=["yellow_leaves", "purple_weak", "brown_edges", "healthy_green", "unsure"]
        ),
        required=False,
        default=list,
    )
    land_acres = serializers.FloatField(min_value=0.1, max_value=1000, default=1.0)


class FarmerSymptomScreenSerializer(serializers.Serializer):
    crop = serializers.CharField(max_length=100, required=False, allow_blank=True, default="")
    symptoms = serializers.ListField(
        child=serializers.ChoiceField(
            choices=[
                "leaf_spots",
                "yellow_curling",
                "white_powder",
                "rotting_fruit",
                "insect_damage",
                "dry_wilting",
            ]
        ),
        min_length=1,
    )

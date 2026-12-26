"""Serializers for farmer account registration and login."""
import re
from rest_framework import serializers


EMAIL_PATTERN = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")


class RegisterSerializer(serializers.Serializer):
    full_name = serializers.CharField(min_length=2, max_length=120, trim_whitespace=False)
    email = serializers.CharField(min_length=5, max_length=190, trim_whitespace=False)
    password = serializers.CharField(min_length=8, max_length=128, write_only=True, trim_whitespace=False)

    def validate_full_name(self, value: str) -> str:
        stripped = value.strip()
        if len(stripped) < 2:
            raise serializers.ValidationError(
                "Full name must contain at least 2 non-space characters."
            )
        return stripped

    def validate_email(self, value: str) -> str:
        normalized = value.strip().lower()
        if not EMAIL_PATTERN.fullmatch(normalized):
            raise serializers.ValidationError("Enter a valid email address.")
        return normalized


class LoginSerializer(serializers.Serializer):
    email = serializers.CharField(min_length=5, max_length=190, trim_whitespace=False)
    password = serializers.CharField(min_length=1, max_length=128, write_only=True, trim_whitespace=False)

    def validate_email(self, value: str) -> str:
        return value.strip().lower()

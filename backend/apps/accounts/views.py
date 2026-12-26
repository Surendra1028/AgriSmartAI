"""Authentication API views: register, login, and current farmer profile."""
from django.db import IntegrityError
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import FarmerUser
from .security import create_access_token, hash_password, verify_password
from .serializers import LoginSerializer, RegisterSerializer


@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    email = data["email"]
    if FarmerUser.objects.filter(email=email).exists():
        return Response(
            {"detail": "An account with this email already exists."},
            status=status.HTTP_409_CONFLICT,
        )

    try:
        user = FarmerUser.objects.create(
            full_name=data["full_name"],
            email=email,
            password_hash=hash_password(data["password"]),
        )
    except IntegrityError:
        return Response(
            {"detail": "An account with this email already exists."},
            status=status.HTTP_409_CONFLICT,
        )

    return Response(
        {
            "access_token": create_access_token(user.id),
            "token_type": "bearer",
            "user": user.to_public_dict(),
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    user = FarmerUser.objects.filter(email=data["email"]).first()
    if user is None or not verify_password(data["password"], user.password_hash):
        return Response(
            {"detail": "Incorrect email or password."},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    return Response(
        {
            "access_token": create_access_token(user.id),
            "token_type": "bearer",
            "user": user.to_public_dict(),
        },
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me(request):
    return Response(request.user.to_public_dict(), status=status.HTTP_200_OK)

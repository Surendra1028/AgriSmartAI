"""DRF Bearer JWT authentication backend for FarmerUser."""
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .models import FarmerUser
from .security import decode_access_token


class BearerTokenAuthentication(BaseAuthentication):
    keyword = "Bearer"

    def authenticate(self, request):
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if not auth_header:
            return None

        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != self.keyword.lower():
            raise AuthenticationFailed("Invalid Authorization header format.")

        token = parts[1]
        try:
            user_id = decode_access_token(token)
        except Exception:
            raise AuthenticationFailed("Invalid or expired access token.")

        user = FarmerUser.objects.filter(id=user_id).first()
        if user is None:
            raise AuthenticationFailed("User account no longer exists.")

        return (user, token)

    def authenticate_header(self, request):
        return self.keyword

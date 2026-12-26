"""Password hashing (scrypt) and signed HS256 bearer access tokens."""
import base64
import hashlib
import hmac
import json
import secrets
import time

from django.conf import settings


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _unb64(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return f"scrypt${_b64(salt)}${_b64(digest)}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algorithm, salt_text, digest_text = stored.split("$", 2)
        if algorithm != "scrypt":
            return False
        actual = hashlib.scrypt(
            password.encode("utf-8"), salt=_unb64(salt_text), n=2**14, r=8, p=1
        )
        return hmac.compare_digest(actual, _unb64(digest_text))
    except (ValueError, TypeError):
        return False


def create_access_token(user_id: int) -> str:
    now = int(time.time())
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    }
    signing_input = (
        f"{_b64(json.dumps(header, separators=(',', ':')).encode())}."
        f"{_b64(json.dumps(payload, separators=(',', ':')).encode())}"
    )
    signature = hmac.new(
        settings.SECRET_KEY.encode(), signing_input.encode(), hashlib.sha256
    ).digest()
    return f"{signing_input}.{_b64(signature)}"


def decode_access_token(token: str) -> int:
    header_text, payload_text, signature_text = token.split(".")
    signing_input = f"{header_text}.{payload_text}"
    expected = hmac.new(
        settings.SECRET_KEY.encode(), signing_input.encode(), hashlib.sha256
    ).digest()
    if not hmac.compare_digest(expected, _unb64(signature_text)):
        raise ValueError("Invalid token signature.")
    header = json.loads(_unb64(header_text))
    payload = json.loads(_unb64(payload_text))
    if header.get("alg") != "HS256" or int(payload["exp"]) < int(time.time()):
        raise ValueError("Token expired or unsupported algorithm.")
    return int(payload["sub"])

"""Custom DRF exception handler ensuring consistent `detail` error messages."""
from rest_framework.exceptions import ValidationError
from rest_framework.views import exception_handler


def _flatten_errors(data) -> str:
    if isinstance(data, dict):
        parts = []
        for field, messages in data.items():
            text = _flatten_errors(messages)
            if field == "non_field_errors":
                parts.append(text)
            else:
                parts.append(f"{field}: {text}")
        return "; ".join(parts)
    if isinstance(data, list):
        return "; ".join(_flatten_errors(item) for item in data)
    return str(data)


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    if isinstance(exc, ValidationError) and "detail" not in response.data:
        detail_message = _flatten_errors(response.data)
        response.data = {
            "detail": detail_message,
            "errors": response.data,
        }
        response.status_code = 422

    return response

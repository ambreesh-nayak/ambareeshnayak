"""API key check for every request."""

import hmac
from functools import wraps

from flask import current_app, jsonify, request

HEADER = "X-API-Key"


def require_api_key(view):
    """Reject the request unless it carries the configured API key."""

    @wraps(view)
    def wrapper(*args, **kwargs):
        expected = current_app.config.get("API_KEY", "")
        supplied = request.headers.get(HEADER, "")
        # Constant-time comparison so the key cannot be guessed byte by byte.
        if not expected or not hmac.compare_digest(supplied.encode(), expected.encode()):
            return jsonify(error="missing or invalid API key"), 401
        return view(*args, **kwargs)

    return wrapper

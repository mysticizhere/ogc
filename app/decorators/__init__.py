"""Route decorators."""

from app.decorators.auth import require_bearer_token

__all__ = ["require_bearer_token"]

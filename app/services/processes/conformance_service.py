"""Conformance declaration service (GET /conformance)."""

from __future__ import annotations

from app.constants import OGC_CONFORMANCE_URIS
from app.parsers.response_parsers import conformance_to_dict


def get_conformance() -> dict:
    return conformance_to_dict(list(OGC_CONFORMANCE_URIS))

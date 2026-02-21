from __future__ import annotations

from app.parsers.response_parsers import landing_page_to_dict


def get_landing_page(base_url: str = "") -> dict:
    prefix = base_url.rstrip("/") if base_url else ""
    return landing_page_to_dict(
        api_def_url=f"{prefix}/openapi.json",
        conformance_url=f"{prefix}/conformance",
        processes_url=f"{prefix}/processes",
        jobs_url=f"{prefix}/jobs",
    )

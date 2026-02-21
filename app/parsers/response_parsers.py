from __future__ import annotations

import typing as t


def landing_page_to_dict(
    *,
    title: str = "OGC API - Processes",
    api_def_url: str = "/openapi.json",
    conformance_url: str = "/conformance",
    processes_url: str = "/processes",
    jobs_url: str = "/jobs",
) -> dict[str, t.Any]:
    return {
        "title": title,
        "links": [
            {"rel": "self", "type": "application/json", "href": "/", "title": title},
            {"rel": "service-desc", "type": "application/openapi+json;version=3.0", "href": api_def_url},
            {"rel": "conformance", "type": "application/json", "href": conformance_url, "title": "Conformance"},
            {"rel": "processes", "type": "application/json", "href": processes_url, "title": "Process list"},
            {"rel": "jobs", "type": "application/json", "href": jobs_url, "title": "Job list"},
        ],
    }


def conformance_to_dict(conformance_uris: list[str]) -> dict[str, t.Any]:
    """Build conformance declaration response (GET /conformance)."""
    return {"conformsTo": conformance_uris}


def process_list_to_dict(
    processes: list[dict[str, t.Any]],
    *,
    self_href: str = "/processes",
) -> dict[str, t.Any]:
    return {
        "processes": processes,
        "links": [
            {"rel": "self", "type": "application/json", "href": self_href, "title": "Process list"},
        ],
    }


def process_description_to_dict(
    process_id: str,
    *,
    title: str | None = None,
    description: str | None = None,
    version: str = "1.0.0",
    job_control_options: list[str] | None = None,
    output_transmission: list[str] | None = None,
    inputs: dict[str, t.Any] | None = None,
    outputs: dict[str, t.Any] | None = None,
    links: list[dict[str, t.Any]] | None = None,
) -> dict[str, t.Any]:
    base_url = f"/processes/{process_id}"
    default_links = [
        {"rel": "self", "type": "application/json", "href": base_url, "title": title or process_id},
        {"rel": "execute", "type": "application/json", "href": f"{base_url}/execution", "title": "Execute"},
    ]
    return {
        "id": process_id,
        "title": title or process_id,
        "description": description or "",
        "version": version,
        "jobControlOptions": job_control_options or ["async-execute", "sync-execute"],
        "outputTransmission": output_transmission or ["value", "reference"],
        "inputs": inputs or {},
        "outputs": outputs or {},
        "links": links or default_links,
    }


def job_list_to_dict(
    jobs: list[dict[str, t.Any]],
    *,
    self_href: str = "/jobs",
) -> dict[str, t.Any]:
    """Build job list response (GET /jobs)."""
    return {
        "jobs": jobs,
        "links": [
            {"rel": "self", "type": "application/json", "href": self_href, "title": "Job list"},
        ],
    }


def job_status_to_dict(
    job_id: str,
    *,
    status: str,
    process_id: str | None = None,
    created: str | None = None,
    started: str | None = None,
    finished: str | None = None,
    updated: str | None = None,
    progress: int | None = None,
    message: str | None = None,
    links: list[dict[str, t.Any]] | None = None,
) -> dict[str, t.Any]:
    base = f"/jobs/{job_id}"
    default_links = [
        {"rel": "self", "type": "application/json", "href": base},
        {"rel": "results", "type": "application/json", "href": f"{base}/results"},
    ]
    out = {
        "jobID": job_id,
        "status": status,
        "links": links or default_links,
    }
    if process_id is not None:
        out["processID"] = process_id
    if created is not None:
        out["created"] = created
    if started is not None:
        out["started"] = started
    if finished is not None:
        out["finished"] = finished
    if updated is not None:
        out["updated"] = updated
    if progress is not None:
        out["progress"] = progress
    if message is not None:
        out["message"] = message
    return out


def results_to_dict(
    job_id: str,
    *,
    outputs: dict[str, t.Any] | None = None,
    links: list[dict[str, t.Any]] | None = None,
) -> dict[str, t.Any]:
    base = f"/jobs/{job_id}"
    return {
        "jobID": job_id,
        "outputs": outputs or {},
        "links": links or [
            {"rel": "self", "type": "application/json", "href": f"{base}/results"},
        ],
    }


def execute_async_to_dict(job_id: str, status_url: str, results_url: str) -> dict[str, t.Any]:
    return {
        "jobID": job_id,
        "type": "application/json",
        "links": [
            {"rel": "status", "type": "application/json", "href": status_url},
            {"rel": "results", "type": "application/json", "href": results_url},
        ],
    }


def execute_sync_to_dict(outputs: dict[str, t.Any]) -> dict[str, t.Any]:
    return {"outputs": outputs}

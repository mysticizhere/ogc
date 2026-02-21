"""OGC API - Processes services."""

from app.services.processes.conformance_service import get_conformance
from app.services.processes.execution_service import dismiss_job, execute_process, get_job_results
from app.services.processes.jobs_service import get_job_status, list_jobs
from app.services.processes.landing_service import get_landing_page
from app.services.processes.processes_service import get_process_description, list_processes

__all__ = [
    "dismiss_job",
    "execute_process",
    "get_conformance",
    "get_job_results",
    "get_job_status",
    "get_landing_page",
    "get_process_description",
    "list_jobs",
    "list_processes",
]

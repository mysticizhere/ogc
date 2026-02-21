"""
Migration script to seed the processes table with five process types.

Run from project root with:
  python -m scripts.seed_processes

Or with Docker (after api/postgres are up):
  docker compose exec api python -m scripts.seed_processes

One process is a geospatial buffer operation; the others are generic/analytical.
"""

from __future__ import annotations

import asyncio
import logging
import os
import sys

# Ensure app package is on path when run as __main__
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.repository.base import Base, get_database_url
from app.repository import models  # noqa: F401 - register Process, Job
from app.repository.models import Process

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# OGC API - Processes style: inputs/outputs are objects keyed by identifier,
# each with optional title, description, schema.
JOB_CONTROL = ["async-execute", "sync-execute"]
OUTPUT_TRANSMISSION = ["value", "reference"]

PROCESSES = [
    {
        "id": "echo",
        "title": "Echo",
        "description": "Returns the provided inputs unchanged. Useful for testing and piping.",
        "version": "1.0.0",
        "job_control_options": JOB_CONTROL,
        "output_transmission": OUTPUT_TRANSMISSION,
        "inputs_schema": {
            "message": {
                "title": "Message",
                "description": "Any value to echo back.",
                "schema": {"type": "string", "default": "Hello"},
            },
        },
        "outputs_schema": {
            "message": {
                "title": "Echoed message",
                "description": "The same value that was provided as input.",
                "schema": {"type": "string"},
            },
        },
    },
    {
        "id": "add",
        "title": "Add Numbers",
        "description": "Adds two numbers and returns the sum.",
        "version": "1.0.0",
        "job_control_options": JOB_CONTROL,
        "output_transmission": OUTPUT_TRANSMISSION,
        "inputs_schema": {
            "a": {
                "title": "First number",
                "description": "First operand.",
                "schema": {"type": "number"},
            },
            "b": {
                "title": "Second number",
                "description": "Second operand.",
                "schema": {"type": "number"},
            },
        },
        "outputs_schema": {
            "sum": {
                "title": "Sum",
                "description": "Sum of a and b.",
                "schema": {"type": "number"},
            },
        },
    },
    {
        "id": "buffer",
        "title": "Buffer (geospatial)",
        "description": (
            "Creates a buffer polygon around an input geometry at a given distance. "
            "Accepts a GeoJSON geometry (Point, LineString, or Polygon) and a distance in meters; "
            "returns the buffered geometry as GeoJSON. Uses a simple planar buffer; "
            "for production use consider a geodesic implementation."
        ),
        "version": "1.0.0",
        "job_control_options": JOB_CONTROL,
        "output_transmission": OUTPUT_TRANSMISSION,
        "inputs_schema": {
            "geometry": {
                "title": "Input geometry",
                "description": "GeoJSON geometry (Point, LineString, or Polygon) to buffer.",
                "schema": {
                    "type": "object",
                    "oneOf": [
                        {"$ref": "https://geojson.org/schema/Point.json"},
                        {"$ref": "https://geojson.org/schema/LineString.json"},
                        {"$ref": "https://geojson.org/schema/Polygon.json"},
                    ],
                },
            },
            "distance": {
                "title": "Buffer distance",
                "description": "Distance in meters for the buffer.",
                "schema": {"type": "number", "minimum": 0, "default": 100},
            },
        },
        "outputs_schema": {
            "geometry": {
                "title": "Buffered geometry",
                "description": "GeoJSON polygon representing the buffer around the input geometry.",
                "schema": {"type": "object"},
            },
        },
    },
    {
        "id": "aggregate",
        "title": "Aggregate Statistics",
        "description": (
            "Computes simple statistics over an array of numbers: minimum, maximum, "
            "mean, sum, and count. Useful for analytical workflows."
        ),
        "version": "1.0.0",
        "job_control_options": JOB_CONTROL,
        "output_transmission": OUTPUT_TRANSMISSION,
        "inputs_schema": {
            "values": {
                "title": "Values",
                "description": "Array of numbers to aggregate.",
                "schema": {"type": "array", "items": {"type": "number"}},
            },
        },
        "outputs_schema": {
            "min": {"title": "Minimum", "description": "Minimum value.", "schema": {"type": "number"}},
            "max": {"title": "Maximum", "description": "Maximum value.", "schema": {"type": "number"}},
            "mean": {"title": "Mean", "description": "Arithmetic mean.", "schema": {"type": "number"}},
            "sum": {"title": "Sum", "description": "Sum of all values.", "schema": {"type": "number"}},
            "count": {"title": "Count", "description": "Number of values.", "schema": {"type": "integer"}},
        },
    },
    {
        "id": "bbox-intersection",
        "title": "Bounding Box Intersection",
        "description": (
            "Computes the intersection of two axis-aligned bounding boxes. "
            "Inputs are two bboxes as [minX, minY, maxX, maxY]; output is the intersection bbox "
            "or null if they do not overlap. Common in geospatial indexing and filtering."
        ),
        "version": "1.0.0",
        "job_control_options": JOB_CONTROL,
        "output_transmission": OUTPUT_TRANSMISSION,
        "inputs_schema": {
            "bbox_a": {
                "title": "First bounding box",
                "description": "First bbox as [minX, minY, maxX, maxY].",
                "schema": {
                    "type": "array",
                    "items": {"type": "number"},
                    "minItems": 4,
                    "maxItems": 4,
                },
            },
            "bbox_b": {
                "title": "Second bounding box",
                "description": "Second bbox as [minX, minY, maxX, maxY].",
                "schema": {
                    "type": "array",
                    "items": {"type": "number"},
                    "minItems": 4,
                    "maxItems": 4,
                },
            },
        },
        "outputs_schema": {
            "bbox": {
                "title": "Intersection bbox",
                "description": "Intersection as [minX, minY, maxX, maxY] or null if no overlap.",
                "schema": {"oneOf": [{"type": "array", "items": {"type": "number"}}, {"type": "null"}]},
            },
        },
    },
]


async def run() -> None:
    url = get_database_url()
    engine = create_async_engine(url, echo=False, pool_pre_ping=True)
    async_session = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False, autocommit=False, autoflush=False
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Tables created (if not exist)")

    async with async_session() as session:
        for spec in PROCESSES:
            result = await session.execute(select(Process).where(Process.id == spec["id"]))
            existing = result.scalar_one_or_none()
            if existing:
                logger.info("Process %s already exists, skipping", spec["id"])
                continue
            process = Process(
                id=spec["id"],
                title=spec["title"],
                description=spec["description"],
                version=spec["version"],
                job_control_options=spec["job_control_options"],
                output_transmission=spec["output_transmission"],
                inputs_schema=spec["inputs_schema"],
                outputs_schema=spec["outputs_schema"],
            )
            session.add(process)
            logger.info("Inserted process: %s", spec["id"])
        await session.commit()

    await engine.dispose()
    logger.info("Seed completed.")


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()

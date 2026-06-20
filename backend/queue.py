"""Async job queue + in-memory job store for KartCompare scrape jobs."""
from __future__ import annotations

import asyncio
import logging
import uuid
from typing import Any

from .config import settings
from .models import CartTotals, CompareResult, ItemRow, JobStatus, PlatformCoverage, PlatformResult

logger = logging.getLogger(__name__)

# --------------------------------------------------------------------------- #
# In-memory job store
# --------------------------------------------------------------------------- #

class Job:
    __slots__ = ("id", "status", "progress", "message", "result", "error", "share_url", "lat", "lon")

    def __init__(self, share_url: str, lat: float, lon: float):
        self.id:        str = str(uuid.uuid4())
        self.status:    JobStatus = JobStatus.PENDING
        self.progress:  int = 0
        self.message:   str = "Queued"
        self.result:    CompareResult | None = None
        self.error:     str | None = None
        self.share_url: str = share_url
        self.lat:       float = lat
        self.lon:       float = lon

    def to_dict(self) -> dict:
        return {
            "job_id":   self.id,
            "status":   self.status,
            "progress": self.progress,
            "message":  self.message,
            "result":   self.result.model_dump() if self.result else None,
            "error":    self.error,
        }


_jobs: dict[str, Job] = {}


def get_job(job_id: str) -> Job | None:
    return _jobs.get(job_id)


def create_job(share_url: str, lat: float, lon: float) -> Job:
    job = Job(share_url=share_url, lat=lat, lon=lon)
    _jobs[job.id] = job
    return job


# --------------------------------------------------------------------------- #
# Queue & workers
# --------------------------------------------------------------------------- #

_queue: asyncio.Queue[Job] = asyncio.Queue(maxsize=settings.queue_max_size)


async def enqueue(job: Job) -> None:
    """Put a job on the work queue. Raises asyncio.QueueFull if the queue is at capacity."""
    _queue.put_nowait(job)


async def _process(job: Job) -> None:
    """Run the full scrape pipeline for a single job."""
    from .scrapers import parse_blinkit_cart
    from .scrapers.coordinator import build_comparison, search_all

    try:
        # Stage 1 — parse cart
        job.status = JobStatus.PARSING
        job.progress = 5
        job.message = "Parsing Blinkit share link…"
        logger.info("[job %s] parsing cart", job.id)

        cart_items = await parse_blinkit_cart(job.share_url, cdp_url=settings.cdp_url)
        if not cart_items:
            raise ValueError("No items found in the Blinkit cart. Is the share link valid?")

        job.progress = 20
        job.message = f"Found {len(cart_items)} items. Searching all platforms…"
        job.status = JobStatus.SEARCHING
        logger.info("[job %s] searching %d items", job.id, len(cart_items))

        # Stage 2 — parallel search for each item across all platforms
        step = (80 - 20) // max(len(cart_items), 1)
        results_by_item: list[dict[str, list]] = []

        for i, item in enumerate(cart_items, 1):
            platform_results = await search_all(
                query=item["name"],
                lat=job.lat,
                lon=job.lon,
                cdp_url=settings.cdp_url,
            )
            results_by_item.append(platform_results)
            job.progress = 20 + i * step
            job.message = f"Searched {i}/{len(cart_items)}: {item['name']}"

        # Stage 3 — build comparison table
        from .scrapers.coordinator import summarize_cart

        raw_rows = build_comparison(cart_items, results_by_item)
        summary = summarize_cart(raw_rows)

        items = [
            ItemRow(
                item_name=r["item_name"],
                quantity_desc=r["quantity_desc"],
                qty=r["qty"],
                prices={
                    k: PlatformResult(**v) if v else None
                    for k, v in r["prices"].items()
                },
                cheapest=r["cheapest"],
                savings=r["savings"],
            )
            for r in raw_rows
        ]

        totals = CartTotals(**summary["totals"])
        cheapest_platform = summary["cheapest_platform"]
        total_savings = summary["total_savings"]
        coverage = {
            k: PlatformCoverage(**v) for k, v in summary["coverage"].items()
        }

        job.result = CompareResult(
            items=items,
            totals=totals,
            coverage=coverage,
            cheapest_platform=cheapest_platform,
            total_savings=total_savings,
            savings_reliable=summary["savings_reliable"],
        )
        job.status = JobStatus.DONE
        job.progress = 100
        job.message = "Done"
        logger.info("[job %s] done — cheapest: %s (saves ₹%.2f)", job.id, cheapest_platform, total_savings)

        await _persist_completion(
            job_id=job.id,
            status="done",
            item_count=len(items),
            cheapest_platform=cheapest_platform,
            total_savings=total_savings,
            result_json=job.result.model_dump(),
            error=None,
        )

    except Exception as exc:
        logger.exception("[job %s] failed: %s", job.id, exc)
        job.status = JobStatus.FAILED
        job.error = str(exc)
        job.message = "Failed"

        await _persist_completion(
            job_id=job.id,
            status="failed",
            item_count=None,
            cheapest_platform=None,
            total_savings=None,
            result_json=None,
            error=str(exc),
        )


async def _persist_completion(
    *,
    job_id: str,
    status: str,
    item_count: int | None,
    cheapest_platform: str | None,
    total_savings: float | None,
    result_json: Any | None,
    error: str | None,
) -> None:
    """Persist final job outcome to the DB in its own session.

    DB persistence failures must never crash the worker, so they're logged and
    swallowed.
    """
    from .db import AsyncSessionLocal
    from .services import logging_service

    try:
        async with AsyncSessionLocal() as session:
            await logging_service.complete_compare_request(
                session,
                job_id=job_id,
                status=status,
                item_count=item_count,
                cheapest_platform=cheapest_platform,
                total_savings=total_savings,
                result_json=result_json,
                error=error,
            )
            await session.commit()
    except Exception:
        logger.exception("[job %s] failed to persist completion", job_id)


async def worker() -> None:
    """Background worker — consumes jobs from the queue indefinitely."""
    logger.info("Queue worker started")
    while True:
        job = await _queue.get()
        try:
            await _process(job)
        except Exception:
            logger.exception("Unhandled exception in worker for job %s", job.id)
        finally:
            _queue.task_done()

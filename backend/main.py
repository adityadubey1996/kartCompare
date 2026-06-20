"""KartCompare FastAPI application."""
from __future__ import annotations

import asyncio
import json
import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession

from .config import settings
from .db import get_session, init_db
from .middleware import GuestContextMiddleware
from .models import CompareRequest, JobResponse, JobStatus, JobStatusResponse
from .queue import create_job, enqueue, get_job, worker
from .routers import consent as consent_router
from .routers import legal as legal_router
from .services import logging_service

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    logger.info("Database initialised")
    tasks = [asyncio.create_task(worker()) for _ in range(settings.worker_count)]
    logger.info("Started %d queue workers", settings.worker_count)
    yield
    for t in tasks:
        t.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)
    logger.info("Workers shut down")


app = FastAPI(title="KartCompare API", version="1.0.0", lifespan=lifespan)

app.add_middleware(GuestContextMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(legal_router.router)
app.include_router(consent_router.router)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/compare", response_model=JobResponse, status_code=202)
async def submit_compare(
    req: CompareRequest,
    request: Request,
    session: AsyncSession = Depends(get_session),
):
    """Submit a Blinkit share link + location for price comparison.

    Requires a prior accepted consent for the guest (DPDP). Returns a job_id
    that the client polls or subscribes to via WebSocket.
    """
    guest_id = request.state.guest_id

    # Consent gate — must have a prior accepted consent before processing.
    latest_consent = await logging_service.get_latest_consent(session, guest_id)
    if latest_consent is None or not latest_consent.consent_given:
        raise HTTPException(
            status_code=403,
            detail={
                "code": "consent_required",
                "message": "Consent to the Terms and Privacy Policy is required before comparing.",
            },
        )

    job = create_job(share_url=req.share_url, lat=req.lat, lon=req.lon)
    try:
        await enqueue(job)
    except asyncio.QueueFull:
        raise HTTPException(status_code=503, detail="Server is busy — try again shortly")

    # Persist the guest + the pending compare request.
    await logging_service.upsert_guest(
        session,
        guest_id=guest_id,
        ip=request.state.client_ip,
        ip_anon=request.state.client_ip_anon,
        user_agent=request.state.user_agent,
    )
    await logging_service.create_compare_request(
        session,
        guest_id=guest_id,
        job_id=job.id,
        share_url=req.share_url,
        lat=req.lat,
        lon=req.lon,
        ip=request.state.client_ip,
        ip_anon=request.state.client_ip_anon,
        user_agent=request.state.user_agent,
        status="pending",
    )
    await session.commit()

    return JobResponse(job_id=job.id, status=JobStatus.PENDING, message="Job queued")


@app.get("/api/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobStatusResponse(**job.to_dict())


@app.websocket("/ws/jobs/{job_id}")
async def ws_job_status(websocket: WebSocket, job_id: str):
    """WebSocket stream — sends status updates until the job completes or fails."""
    await websocket.accept()
    job = get_job(job_id)
    if not job:
        await websocket.send_text(json.dumps({"error": "Job not found"}))
        await websocket.close()
        return

    try:
        while True:
            payload = job.to_dict()
            await websocket.send_text(json.dumps(payload))
            if job.status in (JobStatus.DONE, JobStatus.FAILED):
                break
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        pass
    finally:
        await websocket.close()


# --------------------------------------------------------------------------- #
# Static frontend (production build)
# --------------------------------------------------------------------------- #
# Serve the built Vite app from frontend/dist if it exists. Mounted last so it
# never shadows the /api and /ws routes above. In development you instead run
# the Vite dev server (npm run dev), which proxies /api and /ws back here.
from pathlib import Path  # noqa: E402

from fastapi.staticfiles import StaticFiles  # noqa: E402

_FRONTEND_DIST = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if _FRONTEND_DIST.is_dir():
    app.mount("/", StaticFiles(directory=str(_FRONTEND_DIST), html=True), name="frontend")
    logger.info("Serving frontend from %s", _FRONTEND_DIST)
else:
    logger.info("No frontend build found at %s — run `npm run build` in frontend/", _FRONTEND_DIST)

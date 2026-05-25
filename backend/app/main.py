from __future__ import annotations

from typing import Dict

from fastapi import FastAPI

from app.api.routes_analyze import router as analyze_router
from app.config import settings


app = FastAPI(title=settings.app_name)


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok", "environment": settings.environment}


app.include_router(analyze_router)

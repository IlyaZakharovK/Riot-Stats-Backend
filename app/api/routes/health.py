from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db_health import check_database
from app.core.db import get_db

router = APIRouter(tags=["health"])


@router.get("/healthz")
async def healthz(
    db: AsyncSession = Depends(get_db),
):
    db_ok = await check_database(db)

    if not db_ok:
        return {
            "status": "error",
            "database": "unavailable",
        }

    return {
        "status": "ok",
        "database": "available",
    }

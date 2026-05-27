from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.core.errors import (
    RiotApiKeyExpired,
    RiotNotFound,
    RiotRateLimited,
    RiotTemporaryError,
)
from app.schemas.admin import PlayerSyncRequest, PlayerSyncResponse
from app.services.player_sync import PlayerSyncService

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
)


@router.post(
    "/players/sync",
    response_model=PlayerSyncResponse,
    status_code=status.HTTP_200_OK,
)
async def sync_player(
        payload: PlayerSyncRequest,
        db: AsyncSession = Depends(get_db),
) -> PlayerSyncResponse:
    service = PlayerSyncService(db)

    try:
        result = await service.sync_player_by_riot_id(
            game_name=payload.game_name,
            tag_line=payload.tag_line,
        )
    except RiotApiKeyExpired as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc
    except RiotNotFound as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except RiotRateLimited as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(exc),
        ) from exc
    except RiotTemporaryError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    return PlayerSyncResponse(**result)

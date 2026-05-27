from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.repositories.matches import MatchRepository
from app.repositories.players import PlayerRepository
from app.schemas.players import (
    ChampionAggregateResponse,
    MatchShortResponse,
    PlayerProfileResponse,
    PlayerShortResponse,
    RankedEntryResponse,
)

router = APIRouter(
    prefix="/players",
    tags=["players"],
)


@router.get(
    "/by-riot-id",
    response_model=PlayerShortResponse,
)
async def get_player_by_riot_id(
        game_name: str = Query(..., examples=["G2 SkewMond"]),
        tag_line: str = Query(..., examples=["3327"]),
        db: AsyncSession = Depends(get_db),
) -> PlayerShortResponse:
    repo = PlayerRepository(db)

    player = await repo.get_by_riot_id(
        game_name=game_name,
        tag_line=tag_line,
    )

    if player is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Player not found. Run sync first.",
        )

    return PlayerShortResponse(
        puuid=player.puuid,
        game_name=player.game_name,
        tag_line=player.tag_line,
        platform=player.platform,
        region=player.region,
    )


@router.get(
    "/{puuid}/profile",
    response_model=PlayerProfileResponse,
)
async def get_player_profile(
        puuid: str,
        db: AsyncSession = Depends(get_db),
) -> PlayerProfileResponse:
    repo = PlayerRepository(db)

    player = await repo.get_profile_by_puuid(puuid)

    if player is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Player not found.",
        )

    return PlayerProfileResponse(
        puuid=player.puuid,
        game_name=player.game_name,
        tag_line=player.tag_line,
        platform=player.platform,
        region=player.region,
        profile_icon_id=player.profile_icon_id,
        summoner_level=player.summoner_level,
        ranked_entries=[
            RankedEntryResponse(
                queue_type=entry.queue_type,
                queue_id=entry.queue_id,
                tier=entry.tier,
                rank=entry.rank,
                league_points=entry.league_points,
                wins=entry.wins,
                losses=entry.losses,
            )
            for entry in player.ranked_entries
        ],
    )


@router.get(
    "/{puuid}/matches",
    response_model=list[MatchShortResponse],
)
async def get_player_matches(
        puuid: str,
        limit: int = Query(20, ge=1, le=100),
        db: AsyncSession = Depends(get_db),
) -> list[MatchShortResponse]:
    player_repo = PlayerRepository(db)
    match_repo = MatchRepository(db)

    player = await player_repo.get_by_puuid(puuid)

    if player is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Player not found.",
        )

    rows = await match_repo.get_recent_matches(
        puuid=puuid,
        limit=limit,
    )

    return [
        MatchShortResponse(**row)
        for row in rows
    ]


@router.get(
    "/{puuid}/champions",
    response_model=list[ChampionAggregateResponse],
)
async def get_player_champion_aggregates(
        puuid: str,
        db: AsyncSession = Depends(get_db),
) -> list[ChampionAggregateResponse]:
    player_repo = PlayerRepository(db)
    match_repo = MatchRepository(db)

    player = await player_repo.get_by_puuid(puuid)

    if player is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Player not found.",
        )

    rows = await match_repo.get_champion_aggregates(puuid)

    return [
        ChampionAggregateResponse(**row)
        for row in rows
    ]

from sqlalchemy import Float, case, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.match import Match
from app.models.player_match_stats import PlayerMatchStats


class MatchRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_existing_match_ids(
            self,
            match_ids: list[str],
    ) -> set[str]:
        result = await self.db.execute(
            select(Match.match_id).where(
                Match.match_id.in_(match_ids)
            )
        )

        return set(result.scalars().all())

    async def upsert_match(
            self,
            values: dict,
    ) -> Match:
        stmt = (
            insert(Match)
            .values(**values)
            .on_conflict_do_update(
                index_elements=[Match.match_id],
                set_=values,
            )
            .returning(Match)
        )

        result = await self.db.execute(stmt)

        return result.scalar_one()

    async def upsert_player_match_stats(
            self,
            values: dict,
    ) -> PlayerMatchStats:
        stmt = (
            insert(PlayerMatchStats)
            .values(**values)
            .on_conflict_do_update(
                index_elements=[
                    PlayerMatchStats.match_id,
                    PlayerMatchStats.puuid,
                ],
                set_=values,
            )
            .returning(PlayerMatchStats)
        )

        result = await self.db.execute(stmt)

        return result.scalar_one()

    async def get_recent_matches(
            self,
            puuid: str,
            limit: int = 20,
    ) -> list[dict]:
        result = await self.db.execute(
            select(
                Match.match_id,
                Match.queue_id,
                Match.game_start,
                Match.game_duration_seconds,
                PlayerMatchStats.champion_name,
                PlayerMatchStats.team_position,
                PlayerMatchStats.kills,
                PlayerMatchStats.deaths,
                PlayerMatchStats.assists,
                PlayerMatchStats.win,
                PlayerMatchStats.cs,
                PlayerMatchStats.vision_score,
            )
            .join(
                PlayerMatchStats,
                PlayerMatchStats.match_id == Match.match_id,
            )
            .where(PlayerMatchStats.puuid == puuid)
            .order_by(Match.game_start.desc())
            .limit(limit)
        )

        return list(result.mappings().all())

    async def get_champion_aggregates(
            self,
            puuid: str,
    ) -> list[dict]:
        wins_expr = func.sum(
            case(
                (PlayerMatchStats.win.is_(True), 1),
                else_=0,
            )
        )

        games_expr = func.count()

        result = await self.db.execute(
            select(
                PlayerMatchStats.champion_name.label("champion_name"),
                games_expr.label("games"),
                wins_expr.label("wins"),
                (games_expr - wins_expr).label("losses"),
                (wins_expr.cast(Float) / games_expr * 100).label("winrate"),
                func.avg(PlayerMatchStats.kills).label("avg_kills"),
                func.avg(PlayerMatchStats.deaths).label("avg_deaths"),
                func.avg(PlayerMatchStats.assists).label("avg_assists"),
                func.avg(PlayerMatchStats.cs).label("avg_cs"),
            )
            .where(PlayerMatchStats.puuid == puuid)
            .group_by(PlayerMatchStats.champion_name)
            .order_by(games_expr.desc())
        )

        return list(result.mappings().all())

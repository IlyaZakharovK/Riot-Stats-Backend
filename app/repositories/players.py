from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.player import Player


class PlayerRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_puuid(self, puuid: str) -> Player | None:
        result = await self.db.execute(
            select(Player).where(Player.puuid == puuid)
        )
        return result.scalar_one_or_none()

    async def get_by_riot_id(
            self,
            game_name: str,
            tag_line: str,
    ) -> Player | None:
        result = await self.db.execute(
            select(Player).where(
                Player.game_name == game_name,
                Player.tag_line == tag_line,
            )
        )
        return result.scalar_one_or_none()

    async def get_profile_by_puuid(
            self,
            puuid: str,
    ) -> Player | None:
        result = await self.db.execute(
            select(Player)
            .where(Player.puuid == puuid)
            .options(selectinload(Player.ranked_entries))
        )
        return result.scalar_one_or_none()

    async def upsert_player(self, values: dict) -> Player:
        stmt = (
            insert(Player)
            .values(**values)
            .on_conflict_do_update(
                index_elements=[Player.puuid],
                set_=values,
            )
            .returning(Player)
        )

        result = await self.db.execute(stmt)
        return result.scalar_one()

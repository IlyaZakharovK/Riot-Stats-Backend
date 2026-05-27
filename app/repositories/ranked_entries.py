from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ranked_entry import RankedEntry


class RankedEntryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_for_player(
            self,
            puuid: str,
    ) -> list[RankedEntry]:
        result = await self.db.execute(
            select(RankedEntry).where(
                RankedEntry.puuid == puuid
            )
        )

        return list(result.scalars().all())

    async def replace_for_player(
            self,
            puuid: str,
            entries: list[dict],
    ) -> None:
        await self.db.execute(
            delete(RankedEntry).where(
                RankedEntry.puuid == puuid
            )
        )

        ranked_entries = [
            RankedEntry(**entry)
            for entry in entries
        ]

        self.db.add_all(ranked_entries)

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.repositories.matches import MatchRepository
from app.repositories.players import PlayerRepository
from app.repositories.ranked_entries import RankedEntryRepository
from app.services.normalizers import (
    normalize_match,
    normalize_player,
    normalize_player_match_stats,
    normalize_ranked_entry,
)
from app.services.riot_provider import riot_client
from app.services.sync_locks import get_player_lock


class PlayerSyncService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.riot = riot_client
        self.players = PlayerRepository(db)
        self.ranked = RankedEntryRepository(db)
        self.matches = MatchRepository(db)

    async def sync_player_by_riot_id(
            self,
            game_name: str,
            tag_line: str,
    ) -> dict:
        account = await self.riot.get_account_by_riot_id(
            game_name=game_name,
            tag_line=tag_line,
        )

        puuid = account["puuid"]

        lock = get_player_lock(puuid)

        async with lock:
            return await self._sync_player_by_account(account)

    async def _sync_player_by_account(self, account: dict) -> dict:
        puuid = account["puuid"]

        summoner = await self.riot.get_summoner_by_puuid(puuid)

        player = await self.players.upsert_player(
            normalize_player(
                account=account,
                summoner=summoner,
                platform=settings.riot_platform,
                region=settings.riot_region,
            )
        )

        ranked_entries = await self.riot.get_ranked_entries_by_puuid(puuid)

        await self.ranked.replace_for_player(
            puuid=puuid,
            entries=[
                normalize_ranked_entry(puuid, entry)
                for entry in ranked_entries
            ],
        )

        match_ids = await self.riot.get_match_ids_by_puuid(
            puuid=puuid,
            count=settings.default_match_depth,
            queue_id=420,
        )

        existing_match_ids = await self.matches.get_existing_match_ids(match_ids)

        new_match_ids = [
            match_id
            for match_id in match_ids
            if match_id not in existing_match_ids
        ]

        for match_id in new_match_ids:
            match = await self.riot.get_match_by_id(match_id)

            await self.matches.upsert_match(
                normalize_match(match)
            )

            await self.matches.upsert_player_match_stats(
                normalize_player_match_stats(
                    match=match,
                    puuid=puuid,
                )
            )

        await self.db.commit()

        return {
            "puuid": player.puuid,
            "game_name": player.game_name,
            "tag_line": player.tag_line,
            "ranked_entries": len(ranked_entries),
            "matches_requested": len(match_ids),
            "matches_loaded": len(new_match_ids),
            "matches_skipped": len(existing_match_ids),
        }

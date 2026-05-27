import asyncio
import random
from typing import Any

import httpx

from app.core.config import settings
from app.core.errors import RiotApiKeyExpired, RiotNotFound, RiotRateLimited, RiotTemporaryError


class RiotClient:
    def __init__(self):
        self.headers = {
            "X-Riot-Token": settings.riot_api_key,
        }
        self.timeout = httpx.Timeout(15.0)
        self.client = httpx.AsyncClient(timeout=self.timeout)

    async def close(self) -> None:
        await self.client.aclose()

    @staticmethod
    def _retry_delay(attempt: int) -> float:
        base_delay = 0.5
        max_delay = 10.0

        delay = min(max_delay, base_delay * (2 ** attempt))
        jitter = random.uniform(0, delay * 0.3)

        return delay + jitter

    async def _request(
            self,
            method: str,
            url: str,
            retries: int = 3,
    ) -> Any:
        for attempt in range(retries + 1):
            try:
                response = await self.client.request(
                    method,
                    url,
                    headers=self.headers,
                )
            except httpx.TimeoutException as exc:
                if attempt == retries:
                    raise RiotTemporaryError("Riot API timeout") from exc

                await asyncio.sleep(self._retry_delay(attempt))
                continue

            except httpx.TransportError as exc:
                if attempt == retries:
                    raise RiotTemporaryError("Riot API transport error") from exc

                await asyncio.sleep(self._retry_delay(attempt))
                continue

            if response.status_code == 200:
                return response.json()

            if response.status_code == 403:
                raise RiotApiKeyExpired("Riot API key expired or invalid")

            if response.status_code == 404:
                raise RiotNotFound("Riot resource not found")

            if response.status_code == 429:
                if attempt == retries:
                    raise RiotRateLimited("Riot API rate limit exceeded")

                retry_after = int(response.headers.get("Retry-After", "1"))
                await asyncio.sleep(
                    retry_after + random.uniform(0, 0.5)
                )
                continue

            if 500 <= response.status_code < 600:
                if attempt == retries:
                    raise RiotTemporaryError(
                        f"Riot temporary error: {response.status_code}"
                    )

                await asyncio.sleep(self._retry_delay(attempt))
                continue

            raise RiotTemporaryError(
                f"Unexpected Riot response: {response.status_code}"
            )

        raise RiotTemporaryError("Riot API request failed")

    async def get_account_by_riot_id(self, game_name: str, tag_line: str) -> dict:
        url = (
            f"https://{settings.riot_region}.api.riotgames.com"
            f"/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}"
        )
        return await self._request("GET", url)

    async def get_summoner_by_puuid(self, puuid: str) -> dict:
        url = (
            f"https://{settings.riot_platform}.api.riotgames.com"
            f"/lol/summoner/v4/summoners/by-puuid/{puuid}"
        )
        return await self._request("GET", url)

    async def get_ranked_entries_by_puuid(self, puuid: str) -> list[dict]:
        url = (
            f"https://{settings.riot_platform}.api.riotgames.com"
            f"/lol/league/v4/entries/by-puuid/{puuid}"
        )
        return await self._request("GET", url)

    async def get_match_ids_by_puuid(
        self,
        puuid: str,
        count: int,
        queue_id: int = 420,
    ) -> list[str]:
        url = (
            f"https://{settings.riot_region}.api.riotgames.com"
            f"/lol/match/v5/matches/by-puuid/{puuid}/ids"
            f"?start=0&count={count}&queue={queue_id}"
        )
        return await self._request("GET", url)

    async def get_match_by_id(self, match_id: str) -> dict:
        url = (
            f"https://{settings.riot_region}.api.riotgames.com"
            f"/lol/match/v5/matches/{match_id}"
        )
        return await self._request("GET", url)
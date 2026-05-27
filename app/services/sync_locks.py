import asyncio
from collections import defaultdict


_player_locks: dict[str, asyncio.Lock] = defaultdict(asyncio.Lock)


def get_player_lock(puuid: str) -> asyncio.Lock:
    return _player_locks[puuid]
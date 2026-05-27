from datetime import datetime

from pydantic import BaseModel


class PlayerShortResponse(BaseModel):
    puuid: str
    game_name: str
    tag_line: str
    platform: str
    region: str


class RankedEntryResponse(BaseModel):
    queue_type: str
    queue_id: int | None
    tier: str | None
    rank: str | None
    league_points: int
    wins: int
    losses: int


class PlayerProfileResponse(BaseModel):
    puuid: str
    game_name: str
    tag_line: str
    platform: str
    region: str
    profile_icon_id: int | None
    summoner_level: int | None
    ranked_entries: list[RankedEntryResponse]


class MatchShortResponse(BaseModel):
    match_id: str
    queue_id: int
    game_start: datetime | None
    game_duration_seconds: int | None
    champion_name: str
    team_position: str | None
    kills: int
    deaths: int
    assists: int
    win: bool
    cs: int | None
    vision_score: int | None


class ChampionAggregateResponse(BaseModel):
    champion_name: str
    games: int
    wins: int
    losses: int
    winrate: float
    avg_kills: float
    avg_deaths: float
    avg_assists: float
    avg_cs: float | None
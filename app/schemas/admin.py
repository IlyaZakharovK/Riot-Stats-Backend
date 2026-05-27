from pydantic import BaseModel, Field


class PlayerSyncRequest(BaseModel):
    game_name: str = Field(..., examples=["G2 SkewMond"])
    tag_line: str = Field(..., examples=["3327"])


class PlayerSyncResponse(BaseModel):
    puuid: str
    game_name: str
    tag_line: str
    ranked_entries: int
    matches_requested: int
    matches_loaded: int
    matches_skipped: int

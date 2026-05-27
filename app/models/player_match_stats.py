from sqlalchemy import ForeignKey, String, UniqueConstraint, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Database


class PlayerMatchStats(Database):
    __tablename__ = "player_match_stats"

    __table_args__ = (
        UniqueConstraint("match_id", "puuid", name="uq_player_match_stats_match_puuid"),
        Index("ix_player_match_stats_puuid", "puuid"),
        Index("ix_player_match_stats_champion", "champion_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    match_id: Mapped[str] = mapped_column(ForeignKey("matches.match_id", ondelete="CASCADE"))
    puuid: Mapped[str] = mapped_column(ForeignKey("players.puuid", ondelete="CASCADE"))

    champion_id: Mapped[int | None]
    champion_name: Mapped[str] = mapped_column(String(64))

    team_id: Mapped[int | None]
    team_position: Mapped[str | None] = mapped_column(String(32))

    kills: Mapped[int] = mapped_column(default=0)
    deaths: Mapped[int] = mapped_column(default=0)
    assists: Mapped[int] = mapped_column(default=0)

    win: Mapped[bool] = mapped_column(nullable=False)

    gold_earned: Mapped[int | None]
    total_damage_dealt_to_champions: Mapped[int | None]
    total_damage_taken: Mapped[int | None]
    vision_score: Mapped[int | None]

    cs: Mapped[int | None]

    raw_participant_json: Mapped[dict] = mapped_column(JSONB, nullable=False)

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import String, Text, DateTime, func, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Database

if TYPE_CHECKING:
    from app.models.ranked_entry import RankedEntry


class Player(Database):
    __tablename__ = 'players'

    __table_args__ = (
        Index(
            "ix_players_riot_id",
            "game_name",
            "tag_line", ),
    )

    puuid: Mapped[str] = mapped_column(String(128), primary_key=True)

    game_name: Mapped[str] = mapped_column(Text, nullable=False)
    tag_line: Mapped[str] = mapped_column(Text, nullable=False)

    platform: Mapped[str] = mapped_column(String(16), nullable=False)
    region: Mapped[str] = mapped_column(String(16), nullable=False)

    summoner_id: Mapped[str | None] = mapped_column(Text)
    profile_icon_id: Mapped[int | None]
    summoner_level: Mapped[int | None]

    raw_account_json: Mapped[dict | None] = mapped_column(JSONB)
    raw_summoner_json: Mapped[dict | None] = mapped_column(JSONB)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(),
                                                 onupdate=func.now())
    ranked_entries: Mapped[list["RankedEntry"]] = relationship(
        back_populates="player",
        cascade="all, delete-orphan",
    )

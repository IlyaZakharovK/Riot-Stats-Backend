from datetime import datetime

from sqlalchemy import String, DateTime, func, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Database


class Match(Database):
    __tablename__ = "matches"

    __table_args__ = (
        Index("ix_matches_queue_start", "queue_id", "game_start"),
    )

    match_id: Mapped[str] = mapped_column(String(32), primary_key=True)

    platform: Mapped[str] = mapped_column(String(16), nullable=False)  # EUW1
    queue_id: Mapped[int] = mapped_column(nullable=False)

    game_creation: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    game_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    game_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    game_duration_seconds: Mapped[int | None]

    game_version: Mapped[str | None] = mapped_column(String(64))
    patch: Mapped[str | None] = mapped_column(String(16))  # 16.8

    raw_json: Mapped[dict] = mapped_column(JSONB, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
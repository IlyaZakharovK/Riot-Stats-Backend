from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, DateTime, func, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Database

if TYPE_CHECKING:
    from app.models.player import Player


class RankedEntry(Database):
    __tablename__ = 'ranked_entries'

    __table_args__ = (
        UniqueConstraint("puuid", "queue_type", name="uq_ranked_entries_puuid_queue"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    puuid: Mapped[str] = mapped_column(ForeignKey("players.puuid", ondelete="CASCADE"))

    queue_type: Mapped[str] = mapped_column(String(32))
    queue_id: Mapped[int | None]

    tier: Mapped[str | None] = mapped_column(String(32))
    rank: Mapped[str | None] = mapped_column(String(8))
    league_points: Mapped[int] = mapped_column(default=0)

    wins: Mapped[int] = mapped_column(default=0)
    losses: Mapped[int] = mapped_column(default=0)

    raw_json: Mapped[dict] = mapped_column(JSONB)

    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(),
                                                 onupdate=func.now())
    player: Mapped["Player"] = relationship(
        back_populates="ranked_entries",
    )

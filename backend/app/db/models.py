import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


JSONType = JSON().with_variant(JSONB(), "postgresql")


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username: Mapped[Optional[str]] = mapped_column(String(64), unique=True, nullable=True, index=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), unique=True, nullable=True, index=True)
    password_hash: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    cf_handle: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    cf_rating: Mapped[int] = mapped_column(Integer, nullable=False, default=1200)
    platform_elo: Mapped[int] = mapped_column(Integer, nullable=False, default=1200)
    tag_vector: Mapped[Dict[str, Any]] = mapped_column(JSONType, nullable=False, default=dict)
    verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    participations: Mapped[List["MatchParticipant"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class Match(Base):
    __tablename__ = "matches"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    room_code: Mapped[str] = mapped_column(String(12), unique=True, nullable=False, index=True)
    mode: Mapped[str] = mapped_column(String(16), nullable=False, default="ICPC")  # ICPC | LOCKOUT | SOLO
    format: Mapped[str] = mapped_column(String(8), nullable=False, default="1v1")  # 1v1 | 2v2 | solo
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="WAITING")  # WAITING | ACTIVE | FINISHED | TERMINATED
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=90)
    created_by_user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    winner_team: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    participants: Mapped[List["MatchParticipant"]] = relationship(
        back_populates="match", cascade="all, delete-orphan"
    )
    problems: Mapped[List["MatchProblem"]] = relationship(
        back_populates="match", cascade="all, delete-orphan"
    )
    submissions: Mapped[List["MatchSubmission"]] = relationship(
        back_populates="match", cascade="all, delete-orphan"
    )


class MatchParticipant(Base):
    __tablename__ = "match_participants"
    __table_args__ = (UniqueConstraint("match_id", "user_id", name="uq_match_user"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    match_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    team_index: Mapped[int] = mapped_column(Integer, nullable=False)  # 0 or 1
    is_ready: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    penalty_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    elo_delta: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    match: Mapped["Match"] = relationship(back_populates="participants")
    user: Mapped["User"] = relationship(back_populates="participations")


class MatchProblem(Base):
    __tablename__ = "match_problems"
    __table_args__ = (UniqueConstraint("match_id", "team_index", "slot", name="uq_match_team_slot"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    match_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    team_index: Mapped[int] = mapped_column(Integer, nullable=False)  # 0 or 1
    slot: Mapped[str] = mapped_column(String(2), nullable=False)  # A, B, C, D, E
    contest_id: Mapped[int] = mapped_column(Integer, nullable=False)
    problem_index: Mapped[str] = mapped_column(String(8), nullable=False)
    problem_name: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    problem_rating: Mapped[int] = mapped_column(Integer, nullable=False, default=1200)
    tags: Mapped[List[str]] = mapped_column(JSONType, nullable=False, default=list)
    points: Mapped[int] = mapped_column(Integer, nullable=False)
    predicted_prob: Mapped[float] = mapped_column(Float, nullable=False, default=0.5)
    ml_reason: Mapped[str] = mapped_column(Text, nullable=False, default="")

    solved_by_team: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    solved_by_handle: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    solved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    locked_by_team: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    wrong_attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    match: Mapped["Match"] = relationship(back_populates="problems")


class MatchSubmission(Base):
    __tablename__ = "match_submissions"
    __table_args__ = (UniqueConstraint("match_id", "cf_submission_id", name="uq_match_cf_sub"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    match_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    cf_submission_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    cf_handle: Mapped[str] = mapped_column(String(64), nullable=False)
    team_index: Mapped[int] = mapped_column(Integer, nullable=False)
    slot: Mapped[str] = mapped_column(String(2), nullable=False)
    verdict: Mapped[str] = mapped_column(String(48), nullable=False)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    elapsed_minutes: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)

    match: Mapped["Match"] = relationship(back_populates="submissions")

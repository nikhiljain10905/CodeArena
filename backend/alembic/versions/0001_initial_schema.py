"""Initial CodeArena PostgreSQL schema."""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("username", sa.String(length=64), nullable=True, unique=True),
        sa.Column("email", sa.String(length=255), nullable=True, unique=True),
        sa.Column("password_hash", sa.String(length=255), nullable=True),
        sa.Column("cf_handle", sa.String(length=64), nullable=False, unique=True),
        sa.Column("cf_rating", sa.Integer(), nullable=False, server_default="1200"),
        sa.Column("platform_elo", sa.Integer(), nullable=False, server_default="1200"),
        sa.Column("tag_vector", sa.JSON(), nullable=False),
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_cf_handle", "users", ["cf_handle"], unique=True)
    op.create_index("ix_users_username", "users", ["username"], unique=True)
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "matches",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("room_code", sa.String(length=12), nullable=False, unique=True),
        sa.Column("mode", sa.String(length=16), nullable=False),
        sa.Column("format", sa.String(length=8), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=False, server_default="90"),
        sa.Column("created_by_user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("winner_team", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_matches_room_code", "matches", ["room_code"], unique=True)

    op.create_table(
        "match_participants",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("match_id", sa.Uuid(as_uuid=True), sa.ForeignKey("matches.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("team_index", sa.Integer(), nullable=False),
        sa.Column("is_ready", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("score", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("penalty_minutes", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("elo_delta", sa.Integer(), nullable=False, server_default="0"),
        sa.UniqueConstraint("match_id", "user_id", name="uq_match_user"),
    )

    op.create_table(
        "match_problems",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("match_id", sa.Uuid(as_uuid=True), sa.ForeignKey("matches.id", ondelete="CASCADE"), nullable=False),
        sa.Column("team_index", sa.Integer(), nullable=False),
        sa.Column("slot", sa.String(length=2), nullable=False),
        sa.Column("contest_id", sa.Integer(), nullable=False),
        sa.Column("problem_index", sa.String(length=8), nullable=False),
        sa.Column("problem_name", sa.String(length=255), nullable=False),
        sa.Column("problem_rating", sa.Integer(), nullable=False),
        sa.Column("tags", sa.JSON(), nullable=False),
        sa.Column("points", sa.Integer(), nullable=False),
        sa.Column("predicted_prob", sa.Float(), nullable=False),
        sa.Column("ml_reason", sa.Text(), nullable=False),
        sa.Column("solved_by_team", sa.Integer(), nullable=True),
        sa.Column("solved_by_handle", sa.String(length=64), nullable=True),
        sa.Column("solved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("locked_by_team", sa.Integer(), nullable=True),
        sa.Column("wrong_attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.UniqueConstraint("match_id", "team_index", "slot", name="uq_match_team_slot"),
    )

    op.create_table(
        "match_submissions",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("match_id", sa.Uuid(as_uuid=True), sa.ForeignKey("matches.id", ondelete="CASCADE"), nullable=False),
        sa.Column("cf_submission_id", sa.Integer(), nullable=False),
        sa.Column("cf_handle", sa.String(length=64), nullable=False),
        sa.Column("team_index", sa.Integer(), nullable=False),
        sa.Column("slot", sa.String(length=2), nullable=False),
        sa.Column("verdict", sa.String(length=48), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("elapsed_minutes", sa.Float(), nullable=False, server_default="0"),
        sa.UniqueConstraint("match_id", "cf_submission_id", name="uq_match_cf_sub"),
    )


def downgrade() -> None:
    op.drop_table("match_submissions")
    op.drop_table("match_problems")
    op.drop_table("match_participants")
    op.drop_table("matches")
    op.drop_table("users")

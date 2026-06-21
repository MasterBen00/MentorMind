"""sessions jobs activity

Revision ID: 20260621_0005
Revises: 20260621_0004
Create Date: 2026-06-21
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260621_0005"
down_revision: str | None = "20260621_0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "access_token_sessions",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("jti", sa.String(length=80), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_access_token_sessions_user_id", "access_token_sessions", ["user_id"])
    op.create_index("ix_access_token_sessions_jti", "access_token_sessions", ["jti"], unique=True)

    op.create_table(
        "study_activities",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("activity_date", sa.Date(), nullable=False),
        sa.UniqueConstraint("user_id", "activity_date", name="uq_study_activity_user_date"),
    )
    op.create_index("ix_study_activities_user_id", "study_activities", ["user_id"])
    op.create_index("ix_study_activities_activity_date", "study_activities", ["activity_date"])

    op.create_table(
        "background_jobs",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("job_type", sa.String(length=80), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("input_json", sa.Text(), nullable=False),
        sa.Column("result_json", sa.Text(), nullable=True),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_background_jobs_user_id", "background_jobs", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_background_jobs_user_id", table_name="background_jobs")
    op.drop_table("background_jobs")
    op.drop_index("ix_study_activities_activity_date", table_name="study_activities")
    op.drop_index("ix_study_activities_user_id", table_name="study_activities")
    op.drop_table("study_activities")
    op.drop_index("ix_access_token_sessions_jti", table_name="access_token_sessions")
    op.drop_index("ix_access_token_sessions_user_id", table_name="access_token_sessions")
    op.drop_table("access_token_sessions")


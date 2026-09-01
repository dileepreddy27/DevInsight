"""initial schema"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None

def upgrade():
    op.create_table("repositories", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("name", sa.String(160), nullable=False), sa.Column("source_type", sa.String(20), nullable=False), sa.Column("status", sa.String(20), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_table("source_files", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("repository_id", sa.Integer(), sa.ForeignKey("repositories.id", ondelete="CASCADE"), nullable=False), sa.Column("path", sa.String(600), nullable=False), sa.Column("language", sa.String(40), nullable=False), sa.Column("sha256", sa.String(64), nullable=False), sa.Column("line_count", sa.Integer(), nullable=False), sa.Column("content", sa.Text(), nullable=False))
    op.create_index("ix_source_files_repository_id", "source_files", ["repository_id"])
    op.create_table("findings", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("repository_id", sa.Integer(), sa.ForeignKey("repositories.id", ondelete="CASCADE"), nullable=False), sa.Column("category", sa.String(50), nullable=False), sa.Column("severity", sa.String(20), nullable=False), sa.Column("title", sa.String(240), nullable=False), sa.Column("explanation", sa.Text(), nullable=False), sa.Column("confidence", sa.String(20), nullable=False), sa.Column("evidence", sa.JSON(), nullable=False))
    op.create_index("ix_findings_repository_id", "findings", ["repository_id"])

def downgrade():
    op.drop_table("findings")
    op.drop_table("source_files")
    op.drop_table("repositories")

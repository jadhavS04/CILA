"""Initial CILA schema."""
from alembic import op
import sqlalchemy as sa
revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("runs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("question", sa.Text(), nullable=False),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_table("observations",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("run_id", sa.String(36), sa.ForeignKey("runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("provider", sa.String(100), nullable=False),
        sa.Column("model", sa.String(200), nullable=False),
        sa.Column("text", sa.Text()), sa.Column("error_type", sa.String(100)),
        sa.Column("policy", sa.String(30), nullable=False),
        sa.Column("training_eligible", sa.Boolean(), nullable=False),
        sa.Column("policy_reference", sa.Text()), sa.Column("policy_reviewed_at", sa.String(40)),
        sa.Column("latency_ms", sa.Integer(), nullable=False))
    op.create_index("ix_observations_run_id", "observations", ["run_id"])
    op.create_table("knowledge_records",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("run_id", sa.String(36), sa.ForeignKey("runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column("curated_answer", sa.Text()), sa.Column("source_observation_ids", sa.Text(), nullable=False),
        sa.Column("reviewer", sa.String(100)), sa.Column("review_note", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_knowledge_records_run_id", "knowledge_records", ["run_id"])

def downgrade():
    op.drop_index("ix_knowledge_records_run_id", table_name="knowledge_records")
    op.drop_table("knowledge_records")
    op.drop_index("ix_observations_run_id", table_name="observations")
    op.drop_table("observations")
    op.drop_table("runs")

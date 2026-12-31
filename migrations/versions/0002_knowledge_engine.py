"""CILA v0.2 knowledge intelligence tables."""
import sqlalchemy as sa
from alembic import op

revision = "0002_knowledge_engine"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "knowledge_clusters",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("run_id", sa.String(36), sa.ForeignKey("runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("canonical_text", sa.Text(), nullable=False),
        sa.Column("normalized_text", sa.Text(), nullable=False),
        sa.Column("claim_count", sa.Integer(), nullable=False),
        sa.Column("source_count", sa.Integer(), nullable=False),
        sa.Column("cohesion", sa.Float(), nullable=False),
        sa.Column("similarity_backend", sa.String(40), nullable=False),
        sa.Column("similarity_threshold", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_knowledge_clusters_run_id", "knowledge_clusters", ["run_id"])

    op.create_table(
        "knowledge_claims",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("run_id", sa.String(36), sa.ForeignKey("runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column(
            "cluster_id",
            sa.String(36),
            sa.ForeignKey("knowledge_clusters.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "observation_id",
            sa.String(36),
            sa.ForeignKey("observations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("provider", sa.String(100), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("normalized_text", sa.Text(), nullable=False),
        sa.Column("polarity", sa.Integer(), nullable=False),
        sa.Column("numeric_values", sa.Text(), nullable=False),
        sa.Column("opposition_signals", sa.Text(), nullable=False),
    )
    op.create_index("ix_knowledge_claims_run_id", "knowledge_claims", ["run_id"])
    op.create_index("ix_knowledge_claims_cluster_id", "knowledge_claims", ["cluster_id"])
    op.create_index("ix_knowledge_claims_observation_id", "knowledge_claims", ["observation_id"])

    op.create_table(
        "contradiction_findings",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("run_id", sa.String(36), sa.ForeignKey("runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column(
            "left_claim_id",
            sa.String(36),
            sa.ForeignKey("knowledge_claims.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "right_claim_id",
            sa.String(36),
            sa.ForeignKey("knowledge_claims.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("finding_type", sa.String(40), nullable=False),
        sa.Column("similarity", sa.Float(), nullable=False),
        sa.Column("detail", sa.Text(), nullable=False),
        sa.Column("review_status", sa.String(30), nullable=False),
        sa.Column("reviewer", sa.String(100)),
        sa.Column("review_note", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_contradiction_findings_run_id", "contradiction_findings", ["run_id"])
    op.create_index(
        "ix_contradiction_findings_left_claim_id", "contradiction_findings", ["left_claim_id"]
    )
    op.create_index(
        "ix_contradiction_findings_right_claim_id", "contradiction_findings", ["right_claim_id"]
    )

    op.create_table(
        "evidence_sources",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("run_id", sa.String(36), sa.ForeignKey("runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column(
            "observation_id",
            sa.String(36),
            sa.ForeignKey("observations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("verification_status", sa.String(30), nullable=False),
        sa.Column("http_status", sa.Integer()),
        sa.Column("content_type", sa.String(200)),
        sa.Column("detail", sa.Text()),
        sa.Column("checked_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("observation_id", "url", name="uq_evidence_observation_url"),
    )
    op.create_index("ix_evidence_sources_run_id", "evidence_sources", ["run_id"])
    op.create_index("ix_evidence_sources_observation_id", "evidence_sources", ["observation_id"])


def downgrade():
    op.drop_index("ix_evidence_sources_observation_id", table_name="evidence_sources")
    op.drop_index("ix_evidence_sources_run_id", table_name="evidence_sources")
    op.drop_table("evidence_sources")
    op.drop_index("ix_contradiction_findings_right_claim_id", table_name="contradiction_findings")
    op.drop_index("ix_contradiction_findings_left_claim_id", table_name="contradiction_findings")
    op.drop_index("ix_contradiction_findings_run_id", table_name="contradiction_findings")
    op.drop_table("contradiction_findings")
    op.drop_index("ix_knowledge_claims_observation_id", table_name="knowledge_claims")
    op.drop_index("ix_knowledge_claims_cluster_id", table_name="knowledge_claims")
    op.drop_index("ix_knowledge_claims_run_id", table_name="knowledge_claims")
    op.drop_table("knowledge_claims")
    op.drop_index("ix_knowledge_clusters_run_id", table_name="knowledge_clusters")
    op.drop_table("knowledge_clusters")

"""Database models (SQLAlchemy) for Grant Intelligence Agent.

Matches the schema defined in data/schema.md:
- grants table with pgvector embedding
- organisations table for user profiles
- queries table for audit logging
- evaluations table for evaluation results
"""

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    Date,
    ARRAY,
    Index,
    func,
    UniqueConstraint,
    BigInteger,
    ForeignKey,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB, NUMERIC
from sqlalchemy.orm import declarative_base, relationship
import uuid
from pgvector.sqlalchemy import Vector

Base = declarative_base()


class Grant(Base):
    """Core grant records. One row per grant opportunity."""

    __tablename__ = "grants"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_id = Column(Text, nullable=False, unique=True)
    source_name = Column(Text, nullable=False)
    title = Column(Text, nullable=False)
    description = Column(Text, nullable=False)
    focus_areas = Column(ARRAY(Text), nullable=False)
    geography = Column(ARRAY(Text), nullable=False)
    org_types = Column(ARRAY(Text), nullable=False)
    min_budget_zar = Column(BigInteger)
    max_budget_zar = Column(BigInteger)
    min_grant_zar = Column(BigInteger, nullable=False)
    max_grant_zar = Column(BigInteger, nullable=False)
    deadline = Column(Date)
    application_url = Column(Text, nullable=False)
    contact_email = Column(Text)
    contact_phone = Column(Text)
    eligibility_criteria = Column(Text, nullable=False)
    required_documents = Column(ARRAY(Text), default=list)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now())
    embedding = Column(Vector(1536))

    # Table-level indexes (defined in schema.md)
    __table_args__ = (
        # Vector similarity search (HNSW for speed)
        Index("grants_embedding_idx", embedding, postgresql_using="hnsw", postgresql_ops={"embedding": "vector_cosine_ops"}),
        # Filtering indexes
        Index("grants_focus_areas_idx", focus_areas, postgresql_using="gin"),
        Index("grants_geography_idx", geography, postgresql_using="gin"),
        Index("grants_org_types_idx", org_types, postgresql_using="gin"),
        Index("grants_deadline_idx", deadline, postgresql_where=deadline.isnot(None)),
        Index("grants_budget_idx", min_budget_zar, max_budget_zar),
        Index("grants_active_idx", is_active, postgresql_where=is_active.is_(True)),
        # Composite for common filter + vector
        Index(
            "grants_active_embedding_idx",
            embedding,
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_cosine_ops"},
            postgresql_where=is_active.is_(True),
        ),
    )


class Organisation(Base):
    """User organisation profiles for personalised matching."""

    __tablename__ = "organisations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(Text, nullable=False)
    org_type = Column(Text, nullable=False)  # NPO, NPC, CBO, university, research-institute, faith-based, social-enterprise
    registration_number = Column(Text)
    province = Column(Text, nullable=False)
    city = Column(Text)
    focus_areas = Column(ARRAY(Text), nullable=False)
    annual_budget_zar = Column(BigInteger, nullable=False)
    staff_count = Column(Integer, default=0)
    years_operating = Column(Integer, default=0)
    mission_statement = Column(Text)
    past_grants = Column(ARRAY(Text), default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("organisations_province_idx", province),
        Index("organisations_org_type_idx", org_type),
    )


class Query(Base):
    """Audit log of every user query for evaluation and compliance."""

    __tablename__ = "queries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(Text, nullable=False)
    query_text = Column(Text, nullable=False)
    parsed_intent = Column(JSONB, nullable=False)
    tools_called = Column(ARRAY(Text), nullable=False)
    grants_returned = Column(ARRAY(UUID(as_uuid=True)), nullable=False)
    response_latency_ms = Column(Integer, nullable=False)
    estimated_cost_usd = Column(NUMERIC(10, 6), nullable=False)
    user_rating = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("queries_session_idx", session_id),
        Index("queries_created_idx", created_at.desc()),
    )


class Evaluation(Base):
    """Golden dataset evaluation results per query."""

    __tablename__ = "evaluations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    query_id = Column(UUID(as_uuid=True), ForeignKey("queries.id"), nullable=False)
    checkpoint = Column(Text, nullable=False)  # retrieval, tool_correctness, hallucination, e2e_quality, performance, constraints
    score = Column(NUMERIC(4, 3), nullable=False)  # 0.000-1.000 or 1-5 for rubric
    details = Column(JSONB, nullable=False)
    evaluator = Column(Text, nullable=False)  # auto, llm_judge, human
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("evaluations_query_id_idx", query_id),
        Index("evaluations_checkpoint_idx", checkpoint),
    )
"""LangGraph state definitions for Grant Intelligence Agent.

Defines the complete state passed between nodes.
Matches specifications in agent/state.md.
"""

from typing import TypedDict, List, Optional, Literal, Annotated
from pydantic import BaseModel, Field
from langgraph.graph import add_messages
from datetime import datetime
import uuid


# ============================================================
# Input / Output Models
# ============================================================

class OrganisationProfile(BaseModel):
    """User-provided organisation context for personalised matching."""
    name: str
    org_type: str  # NPO, NPC, CBO, university, research-institute, faith-based
    registration_number: Optional[str] = None
    province: str
    city: Optional[str] = None
    focus_areas: List[str] = Field(default_factory=list)
    annual_budget_zar: int  # ZAR cents
    staff_count: int = 0
    years_operating: int = 0
    mission_statement: Optional[str] = None
    past_grants: List[str] = Field(default_factory=list)


class GrantResult(BaseModel):
    """Single grant match with reasoning."""
    grant_id: uuid.UUID
    source_id: str
    source_name: str
    title: str
    similarity_score: float  # 0-1 from vector search
    match_reasons: List[str]  # Why this grant matches
    eligibility_score: float  # 0-1 from eligibility check
    eligibility_reasoning: str  # Explanation
    min_grant_zar: int
    max_grant_zar: int
    deadline: Optional[datetime] = None
    days_until_deadline: Optional[int] = None
    application_url: str
    required_documents: List[str]


class ProposalOutline(BaseModel):
    """Generated proposal structure tailored to grant + org."""
    grant_id: uuid.UUID
    executive_summary: str
    problem_statement: str
    proposed_solution: str
    objectives: List[str]
    activities: List[str]
    timeline: List[dict]  # [{"phase": "...", "duration": "...", "milestones": [...]}]
    budget_outline: List[dict]  # [{"category": "...", "amount_zar": ..., "justification": "..."}]
    monitoring_evaluation: str
    sustainability_plan: str
    key_personnel: List[str]
    risk_mitigation: List[str]


class AgentResponse(BaseModel):
    """Final structured response to user."""
    query_id: uuid.UUID
    grants: List[GrantResult]
    proposal_outline: Optional[ProposalOutline] = None
    reasoning_summary: str  # Human-readable explanation of matching
    confidence_score: float  # 0-1 overall confidence
    next_steps: List[str]
    warnings: List[str] = Field(default_factory=list)
    citations: List[dict]  # [{"grant_id": ..., "field": "...", "text": "..."}]


# ============================================================
# LangGraph State
# ============================================================

class GrantAgentState(TypedDict):
    """Complete state for the grant intelligence agent graph."""

    # --- Input ---
    query: str                           # Raw user query
    session_id: str                      # Anonymous session ID
    organisation: Optional[OrganisationProfile] = None

    # --- Parsed Intent ---
    intent: Optional[dict] = None        # Structured intent from planner
    search_filters: Optional[dict] = None  # Extracted filters for search

    # --- Retrieval ---
    candidate_grants: List[dict] = []    # Raw grants from vector search
    filtered_grants: List[dict] = []     # After metadata filtering

    # --- Tool Results ---
    tool_results: dict = {}              # Results from each tool call
    grants_with_details: List[dict] = [] # Full grant records after fetch

    # --- Matching & Scoring ---
    scored_grants: List[GrantResult] = []  # With eligibility + match scores
    top_grants: List[GrantResult] = []     # Top N for outline generation

    # --- Generation ---
    proposal_outline: Optional[ProposalOutline] = None

    # --- Evaluation (internal) ---
    evaluation_scores: dict = {}         # Per-checkpoint scores

    # --- Output ---
    response: Optional[AgentResponse] = None

    # --- Metadata ---
    query_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    started_at: datetime = Field(default_factory=datetime.utcnow)
    tools_called: List[str] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)
    latency_ms: int = 0
    estimated_cost_usd: float = 0.0


# ============================================================
# Intent Parsing Output
# ============================================================

class ParsedIntent(BaseModel):
    """Structured intent from the planner LLM."""
    query_type: Literal[
        "broad_search",           # "What grants for ECD?"
        "profile_matched",        # "I run an ECD nonprofit in Soweto..."
        "deadline_driven",        # "Grants closing in 30 days"
        "comparison",             # "Compare DGMT vs NAC for arts"
        "detail_and_outline",     # "Detail on DGMT ECD + proposal outline"
        "edge_case"               # "Grants for for-profit" / "grants in Antarctica"
    ]
    focus_areas: List[str] = Field(default_factory=list)
    geography: List[str] = Field(default_factory=list)
    org_types: List[str] = Field(default_factory=list)
    budget_min_zar: Optional[int] = None
    budget_max_zar: Optional[int] = None
    deadline_within_days: Optional[int] = None
    needs_outline: bool = False
    needs_comparison: bool = False
    confidence: float = 0.0
    reasoning: str = ""


# ============================================================
# Tool Call Tracking
# ============================================================

class ToolCall(BaseModel):
    """Record of a single tool invocation."""
    tool_name: str
    arguments: dict
    result: Optional[dict] = None
    error: Optional[str] = None
    latency_ms: int = 0
    tokens_in: int = 0
    tokens_out: int = 0
    estimated_cost_usd: float = 0.0


# ============================================================
# State Initialization
# ============================================================

def create_initial_state(
    query: str,
    session_id: str,
    organisation: Optional[OrganisationProfile] = None
) -> GrantAgentState:
    """Create initial state for a new query."""
    return GrantAgentState(
        query=query,
        session_id=session_id,
        organisation=organisation,
        query_id=uuid.uuid4(),
        started_at=datetime.utcnow(),
    )
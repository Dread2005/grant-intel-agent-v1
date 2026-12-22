"""Tool input/output models for Grant Intelligence Agent.

Four core tools exposed to the LangGraph planner agent.
Each tool is a Python async function with Pydantic input/output validation.
Matches specifications in agent/tools.md.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import date
import uuid


# ============================================================
# Tool 1: search_grants
# ============================================================

class SearchGrantsInput(BaseModel):
    """Input for vector similarity search over grants table with optional metadata filters."""
    query_embedding: List[float] = Field(..., min_length=1536, max_length=1536)
    focus_areas: Optional[List[str]] = None
    geography: Optional[List[str]] = None
    org_types: Optional[List[str]] = None
    budget_min_zar: Optional[int] = None
    budget_max_zar: Optional[int] = None
    deadline_within_days: Optional[int] = None
    limit: int = Field(default=10, ge=1, le=50)
    similarity_threshold: float = Field(default=0.3, ge=0.0, le=1.0)


class GrantSearchResult(BaseModel):
    """Single grant result from vector search."""
    id: uuid.UUID
    source_id: str
    source_name: str
    title: str
    description: str
    focus_areas: List[str]
    geography: List[str]
    org_types: List[str]
    min_grant_zar: int
    max_grant_zar: int
    deadline: Optional[date] = None
    similarity_score: float


class SearchGrantsOutput(BaseModel):
    """Output from search_grants tool."""
    grants: List[GrantSearchResult]
    total_candidates: int
    search_latency_ms: int


# ============================================================
# Tool 2: fetch_grant_details
# ============================================================

class FetchGrantDetailsInput(BaseModel):
    """Input for retrieving full grant records."""
    grant_ids: List[uuid.UUID] = Field(..., min_length=1, max_length=20)


class GrantDetail(BaseModel):
    """Complete grant record with all fields."""
    id: uuid.UUID
    source_id: str
    source_name: str
    title: str
    description: str
    focus_areas: List[str]
    geography: List[str]
    org_types: List[str]
    min_budget_zar: int
    max_budget_zar: int
    min_grant_zar: int
    max_grant_zar: int
    deadline: Optional[date] = None
    application_url: str
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    eligibility_criteria: str
    required_documents: List[str]
    is_active: bool


class FetchGrantDetailsOutput(BaseModel):
    """Output from fetch_grant_details tool."""
    grants: List[GrantDetail]
    fetch_latency_ms: int


# ============================================================
# Tool 3: match_organisation_profile
# ============================================================

class OrganisationProfile(BaseModel):
    """Organisation context for personalised matching."""
    name: str
    org_type: str
    registration_number: Optional[str] = None
    province: str
    city: Optional[str] = None
    focus_areas: List[str] = Field(default_factory=list)
    annual_budget_zar: int
    staff_count: int = 0
    years_operating: int = 0
    mission_statement: Optional[str] = None
    past_grants: List[str] = Field(default_factory=list)


class GrantMatch(BaseModel):
    """Single grant-organisation match with scoring and reasoning."""
    grant_id: uuid.UUID
    eligibility_score: float = Field(..., ge=0.0, le=1.0)
    eligibility_reasoning: str
    match_reasons: List[str]  # Positive match signals
    concern_flags: List[str]  # Potential issues
    budget_fit: Literal["excellent", "good", "marginal", "poor"]
    geographic_fit: Literal["exact", "province", "country", "regional", "none"]
    focus_alignment: float = Field(..., ge=0.0, le=1.0)


class MatchOrganisationInput(BaseModel):
    """Input for matching organisation profile against grants."""
    grants: List[GrantDetail]
    organisation: OrganisationProfile
    model: Literal["gpt-4o-mini", "gpt-4o"] = "gpt-4o-mini"


class MatchOrganisationOutput(BaseModel):
    """Output from match_organisation_profile tool."""
    matches: List[GrantMatch]
    total_latency_ms: int
    estimated_cost_usd: float


# ============================================================
# Tool 4: generate_proposal_outline
# ============================================================

class ProposalOutline(BaseModel):
    """Generated proposal structure tailored to grant + organisation."""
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


class GenerateProposalOutlineInput(BaseModel):
    """Input for generating proposal outline."""
    grant: GrantDetail
    organisation: OrganisationProfile
    match: GrantMatch
    model: Literal["gpt-4o-mini", "gpt-4o"] = "gpt-4o-mini"


class GenerateProposalOutlineOutput(BaseModel):
    """Output from generate_proposal_outline tool."""
    outline: ProposalOutline
    latency_ms: int
    estimated_cost_usd: float
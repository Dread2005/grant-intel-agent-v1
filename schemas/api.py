"""FastAPI request/response models for Grant Intelligence Agent.

All models include validation, examples, and OpenAPI documentation.
Matches specifications in api/schemas.md.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Literal
from datetime import date
import uuid


# ============================================================
# Request Models
# ============================================================

class OrganisationProfile(BaseModel):
    """Organisation context for personalised matching."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Siyakhula ECD Centre",
                "org_type": "NPO",
                "registration_number": "123-456 NPO",
                "province": "Gauteng",
                "city": "Soweto",
                "focus_areas": ["ECD", "early-learning", "nutrition"],
                "annual_budget_zar": 200000000,
                "staff_count": 8,
                "years_operating": 4,
                "mission_statement": "Quality early learning for every child in Soweto",
                "past_grants": []
            }
        }
    )

    name: str = Field(..., min_length=1, max_length=200, description="Organisation name")
    org_type: str = Field(..., description="Legal type: NPO, NPC, CBO, university, research-institute, faith-based, social-enterprise")
    registration_number: Optional[str] = Field(None, max_length=50, description="NPO/NPC registration number")
    province: str = Field(..., min_length=1, max_length=100, description="South African province")
    city: Optional[str] = Field(None, max_length=100, description="City or town")
    focus_areas: List[str] = Field(default_factory=list, description="Programmatic focus areas")
    annual_budget_zar: int = Field(..., ge=0, description="Annual budget in ZAR cents")
    staff_count: int = Field(default=0, ge=0, description="Full-time equivalent staff")
    years_operating: int = Field(default=0, ge=0, description="Years in operation")
    mission_statement: Optional[str] = Field(None, max_length=1000, description="Mission statement")
    past_grants: List[str] = Field(default_factory=list, description="Previously received grant source_ids")


class QueryOptions(BaseModel):
    """Optional query processing parameters."""
    model_config = ConfigDict(protected_namespaces=())

    needs_outline: bool = Field(default=False, description="Generate proposal outline for top grant")
    max_grants: int = Field(default=5, ge=1, le=20, description="Maximum grants to return")
    include_reasoning: bool = Field(default=True, description="Include match reasoning in response")
    deadline_within_days: Optional[int] = Field(None, ge=1, le=365, description="Filter grants closing within N days")
    min_similarity: float = Field(default=0.3, ge=0.0, le=1.0, description="Minimum vector similarity threshold")
    model_preference: str = Field(default="auto", description="Model routing: auto, mini, 4o")


class QueryRequest(BaseModel):
    """Main query endpoint request."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "query": "I run an ECD nonprofit in Soweto with R2M budget. What grants fit us and can you give a proposal outline?",
                "organisation": {
                    "name": "Siyakhula ECD Centre",
                    "org_type": "NPO",
                    "province": "Gauteng",
                    "city": "Soweto",
                    "focus_areas": ["ECD", "early-learning"],
                    "annual_budget_zar": 200000000,
                    "staff_count": 8,
                    "years_operating": 4
                },
                "session_id": "sess_abc123",
                "options": {
                    "needs_outline": True,
                    "max_grants": 5,
                    "include_reasoning": True
                }
            }
        }
    )

    query: str = Field(..., min_length=3, max_length=2000, description="Natural language query about grants")
    organisation: Optional[OrganisationProfile] = Field(None, description="Organisation context for personalised matching")
    session_id: Optional[str] = Field(None, max_length=100, description="Anonymous session identifier for conversation continuity")
    options: Optional[QueryOptions] = Field(None, description="Query processing options")


# ============================================================
# Response Models
# ============================================================

class GrantMatch(BaseModel):
    """Single grant match with scoring and reasoning."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "grant_id": "550e8400-e29b-41d4-a716-446655440000",
                "source_id": "dgmt-ecd-innovation-2025",
                "source_name": "DGMT",
                "title": "DGMT Early Childhood Development Innovation Fund",
                "similarity_score": 0.87,
                "match_reasons": [
                    "Strong focus alignment: ECD and early-learning match grant's ECD/innovation/nutrition",
                    "Organisation type NPO is eligible",
                    "Annual budget R2M within grant range R500K-R5M"
                ],
                "eligibility_score": 0.82,
                "eligibility_reasoning": "Org is registered NPO operating 4 years in Soweto. Budget R2M fits range. Focus alignment strong. Geographic partial match - grant prioritises Eastern Cape/Limpopo/KZN.",
                "budget_fit": "good",
                "geographic_fit": "province",
                "focus_alignment": 0.85,
                "min_grant_zar": 100000000,
                "max_grant_zar": 300000000,
                "deadline": "2026-03-31",
                "days_until_deadline": 107,
                "application_url": "https://dgmt.co.za/ecd-innovation-fund",
                "required_documents": [
                    "NPO certificate",
                    "Audited financial statements (2 years)",
                    "Annual report",
                    "Programme theory of change",
                    "Letters of support (2)"
                ]
            }
        }
    )

    grant_id: uuid.UUID = Field(..., description="Internal grant UUID")
    source_id: str = Field(..., description="Provider's grant identifier")
    source_name: str = Field(..., description="Grant provider name")
    title: str = Field(..., description="Grant programme title")
    similarity_score: float = Field(..., ge=0.0, le=1.0, description="Vector similarity score (0-1)")
    match_reasons: List[str] = Field(default_factory=list, description="Why this grant matches the query/org")
    eligibility_score: float = Field(..., ge=0.0, le=1.0, description="Eligibility fit score (0-1)")
    eligibility_reasoning: str = Field(..., description="Detailed eligibility explanation")
    budget_fit: str = Field(..., description="Budget fit: excellent, good, marginal, poor")
    geographic_fit: str = Field(..., description="Geographic fit: exact, province, country, regional, none")
    focus_alignment: float = Field(..., ge=0.0, le=1.0, description="Focus area Jaccard similarity")
    min_grant_zar: int = Field(..., description="Minimum award amount (ZAR cents)")
    max_grant_zar: int = Field(..., description="Maximum award amount (ZAR cents)")
    deadline: Optional[date] = Field(None, description="Application deadline")
    days_until_deadline: Optional[int] = Field(None, description="Days until deadline (negative if passed)")
    application_url: str = Field(..., description="Application portal URL")
    required_documents: List[str] = Field(default_factory=list, description="Required application documents")


class ProposalSection(BaseModel):
    """Individual section of proposal outline."""
    title: str
    content: str
    word_count: int


class ProposalOutline(BaseModel):
    """Generated proposal outline tailored to grant + organisation."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "grant_id": "550e8400-e29b-41d4-a716-446655440000",
                "executive_summary": "Siyakhula ECD Centre requests R2.5M from DGMT ECD Innovation Fund to launch an innovative mobile early learning programme...",
                "problem_statement": "Soweto faces critical ECD access gaps...",
                "proposed_solution": "Mobile ECD units bringing play-based learning directly to underserved communities...",
                "objectives": [
                    "Enrol 150 children aged 3-5 in mobile ECD programme within 12 months",
                    "Train 50 caregivers in responsive caregiving practices",
                    "Achieve 80% attendance rate across all sites"
                ],
                "activities": [
                    "Months 1-2: Procure and equip 2 mobile ECD units",
                    "Months 2-3: Recruit and train 4 ECD practitioners",
                    "Months 3-12: Operate weekly sessions at 8 Soweto sites"
                ],
                "timeline": [
                    {"phase": "Setup", "duration": "Months 1-2", "milestones": ["Units equipped", "Staff hired", "Partnerships signed"]},
                    {"phase": "Implementation", "duration": "Months 3-10", "milestones": ["150 children enrolled", "Monthly monitoring", "Caregiver workshops"]},
                    {"phase": "Evaluation", "duration": "Months 11-12", "milestones": ["Endline assessment", "Final report", "Sustainability plan"]}
                ],
                "budget_outline": [
                    {"category": "Personnel", "amount_zar": 96000000, "justification": "4 practitioners @ R20K/mo × 12 months"},
                    {"category": "Vehicle Operations", "amount_zar": 30000000, "justification": "Fuel, maintenance, insurance for 2 mobile units"},
                    {"category": "Learning Materials", "amount_zar": 15000000, "justification": "Play-based curriculum kits for 150 children"},
                    {"category": "Caregiver Training", "amount_zar": 20000000, "justification": "4 workshops × 25 caregivers × R2K materials"},
                    {"category": "Monitoring & Evaluation", "amount_zar": 15000000, "justification": "Baseline/midline/endline surveys"},
                    {"category": "Overhead (10%)", "amount_zar": 17600000, "justification": "Rent, utilities, admin support"}
                ],
                "monitoring_evaluation": "Monthly attendance tracking, quarterly caregiver surveys, baseline/midline/endline child development assessments using IDELA tool...",
                "sustainability_plan": "Transition to community-owned model; train local ECD forum; pursue DSD subsidy registration; diversify funding...",
                "key_personnel": [
                    "Director: 15 years ECD experience, PGDip ECD Leadership",
                    "Programme Manager: 8 years community development, mobile ECD pilot experience"
                ],
                "risk_mitigation": [
                    {"risk": "Staff turnover", "likelihood": "Medium", "impact": "High", "mitigation": "Cross-training, competitive salaries, documented SOPs"},
                    {"risk": "Vehicle breakdown", "likelihood": "Low", "impact": "High", "mitigation": "Maintenance schedule, backup vehicle partnership, session contingency plans"}
                ]
            }
        }
    )

    grant_id: uuid.UUID = Field(..., description="Grant this outline is for")
    executive_summary: str = Field(..., max_length=500, description="150-word compelling summary")
    problem_statement: str = Field(..., max_length=1000, description="Data-driven problem statement")
    proposed_solution: str = Field(..., max_length=1500, description="Solution aligned to grant focus")
    objectives: List[str] = Field(..., min_length=3, max_length=5, description="3-5 SMART objectives")
    activities: List[str] = Field(..., min_length=5, max_length=8, description="Concrete activities with implied timeline")
    timeline: List[dict] = Field(..., description="Gantt-style phases with milestones")
    budget_outline: List[dict] = Field(..., description="Budget categories with ZAR amounts and justifications")
    monitoring_evaluation: str = Field(..., max_length=1000, description="M&E framework description")
    sustainability_plan: str = Field(..., max_length=1000, description="Post-grant sustainability strategy")
    key_personnel: List[str] = Field(default_factory=list, description="Key staff names/roles")
    risk_mitigation: List[dict] = Field(default_factory=list, description="Risk register with mitigations")


class Citation(BaseModel):
    """Source citation for a factual claim."""
    grant_id: uuid.UUID
    field: str = Field(..., description="Grant field cited: eligibility_criteria, deadline, max_grant_zar, etc.")
    text: str = Field(..., description="Exact text from source")


class QueryMetadata(BaseModel):
    """Processing metadata for debugging and evaluation."""
    model_config = ConfigDict(protected_namespaces=())

    latency_ms: int = Field(..., description="Total processing time")
    estimated_cost_usd: float = Field(..., description="Estimated LLM cost")
    tools_called: List[str] = Field(default_factory=list, description="Tools invoked")
    model_used: str = Field(..., description="Primary model used")
    fallback_used: bool = Field(default=False, description="Whether any fallback was activated")
    trace_id: Optional[str] = Field(None, description="Distributed trace ID")


class QueryResponse(BaseModel):
    """Complete response to a grant query."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "query_id": "550e8400-e29b-41d4-a716-446655440000",
                "grants": [
                    {"grant_id": "...", "source_id": "dgmt-ecd-innovation-2025", "title": "DGMT ECD Innovation Fund", "...": "..."}
                ],
                "proposal_outline": {"grant_id": "...", "executive_summary": "...", "...": "..."},
                "reasoning_summary": "Based on your profile as an ECD nonprofit in Soweto with R2M budget, I found 4 strong matches. DGMT ECD Innovation Fund is the top match...",
                "confidence_score": 0.88,
                "next_steps": [
                    "Review DGMT eligibility criteria (deadline: 2026-03-31) — prepare audited financials",
                    "Contact DGMT at ecd@dgmt.co.za for application guidance",
                    "Prepare theory of change document highlighting innovation",
                    "Check NAC Arts support if you have arts component (deadline: 2026-02-28)"
                ],
                "warnings": [
                    "DGMT prioritises Eastern Cape/Limpopo/KZN — Gauteng applications less competitive",
                    "USAID grant requires UEI/SAM.gov registration — allow 4-6 weeks"
                ],
                "citations": [
                    {"grant_id": "...", "field": "eligibility_criteria", "text": "Registered NPO/NPC operating in South Africa for ≥2 years..."},
                    {"grant_id": "...", "field": "deadline", "text": "2026-03-31"}
                ],
                "metadata": {
                    "latency_ms": 3245,
                    "estimated_cost_usd": 0.0082,
                    "tools_called": ["search_grants", "fetch_grant_details", "match_organisation", "generate_outline"],
                    "model_used": "gpt-4o-mini"
                }
            }
        }
    )

    query_id: uuid.UUID = Field(..., description="Unique query identifier")
    grants: List[GrantMatch] = Field(..., description="Ranked grant matches")
    proposal_outline: Optional[ProposalOutline] = Field(None, description="Proposal outline for top grant (if requested)")
    reasoning_summary: str = Field(..., description="Human-readable explanation of matching logic")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Overall confidence in results")
    next_steps: List[str] = Field(default_factory=list, description="Concrete actionable next steps")
    warnings: List[str] = Field(default_factory=list, description="Caveats and concerns")
    citations: List[Citation] = Field(default_factory=list, description="Source citations for all factual claims")
    metadata: QueryMetadata = Field(..., description="Processing metadata")


# ============================================================
# Error Response
# ============================================================

class ErrorDetail(BaseModel):
    """Structured error detail."""
    code: str = Field(..., description="Machine-readable error code")
    message: str = Field(..., description="Human-readable message")
    field: Optional[str] = Field(None, description="Field that caused error (for validation)")


class ErrorResponse(BaseModel):
    """Standard error response."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Query must be at least 3 characters",
                    "field": "query"
                },
                "query_id": "550e8400-e29b-41d4-a716-446655440000",
                "timestamp": "2026-12-14T10:30:45.123Z"
            }
        }
    )

    error: ErrorDetail
    query_id: uuid.UUID
    timestamp: str = Field(..., description="ISO 8601 timestamp")


# ============================================================
# Health Check Response
# ============================================================

class HealthResponse(BaseModel):
    """Health check endpoint response."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "status": "healthy",
                "version": "1.0.0",
                "database": "connected",
                "llm_api": "available",
                "timestamp": "2026-12-14T10:30:45.123Z"
            }
        }
    )

    status: str = Field(..., description="healthy, degraded, unhealthy")
    version: str
    database: str = Field(..., description="connected, disconnected, error")
    llm_api: str = Field(..., description="available, unavailable, error")
    timestamp: str


# ============================================================
# Evaluation Models (Internal)
# ============================================================

class EvaluationRunRequest(BaseModel):
    """Trigger evaluation run."""
    checkpoints: Optional[List[str]] = Field(None, description="Specific checkpoints to run")
    runs_per_query: int = Field(default=3, ge=1, le=10)
    judge_model: str = Field(default="gpt-4o")


class EvaluationRunResponse(BaseModel):
    """Evaluation run result."""
    run_id: str
    status: str  # running, completed, failed
    checkpoints: dict
    overall_passed: bool
    report_url: Optional[str] = None


# ============================================================
# OpenAPI Tags
# ============================================================

tags_metadata = [
    {"name": "query", "description": "Grant discovery and matching"},
    {"name": "health", "description": "Service health checks"},
    {"name": "evaluation", "description": "Evaluation runs (internal)"},
]
"""Grant Intelligence Agent - Schema Package."""

from .database import Grant, Organisation, Query, Evaluation, Base
from .tools import (
    SearchGrantsInput,
    SearchGrantsOutput,
    GrantSearchResult,
    FetchGrantDetailsInput,
    FetchGrantDetailsOutput,
    GrantDetail,
    MatchOrganisationInput,
    MatchOrganisationOutput,
    GrantMatch,
    GenerateProposalOutlineInput,
    GenerateProposalOutlineOutput,
    ProposalOutline,
)
from .api import (
    OrganisationProfile,
    QueryRequest,
    QueryOptions,
    GrantMatch as APIGrantMatch,
    ProposalSection,
    ProposalOutline as APIProposalOutline,
    QueryResponse,
    Citation,
    QueryMetadata,
    ErrorDetail,
    ErrorResponse,
    HealthResponse,
)
from .state import (
    GrantAgentState,
    ParsedIntent,
    ToolCall,
    AgentResponse,
    GrantResult,
    create_initial_state,
)

__all__ = [
    # Database
    "Grant",
    "Organisation",
    "Query",
    "Evaluation",
    "Base",
    # Tools
    "SearchGrantsInput",
    "SearchGrantsOutput",
    "GrantSearchResult",
    "FetchGrantDetailsInput",
    "FetchGrantDetailsOutput",
    "GrantDetail",
    "MatchOrganisationInput",
    "MatchOrganisationOutput",
    "GrantMatch",
    "GenerateProposalOutlineInput",
    "GenerateProposalOutlineOutput",
    "ProposalOutline",
    # API
    "OrganisationProfile",
    "QueryRequest",
    "QueryOptions",
    "APIGrantMatch",
    "ProposalSection",
    "APIProposalOutline",
    "QueryResponse",
    "Citation",
    "QueryMetadata",
    "ErrorDetail",
    "ErrorResponse",
    "HealthResponse",
    # State
    "GrantAgentState",
    "ParsedIntent",
    "ToolCall",
    "AgentResponse",
    "GrantResult",
    "create_initial_state",
]
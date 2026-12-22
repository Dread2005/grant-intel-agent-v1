"""FastAPI application for Grant Intelligence Agent.

Endpoints:
- POST /query — Main grant discovery endpoint
- GET /health — Health check
- GET /metrics — Prometheus metrics
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_fastapi_instrumentator import Instrumentator
import uuid
import time

from schemas.api import (
    QueryRequest,
    QueryResponse,
    ErrorResponse,
    ErrorDetail,
    HealthResponse,
    tags_metadata,
)
from schemas.state import create_initial_state, GrantAgentState
from schemas.tools import OrganisationProfile


# ============================================================
# Lifespan & Startup
# ============================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: init DB pool, LLM client, etc.
    # await init_db()
    # app.state.llm_client = AsyncOpenAI()
    yield
    # Shutdown: close connections
    # await close_db()


app = FastAPI(
    title="Grant Intelligence Agent",
    description="AI-powered grant discovery and matching for South African nonprofits",
    version="1.0.0",
    openapi_tags=tags_metadata,
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Prometheus metrics
Instrumentator(
    should_group_status_codes=True,
    should_ignore_untemplated=True,
    should_respect_env_var=True,
    should_instrument_requests_inprogress=True,
).instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)


# ============================================================
# Dependencies
# ============================================================

async def get_session_id(request: Request) -> str:
    """Extract or generate session ID."""
    return request.headers.get("X-Session-ID", str(uuid.uuid4()))


# ============================================================
# Error Handlers
# ============================================================

@app.exception_handler(ValueError)
async def validation_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=400,
        content=ErrorResponse(
            error=ErrorDetail(code="VALIDATION_ERROR", message=str(exc)),
            query_id=uuid.uuid4(),
            timestamp=time.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        ).model_dump(),
    )


@app.exception_handler(Exception)
async def internal_error_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error=ErrorDetail(code="INTERNAL_ERROR", message="An unexpected error occurred"),
            query_id=uuid.uuid4(),
            timestamp=time.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        ).model_dump(),
    )


# ============================================================
# Health Check
# ============================================================

@app.get("/health", response_model=HealthResponse, tags=["health"])
async def health_check():
    """Service health check."""
    # TODO: Add actual DB/LLM connectivity checks
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        database="connected",
        llm_api="available",
        timestamp=time.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
    )


# ============================================================
# Main Query Endpoint
# ============================================================

@app.post("/query", response_model=QueryResponse, tags=["query"])
async def query_grants(
    request: QueryRequest,
    session_id: str = Depends(get_session_id),
):
    """
    Main grant discovery endpoint.

    Accepts a natural language query and optional organisation profile,
    returns ranked grant matches with reasoning and optional proposal outline.
    """
    start_time = time.perf_counter()

    # Create initial agent state
    state = create_initial_state(
        query=request.query,
        session_id=session_id,
        organisation=request.organisation,
    )

    # TODO: Run LangGraph agent
    # result = await run_agent(state, request.options)

    # For now, return a placeholder response
    latency_ms = int((time.perf_counter() - start_time) * 1000)

    return QueryResponse(
        query_id=state["query_id"],
        grants=[],  # Will be populated by agent
        proposal_outline=None,
        reasoning_summary="Agent not yet implemented — this is a placeholder response.",
        confidence_score=0.0,
        next_steps=["Implement LangGraph agent pipeline"],
        warnings=["Running in placeholder mode"],
        citations=[],
        metadata={
            "latency_ms": latency_ms,
            "estimated_cost_usd": 0.0,
            "tools_called": [],
            "model_used": "none",
            "fallback_used": False,
        },
    )


# ============================================================
# Evaluation Endpoints (Internal)
# ============================================================

@app.post("/eval/run", tags=["evaluation"])
async def run_evaluation():
    """Trigger evaluation run (internal)."""
    return {"status": "not_implemented", "message": "Evaluation harness not yet implemented"}


@app.get("/eval/results", tags=["evaluation"])
async def get_evaluation_results():
    """Get latest evaluation results (internal)."""
    return {"status": "not_implemented"}
---
title: API Endpoints — Grant Intelligence Agent
date: 2026-12-14
tags:
  - api
  - endpoints
  - fastapi
  - rest
status: draft
---

# API Endpoint Specifications

RESTful endpoints for the Grant Intelligence Agent. All endpoints return JSON. Authentication via API key header (when deployed).

---

## Base Configuration

```
Base URL: https://api.grant-intel.example.com/v1
Content-Type: application/json
Rate Limit: 30 requests/minute per IP
Timeout: 30 seconds
```

---

## Endpoints

### POST /query

**Primary endpoint** — Process a natural language grant query.

#### Request

```http
POST /v1/query
Content-Type: application/json
X-API-Key: <api_key>  # When deployed
X-Session-ID: sess_abc123  # Optional, for conversation continuity
```

```json
{
  "query": "I run an ECD nonprofit in Soweto with R2M budget. What grants fit us and can you give a proposal outline?",
  "organisation": {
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
  },
  "session_id": "sess_abc123",
  "options": {
    "needs_outline": true,
    "max_grants": 5,
    "include_reasoning": true,
    "deadline_within_days": null,
    "min_similarity": 0.3,
    "model_preference": "auto"
  }
}
```

#### Response (200 OK)

```json
{
  "query_id": "550e8400-e29b-41d4-a716-446655440000",
  "grants": [
    {
      "grant_id": "550e8400-e29b-41d4-a716-446655440001",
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
  ],
  "proposal_outline": {
    "grant_id": "550e8400-e29b-41d4-a716-446655440001",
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
  },
  "reasoning_summary": "Based on your profile as an ECD nonprofit in Soweto with R2M budget, I found 4 strong matches. DGMT ECD Innovation Fund is the top match with 87% similarity and 82% eligibility. Geographic fit is partial (Gauteng vs grant's Eastern Cape/Limpopo/KZN focus) but budget and focus alignment are excellent.",
  "confidence_score": 0.88,
  "next_steps": [
    "Review DGMT eligibility criteria (deadline: 2026-03-31) — prepare audited financials",
    "Contact DGMT at ecd@dgmt.co.za for application guidance",
    "Prepare theory of change document highlighting innovation beyond centre-based care",
    "Consider Community Chest capacity building grant for governance support (deadline: 2026-01-31)"
  ],
  "warnings": [
    "DGMT prioritises Eastern Cape/Limpopo/KZN — Gauteng applications less competitive",
    "USAID grant requires UEI/SAM.gov registration — allow 4-6 weeks"
  ],
  "citations": [
    {"grant_id": "550e8400-e29b-41d4-a716-446655440001", "field": "eligibility_criteria", "text": "Registered NPO/NPC operating in South Africa for ≥2 years. Annual budget R500K–R5M. Focus on ECD in underserved communities."},
    {"grant_id": "550e8400-e29b-41d4-a716-446655440001", "field": "deadline", "text": "2026-03-31"},
    {"grant_id": "550e8400-e29b-41d4-a716-446655440001", "field": "max_grant_zar", "text": "300000000"}
  ],
  "metadata": {
    "latency_ms": 3245,
    "estimated_cost_usd": 0.0082,
    "tools_called": ["search_grants", "fetch_grant_details", "match_organisation", "generate_outline"],
    "model_used": "gpt-4o-mini",
    "fallback_used": false,
    "trace_id": "01abc234def56789"
  }
}
```

#### Error Responses

**400 Bad Request** — Validation error
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Query must be at least 3 characters",
    "field": "query"
  },
  "query_id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2026-12-14T10:30:45.123Z"
}
```

**429 Too Many Requests** — Rate limited
```json
{
  "error": {
    "code": "RATE_LIMITED",
    "message": "Rate limit exceeded. Maximum 30 requests per minute.",
    "retry_after_seconds": 45
  },
  "query_id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2026-12-14T10:30:45.123Z"
}
```

**500 Internal Server Error** — Processing failure
```json
{
  "error": {
    "code": "PROCESSING_ERROR",
    "message": "Failed to process query. Please try again.",
    "details": "LLM API timeout after 3 retries"
  },
  "query_id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2026-12-14T10:30:45.123Z"
}
```

**503 Service Unavailable** — Dependencies down
```json
{
  "error": {
    "code": "SERVICE_UNAVAILABLE",
    "message": "Grant search temporarily unavailable",
    "details": "Database connection failed"
  },
  "query_id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2026-12-14T10:30:45.123Z"
}
```

---

### GET /health

**Health check** — Service status for load balancers.

#### Request
```http
GET /v1/health
```

#### Response (200 OK)
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "database": "connected",
  "llm_api": "available",
  "timestamp": "2026-12-14T10:30:45.123Z"
}
```

#### Response (503 Service Unavailable) — Degraded
```json
{
  "status": "degraded",
  "version": "1.0.0",
  "database": "connected",
  "llm_api": "unavailable",
  "timestamp": "2026-12-14T10:30:45.123Z"
}
```

---

### GET /metrics

**Prometheus metrics** — Scraping endpoint.

#### Request
```http
GET /v1/metrics
```

#### Response (200 OK)
```
# HELP grant_agent_queries_total Total queries processed
# TYPE grant_agent_queries_total counter
grant_agent_queries_total{status="success"} 1247
grant_agent_queries_total{status="error"} 23
...
```

---

### POST /eval/run (Internal)

**Trigger evaluation run** — For CI/CD and manual testing.

#### Request
```http
POST /v1/eval/run
Content-Type: application/json
X-Internal-Key: <internal_key>
```

```json
{
  "checkpoints": ["retrieval", "tool_correctness", "hallucination", "e2e_quality", "performance", "constraints"],
  "runs_per_query": 3,
  "judge_model": "gpt-4o"
}
```

#### Response (202 Accepted)
```json
{
  "run_id": "eval_20261214_103000",
  "status": "running",
  "started_at": "2026-12-14T10:30:00.000Z",
  "estimated_duration_seconds": 300
}
```

---

### GET /eval/runs/{run_id} (Internal)

**Get evaluation run status/results**.

#### Request
```http
GET /v1/eval/runs/eval_20261214_103000
X-Internal-Key: <internal_key>
```

#### Response (200 OK)
```json
{
  "run_id": "eval_20261214_103000",
  "status": "completed",
  "started_at": "2026-12-14T10:30:00.000Z",
  "completed_at": "2026-12-14T10:35:23.000Z",
  "checkpoints": {
    "retrieval": {"passed": true, "metrics": {"p_at_5": 0.82, "recall_at_10": 0.68, "mrr": 0.76}},
    "tool_correctness": {"passed": true, "metrics": {"overall": 0.96, "search_grants": 0.98, "fetch_grant_details": 1.0, "match_organisation": 0.92, "generate_outline": 0.94}},
    "hallucination": {"passed": true, "metrics": {"hallucination_rate": 0.02, "citation_coverage": 1.0}},
    "e2e_quality": {"passed": true, "metrics": {"overall_mean": 4.3, "relevance": 4.5, "accuracy": 4.7, "reasoning": 4.2, "actionability": 4.4, "completeness": 4.1, "tone": 4.5}},
    "performance": {"passed": true, "metrics": {"p95_latency_ms": 6200, "mean_cost_usd": 0.008}},
    "constraints": {"passed": true, "metrics": {"low_cost": true, "offline_capable": true, "no_pii": true, "rate_limited": true, "auditable": true}}
  },
  "overall_passed": true,
  "report_url": "https://storage.example.com/eval_reports/eval_20261214_103000.md"
}
```

---

## Rate Limiting

```python
# FastAPI middleware (using slowapi or custom)
RATE_LIMIT = "30/minute"  # Per IP
RATE_LIMIT_BURST = 10     # Allow burst

# Headers returned:
X-RateLimit-Limit: 30
X-RateLimit-Remaining: 27
X-RateLimit-Reset: 1702550400  # Unix timestamp
Retry-After: 45  # On 429
```

---

## CORS Configuration

```python
# For web demo
CORS_ORIGINS = [
    "https://grant-intel.example.com",
    "http://localhost:3000",  # Development
]
CORS_METHODS = ["GET", "POST", "OPTIONS"]
CORS_HEADERS = ["Content-Type", "X-API-Key", "X-Session-ID"]
```

---

## API Versioning

- **v1** — Current stable version
- **Breaking changes** → v2 with new base path `/v2/`
- **Deprecation**: 6 months notice via `Deprecation` header and docs

---

## SDK Usage Example (Python)

```python
import httpx
import os

client = httpx.Client(
    base_url="https://api.grant-intel.example.com/v1",
    headers={"X-API-Key": os.getenv("GRANT_INTEL_API_KEY")},
    timeout=30.0
)

response = client.post("/query", json={
    "query": "ECD grants for Soweto nonprofit R2M budget",
    "organisation": {
        "name": "Siyakhula ECD Centre",
        "org_type": "NPO",
        "province": "Gauteng",
        "city": "Soweto",
        "focus_areas": ["ECD"],
        "annual_budget_zar": 200000000
    },
    "options": {"needs_outline": True}
})

result = response.json()
print(result["reasoning_summary"])
for grant in result["grants"]:
    print(f"- {grant['source_name']}: {grant['title']} (R{grant['min_grant_zar']/100000:.0f}M-R{grant['max_grant_zar']/100000:.0f}M)")
```

---

## Related

- [[schemas]]
- [[agent/state]]
- [[observability/metrics]]
- [[observability/logging]]
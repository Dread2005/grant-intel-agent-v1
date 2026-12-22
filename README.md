---
title: Grant Intelligence Agent — Project README
date: 2026-12-14
tags:
  - project
  - readme
  - grant-intel-agent
status: active
---

# Grant Intelligence Agent

**AI-powered grant discovery and matching for South African nonprofits**.

---

## Problem

South African nonprofits waste weeks searching for grants across fragmented sources (DGMT, NAC, Grants.gov, Ford Foundation, corporate CSI, community chests). Most lack dedicated grant writers. The result: missed funding, duplicated effort, and programmes that never launch.

---

## Solution

An AI agent that answers natural-language questions like:

> *"I run an ECD nonprofit in Soweto with R2M budget — what grants fit us?"*

And returns:
1. **Ranked shortlist** of matching grants with citations
2. **Eligibility reasoning** per grant (score + explanation)
3. **Proposal outline** tailored to the grant + organisation
4. **Next steps** — deadlines, required docs, contact info

---

## Architecture Overview

```
User Query
    │
    ▼
┌─────────────────────────────────────┐
│  LangGraph Planner Agent            │
│  • Parses intent                    │
│  • Selects tools                    │
│  • Orchestrates execution           │
└─────────────────────────────────────┘
    │
    ├──────────────────┬──────────────────┬──────────────────┐
    ▼                  ▼                  ▼                  ▼
┌─────────┐      ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ Search  │      │ Fetch       │    │ Match       │    │ Generate    │
│ Grants  │      │ Details     │    │ Org Profile │    │ Outline     │
└─────────┘      └─────────────┘    └─────────────┘    └─────────────┘
    │                  │                  │                  │
    └──────────────────┴──────────────────┴──────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │ Evaluator       │
                    │ • Rubric score  │
                    │ • Citation check│
                    │ • Hallucination │
                    └─────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │ Final Response  │
                    │ • Grants + cites│
                    │ • Reasoning     │
                    │ • Outline       │
                    │ • Confidence    │
                    └─────────────────┘
```

---

## Data Sources (Seed)

| Source | Type | Grants | Focus |
|--------|------|--------|-------|
| DGMT | Foundation | 1 | ECD, innovation |
| NAC | Government | 1 | Arts, culture |
| Grants.gov (USAID) | Government | 1 | Youth, employment |
| Ford Foundation | Foundation | 1 | Civic space, democracy |
| Vodacom Foundation | Corporate CSI | 1 | Digital skills, youth |
| UNICEF | Multilateral | 1 | Education, EdTech |
| Community Chest | Foundation | 1 | Capacity building |
| NRF | Government | 1 | Community research |

**Total: 8 seed grants** covering major SA nonprofit archetypes.

---

## Tech Stack (Planned)

| Layer | Technology | Rationale |
|-------|------------|-----------|
| Database | PostgreSQL 16 + pgvector | Local, free, offline-capable, ACID |
| Embeddings | text-embedding-3-small | 1536-dim, cheap, good retrieval |
| LLM (default) | nvidia_nim/nvidia/nemotron-3-ultra-550b-a55b | 10× cheaper than 4o, tool calling |
| LLM (complex) | nvidia_nim/nvidia/nemotron-3-ultra-550b-a55b | Fallback for hard reasoning |
| Agent Framework | LangGraph | Native state, streaming, human-in-loop |
| API | FastAPI | Async, OpenAPI, Pydantic validation |
| Observability | Prometheus + Grafana | Industry standard, self-hosted |
| Evaluation | Custom harness + LLM judge | Rubric-based, reproducible |
| CI/CD | GitHub Actions | Free for public, matrix testing |
| Deployment | Railway/Render/fly.io | Simple, HTTPS, $5-10/mo |

---

## Nonprofit Design Constraints

| Constraint | Implementation |
|------------|----------------|
| **Low cost** | nvidia_nim/nvidia/nemotron-3-ultra-550b-a55b default; cost-aware routing; $0.05/query budget |
| **Offline-capable** | pgvector search works without LLM API |
| **No PII** | Structured logging filters emails, IDs, names |
| **Rate limited** | 30 req/min via FastAPI middleware + Redis |
| **Auditable** | Every query logged: intent, tools, response, latency, cost |

---

## Evaluation Checkpoints (6 Gates)

| # | Checkpoint | Target |
|---|------------|--------|
| 1 | Retrieval Quality | P@5 ≥ 0.75, Recall@10 ≥ 0.60, MRR ≥ 0.70 |
| 2 | Tool Correctness | ≥ 0.95 overall; no tool < 0.90 |
| 3 | Hallucination & Grounding | Rate ≤ 0.05; citations 100% |
| 4 | E2E Quality (Rubric) | Mean ≥ 4.0/5.0 |
| 5 | Performance | P95 ≤ 8s; Cost ≤ $0.05 |
| 6 | Nonprofit Constraints | All 5 binary gates pass |

**Golden Dataset:** 20 queries across 6 categories (broad search, profile-matched, deadline-driven, comparison, detail+outline, edge cases)

---

## Milestones (6 Weeks)

| Milestone | Target | Focus |
|-----------|--------|-------|
| **M1: Core Agent** | 2026-12-28 | DB, ingest, 4 tools, LangGraph planner, API |
| **M2: Eval + Obs** | 2027-01-11 | Golden dataset, harness, metrics, Grafana, CI gates |
| **M3: Polish** | 2027-01-25 | Deploy, docs, demo, final verification |

---

## Project Structure

```
grant-intel-agent/
├── Vision & Outcomes.md
├── Strategy & Milestones.md
├── Weekly Sprint.md
├── Daily Log.md
├── Retrospective.md
├── README.md
├── data/
│   ├── schema.md           # Database schema documentation
│   └── seed_grants.md      # Seed data documentation
├── agent/
│   ├── state.md            # State definitions
│   ├── tools.md            # Tool specifications
│   └── prompts.md          # Prompt templates
├── eval/
│   ├── rubrics.md          # Evaluation rubric (6 checkpoints)
│   ├── test_queries.md     # Golden dataset (20 queries)
│   └── harness.md          # Evaluation harness design
├── observability/
│   ├── metrics.md          # Prometheus metrics
│   ├── grafana_dashboard.md # Dashboard panels
│   └── logging.md          # Structured logging config
├── api/
│   ├── schemas.md          # Pydantic request/response models
│   └── endpoints.md        # API endpoint specs
└── docs/
    ├── decisions.md        # Architectural decision log
    └── demo_script.md      # Assessment walkthrough
```

---

## Quick Start (When Implemented)

```bash
# 1. Start stack
docker-compose up -d

# 2. Ingest seed data
python -m data.ingest

# 3. Run API
uvicorn api.main:app --reload

# 4. Query
curl -X POST localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "ECD grants for Soweto nonprofit R2M budget"}'

# 5. Run evaluation
python -m eval.run_eval

# 6. View dashboard
open http://localhost:3000  # Grafana (admin/admin)
```

---

## Assessment Demo Scenarios

| Persona | Query | Expected Grants |
|---------|-------|-----------------|
| ECD practitioner | "ECD grants for Soweto, R2M budget" | DGMT, Vodacom |
| Arts org | "Arts funding closing in 60 days" | NAC |
| Youth org | "Digital skills grants for youth" | Vodacom, USAID |
| Civic org | "Democracy/human rights funding Southern Africa" | Ford |
| Grassroots | "Small capacity building grant Western Cape" | Community Chest |
| Research partner | "Community-engaged research grant" | NRF |

---

## Links

- [[Vision & Outcomes]]
- [[Strategy & Milestones]]
- [[Weekly Sprint]]
- [[Daily Log]]
- [[Retrospective]]
- [[data/schema]]
- [[data/seed_grants]]
- [[agent/state]]
- [[agent/tools]]
- [[eval/rubrics]]
- [[eval/test_queries]]
- [[observability/metrics]]
- [[api/schemas]]
-- Enable pgvector
CREATE EXTENSION IF NOT EXISTS vector;

-- Grants table
CREATE TABLE IF NOT EXISTS grants (
    id UUID PRIMARY KEY,
    sourc_id TEXT NOT NULL UNIQUE,
    source_name TEXT NOT NULL, 
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    focus_area TEXT[] NOT NULL,
    geography TEXT[] NOT NULL,
    org_type TEXT NOT NULL,
    min_budget_zar BIGINT,
    max_budget_zar BIGINT,
    min_grant_size_zar BIGINT NOT NULL,
    max_grant_size_zar BIGINT NOT NULL,
    deadline DATE,
    application_link TEXT NOT NULL,
    contact_email TEXT,
    contact_phone TEXT,
    eligibility_criteria TEXT NOT NULL,
    req_docs TEXT[] NOT default '{}',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPZ now(),
    updated_at TIMESTAMPZ now(),
    embedding vector(1536)
);

--Indexes
CREATE INDEX grant_embedding_idx  ON grants USING hnsw (embedding vector_cosine_ops),
CREATE INDEX grant_focus_area_idx ON grants USING gin (focus_area),
CREATE INDEX grant_geography_idx ON grants USING gin (geography),
CREATE INDEX grant_org_type_idx ON grants USING gin (org_type),
CREATE INDEX grant_budget_idx ON grants (min_budget_zar, max_budget_zar),
CREATE INDEX grant_deadline_idx ON grants (deadline) WHERE is_active,
CREATE INDEX grant_budget_idx ON grants (is_active) WHERE is_active;
CREATE INDEX grant_active_embedding_idx ON grants USING hnsw (embedding vector_cosine_ops) WHERE is_active;

--organisations table
CREATE TABLE organisations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    org_type TEXT NOT NULL,
    registration_number TEXT,
    province TEXT NOT NULL,
    city TEXT,
    focus_area TEXT[] NOT NULL,
    annual_budget_zar BIGINT NOT NULL,
    staff_size INT DEFAULT 0,
    years_operating INT DEFAULT 0,
    mission_statement TEXT,
    past_grants TEXT[] DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

--queries table
CREATE TABLE queries(
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id TEXT NOT NULL,
    query_text TEXT NOT NULL,
    parsed_intent JSON NOT NULL,
    tools_called TEXT[] NOT NULL,
    grants_returned UUID[] NOT NULL,
    response_latency_ms INT NOT NULL,
    estimated_cost_zar NUMERIC(10, 6) NOT NULL,
    user_rating SMALLINT,
    created_at TIMESTAMPTZ DEFAULT now()
);


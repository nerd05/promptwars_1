# Database Schema Specification
## Grievance Root-Cause Intelligence & Repeat-Complaint Prevention Platform (GRIP)

**Document Version:** 1.0.0  
**Status:** Approved for Architectural Review  
**Engine:** PostgreSQL 16+ with `pgvector` Extension  

---

## 1. Overview & Extensions

The database architecture is built around three core imperatives:
1. **High-performance semantic retrieval** via PostgreSQL's native vector extension (`pgvector`).
2. **Relational rigor and auditability** for grievance provenance, hypothesis lifecycle, and intervention tracking.
3. **Optimized time-series indexing** to support longitudinal before/after intervention impact analytics.

### Required PostgreSQL Extensions
```sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "vector";
CREATE EXTENSION IF NOT EXISTS "pg_trgm"; -- For fuzzy full-text keyword verification
```

---

## 2. Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    DEPARTMENTS ||--o{ USERS : employs
    DEPARTMENTS ||--o{ GRIEVANCES : categorizes
    DEPARTMENTS ||--o{ CLUSTERS : owns
    DEPARTMENTS ||--o{ PREVENTIVE_INTERVENTIONS : targeted_to

    USERS ||--o{ ROOT_CAUSE_HYPOTHESES : reviews
    USERS ||--o{ PREVENTIVE_INTERVENTIONS : creates
    USERS ||--o{ AUDIT_EVENTS : triggers

    GRIEVANCES ||--o| GRIEVANCE_EMBEDDINGS : embeds
    GRIEVANCES ||--o{ CLUSTER_MEMBERS : grouped_in
    
    CLUSTERS ||--o{ CLUSTER_MEMBERS : contains
    CLUSTERS ||--o{ ROOT_CAUSE_HYPOTHESES : generates
    
    ROOT_CAUSE_HYPOTHESES ||--o{ PREVENTIVE_INTERVENTIONS : motivates
    PREVENTIVE_INTERVENTIONS ||--o{ INTERVENTION_METRICS : evaluated_by

    GRIEVANCES {
        uuid id PK
        string tracking_number UK
        timestamp filing_date
        uuid department_id FK
        string category
        string sub_category
        string ward
        string zone
        float geo_lat
        float geo_lng
        string status
        text raw_description
        text sanitized_description
        string citizen_id_hash
        text resolution_notes
        timestamp resolved_at
        boolean is_repeat
        timestamp created_at
    }

    GRIEVANCE_EMBEDDINGS {
        uuid grievance_id PK, FK
        string model_name
        vector_384 embedding
        timestamp created_at
    }

    CLUSTERS {
        uuid id PK
        string title
        uuid department_id FK
        string category
        string cluster_type
        int size
        float recurrence_score
        vector_384 centroid
        jsonb top_keywords
        string status
        timestamp created_at
    }

    CLUSTER_MEMBERS {
        uuid id PK
        uuid cluster_id FK
        uuid grievance_id FK
        float distance_to_centroid
        boolean is_exemplar
    }

    ROOT_CAUSE_HYPOTHESES {
        uuid id PK
        uuid cluster_id FK
        string title
        text hypothesized_cause
        string cause_category
        float confidence_score
        jsonb statistical_support
        jsonb evidence_citations
        string status
        text review_notes
        uuid reviewed_by_id FK
        timestamp reviewed_at
    }

    PREVENTIVE_INTERVENTIONS {
        uuid id PK
        uuid root_cause_id FK
        string title
        text description
        string intervention_type
        uuid target_department_id FK
        string target_ward
        date implementation_date
        string status
        int expected_effect_window_days
        uuid created_by_id FK
    }

    INTERVENTION_METRICS {
        uuid id PK
        uuid intervention_id FK
        timestamp evaluation_date
        int pre_window_days
        int post_window_days
        int pre_grievance_count
        int post_grievance_count
        float volume_change_pct
        float repeat_change_pct
        string efficacy_status
        text notes
    }

    AUDIT_EVENTS {
        uuid id PK
        string entity_type
        uuid entity_id
        string action
        uuid actor_id FK
        jsonb changes
        timestamp timestamp
    }
```

---

## 3. Comprehensive SQL DDL & Table Specifications

### 3.1 Core Administrative Tables

```sql
-- Departments
CREATE TABLE departments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    code VARCHAR(32) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    contact_email VARCHAR(255),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE NOT NULL
);

-- Users & RBAC
CREATE TYPE user_role AS ENUM (
    'SUPER_ADMIN', 
    'DEPARTMENT_HEAD', 
    'NODAL_OFFICER', 
    'AUDITOR'
);

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role user_role DEFAULT 'NODAL_OFFICER' NOT NULL,
    department_id UUID REFERENCES departments(id) ON DELETE SET NULL,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
```

### 3.2 Grievance Records & Vector Embeddings

```sql
CREATE TYPE grievance_status AS ENUM (
    'SUBMITTED',
    'ASSIGNED',
    'IN_PROGRESS',
    'RESOLVED',
    'CLOSED',
    'REOPENED'
);

CREATE TABLE grievances (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tracking_number VARCHAR(64) UNIQUE NOT NULL,
    filing_date TIMESTAMPTZ NOT NULL,
    department_id UUID NOT NULL REFERENCES departments(id) ON DELETE RESTRICT,
    category VARCHAR(128) NOT NULL,
    sub_category VARCHAR(128),
    ward VARCHAR(64) NOT NULL,
    zone VARCHAR(64),
    geo_lat DOUBLE PRECISION,
    geo_lng DOUBLE PRECISION,
    status grievance_status DEFAULT 'SUBMITTED' NOT NULL,
    raw_description TEXT NOT NULL,
    sanitized_description TEXT NOT NULL,
    citizen_id_hash VARCHAR(64), -- SHA-256 hashed citizen identifier for repeat detection without PII exposure
    resolution_notes TEXT,
    resolved_at TIMESTAMPTZ,
    is_repeat BOOLEAN DEFAULT FALSE NOT NULL,
    repeat_parent_id UUID REFERENCES grievances(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 384-dimensional dense semantic vector table for sentence-transformers/all-MiniLM-L6-v2
CREATE TABLE grievance_embeddings (
    grievance_id UUID PRIMARY KEY REFERENCES grievances(id) ON DELETE CASCADE,
    model_name VARCHAR(64) DEFAULT 'all-MiniLM-L6-v2' NOT NULL,
    embedding vector(384) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
```

### 3.3 Semantic Clusters & Root Cause Hypotheses

```sql
CREATE TYPE cluster_status AS ENUM (
    'ACTIVE',
    'INVESTIGATING',
    'INTERVENED',
    'RESOLVED',
    'ARCHIVED'
);

CREATE TABLE clusters (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(255) NOT NULL,
    department_id UUID NOT NULL REFERENCES departments(id) ON DELETE RESTRICT,
    category VARCHAR(128) NOT NULL,
    cluster_type VARCHAR(64) DEFAULT 'SEMANTIC_TEMPORAL' NOT NULL,
    size INTEGER DEFAULT 0 NOT NULL,
    recurrence_score DOUBLE PRECISION DEFAULT 0.0 NOT NULL,
    centroid vector(384),
    top_keywords JSONB DEFAULT '[]'::jsonb NOT NULL,
    status cluster_status DEFAULT 'ACTIVE' NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE cluster_members (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cluster_id UUID NOT NULL REFERENCES clusters(id) ON DELETE CASCADE,
    grievance_id UUID NOT NULL REFERENCES grievances(id) ON DELETE CASCADE,
    distance_to_centroid DOUBLE PRECISION NOT NULL,
    is_exemplar BOOLEAN DEFAULT FALSE NOT NULL,
    assigned_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(cluster_id, grievance_id)
);

CREATE TYPE hypothesis_status AS ENUM (
    'PENDING_REVIEW',
    'APPROVED',
    'MODIFIED',
    'REJECTED'
);

CREATE TYPE cause_category AS ENUM (
    'INFRASTRUCTURE_FAILURE',
    'CONTRACTOR_DEFECT',
    'PROCESS_BOTTLENECK',
    'REGULATORY_GAP',
    'BILLING_SOFTWARE',
    'CITIZEN_MISUNDERSTANDING'
);

CREATE TABLE root_cause_hypotheses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cluster_id UUID NOT NULL REFERENCES clusters(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    hypothesized_cause TEXT NOT NULL,
    cause_category cause_category NOT NULL,
    confidence_score DOUBLE PRECISION NOT NULL CHECK (confidence_score >= 0.0 AND confidence_score <= 1.0),
    statistical_support JSONB NOT NULL, -- e.g., {"p_value": 0.003, "sample_size": 142, "chi_square": 14.8, "odds_ratio": 3.7}
    evidence_citations JSONB NOT NULL,  -- e.g., [{"grievance_id": "...", "snippet": "pipe burst 3rd time", "date": "2026-10-12"}]
    status hypothesis_status DEFAULT 'PENDING_REVIEW' NOT NULL,
    review_notes TEXT,
    reviewed_by_id UUID REFERENCES users(id) ON DELETE SET NULL,
    reviewed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
```

### 3.4 Preventive Interventions & Closed-Loop Efficacy

```sql
CREATE TYPE intervention_type AS ENUM (
    'PROCESS_REVISION',
    'INFRASTRUCTURE_REPAIR',
    'VENDOR_PENALTY',
    'POLICY_CHANGE',
    'STAFF_TRAINING',
    'AUTOMATION_FEATURE'
);

CREATE TYPE intervention_status AS ENUM (
    'PLANNED',
    'IN_PROGRESS',
    'COMPLETED',
    'CANCELLED'
);

CREATE TABLE preventive_interventions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    root_cause_id UUID NOT NULL REFERENCES root_cause_hypotheses(id) ON DELETE RESTRICT,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    intervention_type intervention_type NOT NULL,
    target_department_id UUID NOT NULL REFERENCES departments(id) ON DELETE RESTRICT,
    target_ward VARCHAR(64),
    target_category VARCHAR(128),
    implementation_date DATE,
    status intervention_status DEFAULT 'PLANNED' NOT NULL,
    expected_effect_window_days INTEGER DEFAULT 60 NOT NULL,
    created_by_id UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TYPE efficacy_status AS ENUM (
    'EFFECTIVE',
    'INCONCLUSIVE',
    'REGRESSIVE',
    'PENDING_DATA'
);

CREATE TABLE intervention_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    intervention_id UUID NOT NULL REFERENCES preventive_interventions(id) ON DELETE CASCADE,
    evaluation_date TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP NOT NULL,
    pre_window_days INTEGER NOT NULL,
    post_window_days INTEGER NOT NULL,
    pre_grievance_count INTEGER NOT NULL,
    post_grievance_count INTEGER NOT NULL,
    pre_repeat_count INTEGER NOT NULL,
    post_repeat_count INTEGER NOT NULL,
    volume_change_pct DOUBLE PRECISION NOT NULL,
    repeat_change_pct DOUBLE PRECISION NOT NULL,
    efficacy_status efficacy_status DEFAULT 'PENDING_DATA' NOT NULL,
    statistical_details JSONB DEFAULT '{}'::jsonb,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
```

### 3.5 Compliance & Audit Logging

```sql
CREATE TABLE audit_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    entity_type VARCHAR(64) NOT NULL, -- 'GRIEVANCE', 'HYPOTHESIS', 'INTERVENTION', 'USER'
    entity_id UUID NOT NULL,
    action VARCHAR(32) NOT NULL,       -- 'CREATE', 'UPDATE', 'STATUS_CHANGE', 'DELETE', 'EXPORT'
    actor_id UUID REFERENCES users(id) ON DELETE SET NULL,
    changes JSONB NOT NULL,            -- {"before": {...}, "after": {...}}
    ip_address VARCHAR(45),
    timestamp TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP NOT NULL
);
```

---

## 4. Indexing & Optimization Strategy

### 4.1 Vector Indexing (HNSW)
To enable sub-50ms cosine similarity queries over massive grievance datasets:
```sql
CREATE INDEX idx_grievance_embeddings_hnsw 
ON grievance_embeddings 
USING hnsw (embedding vector_cosine_ops) 
WITH (m = 16, ef_construction = 64);
```

### 4.2 Composite & Analytical Filtering Indexes
```sql
-- Fast temporal and departmental dashboard aggregates
CREATE INDEX idx_grievances_dept_date ON grievances(department_id, filing_date DESC);
CREATE INDEX idx_grievances_ward_cat ON grievances(ward, category);
CREATE INDEX idx_grievances_status ON grievances(status);
CREATE INDEX idx_grievances_citizen_hash ON grievances(citizen_id_hash);
CREATE INDEX idx_grievances_is_repeat ON grievances(is_repeat) WHERE is_repeat = TRUE;

-- Trigram indexing for text search fallbacks
CREATE INDEX idx_grievances_sanitized_trgm ON grievances USING gin (sanitized_description gin_trgm_ops);

-- JSONB indexing for statistical provenance inspection
CREATE INDEX idx_hypotheses_stats ON root_cause_hypotheses USING gin (statistical_support);
CREATE INDEX idx_audit_changes ON audit_events USING gin (changes);
```

---

## 5. Sample Query Patterns

### 5.1 Nearest Neighbor Cosine Similarity Query
Find the top 10 most semantically similar grievances to an incoming ticket vector with similarity $\ge 0.80$:
```sql
SELECT 
    g.id,
    g.tracking_number,
    g.filing_date,
    g.ward,
    g.category,
    g.sanitized_description,
    1 - (e.embedding <=> :query_vector) AS cosine_similarity
FROM grievance_embeddings e
JOIN grievances g ON g.id = e.grievance_id
WHERE 1 - (e.embedding <=> :query_vector) >= 0.80
  AND g.id != :target_grievance_id
ORDER BY cosine_similarity DESC
LIMIT 10;
```

### 5.2 Recurrence Velocity per Ward/Category
```sql
SELECT 
    ward,
    category,
    COUNT(*) AS total_complaints,
    COUNT(*) FILTER (WHERE is_repeat = TRUE) AS repeat_complaints,
    ROUND((COUNT(*) FILTER (WHERE is_repeat = TRUE)::NUMERIC / NULLIF(COUNT(*), 0)) * 100, 2) AS repeat_rate_pct
FROM grievances
WHERE filing_date >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY ward, category
HAVING COUNT(*) >= 5
ORDER BY repeat_rate_pct DESC;
```

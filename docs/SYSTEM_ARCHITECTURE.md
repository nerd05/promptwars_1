# System Architecture Document
## Grievance Root-Cause Intelligence & Repeat-Complaint Prevention Platform (GRIP)

**Document Version:** 1.0.0  
**Status:** Approved for Architectural Review  

---

## 1. Architectural Philosophy & Design Principles

The GRIP system architecture is engineered to satisfy three non-negotiable operational requirements:
1. **Explainable AI Boundary**: Machine learning models isolate patterns and calculate statistical anomalies, but *never* generate unverified assertions. Every cluster, similarity score, and root-cause hypothesis is explicitly linked to primary-key grievance records and statistical p-values.
2. **Strict Separation of Concerns**: The machine learning inference engine is decoupled from the transactional API layer. Heavy vector embeddings and clustering routines execute without blocking the low-latency interactive dashboard APIs.
3. **Data Provenance & Privacy by Design**: Raw citizen complaint narratives are scrubbed of Personally Identifiable Information (PII) before vectorization and analytics. All original complaints, status transitions, and administrative reviews are preserved in an append-only audit trail.

---

## 2. High-Level System Architecture Diagram

```mermaid
flowchart TD
    subgraph ClientLayer ["Frontend Presentation Layer (React + TypeScript)"]
        UI_Dash["Executive Intelligence Dashboard (Recharts)"]
        UI_Explorer["Grievance Explorer & Ingestion Portal"]
        UI_Studio["Root-Cause & Cluster Studio"]
        UI_Intervention["Intervention Lifecycle & Efficacy Tracker"]
        UI_Audit["Compliance & Audit Log Viewer"]
    end

    subgraph APILayer ["Application Gateway & API Layer (FastAPI)"]
        AuthMid["JWT Auth & RBAC Middleware"]
        PIIMid["PII Sanitizer & Data Scrubber"]
        APIRouters["FastAPI Modular Routers\n(/grievances, /clusters, /hypotheses, /interventions)"]
    end

    subgraph MLEngine ["ML & Intelligence Engine (Python / Scikit-learn)"]
        Embedder["Sentence Transformer Worker\n(all-MiniLM-L6-v2 - 384 Dim)"]
        Clusterer["Density & Semantic Clusterer\n(HDBSCAN / Agglomerative)"]
        Attributor["Root-Cause Attribution Engine\n(c-TF-IDF, Co-occurrence Chi-Sq)"]
        Evaluator["Intervention Impact Evaluator\n(Interrupted Time Series)"]
    end

    subgraph StorageLayer ["Persistence & Vector Layer (PostgreSQL + pgvector)"]
        PG_Grievance["grievances Table\n(Metadata + PII-Scrubbed Text)"]
        PG_Vectors["grievance_embeddings Table\n(vector(384) + HNSW Index)"]
        PG_Clusters["clusters & cluster_memberships"]
        PG_Hypotheses["root_cause_hypotheses\n(State, Citations, Confidence)"]
        PG_Interventions["preventive_interventions\n(Pre/Post Metrics)"]
        PG_Audit["audit_events\n(Immutable Log)"]
    end

    ClientLayer <-->|HTTPS / JSON REST API| APILayer
    APILayer --> AuthMid
    AuthMid --> PIIMid
    PIIMid --> APIRouters
    
    APIRouters <-->|SQLAlchemy 2.0 ORM| StorageLayer
    APIRouters <-->|Task Invocation & Queue| MLEngine
    MLEngine <-->|pgvector Cosine Queries & Bulk Updates| StorageLayer
```

---

## 3. Component Breakdown

### 3.1 Frontend Presentation Layer (React + TypeScript)
- **Framework & Bundling**: React 18+ bootstrapped with Vite for instant Hot Module Replacement (HMR) and optimized static chunking.
- **Styling & Component System**: Tailwind CSS paired with accessible primitive components from `shadcn/ui` (Radix UI wrappers).
- **State & Data Fetching**: TanStack Query (React Query) for client-side caching, background refetching, and optimistic mutations; Zustand for lightweight global state (active filters, user session, selected clusters).
- **Analytical Visualizations**: Recharts for responsive, SVG-based rendering of recurrence timelines, bubble charts, and before/after intervention run charts.

### 3.2 Application Gateway & API Layer (FastAPI)
- **Runtime**: Python 3.11+ running with `uvicorn` / `gunicorn`.
- **Validation**: Pydantic v2 schemas for strict input/output serialization, runtime type safety, and automatic OpenAPI 3.1 documentation generation.
- **Security & Authorization**:
  - JWT Bearer token authentication with bcrypt password hashing.
  - Role-Based Access Control (RBAC) dependency injection:
    - `SuperAdmin`: System configuration, user provisioning, global overrides.
    - `DepartmentHead`: Department-wide analytics, hypothesis review, intervention sanctioning.
    - `NodalOfficer`: Ticket review, cluster exploration, intervention progress updates.
    - `Auditor`: Read-only access to audit logs, data provenance, and redacted grievance records.
- **PII Scrubbing Middleware**: Intercepts raw unstructured complaints upon ingestion, applying deterministic regex patterns (Aadhaar, PAN, phone, email) and rule-based NER to prevent PII from persisting into vectorized text fields.

### 3.3 Asynchronous ML & Intelligence Engine
- **Dense Vector Embedding Pipeline**:
  - Model: `sentence-transformers/all-MiniLM-L6-v2`.
  - Generates compact, highly performant 384-dimensional dense semantic vectors.
  - Normalizes embeddings to unit Euclidean length ($\|v\|_2 = 1$) so that cosine similarity is computed efficiently via dot product.
- **Clustering & Recurrence Detection**:
  - Combines temporal windowing (e.g., 30-day rolling), categorical matching (Department/Category), and spatial/semantic cosine distance.
  - Uses `scikit-learn` Agglomerative Clustering and HDBSCAN with cosine affinity.
- **Statistical Root-Cause Attribution**:
  - **c-TF-IDF (Class-based TF-IDF)**: Extracts the top $k$ differentiating terms characterizing a complaint cluster against the global civic corpus.
  - **Contingency Analysis**: Uses Chi-Square ($\chi^2$) and Fisher's Exact tests on categorical attributes (e.g., specific contractor, pump station, valve ward, sub-division) to identify over-represented failure conditions ($p < 0.05$).
- **Impact Evaluation Module**:
  - Implements Interrupted Time Series (ITS) segmented regression to measure level shifts and slope changes in grievance intake rates before vs after intervention completion.

### 3.4 Data Persistence & Vector Engine (PostgreSQL + pgvector)
- **Relational Schema**: Standard 3NF schema capturing grievances, departments, categories, locations, users, hypotheses, and interventions.
- **Vector Extension (`pgvector`)**:
  - Stores 384-dimensional vector columns.
  - HNSW (Hierarchical Navigable Small World) index with `vector_cosine_ops` parameter (`m=16`, `ef_construction=64`) for sub-second approximate nearest neighbor (ANN) retrieval over $>100,000$ complaint records.
- **Audit Immutability**: Dedicated `audit_events` table capturing every hypothesis status change, intervention modification, and user action with before/after state JSON payloads.

---

## 4. End-to-End Data Flow Workflows

### 4.1 Ingestion & Vectorization Flow
```mermaid
sequenceDiagram
    autonumber
    actor Admin as Grievance Officer / System
    participant API as FastAPI Ingestion Router
    participant PII as PII Redactor
    participant DB as PostgreSQL
    participant ML as Embedding Engine
    participant VDB as pgvector Index

    Admin->>API: POST /api/v1/grievances/bulk (CSV/JSON)
    API->>PII: Sanitize description & citizen notes
    PII-->>API: Return sanitized text & redacted tokens
    API->>DB: INSERT into grievances (raw text stored securely, sanitized text indexed)
    DB-->>API: Grievance IDs committed
    API->>ML: Queue batch embedding task (Grievance IDs, sanitized text)
    API-->>Admin: 202 Accepted (Batch Job ID returned)
    ML->>ML: Generate 384d vectors using all-MiniLM-L6-v2
    ML->>VDB: INSERT into grievance_embeddings (grievance_id, embedding)
    VDB-->>ML: HNSW index updated
```

### 4.2 Semantic Repeat Complaint Detection Flow
```mermaid
sequenceDiagram
    autonumber
    actor Officer as Department Nodal Officer
    participant API as FastAPI Query Router
    participant ML as Semantic Search Service
    participant VDB as pgvector (HNSW)
    participant DB as PostgreSQL

    Officer->>API: GET /api/v1/grievances/{id}/similar?threshold=0.82
    API->>DB: Retrieve grievance embedding vector
    DB-->>API: 384-dim vector
    API->>VDB: SELECT grievance_id, 1 - (embedding <=> target_vec) AS similarity FROM grievance_embeddings WHERE similarity >= 0.82 ORDER BY similarity DESC LIMIT 50
    VDB-->>API: Matching candidate grievance IDs & cosine distances
    API->>DB: Hydrate metadata (ward, category, status, filing_date)
    API-->>Officer: Structured list of semantic repeat complaints with temporal & spatial tags
```

### 4.3 Root-Cause Hypothesis Review & Intervention Lifecycle Flow
```mermaid
stateDiagram-v2
    [*] --> Ingested: Citizen Grievance Filed
    Ingested --> Clustered: Vectorized & Grouped into Chronic Pattern
    Clustered --> HypothesisGenerated: Statistical Attribution Engine flags Root Cause
    
    state HypothesisReview {
        HypothesisGenerated --> UnderReview: Nodal Officer Inspects Evidence Dossier
        UnderReview --> Approved: Verified Systemic Failure Mode
        UnderReview --> Rejected: Deemed Spurious or Third-Party Issue
        UnderReview --> Modified: Officer Adjusts Scope & Root Cause Tag
    }
    
    Approved --> InterventionPlanned: Preventive Action Formulated
    InterventionPlanned --> InterventionActive: Intervention Executed in Field
    
    state LongitudinalEvaluation {
        InterventionActive --> Monitoring30d: Baseline window tracking
        Monitoring30d --> Monitoring60d: Mid-term recurrence check
        Monitoring60d --> Monitoring90d: Final efficacy determination
    }
    
    Monitoring90d --> Effective: Recurrence dropped >25%
    Monitoring90d --> Ineffective: Recurrence unchanged or worsened
    Effective --> [*]
    Ineffective --> HypothesisGenerated: Re-triggers Diagnostic Review
```

---

## 5. Security, RBAC & Privacy Architecture

### 5.1 Role-Based Access Control Matrix
| Resource / Operation | SuperAdmin | DepartmentHead | NodalOfficer | Auditor |
| :--- | :---: | :---: | :---: | :---: |
| Ingest Raw Grievance Data | Yes | Yes | Yes | Read-Only |
| View Masked Analytics & Clusters | Yes | Yes | Yes | Yes |
| View Unmasked Citizen PII | Audited Only | No | Department Only | No |
| Approve / Reject Root-Cause Hypotheses | Yes | Yes | Assigned Wards | Read-Only |
| Create Preventive Interventions | Yes | Yes | Assigned Dept | No |
| Update Intervention Implementation Status | Yes | Yes | Yes | No |
| Access System Audit Logs | Yes | Dept Audit Only | No | Full Access |
| Manage User Roles & Permissions | Yes | No | No | No |

### 5.2 PII Protection Strategy
1. **At Ingestion**: Regular expression matching for Indian Citizen Identifiers (Aadhaar: `\b\d{4}\s\d{4}\s\d{4}\b`, PAN: `\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b`), Indian phone numbers (`\b(?:\+91|0)?[6-9]\d{9}\b`), and email addresses.
2. **At Storage**: Redacted text is placed in `sanitized_description`. The unredacted original is encrypted at rest using AES-256 and only accessible under elevated, audited SuperAdmin access.
3. **In Machine Learning**: Only `sanitized_description` is passed to the embedding tokenizer and TF-IDF vocabulary builders.

---

## 6. Deployment & Runtime Topology

```
                       +-------------------------------+
                       |   Reverse Proxy / Load Balancer|
                       |          (NGINX / Caddy)      |
                       +---------------+---------------+
                                       |
                   +-------------------+-------------------+
                   |                                       |
         +---------v---------+                   +---------v---------+
         |  React + Vite SPA |                   | FastAPI Backend   |
         |  (Static Server)  |                   | (Uvicorn Workers) |
         +-------------------+                   +---------+---------+
                                                           |
                                       +-------------------+-------------------+
                                       |                                       |
                             +---------v---------+                   +---------v---------+
                             | PostgreSQL 16+    |                   | ML Worker Engine  |
                             | with pgvector     |                   | (Batch Embed/NLP) |
                             +-------------------+                   +-------------------+
```

- **Environment Isolation**: 100% of credentials, database URIs, secret keys, and model cache paths are injected via `.env` configurations.
- **Stateless Application Servers**: FastAPI instances are completely stateless, allowing horizontal scaling behind standard load balancers.
- **Database Index Optimization**: PostgreSQL memory settings configured for vector searches (`maintenance_work_mem = 512MB` for HNSW construction, `work_mem = 64MB`).

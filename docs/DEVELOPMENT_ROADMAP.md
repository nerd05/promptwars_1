# Incremental Development Roadmap
## Grievance Root-Cause Intelligence & Repeat-Complaint Prevention Platform (GRIP)

**Document Version:** 1.0.0  
**Status:** Approved for Architectural Review  
**Execution Strategy:** Test-Driven, Modular Phasing with Verification Gates  

---

## 1. Phased Delivery Roadmap Overview

The GRIP system follows a strict incremental architecture where each layer is validated with automated unit and integration tests before the next dependent layer is constructed.

```
[Phase 1: Specs & Architecture] (Current)
             │
             ▼
[Phase 2: Database & Ingestion Engine]
  ├── PostgreSQL + pgvector setup
  ├── SQLAlchemy 2.0 ORM & Alembic DDL
  ├── Regex & NER PII Redactor
  └── Synthetic Civic Seed Dataset (500+ records)
             │
             ▼
[Phase 3: AI/ML & Explainable Root-Cause Engine]
  ├── all-MiniLM-L6-v2 Embedder Pipeline
  ├── pgvector HNSW Cosine Similarity Matcher
  ├── Semantic Clustering & Centroid Profiler
  ├── c-TF-IDF & Chi-Square Attribution
  └── Zero-Hallucination Hypothesis Builder
             │
             ▼
[Phase 4: Backend REST API (FastAPI)]
  ├── JWT Auth & RBAC Middleware
  ├── Modular Routers (/grievances, /clusters, /hypotheses, /interventions)
  └── Pytest Automated Test Suite (>=85% coverage)
             │
             ▼
[Phase 5: Frontend UI (React + TypeScript + Vite)]
  ├── Tailwind CSS + shadcn/ui Component Library
  ├── Recharts Executive Dashboard & Visualizations
  ├── Grievance Explorer & Semantic Search UI
  ├── Root-Cause & Cluster Studio with Evidence Dossier
  └── Preventive Intervention Hub & Impact Tracker
             │
             ▼
[Phase 6: Human-in-the-Loop & Efficacy Closed-Loop]
  ├── Hypothesis Review Workflow (Approve/Reject/Modify)
  ├── Interrupted Time Series (ITS) Efficacy Engine
  └── Immutable Compliance & Audit Logging
             │
             ▼
[Phase 7: End-to-End Validation & Documentation]
  ├── Full Integration & Regression Suite
  ├── Vector Search Performance Benchmark (<50ms)
  └── Final User Guides & Deployment Runbook
```

---

## 2. Detailed Phase Breakdown & Milestones

### Phase 1: Requirements Analysis, Architecture & Specs (Milestone M1)
- [x] Analyze civic grievance domain problems (symptom vs cause, whack-a-mole syndrome).
- [x] Identify ambiguities, assumptions, and essential design questions.
- [x] Author comprehensive PRD (`docs/PRD.md`).
- [x] Author System Architecture (`docs/SYSTEM_ARCHITECTURE.md`).
- [x] Author Database Schema with pgvector (`docs/DATABASE_SCHEMA.md`).
- [x] Author AI/ML Design Specification (`docs/AI_ML_DESIGN.md`).
- [x] Author REST API Specification (`docs/API_SPECIFICATION.md`).
- [x] Author Incremental Development Roadmap (`docs/DEVELOPMENT_ROADMAP.md`).
- [x] Align `AGENTS.md` operational guidelines.
- **Verification Gate**: Architectural and scope review with user.

---

### Phase 2: Database Foundation, PII Sanitization & Ingestion (Milestone M2)
- **Deliverables**:
  - `backend/app/core/database.py`: PostgreSQL connection pool and session factory.
  - `backend/app/models/`: SQLAlchemy 2.0 declarative models (`User`, `Department`, `Grievance`, `GrievanceEmbedding`, `Cluster`, `ClusterMember`, `RootCauseHypothesis`, `PreventiveIntervention`, `InterventionMetric`, `AuditEvent`).
  - `backend/app/services/pii_scrubber.py`: Deterministic PII redactor (Aadhaar, PAN, phone, email, names).
  - `backend/app/scripts/seed_civic_data.py`: Realistic seed data generator creating multi-department grievances with engineered systemic failure clusters (e.g., contaminated water valves, monsoon drainage blockage, streetlight contractor defects).
- **Verification Gate**:
  - `pytest tests/test_models.py`: Verify schema constraints, foreign keys, and vector column creation.
  - `pytest tests/test_pii_scrubber.py`: Verify $\ge 99\%$ redaction recall on test strings.
  - Successful execution of database migrations and seed script.

---

### Phase 3: AI/ML Embedding, Clustering & Attribution Engine (Milestone M3)
- **Deliverables**:
  - `backend/app/ml/embedder.py`: Batch Sentence Transformer inference wrapper (`all-MiniLM-L6-v2`) with $L_2$ normalization.
  - `backend/app/ml/similarity.py`: pgvector cosine search and temporal decay recurrence scoring.
  - `backend/app/ml/clusterer.py`: Agglomerative and HDBSCAN clustering engine.
  - `backend/app/ml/attribution.py`: c-TF-IDF keyword extraction and Chi-Square contingency anomaly detector.
  - `backend/app/ml/hypothesis_generator.py`: Deterministic hypothesis builder assembling citations and statistical support.
- **Verification Gate**:
  - `pytest tests/test_embedder.py`: Test embedding output dimension (384) and normalization.
  - `pytest tests/test_similarity.py`: Test cosine distance retrieval against ground-truth duplicate pairs.
  - `pytest tests/test_attribution.py`: Verify zero-hallucination constraint (all cited IDs exist in dataset).

---

### Phase 4: Core FastAPI REST API Application (Milestone M4)
- **Deliverables**:
  - `backend/app/main.py`: FastAPI application setup with CORS and exception handlers.
  - `backend/app/core/auth.py`: JWT token generation, password hashing, and RBAC dependencies.
  - `backend/app/schemas/`: Pydantic v2 schemas for requests and responses.
  - `backend/app/api/v1/`: Modular API endpoints (`auth.py`, `grievances.py`, `clusters.py`, `hypotheses.py`, `interventions.py`, `analytics.py`, `audit.py`).
- **Verification Gate**:
  - `pytest tests/test_api_auth.py`: Test role permissions and unauthenticated blocks.
  - `pytest tests/test_api_grievances.py`: Test single and bulk ingestion.
  - `pytest tests/test_api_hypotheses.py`: Test review workflow state transitions.

---

### Phase 5: Modern React + TypeScript Frontend (Milestone M5)
- **Deliverables**:
  - `frontend/`: Vite + React 18 + TypeScript scaffold.
  - Tailwind CSS + `shadcn/ui` UI component suite (Button, Card, Dialog, Badge, Table, Tabs, Select).
  - Navigation shell: Header, sidebar, role indicator, and PII toggle.
  - View 1: `ExecutiveDashboard` (KPI cards, Recurrence Velocity area chart, Ward breakdown bar chart).
  - View 2: `GrievanceExplorer` (Filterable data table, semantic similarity drawer, bulk CSV uploader).
  - View 3: `RootCauseStudio` (Cluster bubble scatter, evidence citation cards, statistical provenance modal).
  - View 4: `InterventionTracker` (Action builder, status updater, pre/post run chart).
- **Verification Gate**:
  - TypeScript compilation check (`tsc --noEmit`).
  - Frontend unit/component tests (`vitest`).
  - Verified in browser: responsive design, smooth chart interactions, clear typography.

---

### Phase 6: Human-in-the-Loop & Closed-Loop Efficacy (Milestone M6)
- **Deliverables**:
  - `backend/app/services/intervention_evaluator.py`: Interrupted Time Series regression engine.
  - Human validation modal allowing Nodal Officers to approve, reject (with mandatory reason), or reclassify hypotheses.
  - Pre vs Post intervention comparison charts rendering observed grievance drops against counterfactual baselines.
  - Audit logging subscriber recording all administrative interventions and review decisions.
- **Verification Gate**:
  - Automated evaluation tests verifying classification of "EFFECTIVE", "INCONCLUSIVE", and "REGRESSIVE" interventions.
  - Complete audit log immutability verification.

---

### Phase 7: End-to-End System Testing & Documentation (Milestone M7)
- **Deliverables**:
  - End-to-end integration test validating the complete lifecycle: Ingestion $\rightarrow$ Embedding $\rightarrow$ Clustering $\rightarrow$ Hypothesis generation $\rightarrow$ Human approval $\rightarrow$ Preventive intervention $\rightarrow$ Closed-loop efficacy evaluation.
  - Performance benchmarks: Vector similarity query latency under load.
  - Finalized `docs/IMPLEMENTATION_STATUS.md` and user manual.
- **Verification Gate**:
  - 100% passing tests across backend and frontend suites.
  - Verified system stability, security, and explainability.

---

## 3. Risk Management & Mitigations

| Identified Risk | Impact | Probability | Mitigation Strategy |
| :--- | :---: | :---: | :--- |
| **Hallucinated or Fabricated Causes** | High | Low | Pure deterministic statistical attribution (c-TF-IDF + Chi-Square); citations strictly derived from database foreign keys. |
| **Heavy Vector Inference Latency** | Med | Med | Lightweight model (`all-MiniLM-L6-v2`); batched embeddings; pgvector HNSW indexing; caching. |
| **Citizen Privacy Leak** | High | Low | Deterministic regex PII masking executed *prior* to persistence and vectorization. |
| **Low Nodal Officer Adoption** | Med | Med | Intuitive UI showing concrete evidence snippets; one-click Approve/Reject buttons; clear operational value. |

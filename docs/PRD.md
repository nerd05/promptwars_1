# Product Requirements Document (PRD)
## Grievance Root-Cause Intelligence & Repeat-Complaint Prevention Platform (GRIP)

**Document Version:** 1.0.0  
**Status:** Approved for Architectural Review  
**Target Delivery:** Phased MVP Implementation  

---

## 1. Executive Summary & Vision

Municipal, regional, and national grievance redressal portals (e.g., CPGRAMS, municipal helplines, utility call centers) process millions of citizen complaints every year. Currently, administrative workflows treat grievances as isolated transactional tickets: an agent resolves the symptom (e.g., fixing a localized water pipe burst or clearing an overflowing dumpster), closes the ticket, and moves on. 

This transactional model suffers from the **"Whack-a-Mole" syndrome**: the underlying systemic defect (e.g., an aging pipeline network, negligent contractor SLA violations, corrupt inspection routines, or defective web payment gateways) remains unaddressed. Consequently, citizens register repeat complaints for the exact same failure mode, degrading civic trust and ballooning administrative overhead.

The **Grievance Root-Cause Intelligence & Repeat-Complaint Prevention Platform (GRIP)** is an enterprise civic intelligence platform designed to shift governance from reactive ticket closure to proactive, evidence-based systemic prevention. It aggregates multi-channel structured and unstructured grievance records, clusters semantically similar issues using high-dimensional vector embeddings, uncovers latent root causes with explainable attribution models, and empowers administrators to formulate, validate, and measure the real-world efficacy of preventive policy and operational interventions.

---

## 2. Problem Statement & Core Thesis

### 2.1 The Problem
1. **Symptomatic Redressal**: 82% of grievance resolution metrics focus exclusively on "Average Time to Resolution" (TAT), incentivizing superficial status changes (e.g., "Marked Resolved") rather than structural fixes.
2. **Hidden Recurrence**: Without semantic deduplication, complaints filed with slightly different wording across departments (e.g., "pothole on 5th main", "road caved in near market", "damaged bitumen near school") are treated as separate incidents rather than symptoms of a localized road contractor failure.
3. **Black-Box AI Skepticism**: Public administrators reject generative AI tools that hallucinate causes or cannot cite the exact grievance records justifying a policy recommendation.
4. **Lack of Intervention Impact Tracking**: Governments spend millions on road re-laying or drainage overhauls without a closed-loop system verifying whether complaint volumes dropped in the affected geography after intervention.

### 2.2 Core Architectural Thesis
> Root cause intelligence must be **strictly evidence-backed**, **computationally explainable**, and **actionable**. The platform must provide an end-to-end lineage connecting raw citizen words $\rightarrow$ semantic clusters $\rightarrow$ statistical correlations $\rightarrow$ human-reviewed root cause hypotheses $\rightarrow$ preventive interventions $\rightarrow$ longitudinal impact verification.

---

## 3. Stakeholder Personas & User Matrix

| Persona | Role | Primary Goal | Critical Pain Point | Key Required Capabilities |
| :--- | :--- | :--- | :--- | :--- |
| **Municipal Commissioner / City Admin (Executive)** | City-wide / Departmental Oversight | Strategic resource allocation; identifying worst-performing zones and chronic bottlenecks. | Receives aggregated summaries with zero causal explanation. | Macro dashboard, repeat-complaint velocity heatmaps, intervention ROI tracking. |
| **Grievance Nodal Officer (Department Lead)** | Water Supply, Roads, Electricity, Sanitation | Diagnosing department-specific recurring complaints and planning preventive maintenance. | Overwhelmed by thousands of unstructured daily tickets. | Cluster drill-down, contractor attribution, evidence-backed hypothesis evaluation, intervention builder. |
| **Operational Quality & Audit Specialist (Auditor)** | Vigilance & Performance Audit | Validating whether grievances were legitimately resolved or falsely closed. | Cannot track repeat tickets filed by the same citizen or regarding the same physical asset. | PII-redacted audit logs, citizen journey timeline, recurrence verification. |
| **Citizen (Indirect Stakeholder)** | Service Consumer | Lasting resolution of civic grievances without having to file repeatedly. | Repeated service failure without permanent fixes. | Clear communication of systemic remedies (future public portal integration). |

---

## 4. Key Performance Indicators (Success Metrics)

1. **Repeat Complaint Rate (RCR)**: Percentage of grievances filed within a 90-day window concerning previously resolved issues within the same asset/geography/category. Target: $\ge 25\%$ reduction within 6 months post-intervention.
2. **Time to Root Cause Identification (TRCI)**: Time required for departmental leadership to detect systemic failure clusters. Target: reduced from 45 days (manual quarterly audits) to $< 24$ hours (automated clustering).
3. **Actionable Hypothesis Validation Rate**: Percentage of AI-hypothesized root causes formally accepted and actioned by nodal officers. Target: $\ge 70\%$.
4. **Intervention Efficacy Score (IES)**: Pre- vs Post-intervention grievance volume delta over normalized 30-, 60-, and 90-day post-implementation horizons. Target: $> 40\%$ sustained reduction in target category.
5. **Zero Hallucination / Provenance Fidelity**: 100% of generated hypotheses must link to verifiable grievance primary keys and statistical support metrics ($p$-values, confidence intervals, keyword salience).

---

## 5. Scope & Functional Requirements

### Module 1: Grievance Ingestion & Data Hygiene
- **FR-1.1**: Ingest structured and unstructured data via Batch CSV/Excel upload and REST API (`POST /api/v1/grievances/bulk`).
- **FR-1.2**: Support standard fields: `grievance_id`, `filing_date`, `department`, `category`, `sub_category`, `ward/zone`, `geo_lat`, `geo_lng`, `status`, `description` (free text), `citizen_identifier` (hashed/anonymized), `resolution_notes`, `resolved_date`.
- **FR-1.3 Automated PII Sanitization**: Real-time regex and NER-based masking of Aadhaar/National ID, phone numbers, email addresses, and personal names prior to downstream NLP embedding generation.
- **FR-1.4 Deduplication & Hash Verification**: Cryptographic hashing of raw descriptions to identify verbatim duplicate submissions.

### Module 2: Semantic Clustering & Repeat Detection
- **FR-2.1 Dense Vector Embeddings**: Generate 384-dimensional dense semantic vectors using `all-MiniLM-L6-v2` (Sentence Transformers).
- **FR-2.2 High-Performance Similarity Indexing**: Store and index vectors using PostgreSQL `pgvector` with HNSW (`vector_cosine_ops`) indexing for sub-second nearest-neighbor similarity searches.
- **FR-2.3 Hierarchical / Density Clustering**: Execute automated clustering (HDBSCAN / Agglomerative) across spatio-temporal and semantic dimensions to isolate persistent complaint clusters.
- **FR-2.4 Recurrence Classifier**: Flag complaints as "First-Time", "Recurring - Symptomatic" (same symptom, same location), or "Recurring - Structural" (same process defect, varied locations).

### Module 3: Explainable Root-Cause Intelligence Engine
- **FR-3.1 Hypothesis Generation Without Hallucination**:
  - Extract salient linguistic discriminators using Class-based TF-IDF (c-TF-IDF) and KeyBERT.
  - Compute statistical co-occurrence anomalies (e.g., complaints in Ward 4 mention "low pressure" $4.8\times$ more frequently when "Pump Station B" is offline, $p < 0.01$).
  - Correlate temporal surges with operational attributes (contractor shifts, seasonal monsoon triggers, vendor transitions).
- **FR-3.2 Evidence Citation Dossier**: For every generated hypothesis, render an immutable evidence card comprising:
  - Total supporting grievance count ($N$)
  - Representative excerpt snippets highlighting key phrases
  - Geographic/temporal concentration score
  - Historical resolution failure rate (how often prior "resolved" status resulted in re-filing within 14 days)

### Module 4: Human-in-the-Loop Validation & Decision Portal
- **FR-4.1 Hypothesis Review Workflow**: Departmental officers can:
  - **Approve**: Confirm hypothesis as a valid systemic root cause.
  - **Modify**: Adjust the causal categorization (e.g., reassign from "Material Quality" to "Contractor Non-Compliance").
  - **Reject**: Dismiss hypothesis with mandatory reason logging (e.g., "External third-party utility excavation; not municipal pipeline failure").
- **FR-4.2 Feedback Reinforcement**: Rejected hypotheses calibrate confidence thresholds to prevent duplicate low-quality recommendations.

### Module 5: Preventive Action & Intervention Management
- **FR-5.1 Intervention Registration**: Log preventive interventions categorized by type:
  - *Process Modification* (e.g., revised inspection checklist)
  - *Infrastructure Asset Renewal* (e.g., replacing 500m ductile iron pipeline)
  - *Vendor Enforcement* (e.g., liquidated damages on contractor)
  - *Regulatory / Policy Shift* (e.g., automated refund on billing glitch)
- **FR-5.2 Implementation Timeline**: Define target completion date, target zones/wards, and expected impact lead time.
- **FR-5.3 Closed-Loop Impact Evaluation**: Interrupted Time Series (ITS) analysis comparing daily complaint arrival rate $D_{pre}$ vs $D_{post}$ with 30/60/90-day tracking windows, rendering automated "Efficacy Status" (Effective, Inconclusive, Ineffective/Regressive).

### Module 6: Executive Visualizations & Reporting
- **FR-6.1 Interactive Dashboards**: Visualizations built with Recharts displaying:
  - City-wide Grievance Inflow & Recurrence Rate
  - Systemic Cluster Map & Bubble Plots (Severity vs Size vs Recurrence)
  - Root Cause Evidence Treemaps
  - Intervention Before/After Comparative Run Charts
- **FR-6.2 Exportable Intelligence Briefings**: PDF/CSV exports for committee reviews and municipal legislative briefings.

---

## 6. Non-Functional Requirements (NFR)

1. **Security & RBAC**:
   - Four distinct roles: `SuperAdmin`, `DepartmentHead`, `NodalOfficer`, `Auditor`.
   - JWT authentication with secure HTTP-only cookies or standard bearer tokens.
   - Field-level redaction of citizen PII in all analytics views.
2. **Performance & Latency**:
   - Sub-200ms API response time for analytical dashboard queries.
   - Vector similarity query response $< 50$ms on 100,000 vectors using HNSW index.
   - Batch ingestion rate $\ge 1,000$ grievances/second.
3. **Data Integrity & Immutability**:
   - Original citizen grievance texts are immutable.
   - Append-only audit logs for all hypothesis validations and intervention status transitions.
4. **Explainability & Trust**:
   - Purely transparent heuristics, statistics, and verifiable embeddings. Zero LLM uncontrolled generation without grounding in database-backed primary keys.

---

## 7. UI/UX Wireframe Concepts & Information Architecture

### 7.1 Information Architecture
```
GRIP Portal
├── 1. Executive Intelligence Overview
│   ├── Key Metric Cards (Total, Repeat Rate, Resolved, Active Interventions)
│   ├── Recurrence Velocity Trend (Recharts Area Chart)
│   └── Top 5 Chronic Failure Modes (Ranked by Citizen Impact)
├── 2. Grievance Explorer & Ingestion
│   ├── Batch Ingestion (Drag-and-drop CSV with schema validator)
│   └── Filterable Data Table (with PII-masking toggle for auditors)
├── 3. Systemic Cluster & Root-Cause Studio
│   ├── Cluster Scatter/Bubble Matrix (Recurrence vs Volume)
│   ├── Cluster Detail Drawer (Semantic distance, word salience)
│   └── Evidence Dossier (Interactive grievance citation cards)
├── 4. Preventive Intervention Hub
│   ├── Action Builder (Draft intervention linked to approved root cause)
│   └── Efficacy Tracker (Pre vs Post Interrupted Time Series charts)
└── 5. Audit & Provenance Log
    └── Immutable event trail (Actor, Timestamp, Action, Diff)
```

---

## 8. MVP Scope vs Future Roadmap

### MVP Scope (Current Phase)
- PostgreSQL + pgvector database foundation with full DDL and sample civic seed datasets.
- Sentence Transformers embedding generation pipeline with batch worker.
- Semantic repeat complaint detection and cosine similarity thresholding.
- Statistical root-cause extraction (frequency skew, co-occurrence, c-TF-IDF keyword salience).
- FastAPI backend implementing ingestion, clustering, hypothesis generation, and intervention tracking.
- React + TypeScript + Vite + Tailwind CSS + shadcn/ui frontend with interactive Recharts.
- Human review workflow (Approve/Reject/Modify hypotheses).

### Future Horizons (Post-MVP)
- Automated spatial clustering using PostGIS polygons.
- Real-time LLM structured extraction (fine-tuned localized LLM for Indian regional languages / multilingual voice-to-text).
- Integration with external ERP/GIS systems (e.g., SCADA water pressure sensors, municipal GIS road maps).
- Citizen-facing notification engine ("Your complaint helped trigger road re-surfacing").

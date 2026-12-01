# AI & Machine Learning Design Specification
## Grievance Root-Cause Intelligence & Repeat-Complaint Prevention Platform (GRIP)

**Document Version:** 1.0.0  
**Status:** Approved for Architectural Review  
**Core Technologies:** Sentence Transformers (`all-MiniLM-L6-v2`), Scikit-learn, pgvector, SciPy  

---

## 1. Principles of Explainable Civic Intelligence

Public administration mandates high transparency: decisions regarding infrastructure investments, vendor penalties, or operational reorganizations cannot be justified by an opaque "black-box" neural prediction. 

The GRIP AI/ML subsystem adheres to four foundational rules:
1. **Zero Hallucination Constraint**: Every analytical insight, cluster, and root-cause hypothesis is deterministically linked to underlying database primary keys ($N$ supporting complaints), verifiable keywords, and statistical significance tests.
2. **Causality vs. Correlation Distinction**: High semantic similarity indicates *symptom alignment*; it does not inherently prove a singular operational cause. Hypotheses are explicitly framed as *probabilistic failure modes* accompanied by confidence intervals and p-values.
3. **Transparent Feature Attribution**: Differentiating factors of a complaint cluster are exposed through normalized class-based TF-IDF scores and contingency table statistics ($\chi^2$, odds ratios).
4. **Human-in-the-Loop Calibration**: ML models surface ranked candidate hypotheses for municipal nodal officers to inspect, validate, modify, or reject, using human feedback to recalibrate future confidence scores.

---

## 2. Multi-Stage Intelligence Pipeline Architecture

```mermaid
flowchart TD
    Raw["Raw Grievance Narrative & Metadata"] --> S1["Stage 1: PII Redaction & Normalization\n(Regex + Rule Tokenizer)"]
    S1 --> S2["Stage 2: Dense Semantic Embedding\n(all-MiniLM-L6-v2, 384-dim)"]
    S2 --> S3["Stage 3: Vector Storage & HNSW Indexing\n(PostgreSQL pgvector)"]
    
    S3 --> S4A["Stage 4A: Real-time Repeat Detection\n(Cosine Similarity >= 0.82 + Temporal Decay)"]
    S3 --> S4B["Stage 4B: Spatio-Temporal Cluster Engine\n(Agglomerative / HDBSCAN)"]
    
    S4B --> S5["Stage 5: Salience & Anomaly Attribution\n(c-TF-IDF + Chi-Square Contingency Analysis)"]
    S5 --> S6["Stage 6: Evidence Dossier & Hypothesis Generator\n(Zero-Hallucination Template + Citations)"]
    
    S6 --> S7["Stage 7: Human Officer Review\n(Approve / Modify / Reject)"]
    S7 --> S8["Stage 8: Longitudinal Intervention Tracking\n(Pre/Post Interrupted Time Series Analysis)"]
```

---

## 3. Detailed Algorithmic Stages

### Stage 1: PII Sanitization & Text Preprocessing
Before any narrative enters the vectorization pipeline, sensitive citizen details are redacted to guarantee citizen privacy and prevent demographic bias:
- **Identifier Masking**:
  - Aadhaar format: `\b\d{4}\s?\d{4}\s?\d{4}\b` $\rightarrow$ `[REDACTED_AADHAAR]`
  - Indian Mobile Numbers: `\b(?:\+91|0)?[6-9]\d{9}\b` $\rightarrow$ `[REDACTED_PHONE]`
  - Email addresses: `\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b` $\rightarrow$ `[REDACTED_EMAIL]`
- **Text Normalization**:
  - Lowercasing, punctuation normalization, removal of HTML artifacts.
  - Retaining civic terminology (e.g., "pothole", "pipeline", "sub-station", "contractor", "sewer").

### Stage 2: Dense Semantic Representation
- **Model Selection**: `sentence-transformers/all-MiniLM-L6-v2`.
- **Properties**:
  - Embedding Dimension: 384.
  - Context Length: 256 word pieces (covers 98.4% of municipal complaints).
  - CPU Inference Latency: $< 15$ms per complaint.
  - Pre-trained on $> 1$ billion sentence pairs, excelling at semantic equivalence across varying civic colloquialisms (e.g., "water is filthy and smelling" $\approx$ "contaminated drinking water supply").
- **Vector Normalization**:
  Embeddings are $L_2$-normalized upon computation:
  $$\hat{\mathbf{v}} = \frac{\mathbf{v}}{\|\mathbf{v}\|_2}$$
  This reduces cosine similarity to a simple Euclidean dot product:
  $$\text{CosineSimilarity}(\mathbf{u}, \mathbf{v}) = \hat{\mathbf{u}} \cdot \hat{\mathbf{v}}$$

### Stage 3: Repeat Complaint Detection
When a new complaint $g_{new}$ arrives, the system queries the HNSW index in `pgvector` for prior complaints within the same jurisdiction (department, ward) or globally across the city:
1. **Raw Semantic Similarity**:
   $$\text{Sim}_{semantic}(g_{new}, g_{old}) = \hat{\mathbf{v}}_{new} \cdot \hat{\mathbf{v}}_{old}$$
2. **Temporal Proximity Decay**:
   Complaints filed closer together in time are more likely to represent the exact same unresolved physical defect:
   $$w_{temporal}(\Delta t) = \exp\left( -\frac{\Delta t}{\tau} \right)$$
   Where $\Delta t$ is days elapsed since $g_{old}$ was filed, and $\tau = 30\text{ days}$.
3. **Composite Recurrence Metric**:
   $$S_{recurrence} = \alpha \cdot \text{Sim}_{semantic} + (1 - \alpha) \cdot w_{temporal}$$
   With default calibrated weights $\alpha = 0.75, (1 - \alpha) = 0.25$.
4. **Classification Rule**:
   - If $\text{Sim}_{semantic} \ge 0.84$ AND within the same ward/asset $\implies$ **Definite Repeat Complaint** (Flagged and linked to parent ticket).
   - If $0.75 \le \text{Sim}_{semantic} < 0.84 \implies$ **Probable Semantic Repeat** (Surfaced to nodal officer for confirmation).
   - Otherwise $\implies$ **Distinct Issue**.

### Stage 4: Unsupervised Clustering & Pattern Discovery
Rather than relying on static predefined complaint categories (which often hide cross-functional failures), GRIP runs hierarchical clustering to group complaints:
- **Algorithm**: Agglomerative Hierarchical Clustering with Cosine Distance metric and Average Linkage, or HDBSCAN for density-based grouping with noise isolation.
- **Distance Metric**:
  $$d(\mathbf{u}, \mathbf{v}) = 1 - (\hat{\mathbf{u}} \cdot \hat{\mathbf{v}})$$
- **Cluster Centroid**:
  For cluster $C_k$ containing $M$ items:
  $$\mathbf{c}_k = \frac{1}{M} \sum_{i \in C_k} \hat{\mathbf{v}}_i, \quad \hat{\mathbf{c}}_k = \frac{\mathbf{c}_k}{\|\mathbf{c}_k\|_2}$$
- **Exemplar Selection**: The complaint closest to $\hat{\mathbf{c}}_k$ is designated the cluster exemplar for quick human review.

### Stage 5: Explainable Root-Cause Attribution Engine
To determine *why* a cluster exists without generating hallucinatory narratives:

#### 1. Salient Term Extraction via c-TF-IDF
We treat all complaints in cluster $k$ as a single document $d_k$, and the rest of the civic grievances as the reference corpus:
$$\text{c-TF-IDF}_{t, k} = \frac{tf_{t, k}}{len(d_k)} \times \log\left( 1 + \frac{A}{tf_{t, total}} \right)$$
Where $tf_{t, k}$ is the count of term $t$ in cluster $k$, $len(d_k)$ is the total word count in cluster $k$, $A$ is the total word count across all clusters, and $tf_{t, total}$ is the total occurrence of term $t$. The top 5 terms with highest c-TF-IDF characterize the specific failure signature.

#### 2. Categorical Anomaly Detection (Chi-Square Contingency Analysis)
For external metadata variables (e.g., Contractor $X$, Material Batch $Y$, Pump Station $Z$, Sub-division $W$), we construct $2 \times 2$ contingency tables:

| | Inside Cluster $C_k$ | Outside Cluster $C_k$ | Total |
| :--- | :---: | :---: | :---: |
| **Attribute Present ($A=1$)** | $O_{11}$ | $O_{12}$ | $R_1$ |
| **Attribute Absent ($A=0$)** | $O_{21}$ | $O_{22}$ | $R_2$ |
| **Total** | $C_1$ | $C_2$ | $N$ |

Expected frequency under null hypothesis:
$$E_{ij} = \frac{R_i \cdot C_j}{N}$$
Chi-Square statistic:
$$\chi^2 = \sum_{i=1}^2 \sum_{j=1}^2 \frac{(O_{ij} - E_{ij})^2}{E_{ij}}$$
Odds Ratio (Effect Size):
$$\text{OR} = \frac{O_{11} \cdot O_{22}}{O_{12} \cdot O_{21}}$$
If $\chi^2 > 10.83$ ($p < 0.001$) and $\text{OR} \ge 2.5$, the attribute is flagged as a **Statistically Significant Root-Cause Factor**.

### Stage 6: Hypothesis Dossier Generation
The hypothesis generator combines the extracted statistical findings into a structured, verifiable hypothesis card without ungrounded free-form hallucination:

```json
{
  "cluster_id": "8f5c8b74-1234-4567-89ab-cdef01234567",
  "title": "Recurrent Low Water Pressure & Contamination in Ward 12",
  "cause_category": "INFRASTRUCTURE_FAILURE",
  "confidence_score": 0.89,
  "statistical_support": {
    "sample_size": 84,
    "repeat_percentage": 61.9,
    "top_discriminative_keywords": ["booster pump", "turbid water", "valve 4b", "morning supply"],
    "contingency_factor": "Valve Station 4B",
    "odds_ratio": 4.82,
    "p_value": 0.0004
  },
  "evidence_citations": [
    {
      "grievance_id": "a1b2c3d4-...",
      "tracking_number": "WAT-2026-0891",
      "filing_date": "2026-10-14",
      "excerpt": "No water pressure for past 5 days, water coming brownish from main supply line."
    },
    {
      "grievance_id": "e5f6g7h8-...",
      "tracking_number": "WAT-2026-0943",
      "filing_date": "2026-10-18",
      "excerpt": "Complained last week, ticket marked closed but valve 4B still leaking and pressure zero."
    }
  ]
}
```

---

## 4. Longitudinal Intervention Efficacy Evaluation

Once a preventive intervention (e.g., "Overhaul of Valve Station 4B") is executed on date $T_0$, the system monitors complaint trends over equal pre- and post-intervention windows ($T_0 - W$ to $T_0$ vs $T_0$ to $T_0 + W$, where $W \in \{30, 60, 90\}$ days).

### Interrupted Time Series (ITS) Regression
We model daily grievance counts $Y_t$ using segmented linear regression:
$$Y_t = \beta_0 + \beta_1 T + \beta_2 D_t + \beta_3 P_t + \epsilon_t$$
Where:
- $T$: Continuous time indicator (day $1, 2, \dots, 2W$).
- $D_t$: Binary indicator of intervention ($0$ before $T_0$, $1$ after $T_0$).
- $P_t$: Continuous time indicator after intervention ($0$ before $T_0$, $t - T_0$ after $T_0$).
- $\beta_2$: Immediate level shift (step change).
- $\beta_3$: Slope change (trend alteration).

### Automated Efficacy Classification
- **EFFECTIVE**: $\beta_2 < 0$ ($p < 0.05$) or sustained volume drop $\ge 30\%$ with repeat complaint rate drop $\ge 40\%$.
- **INCONCLUSIVE**: Volume change between $-15\%$ and $+10\%$, or statistical $p \ge 0.10$.
- **REGRESSIVE**: Complaint volume or repeat rate increased post-intervention ($p < 0.05$).

---

## 5. Model Evaluation Metrics & Benchmarks

| Metric | Target Benchmark | Verification Method |
| :--- | :--- | :--- |
| **Semantic Retrieval Top-5 Recall** | $\ge 92\%$ | Evaluated against labeled synthetic/benchmark civic duplicate pairs |
| **HNSW Query Latency** | $< 35\text{ms}$ at $N=100\text{k}$ | Load testing PostgreSQL pgvector with concurrent client workers |
| **PII Redaction Recall** | $\ge 99.5\%$ | Evaluated on validation set with synthetic Aadhaar, phone, and names |
| **Hypothesis Acceptance Rate** | $\ge 75\%$ | Tracked via nodal officer accept/reject click actions |
| **False Correlation Rate** | $< 5\%$ | Bonferroni correction applied to multiple contingency comparisons |

---

## 6. Model Limitations & Safeguards

1. **Vocabulary Drift**: Slang, colloquial transliterations (e.g., Hinglish or local language phrases typed in Latin script) can yield lower similarity scores. GRIP includes customizable synonym maps for local municipal terms.
2. **Confounding External Shocks**: Natural disasters (e.g., sudden flash floods) cause complaint surges that could be misattributed to contractor failure. The system normalizes against city-wide baseline rates.
3. **Data Sparsity in Small Wards**: If sample size $N < 10$, the engine marks statistical confidence as `LOW_SAMPLE_SIZE` and withholds automated causal claims.

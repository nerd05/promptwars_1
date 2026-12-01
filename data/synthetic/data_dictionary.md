# Data Dictionary: Synthetic Government Grievance Dataset
## State of Madhya Pradesh, India (2024–2026)

> **SYNTHETIC DATA DISCLAIMER**  
> All records in this dataset are artificially generated for research, benchmark evaluation, and development of the **Grievance Root-Cause Intelligence and Repeat-Complaint Prevention (GRIP)** system. They do not represent real government complaints, living individuals, or actual administrative transactions.

---

## 1. Dataset Overview

- **Total Records:** 500
- **Time Horizon:** January 1, 2024 – November 25, 2026
- **Geographic Coverage:** 8 Districts of Madhya Pradesh (Bhopal, Indore, Jabalpur, Gwalior, Ujjain, Sagar, Rewa, Satna)
- **Administrative Departments:** 8 State Departments
- **Root-Cause Taxonomy:** 10 Standard Systemic Root-Cause Groups
- **Primary Formats:** CSV (`model_input.csv`, `ground_truth.csv`) and Excel (`complete_dataset.xlsx`)

---

## 2. Dataset Separation & Machine Learning Safety

To prevent label leakage during machine learning evaluation, the dataset is strictly decoupled into two files:

1. **`model_input.csv`**: Contains operational complaint texts and observable administrative metadata. **Strictly omits** `root_cause_id`, `root_cause_label`, and `cluster_id`.
2. **`ground_truth.csv`**: Contains the gold-standard causal labels, cluster assignments, and repeat identifiers. Kept isolated from training and used exclusively for metric calculation (Precision@K, Adjusted Rand Index, Normalized Mutual Information).
3. **`complete_dataset.xlsx`**: Unified administrative workbook containing all columns for audit and human review.

---

## 3. Column Specifications (`complete_dataset.xlsx`)

| Column Name | Data Type | Nullable | Primary Dataset | Description & Constraints | Sample Values |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `grievance_id` | String (Pattern) | No | Both | Unique alphanumeric primary key formatted as `MP-GRV-YYYY-XXXX`. | `MP-GRV-2024-0001`, `MP-GRV-2025-0214` |
| `complaint_text` | Text | No | Model Input | Free-form citizen grievance narrative in natural Indian English with realistic vocabulary variations. | `"Tap water in Kolar road near Sarvdharm colony is completely muddy..."` |
| `department` | String (Enum) | No | Model Input | State administrative department responsible for redressal (8 distinct values). | `Public Health Engineering`, `Electricity Department` |
| `category` | String | No | Model Input | Departmental service or failure category. | `Contaminated Water Supply`, `Road Surface & Potholes` |
| `district` | String (Enum) | No | Model Input | Administrative district in Madhya Pradesh (8 distinct values). | `Bhopal`, `Indore`, `Gwalior`, `Jabalpur` |
| `locality` | String | Yes | Model Input | Neighborhood, ward, or colony within the district. ~1% null simulating omitted addresses. | `Kolar Road`, `Vijay Nagar`, `Civil Lines` |
| `submission_date` | Date (ISO 8601) | No | Model Input | Date on which the grievance was formally lodged (`YYYY-MM-DD`). | `2024-04-12`, `2025-08-19` |
| `resolution_date` | Date (ISO 8601) | Yes | Model Input | Date on which ticket was resolved. Populated for `Resolved` and `Reopened` cases; null for `Pending`. Always $\ge$ `submission_date`. | `2024-04-26`, `null` |
| `status` | String (Enum) | No | Model Input | Current lifecycle status: `Resolved`, `Pending`, `In Progress`, `Reopened`. | `Resolved`, `Pending` |
| `resolution_remarks` | Text | Yes | Model Input | Official action notes recorded upon field resolution or status transition. Null for pending cases. | `"New sluice valve fitted and pipeline pressure tested..."` |
| `is_repeat_complaint` | Boolean | No | Both | `True` if the ticket represents a recurring manifestation of an existing unresolved defect; `False` otherwise. (Target: 35–45%). | `True`, `False` |
| `root_cause_id` | String (Code) | No | Ground Truth | Normalized systemic failure category code (`RC_01` to `RC_10`). **Hidden from ML model.** | `RC_01`, `RC_03`, `RC_09` |
| `root_cause_label` | String | No | Ground Truth | Human-readable root cause classification label. **Hidden from ML model.** | `Infrastructure deterioration`, `Equipment failure` |
| `cluster_id` | String (ID) | No | Ground Truth | Systemic failure pattern cluster identifier (`CLUST_001` to `CLUST_032` or `CLUST_ISOLATED_XXX`). **Hidden from ML model.** | `CLUST_001`, `CLUST_008` |
| `source_type` | String (Enum) | Yes | Model Input | Ingestion channel (~1.2% null simulating legacy data gaps). | `CM Helpline 181`, `Samadhan Online Portal` |

---

## 4. Controlled Taxonomies

### 4.1 Departments (8)
1. `Public Health Engineering`: Piped water, handpumps, reservoirs, chlorination, water quality.
2. `Public Works Department`: Roads, asphalt repair, culverts, bridges, speed breakers.
3. `Electricity Department`: Transformers, low voltage, hanging conductors, digital billing meters.
4. `Municipal Corporation`: Sanitation, door-to-door garbage, sewage drainage, stray animals, streetlights.
5. `Social Welfare Department`: Old age pensions, widow pensions, scholarships, disability tricycles.
6. `Food and Civil Supplies`: NFSA ration distribution, e-POS biometric scanners, wheat/rice grain quality.
7. `Revenue Department`: Land mutation (Namantaran), demarcation (Seemankan), caste/income certificates.
8. `Public Transport Department`: City bus fleet maintenance, route frequency, metro feeder fares, bus shelters.

### 4.2 Root Causes (10)
| Root Cause ID | Standard Classification Label | Underlying Systemic Defect |
| :--- | :--- | :--- |
| `RC_01` | Inadequate maintenance | Routine pre-monsoon checks or preventative overhauls were neglected. |
| `RC_02` | Delayed administrative processing | Desk backlogs, expired tokens, or unreviewed files at clerk/officer level. |
| `RC_03` | Infrastructure deterioration | Physical assets past their engineering lifespan (corroded pipes, broken culverts). |
| `RC_04` | Poor quality inspection | Substandard materials or uncalibrated devices accepted without lab tests. |
| `RC_05` | Equipment failure | Mechanical or electronic breakdown of hardware (transformers, POS machines, valves). |
| `RC_06` | Resource shortages | Lack of spare parts, fleet vehicles, fuel budget, or survey equipment. |
| `RC_07` | Inefficient workflow | Redundant physical file movements and obsolete paper-based verification loops. |
| `RC_08` | Communication failures | Missing citizen notifications, absent rate cards, or conflicting circulars. |
| `RC_09` | Contractor performance issues | Vendor abandonment, thin asphalt laying, or unfulfilled service level agreements. |
| `RC_10` | Inadequate monitoring | Lack of field inspection, failure to audit godowns, or unchecked encroachments. |

### 4.3 Ingestion Channels (`source_type`)
- `CM Helpline 181`: Toll-free state grievances call center.
- `Samadhan Online Portal`: State centralized web portal.
- `District Collectorate Jan-Sunwai`: Weekly public hearing at district magistrate office.
- `Mobile Citizen App`: Smartphone application submissions.
- `Written Grievance Petition`: Physical petitions scanned at block/tehsil desks.

# Synthetic Dataset Quality & Validation Report
## Grievance Root-Cause Intelligence and Repeat-Complaint Prevention (GRIP)

**Random Seed:** 42 (Strictly Reproducible)  
**Total Records:** 500  
**State:** Madhya Pradesh, India  
**Observed Submission Date Range:** 2024-01-02 to 2026-11-21  

> **SYNTHETIC DATA DISCLAIMER**  
> All records in this dataset are artificially generated for research and algorithmic benchmarking. They do not represent actual government complaints or living individuals.

---

## 1. Overall Record Summary
- **Total Grievances:** 500
- **Unique Grievance IDs:** 500
- **Exact Duplicate Complaint Texts:** 0
- **Repeat Complaints:** 192 (38.40%) — *Complies with the 35%–45% requirement*
- **Distinct Clusters:** 164 (32 systemic failure clusters + 132 isolated one-off tickets)
- **Word Count Distribution:** Min = 11, Mean = 23.50, Max = 56 words

---

## 2. Department-Wise Distribution

| Department | Record Count | Percentage |
| :--- | :---: | :---: |
| Municipal Corporation | 75 | 15.0% |
| Public Health Engineering | 73 | 14.6% |
| Electricity Department | 63 | 12.6% |
| Social Welfare Department | 63 | 12.6% |
| Public Works Department | 63 | 12.6% |
| Revenue Department | 62 | 12.4% |
| Food and Civil Supplies | 51 | 10.2% |
| Public Transport Department | 50 | 10.0% |
| **Total** | **500** | **100.0%** |

---

## 3. Geographical Distribution across Districts

| District | Record Count | Percentage | Sample Localities |
| :--- | :---: | :---: | :--- |
| Bhopal | 97 | 19.4% | MP Nagar, Arera Colony, Kolar Road, Bairagarh, Karond |
| Indore | 89 | 17.8% | Vijay Nagar, Palasia, Rajwada, Bhanwarkuan, Rau |
| Gwalior | 72 | 14.4% | City Center, Lashkar, Morar, Thatipur, Hazira |
| Rewa | 55 | 11.0% | Bodbagh, Civil Lines, Dhirendra Nagar, Fort Area, Saman |
| Ujjain | 53 | 10.6% | Freeganj, Nanakheda, Mahakal Marg, Maksi Road, Rishi Nagar |
| Jabalpur | 53 | 10.6% | Madan Mahal, Wright Town, Napier Town, Adhartal, Ghamapur |
| Satna | 48 | 9.6% | Rajendra Nagar, Bharhut Nagar, Semariya Chowk, Maihar Road, Pateri |
| Sagar | 33 | 6.6% | Makronia, Civil Lines, Gopal Ganj, Cantt Area, Tili |
| **Total** | **500** | **100.0%** |

---

## 4. Underlying Root-Cause Distribution

| Root Cause ID | Classification Label | Complaint Count | Proportion |
| :--- | :--- | :---: | :---: |
| `RC_10` | Inadequate monitoring | 78 | 15.6% |
| `RC_01` | Inadequate maintenance | 63 | 12.6% |
| `RC_05` | Equipment failure | 54 | 10.8% |
| `RC_06` | Resource shortages | 52 | 10.4% |
| `RC_02` | Delayed administrative processing | 51 | 10.2% |
| `RC_04` | Poor quality inspection | 50 | 10.0% |
| `RC_09` | Contractor performance issues | 44 | 8.8% |
| `RC_08` | Communication failures | 42 | 8.4% |
| `RC_03` | Infrastructure deterioration | 35 | 7.0% |
| `RC_07` | Inefficient workflow | 31 | 6.2% |
| **Total** | | **500** | **100.0%** |

---

## 5. Grievance Status & Resolution Durations

| Status | Count | Percentage | Avg Resolution Time |
| :--- | :---: | :---: | :---: |
| **Resolved** | 282 | 56.4% | 17.74 days |
| **Pending** | 108 | 21.6% | N/A (unresolved) |
| **In Progress** | 60 | 12.0% | N/A (unresolved) |
| **Reopened** | 50 | 10.0% | 13.4 days |
| **Total** | **500** | **100.0%** | — |

---

## 6. Missing Value Analysis

| Field Name | Mandatory / Optional | Missing Count | Missing % |
| :--- | :---: | :---: | :---: |
| `grievance_id` | Mandatory | 0 | 0.0% |
| `complaint_text` | Mandatory | 0 | 0.0% |
| `department` | Mandatory | 0 | 0.0% |
| `category` | Mandatory | 0 | 0.0% |
| `district` | Mandatory | 0 | 0.0% |
| `locality` | Optional | 6 | 1.2% |
| `submission_date` | Mandatory | 0 | 0.0% |
| `resolution_date` | Optional | 168 | 33.6% |
| `status` | Mandatory | 0 | 0.0% |
| `resolution_remarks` | Optional | 129 | 25.8% |
| `is_repeat_complaint` | Mandatory | 0 | 0.0% |
| `root_cause_id` | Mandatory | 0 | 0.0% |
| `root_cause_label` | Mandatory | 0 | 0.0% |
| `cluster_id` | Mandatory | 0 | 0.0% |
| `source_type` | Optional | 11 | 2.2% |

---

## 7. Machine Learning Evaluation Compliance

- **No Information Leakage**: `model_input.csv` excludes `root_cause_id`, `root_cause_label`, and `cluster_id`.
- **Ground Truth Isolation**: `ground_truth.csv` contains exclusively `grievance_id`, `root_cause_id`, `root_cause_label`, `cluster_id`, and `is_repeat_complaint`.

---

## 8. Reproducibility & Regeneration

```bash
python scripts/generate_synthetic_data.py
python scripts/validate_synthetic_data.py
```

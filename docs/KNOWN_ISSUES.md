# Known Issues & Architectural Considerations
## Grievance Root-Cause Intelligence & Repeat-Complaint Prevention Platform (GRIP)

**Last Updated:** Phase 1 Completion  

---

## Active Architectural Considerations

| ID | Category | Description | Proposed Mitigation / Status |
| :--- | :--- | :--- | :--- |
| **KI-001** | AI/ML | Low text grievance descriptions (e.g. "pipe broken" with 2 words) lack semantic depth for high-confidence clustering. | Combine lexical/categorical features (`category`, `sub_category`, `ward`) with vector embeddings; enforce minimum confidence thresholds before hypothesis generation. |
| **KI-002** | Data Hygiene | Unstructured citizen names in free-text descriptions are harder to redact than standard Aadhaar/Phone regexes. | Implement combined regex + rule-based civic NER; provide auditor role with explicit PII unmasking audit logs. |
| **KI-003** | PostgreSQL | HNSW index build time on cold PostgreSQL instances without pre-warmed memory. | Set `maintenance_work_mem = 512MB` in database container configuration and construct index after initial bulk seed loading. |
| **KI-004** | Statistical Efficacy | External seasonal shocks (e.g., monsoon rain surges) can confound intervention pre/post comparisons. | Normalise target ward grievance counts against city-wide baseline non-intervened wards using Difference-in-Differences (DiD). |

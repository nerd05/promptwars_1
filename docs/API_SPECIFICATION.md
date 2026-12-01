# API Specification
## Grievance Root-Cause Intelligence & Repeat-Complaint Prevention Platform (GRIP)

**Document Version:** 1.0.0  
**Status:** Approved for Architectural Review  
**Framework:** FastAPI (Python 3.11+)  
**Base URL:** `/api/v1`  
**Security:** Bearer JWT Token  

---

## 1. Authentication & Common Conventions

### Standard Headers
```http
Authorization: Bearer <jwt_access_token>
Content-Type: application/json
Accept: application/json
```

### Standard Error Response Format
```json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "Grievance with ID 'a1b2c3d4-...' not found.",
    "details": {},
    "timestamp": "2026-11-30T17:45:00Z"
  }
}
```

---

## 2. Authentication & User Profile (`/auth`)

### `POST /api/v1/auth/login`
Authenticate administrative user and issue JWT bearer token.
- **Request Body**:
  ```json
  {
    "email": "nodal.water@city.gov.in",
    "password": "SecurePassword123!"
  }
  ```
- **Response `200 OK`**:
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer",
    "expires_in": 28800,
    "user": {
      "id": "u1a2b3c4-...",
      "email": "nodal.water@city.gov.in",
      "full_name": "Suresh Raman",
      "role": "NODAL_OFFICER",
      "department_id": "d1a2b3c4-...",
      "department_name": "Water Supply & Sewerage"
    }
  }
  ```

### `GET /api/v1/auth/me`
Retrieve currently logged-in user profile and permissions.
- **Response `200 OK`**: User profile object.

---

## 3. Grievances Ingestion & Semantic Search (`/grievances`)

### `POST /api/v1/grievances`
Submit a single citizen grievance with automatic synchronous PII sanitization.
- **RBAC**: `SuperAdmin`, `DepartmentHead`, `NodalOfficer`
- **Request Body**:
  ```json
  {
    "tracking_number": "WAT-2026-1049",
    "filing_date": "2026-11-28T09:30:00Z",
    "department_id": "d1a2b3c4-...",
    "category": "Water Supply",
    "sub_category": "Contaminated Water",
    "ward": "Ward 14",
    "zone": "South Zone",
    "geo_lat": 12.9716,
    "geo_lng": 77.5946,
    "raw_description": "Water from tap is muddy brown and smells foul since 3 days. My phone is 9876543210. Aadhaar 1234 5678 9012. Please fix urgently.",
    "citizen_identifier": "CITIZEN_9876543210"
  }
  ```
- **Response `201 Created`**:
  ```json
  {
    "id": "g1a2b3c4-...",
    "tracking_number": "WAT-2026-1049",
    "status": "SUBMITTED",
    "sanitized_description": "Water from tap is muddy brown and smells foul since 3 days. My phone is [REDACTED_PHONE]. Aadhaar [REDACTED_AADHAAR]. Please fix urgently.",
    "is_repeat": false,
    "created_at": "2026-11-28T09:30:01Z"
  }
  ```

### `POST /api/v1/grievances/bulk`
Bulk batch ingestion via CSV upload or multi-record JSON.
- **Content-Type**: `multipart/form-data` with file field `file` (CSV / XLSX), or `application/json`.
- **Response `202 Accepted`**:
  ```json
  {
    "batch_id": "b1a2b3c4-...",
    "records_submitted": 2500,
    "status": "PROCESSING",
    "estimated_seconds": 15
  }
  ```

### `GET /api/v1/grievances`
Retrieve paginated, filterable grievance records.
- **Query Parameters**:
  - `department_id` (UUID, optional)
  - `category` (string, optional)
  - `ward` (string, optional)
  - `status` (string, optional)
  - `is_repeat` (boolean, optional)
  - `start_date` (ISO date, optional)
  - `end_date` (ISO date, optional)
  - `page` (int, default: 1)
  - `page_size` (int, default: 50, max: 200)
- **Response `200 OK`**:
  ```json
  {
    "items": [
      {
        "id": "g1a2b3c4-...",
        "tracking_number": "WAT-2026-1049",
        "filing_date": "2026-11-28T09:30:00Z",
        "category": "Water Supply",
        "ward": "Ward 14",
        "status": "SUBMITTED",
        "sanitized_description": "Water from tap is muddy brown...",
        "is_repeat": true,
        "repeat_parent_id": "g0a1b2c3-..."
      }
    ],
    "total": 1420,
    "page": 1,
    "page_size": 50,
    "total_pages": 29
  }
  ```

### `GET /api/v1/grievances/{id}/similar`
Find semantically similar historical grievances using PostgreSQL `pgvector` HNSW cosine similarity.
- **Query Parameters**:
  - `threshold` (float, default: `0.75`, range: `0.50` - `1.00`)
  - `limit` (int, default: `10`, max: `50`)
- **Response `200 OK`**:
  ```json
  {
    "query_grievance_id": "g1a2b3c4-...",
    "threshold": 0.75,
    "similar_grievances": [
      {
        "grievance_id": "g0a1b2c3-...",
        "tracking_number": "WAT-2026-0812",
        "filing_date": "2026-11-10T14:15:00Z",
        "ward": "Ward 14",
        "sanitized_description": "Dirty turbid water supply reported near cross 4...",
        "status": "RESOLVED",
        "cosine_similarity": 0.892,
        "is_likely_repeat": true
      }
    ]
  }
  ```

---

## 4. Semantic Clusters (`/clusters`)

### `POST /api/v1/clusters/generate`
Trigger unsupervised clustering over a target department and time horizon.
- **Request Body**:
  ```json
  {
    "department_id": "d1a2b3c4-...",
    "lookback_days": 60,
    "similarity_threshold": 0.78,
    "min_cluster_size": 5
  }
  ```
- **Response `200 OK`**:
  ```json
  {
    "clusters_generated": 8,
    "grievances_clustered": 340,
    "noise_count": 42
  }
  ```

### `GET /api/v1/clusters`
Retrieve discovered complaint clusters.
- **Query Parameters**: `department_id`, `status`, `min_recurrence_score`.
- **Response `200 OK`**:
  ```json
  {
    "clusters": [
      {
        "id": "c1a2b3c4-...",
        "title": "Chronic Low Water Pressure & Murky Supply",
        "department_id": "d1a2b3c4-...",
        "category": "Water Supply",
        "size": 78,
        "recurrence_score": 0.64,
        "top_keywords": ["turbid", "pressure", "booster pump", "valve 4b", "morning"],
        "status": "ACTIVE",
        "created_at": "2026-11-29T10:00:00Z"
      }
    ]
  }
  ```

### `GET /api/v1/clusters/{id}`
Retrieve full details, member grievances, and centroid representation.

---

## 5. Root-Cause Hypotheses & Human Review (`/hypotheses`)

### `GET /api/v1/hypotheses`
List evidence-backed root-cause hypotheses pending review or action.
- **Query Parameters**: `cluster_id`, `status` (`PENDING_REVIEW`, `APPROVED`, `MODIFIED`, `REJECTED`), `cause_category`.
- **Response `200 OK`**:
  ```json
  {
    "hypotheses": [
      {
        "id": "h1a2b3c4-...",
        "cluster_id": "c1a2b3c4-...",
        "title": "Defective Gate Valve at Station 4B Causing Siphonage Contamination",
        "cause_category": "INFRASTRUCTURE_FAILURE",
        "confidence_score": 0.88,
        "statistical_support": {
          "sample_size": 78,
          "repeat_complaint_pct": 64.1,
          "odds_ratio": 4.82,
          "p_value": 0.0004
        },
        "evidence_citations": [
          {
            "grievance_id": "g1a2b3c4-...",
            "tracking_number": "WAT-2026-0812",
            "filing_date": "2026-11-10",
            "snippet": "Dirty turbid water supply reported near cross 4..."
          }
        ],
        "status": "PENDING_REVIEW",
        "created_at": "2026-11-29T10:15:00Z"
      }
    ]
  }
  ```

### `POST /api/v1/hypotheses/{id}/review`
Submit a human review decision (Approve / Modify / Reject).
- **RBAC**: `DepartmentHead`, `NodalOfficer`, `SuperAdmin`
- **Request Body**:
  ```json
  {
    "decision": "APPROVED",
    "cause_category_override": null,
    "review_notes": "Field inspection confirmed gate valve 4B has ruptured packing gland causing negative pressure siphonage during pump shutoff."
  }
  ```
- **Response `200 OK`**:
  ```json
  {
    "id": "h1a2b3c4-...",
    "status": "APPROVED",
    "reviewed_by": "Suresh Raman",
    "reviewed_at": "2026-11-30T10:30:00Z"
  }
  ```

---

## 6. Preventive Interventions & Efficacy Tracking (`/interventions`)

### `POST /api/v1/interventions`
Register a concrete preventive action addressing an approved root cause.
- **Request Body**:
  ```json
  {
    "root_cause_id": "h1a2b3c4-...",
    "title": "Replacement of Gate Valve 4B & Sub-line Flushing",
    "description": "Full replacement of aged cast-iron valve with resilient seated gate valve and high-velocity flushing of downstream distribution grid.",
    "intervention_type": "INFRASTRUCTURE_REPAIR",
    "target_department_id": "d1a2b3c4-...",
    "target_ward": "Ward 14",
    "target_category": "Water Supply",
    "implementation_date": "2026-12-05",
    "expected_effect_window_days": 60
  }
  ```
- **Response `201 Created`**: Returns created intervention record with `status: "PLANNED"`.

### `PATCH /api/v1/interventions/{id}/status`
Update execution status (`PLANNED` $\rightarrow$ `IN_PROGRESS` $\rightarrow$ `COMPLETED`).
- **Request Body**:
  ```json
  {
    "status": "COMPLETED",
    "completion_date": "2026-12-08"
  }
  ```

### `GET /api/v1/interventions/{id}/evaluation`
Fetch automated closed-loop Interrupted Time Series efficacy analysis and time series comparison data points.
- **Response `200 OK`**:
  ```json
  {
    "intervention_id": "i1a2b3c4-...",
    "status": "COMPLETED",
    "implementation_date": "2026-12-08",
    "evaluation": {
      "pre_window_days": 60,
      "post_window_days": 60,
      "pre_grievance_count": 86,
      "post_grievance_count": 18,
      "volume_change_pct": -79.07,
      "pre_repeat_count": 55,
      "post_repeat_count": 4,
      "repeat_change_pct": -92.73,
      "efficacy_status": "EFFECTIVE",
      "p_value": 0.0001,
      "level_shift_beta": -1.13,
      "daily_run_chart": [
        {"day": -60, "date": "2026-10-09", "count": 2, "is_repeat": 1, "phase": "PRE"},
        {"day": 0, "date": "2026-12-08", "count": 1, "is_repeat": 0, "phase": "INTERVENTION"},
        {"day": 30, "date": "2027-01-07", "count": 0, "is_repeat": 0, "phase": "POST"}
      ]
    }
  }
  ```

---

## 7. Executive Analytics & Dashboard (`/analytics`)

### `GET /api/v1/analytics/overview`
Summary statistics for executive overview.
- **Response `200 OK`**:
  ```json
  {
    "total_grievances_analyzed": 14250,
    "repeat_complaint_rate_pct": 34.2,
    "chronic_clusters_count": 12,
    "hypotheses_validated_count": 9,
    "active_interventions_count": 5,
    "interventions_effective_pct": 80.0
  }
  ```

### `GET /api/v1/analytics/recurrence-trend`
Time series volume of total complaints vs repeat complaints grouped by day/week.

### `GET /api/v1/analytics/ward-breakdown`
Ward/zone ranking by repeat complaint proportion and average resolution bounce-back rate.

---

## 8. Audit Trail (`/audit`)

### `GET /api/v1/audit/events`
Fetch immutable audit events (RBAC: `Auditor`, `SuperAdmin`).
- **Query Parameters**: `entity_type`, `action`, `actor_id`, `page`, `page_size`.

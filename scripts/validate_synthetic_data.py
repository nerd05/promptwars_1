#!/usr/bin/env python3
"""
Synthetic Grievance Dataset Validator
Validates schema integrity, date consistency, label separation, and statistical distribution.
"""

import sys
import json
from pathlib import Path
import pandas as pd
import numpy as np

DATA_DIR = Path("data/synthetic")

def run_validation():
    print("=" * 60)
    print("RUNNING SYNTHETIC DATASET VALIDATION")
    print("=" * 60)

    model_input_file = DATA_DIR / "model_input.csv"
    ground_truth_file = DATA_DIR / "ground_truth.csv"
    excel_file = DATA_DIR / "complete_dataset.xlsx"
    metadata_file = DATA_DIR / "generation_metadata.json"
    dict_file = DATA_DIR / "data_dictionary.md"
    quality_file = DATA_DIR / "dataset_quality_report.md"

    # 1. File existence
    for fpath in [model_input_file, ground_truth_file, excel_file, metadata_file, dict_file, quality_file]:
        assert fpath.exists(), f"Missing {fpath}"
    print("[PASS] Gate 1: All 6 expected dataset and documentation files exist.")

    df_model = pd.read_csv(model_input_file)
    df_truth = pd.read_csv(ground_truth_file)
    df_full = pd.read_excel(excel_file, sheet_name="Synthetic_Grievances")
    xl = pd.ExcelFile(excel_file)
    assert "Metadata_Disclaimer" in xl.sheet_names, "Missing Metadata_Disclaimer sheet in complete_dataset.xlsx!"
    df_disclaimer = pd.read_excel(excel_file, sheet_name="Metadata_Disclaimer")

    # 2. Record count checks
    assert len(df_model) == 500, f"Expected 500 in model_input, got {len(df_model)}"
    assert len(df_truth) == 500, f"Expected 500 in ground_truth, got {len(df_truth)}"
    assert len(df_full) == 500, f"Expected 500 in complete_dataset, got {len(df_full)}"
    print("[PASS] Gate 2: Record count check: Exactly 500 records across all formats.")

    # 3. Unique Grievance IDs and non-duplicated complaint descriptions
    assert df_model["grievance_id"].nunique() == 500, "Duplicate IDs in model_input!"
    assert df_truth["grievance_id"].nunique() == 500, "Duplicate IDs in ground_truth!"
    assert df_full["grievance_id"].nunique() == 500, "Duplicate IDs in complete_dataset!"
    assert (df_model["grievance_id"] == df_truth["grievance_id"]).all(), "Grievance IDs do not align between model_input and ground_truth!"
    assert (df_model["grievance_id"] == df_full["grievance_id"]).all(), "Grievance IDs do not align with complete_dataset!"
    dup_texts = int(df_full["complaint_text"].duplicated().sum())
    assert dup_texts == 0, f"Found {dup_texts} exact duplicate complaint_text entries!"
    print("[PASS] Gate 3: Unique ID & text uniqueness check: 500 unique grievance_ids and 0 duplicate complaint texts.")

    # 4. Critical ML evaluation separation check
    prohibited_in_model = ["root_cause_id", "root_cause_label", "cluster_id"]
    for col in prohibited_in_model:
        assert col not in df_model.columns, f"CRITICAL LEAK: '{col}' found in model_input.csv!"
    expected_model_cols = [
        "grievance_id", "complaint_text", "department", "category", "district",
        "locality", "submission_date", "resolution_date", "status",
        "resolution_remarks", "is_repeat_complaint", "source_type"
    ]
    assert list(df_model.columns) == expected_model_cols, f"Mismatch in model_input columns: {df_model.columns}"
    assert (df_model["is_repeat_complaint"] == df_truth["is_repeat_complaint"]).all(), "is_repeat_complaint mismatch between model_input and ground_truth!"
    print(f"[PASS] Gate 4: ML Separation check: {prohibited_in_model} strictly excluded from model_input.csv.")

    # 5. Ground truth required columns and alignment
    expected_truth_cols = ["grievance_id", "root_cause_id", "root_cause_label", "cluster_id", "is_repeat_complaint"]
    assert list(df_truth.columns) == expected_truth_cols, f"Mismatch in ground_truth columns: {df_truth.columns}"
    for col in expected_truth_cols:
        assert (df_truth[col] == df_full[col]).all(), f"Mismatch in ground_truth column '{col}' vs complete_dataset.xlsx!"
    print(f"[PASS] Gate 5: Ground truth columns & alignment check: Perfectly matches {expected_truth_cols}.")

    # 6. Temporal validation (Dates range, sequence, and status consistency)
    df_full["sub_dt"] = pd.to_datetime(df_full["submission_date"], format="%Y-%m-%d", errors="raise")
    min_date = pd.to_datetime("2024-01-01")
    max_date = pd.to_datetime("2026-11-30")

    assert (df_full["sub_dt"] >= min_date).all(), "Submission date prior to Jan 2024 found!"
    assert (df_full["sub_dt"] <= max_date).all(), "Submission date past Nov 2026 found!"

    # Resolved / Reopened must have resolution_date >= submission_date; Pending / In Progress must be null
    for st in ["Resolved", "Reopened"]:
        sub = df_full[df_full["status"] == st]
        assert sub["resolution_date"].notnull().all(), f"Null resolution_date found for status '{st}'!"
    for st in ["Pending", "In Progress"]:
        sub = df_full[df_full["status"] == st]
        assert sub["resolution_date"].isnull().all(), f"Unexpected non-null resolution_date found for status '{st}'!"

    resolved_mask = df_full["resolution_date"].notnull()
    df_resolved = df_full[resolved_mask].copy()
    df_resolved["res_dt"] = pd.to_datetime(df_resolved["resolution_date"], format="%Y-%m-%d", errors="raise")

    date_diff = (df_resolved["res_dt"] - df_resolved["sub_dt"]).dt.days
    invalid_resolutions = df_resolved[date_diff < 0]
    assert len(invalid_resolutions) == 0, f"Found {len(invalid_resolutions)} records where resolution_date < submission_date!"
    print(f"[PASS] Gate 6: Temporal validation: All submission dates in [2024-01-01, 2026-11-30]; {len(df_resolved)} resolution dates >= submission_date (range: {date_diff.min()} to {date_diff.max()} days).")

    # 7. Root-cause label to ID integrity
    root_cause_map = {
        "RC_01": "Inadequate maintenance",
        "RC_02": "Delayed administrative processing",
        "RC_03": "Infrastructure deterioration",
        "RC_04": "Poor quality inspection",
        "RC_05": "Equipment failure",
        "RC_06": "Resource shortages",
        "RC_07": "Inefficient workflow",
        "RC_08": "Communication failures",
        "RC_09": "Contractor performance issues",
        "RC_10": "Inadequate monitoring"
    }
    assert set(df_full["root_cause_id"].unique()) == set(root_cause_map.keys()), "Not all 10 root_cause_ids represented!"
    for rc_id, expected_label in root_cause_map.items():
        subset = df_full[df_full["root_cause_id"] == rc_id]
        assert (subset["root_cause_label"] == expected_label).all(), f"Label mismatch for root cause {rc_id}!"
    print("[PASS] Gate 7: Root-cause mapping integrity: 100% concordance across all 10 categories.")

    # 8. Repeat complaints distribution & cluster relationships
    repeat_count = int(df_full["is_repeat_complaint"].sum())
    repeat_pct = (repeat_count / len(df_full)) * 100
    assert 35.0 <= repeat_pct <= 45.0, f"Repeat complaint percentage {repeat_pct:.2f}% outside target range (35% - 45%)!"

    isolated_repeats = df_full[df_full["cluster_id"].str.startswith("CLUST_ISOLATED") & df_full["is_repeat_complaint"]]
    assert len(isolated_repeats) == 0, f"Found {len(isolated_repeats)} isolated complaints marked as repeat!"

    clustered = df_full[~df_full["cluster_id"].str.startswith("CLUST_ISOLATED")]
    for cid, grp in clustered.groupby("cluster_id"):
        non_rep = grp[~grp["is_repeat_complaint"]]
        rep = grp[grp["is_repeat_complaint"]]
        assert len(non_rep) >= 1, f"Cluster {cid} has no initial non-repeat complaint!"
        assert rep["sub_dt"].min() >= non_rep["sub_dt"].min(), f"Cluster {cid} has repeat complaint earlier than initial complaint!"
    print(f"[PASS] Gate 8: Repeat complaint relationships: {repeat_count} repeats ({repeat_pct:.2f}%), 0 isolated repeats, chronological order verified across {clustered['cluster_id'].nunique()} clusters.")

    # 9. Departments, Districts, Localities and Categories Coverage
    expected_depts = {
        "Public Health Engineering",
        "Public Works Department",
        "Electricity Department",
        "Municipal Corporation",
        "Social Welfare Department",
        "Food and Civil Supplies",
        "Revenue Department",
        "Public Transport Department"
    }
    actual_depts = set(df_full["department"].unique())
    assert actual_depts == expected_depts, f"Department set mismatch: {actual_depts ^ expected_depts}"

    district_localities = {
        "Bhopal": {"MP Nagar", "Arera Colony", "Kolar Road", "Bairagarh", "Karond", "Hoshangabad Road", "TT Nagar", "Shahpura", "Ayodhya Nagar"},
        "Indore": {"Vijay Nagar", "Palasia", "Rajwada", "Bhanwarkuan", "Rau", "Sudama Nagar", "Scheme 54", "Annapurna", "Pardesipura"},
        "Jabalpur": {"Madan Mahal", "Wright Town", "Napier Town", "Adhartal", "Ghamapur", "Gorakhpur", "Ranjhi", "Civil Lines"},
        "Gwalior": {"City Center", "Lashkar", "Morar", "Thatipur", "Hazira", "Maharaj Bada", "Pinto Park", "Deen Dayal Nagar"},
        "Ujjain": {"Freeganj", "Nanakheda", "Mahakal Marg", "Maksi Road", "Rishi Nagar", "Seti Nagar", "Agar Road", "Dewas Gate"},
        "Sagar": {"Makronia", "Civil Lines", "Gopal Ganj", "Cantt Area", "Tili", "Rajghat Road", "Bina Road", "Sanodha"},
        "Rewa": {"Bodbagh", "Civil Lines", "Dhirendra Nagar", "Fort Area", "Saman", "Nehru Nagar", "Kothi Compound", "Ratahara"},
        "Satna": {"Rajendra Nagar", "Bharhut Nagar", "Semariya Chowk", "Maihar Road", "Pateri", "Dhavari", "Mukhtiyar Ganj", "Kripalpur"},
    }
    actual_districts = set(df_full["district"].unique())
    assert actual_districts == set(district_localities.keys()), f"District set mismatch: {actual_districts ^ set(district_localities.keys())}"

    for _, row in df_full[df_full["locality"].notnull()].iterrows():
        assert row["locality"] in district_localities[row["district"]], f"Locality '{row['locality']}' invalid for district '{row['district']}'!"
    assert (df_full["category"].astype(str).str.strip().str.len() > 0).all(), "Empty category found!"
    print("[PASS] Gate 9: Geographical, Departmental & Category coverage: All 8 departments, 8 districts, valid localities, and categories verified.")

    # 10. Status distribution
    status_counts = df_full["status"].value_counts().to_dict()
    assert set(status_counts.keys()) == {"Resolved", "Pending", "In Progress", "Reopened"}
    print(f"[PASS] Gate 10: Status distribution: {status_counts}")

    # 11. Missing values check & metadata consistency
    missing_summary = {k: int(v) for k, v in df_full.isnull().sum().items() if k != "sub_dt"}
    mandatory_fields = ["grievance_id", "complaint_text", "department", "category", "district", "submission_date", "status", "is_repeat_complaint", "root_cause_id", "root_cause_label", "cluster_id"]
    for mf in mandatory_fields:
        assert missing_summary[mf] == 0, f"Mandatory field '{mf}' has {missing_summary[mf]} missing values!"

    with open(metadata_file, "r", encoding="utf-8") as f:
        meta = json.load(f)
    assert meta.get("missing_values") == missing_summary, "Missing value stats in generation_metadata.json do not match dataset!"
    print(f"[PASS] Gate 11: Missing value summary verified: resolution_date={missing_summary['resolution_date']}, resolution_remarks={missing_summary['resolution_remarks']}, locality={missing_summary['locality']}, source_type={missing_summary['source_type']}; 0 missing in all {len(mandatory_fields)} mandatory fields.")

    # 12. Synthetic disclaimer verification across metadata, Excel, and data dictionary
    assert meta.get("is_synthetic") is True and "synthetic_disclaimer" in meta, "Missing synthetic disclaimer in metadata!"
    disclaimer_dict = dict(zip(df_disclaimer["field"], df_disclaimer["value"]))
    assert disclaimer_dict.get("is_synthetic") in (True, "True"), "Missing is_synthetic=True in Excel Metadata_Disclaimer!"
    assert "SYNTHETIC DATA DISCLAIMER" in dict_file.read_text(encoding="utf-8"), "Missing synthetic disclaimer in data_dictionary.md!"
    print("[PASS] Gate 12: Synthetic data marking verified across metadata JSON, Excel Metadata_Disclaimer sheet, and data dictionary.")

    print("=" * 60)
    print("ALL 12 VALIDATION GATES PASSED SUCCESSFULLY!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    success = run_validation()
    sys.exit(0 if success else 1)

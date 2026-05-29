"""
Project  : Knowledge, Awareness and Attitudes of Clinical Medical Students at Omdurman Islamic University Toward Risk Factors and Preventive Measures of Cholera in Sudan – 2025
Script   : Data Cleaning & Recoding
Author   : Abdulrahman Sirelkhatim
Date     : October 2025
Input    : 1_data/raw/raw_data.xlsx
Output   : 1_data/cleaned/cleaned_data.xlsx
"""

import pandas as pd
import re
import unicodedata
from pathlib import Path

RAW_PATH = Path("1_data/raw/raw_data.xlsx")
OUTPUT_PATH = Path("1_data/cleaned/cleaned_data.xlsx")


def clean_string(s):
    """Normalize unicode, strip zero-width characters and non-breaking spaces."""
    if pd.isna(s):
        return s
    s = str(s)
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"[\u200B\u200C\u200D\uFEFF]", "", s)
    s = s.replace("\xa0", " ")
    return s.strip()


def tidy_colname(name):
    """Lowercase, replace punctuation with spaces, collapse to underscores."""
    if pd.isna(name):
        return name
    s = clean_string(name).lower()
    s = re.sub(r"[^\w\s]", " ", s)
    s = re.sub(r"\s+", "_", s).strip("_")
    return s


def split_checkbox_to_indicators(df, col, sep_regex=r"[;,|]\s*|\n"):
    """Expand a multi-select column into one binary indicator column per option."""
    if col not in df.columns:
        return []
    lists = (
        df[col]
        .astype(str)
        .fillna("")
        .apply(
            lambda x: [
                clean_string(i) for i in re.split(sep_regex, x) if clean_string(i)
            ]
        )
    )
    options = sorted({opt for sub in lists for opt in sub})
    new_cols = []
    for opt in options:
        if opt.lower() in ["", "nan", "none", "other:", "other"]:
            continue
        col_name = f"{col}__{re.sub(r'[^\w\s]', ' ', opt.lower()).strip()}"
        col_name = re.sub(r"\s+", "_", col_name).strip("_")
        df[col_name] = lists.apply(lambda opts: 1 if opt in opts else 0)
        new_cols.append(col_name)
    return new_cols


def likert_to_numeric(series):
    """Map Likert text responses to 1–5 integers."""
    mapping = {
        "strongly agree": 5,
        "agree": 4,
        "neutral": 3,
        "neither agree nor disagree": 3,
        "disagree": 2,
        "strongly disagree": 1,
        "true": 1,
        "false": 0,
        "don't know": 0,
        "dont know": 0,
    }
    s = series.astype(str).str.strip().str.lower()
    mapped = s.map(mapping)
    return mapped.fillna(pd.to_numeric(s, errors="coerce"))


df = pd.read_excel(RAW_PATH, dtype=object)

df.columns = [tidy_colname(c) for c in df.columns]
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].apply(clean_string)

# Rename columns to interpretable English names
rename_map = {
    "gender": "gender",
    "age": "age",
    "academic_year": "academic_year",
    "residency": "residence",
    "main_sources_of_your_knowledge_about_cholera": "sources",
    "cholera_is_primarily_transmitted_by_ingestion_of_water_contaminated_with_vibrio_cholerae": "know_transmission_water",
    "eating_food_washed_with_contaminated_water_and_poor_sanitation_open_defecation_can_transmit_cholera": "know_transmission_food_sanitation",
    "person_to_person_contact_e_g_touching_is_a_primary_route_of_cholera_transmission": "know_person_to_person",
    "overcrowding_e_g_displacement_camps_can_facilitate_outbreaks": "know_overcrowding",
    "boiling_water_for_1_minute_kills_v_cholerae": "know_boiling",
    "key_symptoms_select_all_that_apply": "symptoms_multi",
    "signs_of_severe_dehydration_select_all_that_apply": "severe_dehydration_multi",
    "effective_prevention_strategies_select_all_that_apply": "prevention_multi",
    "isolation_reporting_suspected_cases_should_be_reported_promptly_to_public_health_authorities": "reporting",
    "antibiotics_alone_are_sufficient_to_cure_cholera_without_oral_or_iv_rehydration": "att_antibiotics_only",
    "oral_cholera_vaccines_ocvs_are_unsafe_to_use_during_outbreaks": "att_ocv_unsafe",
    "i_feel_confident_that_i_can_promptly_recognize_moderate_to_severe_dehydration": "att_confident_recognize_dehydration",
    "i_am_confident_in_preparing_and_administering_ors_correctly": "att_confident_ors",
    "i_am_willing_to_counsel_families_on_safe_water_sanitation_and_hygiene_wash": "att_willing_counsel",
    "healthcare_workers_should_model_strict_hand_hygiene_during_outbreaks": "att_hw_hand_hygiene",
    "clear_communication_help_reduce_stigma_in_affected_communities": "att_clear_comm",
    "if_i_encounter_a_suspected_case_i_would_immediately_assess_dehydration": "att_assess_dehydration",
    "i_would_prioritize_oral_rehydration_solution_ors_and_intravenous_iv_fluids_over_antibiotics_initially": "att_prioritize_ors",
    "what_are_the_biggest_barriers_you_foresee_in_cholera_prevention_and_control_at_oiu_teaching_facilities_or_community_sites_select_up_to_3": "barriers_multi",
}
for old, new in rename_map.items():
    if old in df.columns and old != new:
        df.rename(columns={old: new}, inplace=True)

# Expand multi-select columns into binary indicators
APPROVED_BARRIERS = {
    "barriers_multi__limited_clean_water",
    "barriers_multi__inadequate_infection_prevention_and_control_ipc_supplies",
    "barriers_multi__overcrowding",
    "barriers_multi__misinformation_stigma",
    "barriers_multi__training_gaps",
    "barriers_multi__unclear_reporting_pathways",
    "barriers_multi__vaccine_access",
}

APPROVED_SOURCES = {
    "sources__lectures",
    "sources__clinical_rotations",
    "sources__who_ministry_guidelines",
    "sources__social_media",
    "sources__news_media",
}

for col in [
    "sources",
    "symptoms_multi",
    "severe_dehydration_multi",
    "prevention_multi",
    "barriers_multi",
]:
    if col not in df.columns:
        continue
    new_cols = split_checkbox_to_indicators(df, col)

    if col == "barriers_multi":
        df["barriers_multi__other"] = 0
        cols_to_drop = []
        for c in new_cols:
            if c not in APPROVED_BARRIERS:
                df["barriers_multi__other"] |= df[c].astype(int)
                cols_to_drop.append(c)
        df.drop(columns=cols_to_drop, inplace=True, errors="ignore")

    if col == "sources":
        df["sources__other"] = 0
        cols_to_drop = []
        for c in new_cols:
            if c not in APPROVED_SOURCES:
                df["sources__other"] |= df[c].astype(int)
                cols_to_drop.append(c)
        df.drop(columns=cols_to_drop, inplace=True, errors="ignore")

# Map Likert attitude items to numeric
att_cols = [
    c
    for c in df.columns
    if c.startswith("att_") or "confidence" in c or "willing" in c or "priority" in c
]
for col in att_cols:
    if col in df.columns:
        df[col + "_num"] = likert_to_numeric(df[col])

# Recode True/False knowledge items to binary (1 = correct, 0 = incorrect/unknown)
know_cols = [c for c in df.columns if c.startswith("know_")]
for col in know_cols:
    df[col + "_bin"] = (
        df[col]
        .astype(str)
        .str.lower()
        .map(
            {
                "true": 1,
                "t": 1,
                "yes": 1,
                "1": 1,
                "false": 0,
                "f": 0,
                "no": 0,
                "don't know": 0,
                "dont know": 0,
                "nan": pd.NA,
            }
        )
    )

# Invert person-to-person item: correct answer is False (cholera is NOT primarily person-to-person)
if "know_person_to_person_bin" in df.columns:
    df["know_person_to_person_bin"] = 1 - df["know_person_to_person_bin"]

# Composite scores
know_bin_cols = [c for c in df.columns if c.endswith("_bin") and c.startswith("know_")]
if know_bin_cols:
    df["knowledge_score_raw"] = df[know_bin_cols].sum(axis=1, skipna=True)
    df["knowledge_pct"] = df["knowledge_score_raw"] / len(know_bin_cols) * 100

att_num_cols = [c for c in df.columns if c.endswith("_num") and c.startswith("att_")]
if att_num_cols:
    df["attitude_mean"] = (
        df[att_num_cols].apply(pd.to_numeric, errors="coerce").mean(axis=1)
    )

if "age" in df.columns:
    df["age"] = pd.to_numeric(df["age"], errors="coerce")

df.to_excel(OUTPUT_PATH, index=False)
print(f"Saved: {OUTPUT_PATH}")
print(f"Shape: {df.shape[0]} rows × {df.shape[1]} columns")

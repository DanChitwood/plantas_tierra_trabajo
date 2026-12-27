#!/usr/bin/env python3
"""
Unified ENADID 2023 TMIGRANTE dataset preparation pipeline for FIGURE3.

Run from ./scripts/:
    python 0_prepare_datasets.py

Inputs (relative to ./scripts/):
    ../data/base_datos_enadid23_csv/TMIGRANTE.csv

Outputs (relative to ./scripts/):
    ../outputs/datasets/0_weighted_TMIGRANTE_ENADID23_English.csv
    ../outputs/datasets/1_summarized_TMIGRANTE.csv
    ../outputs/datasets/2_sankey_ready_TMIGRANTE.csv
"""

from pathlib import Path
import pandas as pd


# ============================================================
# PATHS (RELATIVE TO ./scripts/)
# ============================================================

SCRIPTS_DIR = Path(__file__).resolve().parent
DATA_DIR = SCRIPTS_DIR / ".." / "data"
OUTPUTS_ROOT = SCRIPTS_DIR / ".." / "outputs"
DATASETS_DIR = OUTPUTS_ROOT / "datasets"
FIGURES_DIR = OUTPUTS_ROOT / "figures"

INPUT_FILE = DATA_DIR / "base_datos_enadid23_csv" / "TMIGRANTE.csv"
WEIGHTED_OUT = DATASETS_DIR / "0_weighted_TMIGRANTE_ENADID23_English.csv"
SUMMARIZED_OUT = DATASETS_DIR / "1_summarized_TMIGRANTE.csv"
SANKEY_OUT = DATASETS_DIR / "2_sankey_ready_TMIGRANTE.csv"

WEIGHT_CANDIDATES = (
    "fac_hog",
    "FAC_HOG",
    "fav_hog",
    "FAV_HOG",
)


# ============================================================
# COLUMN NAMES & CODE CATALOGS
# ============================================================

COLUMN_NAMES = {
    "upm": "primary_sampling_unit",
    "viv_sel": "selected_dwelling_number",
    "hogar": "household_number",
    "n_ren": "person_line_number",
    "llave_mig": "migrant_record_id",
    "llave_per": "person_id",
    "llave_hog": "household_id",
    "llave_viv": "dwelling_id",
    "ent": "interview_state_code",
    "tam_loc": "locality_size_code",
    "p4_4": "migrant_residence_status_code",
    "p4_5": "birthplace_type_code",
    "p4_5c": "birthplace_code",
    "p4_6": "migrant_sex_code",
    "p4_7": "relationship_to_household_code",
    "p4_7c": "other_relationship_code",
    "p4_8": "age_at_emigration_years",
    "p4_9": "origin_location_type_code",
    "p4_9c": "mexican_origin_state_code",
    "p4_10_1": "emigration_month_code",
    "p4_10_2": "emigration_year",
    "p4_11": "destination_country_type_code",
    "p4_11c": "destination_country_code",
    "p4_12": "initial_us_destination_category_code",
    "p4_12c": "initial_us_destination_state_code",
    "p4_13": "emigration_document_code",
    "p4_14": "emigration_reason_code",
    "p4_14c": "other_emigration_reason_code",
    "p4_15": "current_residence_country_type_code",
    "p4_15c": "current_residence_country_code",
    "p4_16": "current_us_residence_category_code",
    "p4_16c": "current_us_residence_state_code",
    "p4_17": "residence_before_return_type_code",
    "p4_17c": "residence_before_return_code",
    "p4_18_1": "return_month_code",
    "p4_18_2": "return_year",
    "p4_19": "return_reason_code",
    "p4_19c": "other_return_reason_code",
    "p4_20_1": "currently_in_household_code",
    "p4_20_2": "sdem_person_line_number",
    "fac_hog": "household_expansion_factor",
    "t_loc_ur": "urban_rural_locality_code",
    "t_loc_ag1": "locality_size_group_code",
    "p4_8_ag1": "age_at_emigration_5year_group_code",
    "p4_8_ag2": "age_at_emigration_broad_group_code",
    "doc_mig": "emigration_document_status_code",
    "cond_resid": "return_status_code",
    "tpo_mig": "migration_duration_months_code",
    "tpo_mig_ag": "migration_duration_group_code",
    "estrato": "sociodemographic_stratum_code",
    "est_dis": "sampling_stratum_code",
    "upm_dis": "design_sampling_unit_code",
}

MEXICAN_STATES = {
    "001": "Aguascalientes",
    "002": "Baja California",
    "003": "Baja California Sur",
    "004": "Campeche",
    "005": "Coahuila de Zaragoza",
    "006": "Colima",
    "007": "Chiapas",
    "008": "Chihuahua",
    "009": "Ciudad de México",
    "010": "Durango",
    "011": "Guanajuato",
    "012": "Guerrero",
    "013": "Hidalgo",
    "014": "Jalisco",
    "015": "Estado de México",
    "016": "Michoacán de Ocampo",
    "017": "Morelos",
    "018": "Nayarit",
    "019": "Nuevo León",
    "020": "Oaxaca",
    "021": "Puebla",
    "022": "Querétaro",
    "023": "Quintana Roo",
    "024": "San Luis Potosí",
    "025": "Sinaloa",
    "026": "Sonora",
    "027": "Tabasco",
    "028": "Tamaulipas",
    "029": "Tlaxcala",
    "030": "Veracruz de Ignacio de la Llave",
    "031": "Yucatán",
    "032": "Zacatecas",
    "997": "Entidad federativa no especificada",
}

US_STATES = {
    "01": "California",
    "02": "Texas",
    "03": "Illinois",
    "04": "Arizona",
    "05": "New York",
    "06": "Florida",
    "07": "Alabama",
    "08": "Alaska",
    "09": "Arkansas",
    "10": "North Carolina",
    "11": "South Carolina",
    "12": "Colorado",
    "13": "Connecticut",
    "14": "North Dakota",
    "15": "South Dakota",
    "16": "Delaware",
    "17": "Georgia",
    "18": "Hawaii",
    "19": "Idaho",
    "20": "Indiana",
    "21": "Iowa",
    "22": "Kansas",
    "23": "Kentucky",
    "24": "Louisiana",
    "26": "Maryland",
    "27": "Massachusetts",
    "28": "Michigan",
    "29": "Minnesota",
    "30": "Mississippi",
    "31": "Missouri",
    "32": "Montana",
    "33": "Nebraska",
    "34": "Nevada",
    "36": "New Jersey",
    "37": "New Mexico",
    "38": "Ohio",
    "39": "Oklahoma",
    "40": "Oregon",
    "41": "Pennsylvania",
    "42": "Rhode Island",
    "43": "Tennessee",
    "44": "Utah",
    "45": "Vermont",
    "46": "Virginia",
    "48": "Washington",
    "49": "Wisconsin",
    "50": "Wyoming",
    "99": "Estado de EUA no especificado",
}

INITIAL_US_DESTINATION_CATEGORIES = {
    "1": "California",
    "2": "Texas",
    "3": "Florida",
    "4": "Arizona",
    "5": "New York",
    "6": "Illinois",
    "7": "Other state",
}

DESTINATION_COUNTRY_TYPE = {
    "1": "United States",
    "2": "Other country",
}

EMIGRATION_DOCUMENTS = {
    "1": "Permission to reside",
    "2": "Permission to work / Green card",
    "3": "Tourist visa",
    "4": "Student visa",
    "5": "U.S. citizen",
    "6": "Other document",
    "7": "No document",
    "8": "Does not know",
}

SEX_LABELS = {
    "1": "Male",
    "2": "Female",
}

MONTHS = {
    "01": "January",
    "02": "February",
    "03": "March",
    "04": "April",
    "05": "May",
    "06": "June",
    "07": "July",
    "08": "August",
    "09": "September",
    "10": "October",
    "11": "November",
    "12": "December",
    "99": "Unknown / not specified",
}

LABEL_MAPPINGS = {
    "mexican_origin_state_code": MEXICAN_STATES,
    "initial_us_destination_state_code": US_STATES,
    "current_us_residence_state_code": US_STATES,
    "initial_us_destination_category_code": INITIAL_US_DESTINATION_CATEGORIES,
    "destination_country_type_code": DESTINATION_COUNTRY_TYPE,
    "emigration_document_code": EMIGRATION_DOCUMENTS,
    "migrant_sex_code": SEX_LABELS,
    "emigration_month_code": MONTHS,
    "return_month_code": MONTHS,
}

# Catalog assertions
assert len(MEXICAN_STATES) == 33
assert set(f"{i:03d}" for i in range(1, 33)).issubset(MEXICAN_STATES)
assert "997" in MEXICAN_STATES
assert len(US_STATES) == 48
assert "99" in US_STATES
assert "25" not in US_STATES and "35" not in US_STATES and "47" not in US_STATES
assert len(INITIAL_US_DESTINATION_CATEGORIES) == 7
assert len(DESTINATION_COUNTRY_TYPE) == 2
assert len(EMIGRATION_DOCUMENTS) == 8
assert len(SEX_LABELS) == 2


# ============================================================
# HELPERS
# ============================================================

def normalize_code(series: pd.Series, width: int | None = None) -> pd.Series:
    codes = series.astype("string").str.strip()
    codes = codes.str.replace(r"\.0$", "", regex=True)
    if width is not None:
        codes = codes.str.zfill(width)
    return codes


def code_width(code_column: str) -> int | None:
    if code_column == "mexican_origin_state_code":
        return 3
    if code_column in (
        "initial_us_destination_state_code",
        "current_us_residence_state_code",
        "emigration_month_code",
        "return_month_code",
    ):
        return 2
    return None


def add_code_labels(df: pd.DataFrame, mappings: dict) -> pd.DataFrame:
    for code_column, mapping in mappings.items():
        if code_column not in df.columns:
            continue
        width = code_width(code_column)
        codes = normalize_code(df[code_column], width=width)
        labels = codes.map(mapping)
        missing_mask = codes.isna() | codes.eq("")
        labels = labels.astype("object")
        labels.loc[missing_mask] = "Missing / not recorded"
        unmapped_mask = ~missing_mask & labels.isna()
        labels.loc[unmapped_mask] = "Unmapped code: " + codes.loc[unmapped_mask].astype(str)
        label_column = code_column.replace("_code", "_label")
        df[label_column] = labels
    return df


def normalize_label(series: pd.Series) -> pd.Series:
    return (
        series.fillna("")
        .astype(str)
        .str.strip()
        .str.replace(r"\s*/\s*", "/", regex=True)
    )


def clean_str(series: pd.Series) -> pd.Series:
    return series.fillna("").astype(str).str.strip()


# ============================================================
# PIPELINE STAGES
# ============================================================

def step0_weighted_export(input_path: Path, output_path: Path) -> pd.DataFrame:
    if not input_path.is_file():
        raise FileNotFoundError(f"Input CSV not found: {input_path}")

    df = pd.read_csv(input_path, low_memory=False)

    weight_lookup = {str(col).lower(): col for col in df.columns}
    weight_col = next(
        (weight_lookup[c.lower()] for c in WEIGHT_CANDIDATES if c.lower() in weight_lookup),
        None,
    )
    if weight_col is None:
        raise KeyError(
            "Expansion factor not found; expected one of: " + ", ".join(WEIGHT_CANDIDATES)
        )

    df = df.rename(columns={c: COLUMN_NAMES.get(c.lower(), c) for c in df.columns})
    weight_col_english = COLUMN_NAMES.get(weight_col.lower(), "household_expansion_factor")
    if weight_col_english not in df.columns:
        raise KeyError(f"Renamed weight column not found: {weight_col_english}")

    weights = pd.to_numeric(df[weight_col_english], errors="coerce")
    if weights.isna().any():
        print(f"WARNING: {int(weights.isna().sum()):,} records have missing/non-numeric expansion factors.")
    if (weights.dropna() < 0).any():
        print(f"WARNING: {int((weights.dropna() < 0).sum()):,} negative expansion weights detected.")

    df["expansion_weight"] = weights
    df["weighted_migrant_estimate"] = weights
    df = add_code_labels(df, LABEL_MAPPINGS)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False, encoding="utf-8-sig")

    print("=== STEP 0: WEIGHTED TMIGRANTE EXPORT ===")
    print(f"Input:  {input_path}")
    print(f"Output: {output_path}")
    print(f"Rows:   {len(df):,} | Weight sum: {weights.sum(skipna=True):,.2f}")
    return df


def step1_summarize_us_migrants(df: pd.DataFrame, output_path: Path) -> pd.DataFrame:
    weight_col = "weighted_migrant_estimate"
    df = df.copy()
    df[weight_col] = pd.to_numeric(df[weight_col], errors="coerce").fillna(0.0)

    dest_country_clean = normalize_label(df["destination_country_type_label"])
    us_mask = dest_country_clean == "United States"
    dropped_non_us = df.loc[~us_mask]
    us_migrants = df.loc[us_mask].copy()

    ret_code = pd.to_numeric(us_migrants["return_status_code"], errors="coerce")
    us_migrants["returned_to_mexico"] = ret_code.map({1: "Yes", 2: "No"}).fillna("Unknown")

    group_cols = [
        "mexican_origin_state_label",
        "initial_us_destination_state_label",
        "current_us_residence_state_label",
        "returned_to_mexico",
    ]
    for col in group_cols:
        us_migrants[col] = (
            us_migrants[col]
            .fillna("Missing / not recorded")
            .astype(str)
            .str.strip()
            .replace("", "Missing / not recorded")
        )

    summarized = (
        us_migrants.groupby(group_cols, as_index=False, dropna=False)[weight_col]
        .sum()
        .sort_values(by=weight_col, ascending=False)
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    summarized.to_csv(output_path, index=False)

    print("\n=== STEP 1: SUMMARIZED US MIGRANTS ===")
    print(f"Dropped non-US rows: {len(dropped_non_us):,} (weight: {dropped_non_us[weight_col].sum():,.2f})")
    print(f"US rows kept:        {len(us_migrants):,} | Unique combos: {len(summarized):,}")
    print(f"Output:              {output_path}")
    return summarized


def step2_sankey_ready(summarized: pd.DataFrame, output_path: Path) -> pd.DataFrame:
    missing_us_tokens = {
        "",
        "missing/ not recorded",
        "missing / not recorded",
        "estado de eua no especificado",
        "nan",
        "none",
    }
    invalid_mex_tokens = {
        "",
        "unmapped code: 999",
        "nan",
        "none",
    }

    w_col = "weighted_migrant_estimate"
    df = summarized.copy()
    df[w_col] = pd.to_numeric(df[w_col], errors="coerce").fillna(0.0)

    df["mex_origin"] = clean_str(df["mexican_origin_state_label"])
    df["init_us_state"] = clean_str(df["initial_us_destination_state_label"])
    df["curr_us_state"] = clean_str(df["current_us_residence_state_label"])
    df["ret_status"] = clean_str(df["returned_to_mexico"])

    drop_mex_mask = df["mex_origin"].str.lower().isin(invalid_mex_tokens)
    df = df.loc[~drop_mex_mask].copy()

    drop_init_us_mask = df["init_us_state"].str.lower().isin(missing_us_tokens)
    df = df.loc[~drop_init_us_mask].copy()

    unk_ret_mask = df["ret_status"].str.lower().isin(["", "unknown", "nan", "none"])
    df.loc[unk_ret_mask, "ret_status"] = "No"

    curr_missing_mask = df["curr_us_state"].str.lower().isin(missing_us_tokens)
    ret_yes_mask = df["ret_status"] == "Yes"
    ret_no_mask = df["ret_status"] == "No"

    to_mexico_mask = ret_yes_mask & curr_missing_mask
    impute_init_mask = ret_no_mask & curr_missing_mask

    df["sankey_current_state"] = df["curr_us_state"]
    df.loc[to_mexico_mask, "sankey_current_state"] = "Mexico"
    df.loc[impute_init_mask, "sankey_current_state"] = df.loc[impute_init_mask, "init_us_state"]

    sankey_cols = ["mex_origin", "init_us_state", "sankey_current_state", "ret_status"]
    out_df = (
        df.groupby(sankey_cols, as_index=False)[w_col]
        .sum()
        .sort_values(by=w_col, ascending=False)
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(output_path, index=False)

    print("\n=== STEP 2: SANKEY-READY EXPORT ===")
    print(f"Final combo rows: {len(out_df):,} | Final weight: {out_df[w_col].sum():,.2f}")
    print(f"Output:           {output_path}")
    return out_df


def main() -> None:
    DATASETS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    weighted_df = step0_weighted_export(INPUT_FILE, WEIGHTED_OUT)
    summarized_df = step1_summarize_us_migrants(weighted_df, SUMMARIZED_OUT)
    step2_sankey_ready(summarized_df, SANKEY_OUT)


if __name__ == "__main__":
    main()

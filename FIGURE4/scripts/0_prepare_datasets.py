#!/usr/bin/env python3

"""
Prepare weighted NAWS dataset across demographic group (INDIGENOUS x GENDER),
origin categories (B17), NAWS regions (REGION6), Mexican states (B18), and
immigration/work status (CURRSTAT) across two-year fiscal reporting periods.

Origin rules (B17 only):
    3  -> "Mexico"
    10 -> "Guatemala"
    11 -> "El Salvador"
    2  -> "Puerto Rico"
    14 -> "Honduras"
    19 -> "Philippines"
    15 -> "Haiti"
    95, 96, 98, 99 (or >= 90) -> "Not applicable / Missing response" (excluded from CSV)
    Remaining missing (NaN) or other codes (< 90) -> "Other"

Demographic rules:
    INDIGENOUS: 0 = "Non-Indigenous", 1 = "Indigenous"
    GENDER:     0 = "Male", 1 = "Female"
    Missing/unmapped INDIGENOUS or GENDER records are excluded from the saved CSV.

Run from ./scripts:
    python 0_weighted_NAWS.py
"""

from pathlib import Path

import numpy as np
import pandas as pd


# ============================================================
# PATHS (RELATIVE TO ./scripts/)
# ============================================================

SCRIPTS_DIR = Path(__file__).resolve().parent
DATA_DIR = SCRIPTS_DIR / ".." / "data"
OUTPUTS_ROOT = SCRIPTS_DIR / ".." / "outputs"
DATASETS_DIR = OUTPUTS_ROOT / "datasets"
FIGURES_DIR = OUTPUTS_ROOT / "figures"

A2E_FILE = DATA_DIR / "NAWS_A2E1103.csv"
F2Y_FILE = DATA_DIR / "NAWS_F2Y1103.csv"

OUTPUT_FILE = (
    DATASETS_DIR
    / "0_weighted_NAWS_Mexico_origin_state_status_region_period.csv"
)


# ============================================================
# COLUMN NAMES & CODEBOOK MAPPINGS
# ============================================================

WEIGHT_COLUMN = "PWTYCRD"
ID_COLUMN = "FWID"

MEXICO_ORIGIN_CODE = 3

TARGET_B17_LABELS = {
    3: "Mexico",
    10: "Guatemala",
    11: "El Salvador",
    2: "Puerto Rico",
    14: "Honduras",
    19: "Philippines",
    15: "Haiti",
}

NON_ANSWER_B17_CODES = {95, 96, 98, 99}

INDIGENOUS_LABELS = {
    0: "Non-Indigenous",
    1: "Indigenous",
}
INDIGENOUS_CODES = list(INDIGENOUS_LABELS.keys())

GENDER_LABELS = {
    0: "Male",
    1: "Female",
}
GENDER_CODES = list(GENDER_LABELS.keys())

REGION_LABELS = {
    1: "East",
    2: "Southeast",
    3: "Midwest",
    4: "Southwest",
    5: "Northwest",
    6: "California",
}
REGION_CODES = list(REGION_LABELS.keys())

MEXICAN_STATE_LABELS = {
    20: "Aguascalientes",
    21: "Baja California",
    22: "Campeche",
    23: "Chiapas",
    24: "Chihuahua",
    25: "Coahuila de Zaragoza",
    26: "Colima",
    27: "Ciudad de México",
    28: "Durango",
    29: "Estado de México",
    30: "Guanajuato",
    31: "Guerrero",
    32: "Hidalgo",
    33: "Jalisco",
    34: "Michoacán de Ocampo",
    35: "Morelos",
    36: "Nayarit",
    37: "Nuevo León",
    38: "Oaxaca",
    39: "Puebla",
    40: "Querétaro",
    41: "Quintana Roo",
    42: "San Luis Potosí",
    43: "Sinaloa",
    44: "Sonora",
    45: "Tabasco",
    46: "Tamaulipas",
    47: "Tlaxcala",
    48: "Veracruz de Ignacio de la Llave",
    49: "Yucatán",
    50: "Zacatecas",
}
MEXICAN_STATE_CODES = list(MEXICAN_STATE_LABELS.keys())

STATUS_LABELS = {
    1: "Citizen",
    2: "Green card",
    3: "Other work authorization",
    4: "Unauthorized",
}
STATUS_CODES = list(STATUS_LABELS.keys())

COLUMN_ALIASES = {
    "B17": ["B17CODE"],
}


def map_b17_label(b17_val) -> str:
    """Map B17 code to origin label; remaining missing or other (<90) -> 'Other'."""
    if pd.isna(b17_val):
        return "Other"

    code = int(b17_val)
    if code in TARGET_B17_LABELS:
        return TARGET_B17_LABELS[code]
    if code in NON_ANSWER_B17_CODES or code >= 90:
        return "Not applicable / Missing response"
    return "Other"


def map_indigenous_label(val) -> str:
    if pd.isna(val):
        return "<MISSING>"
    code = int(val)
    return INDIGENOUS_LABELS.get(code, f"<CODE_{code}>")


def map_gender_label(val) -> str:
    if pd.isna(val):
        return "<MISSING>"
    code = int(val)
    return GENDER_LABELS.get(code, f"<CODE_{code}>")


def map_status_label(val) -> str:
    if pd.isna(val):
        return "<MISSING>"
    code = int(val)
    return STATUS_LABELS.get(code, f"<CODE_{code}>")


def find_column(df, base_name):
    wanted = base_name.casefold()
    aliases = [alias.casefold() for alias in COLUMN_ALIASES.get(base_name, [])]
    accepted = [wanted] + aliases

    candidates = []
    for col in df.columns:
        col_cf = str(col).casefold()
        for base in accepted:
            if col_cf == base or col_cf in (
                base + "_a2e",
                base + "_f2y",
                base + "_x",
                base + "_y",
            ):
                candidates.append(col)
                break

    priorities = {
        wanted: 0,
        wanted + "_a2e": 1,
        wanted + "_f2y": 2,
        wanted + "_x": 3,
        wanted + "_y": 4,
    }
    for alias in aliases:
        priorities.update({
            alias: 5,
            alias + "_a2e": 6,
            alias + "_f2y": 7,
            alias + "_x": 8,
            alias + "_y": 9,
        })

    return sorted(
        candidates,
        key=lambda col: priorities.get(str(col).casefold(), 10),
    )


def harmonize_column(df, base_name, required=True):
    candidates = find_column(df, base_name)
    if not candidates:
        if required:
            raise KeyError(
                f"Could not find column {base_name!r}.\n"
                f"Similar columns: {[c for c in df.columns if base_name.lower() in str(c).lower()]}"
            )
        return False

    canonical = df[candidates[0]].copy()
    for col in candidates[1:]:
        canonical = canonical.combine_first(df[col])

    df[base_name] = canonical
    return True


def merge_data():
    if not A2E_FILE.exists() or not F2Y_FILE.exists():
        missing = [str(p) for p in (A2E_FILE, F2Y_FILE) if not p.exists()]
        raise FileNotFoundError("Missing NAWS input file(s): " + ", ".join(missing))

    a2e = pd.read_csv(A2E_FILE, low_memory=False)
    f2y = pd.read_csv(F2Y_FILE, low_memory=False)

    if ID_COLUMN not in a2e.columns or ID_COLUMN not in f2y.columns:
        raise KeyError(f"Both files must contain respondent ID {ID_COLUMN}.")

    a2e[ID_COLUMN] = a2e[ID_COLUMN].astype("string")
    f2y[ID_COLUMN] = f2y[ID_COLUMN].astype("string")

    if a2e[ID_COLUMN].duplicated().any() or f2y[ID_COLUMN].duplicated().any():
        raise ValueError("Duplicate respondent IDs detected.")

    weight_a = find_column(a2e, WEIGHT_COLUMN)[0]
    weight_f = find_column(f2y, WEIGHT_COLUMN)[0]

    weight_check = a2e[[ID_COLUMN, weight_a]].merge(
        f2y[[ID_COLUMN, weight_f]],
        on=ID_COLUMN,
        how="inner",
        validate="one_to_one",
        suffixes=("_A2E", "_F2Y"),
    )
    wa = pd.to_numeric(weight_check[weight_a + "_A2E"], errors="coerce")
    wf = pd.to_numeric(weight_check[weight_f + "_F2Y"], errors="coerce")
    mismatch = ((wa - wf).abs() > 1e-8).fillna(wa.isna() != wf.isna())
    if mismatch.any():
        raise ValueError("PWTYCRD differs between A2E and F2Y for some respondents.")

    merged = pd.merge(
        a2e,
        f2y,
        on=ID_COLUMN,
        how="inner",
        validate="one_to_one",
        suffixes=("_A2E", "_F2Y"),
    )

    required_columns = [
        WEIGHT_COLUMN,
        "FY",
        "REGION6",
        "B17",
        "B18",
        "CURRSTAT",
        "INDIGENOUS",
        "GENDER",
    ]
    for col in required_columns:
        harmonize_column(merged, col, required=True)
        merged[col] = pd.to_numeric(merged[col], errors="coerce")

    return merged


def fiscal_period(year):
    if pd.isna(year):
        return pd.NA
    year = int(year)
    start = year - 1 if year % 2 == 0 else year
    return f"{start}-{start + 1}"


def print_diagnostics(df: pd.DataFrame) -> pd.DataFrame:
    """Print summary diagnostics for origin, INDIGENOUS, GENDER, demo_group, and CURRSTAT."""
    out = df.copy()
    out["origin_label"] = out["B17"].apply(map_b17_label)
    out["indigenous_label_diag"] = out["INDIGENOUS"].apply(map_indigenous_label)
    out["gender_label_diag"] = out["GENDER"].apply(map_gender_label)
    out["demo_group_diag"] = (
        out["indigenous_label_diag"] + " " + out["gender_label_diag"]
    )
    out["status_label_diag"] = out["CURRSTAT"].apply(map_status_label)

    weights = pd.to_numeric(out[WEIGHT_COLUMN], errors="coerce").fillna(0.0)
    out["_weight"] = weights

    print("\n=== ORIGIN CATEGORY SUMMARY (B17 ONLY) ===")
    origin_sum = (
        out.groupby("origin_label", dropna=False)
        .agg(respondent_count=("_weight", "size"), weighted_sum=("_weight", "sum"))
        .sort_values(by="weighted_sum", ascending=False)
    )
    origin_sum["pct_weight"] = 100.0 * origin_sum["weighted_sum"] / weights.sum()
    print(origin_sum.to_string())

    print("\n=== INDIGENOUS SUMMARY (ALL PERIODS) ===")
    ind_sum = (
        out.groupby("indigenous_label_diag", dropna=False)
        .agg(respondent_count=("_weight", "size"), weighted_sum=("_weight", "sum"))
        .sort_values(by="weighted_sum", ascending=False)
    )
    ind_sum["pct_weight"] = 100.0 * ind_sum["weighted_sum"] / weights.sum()
    print(ind_sum.to_string())

    print("\n=== GENDER SUMMARY (ALL PERIODS) ===")
    gen_sum = (
        out.groupby("gender_label_diag", dropna=False)
        .agg(respondent_count=("_weight", "size"), weighted_sum=("_weight", "sum"))
        .sort_values(by="weighted_sum", ascending=False)
    )
    gen_sum["pct_weight"] = 100.0 * gen_sum["weighted_sum"] / weights.sum()
    print(gen_sum.to_string())

    print("\n=== DEMOGRAPHIC GROUP (INDIGENOUS x GENDER) SUMMARY ===")
    demo_sum = (
        out.groupby("demo_group_diag", dropna=False)
        .agg(respondent_count=("_weight", "size"), weighted_sum=("_weight", "sum"))
        .sort_values(by="weighted_sum", ascending=False)
    )
    demo_sum["pct_weight"] = 100.0 * demo_sum["weighted_sum"] / weights.sum()
    print(demo_sum.to_string())

    print("\n=== WEIGHTED PWTYCRD BY DEMOGRAPHIC GROUP x CURRSTAT (ALL PERIODS) ===")
    piv_demo_w = out.pivot_table(
        index="demo_group_diag",
        columns="status_label_diag",
        values="_weight",
        aggfunc="sum",
        fill_value=0.0,
        margins=True,
        margins_name="Total",
    )
    print(piv_demo_w.to_string())

    print("\n=== ROW % OF WEIGHTED PWTYCRD WITHIN DEMOGRAPHIC GROUP BY CURRSTAT ===")
    row_totals = out.groupby("demo_group_diag")["_weight"].transform("sum")
    out["_row_pct_w"] = np.where(row_totals > 0, 100.0 * out["_weight"] / row_totals, 0.0)
    piv_demo_pct = out.pivot_table(
        index="demo_group_diag",
        columns="status_label_diag",
        values="_row_pct_w",
        aggfunc="sum",
        fill_value=0.0,
    )
    print(piv_demo_pct.round(2).to_string())

    print("\n=== UNWEIGHTED RESPONDENT COUNT BY DEMOGRAPHIC GROUP x CURRSTAT ===")
    ct_demo_n = pd.crosstab(
        out["demo_group_diag"],
        out["status_label_diag"],
        margins=True,
        margins_name="Total",
    )
    print(ct_demo_n.to_string())

    recent = out.assign(fiscal_year_period=out["FY"].apply(fiscal_period))
    recent = recent[
        recent["fiscal_year_period"].isin(["2017-2018", "2019-2020", "2021-2022"])
    ]
    if not recent.empty:
        print("\n=== WEIGHTED PWTYCRD BY DEMOGRAPHIC GROUP x CURRSTAT (POOLED 2017-2022) ===")
        piv_recent = recent.pivot_table(
            index="demo_group_diag",
            columns="status_label_diag",
            values="_weight",
            aggfunc="sum",
            fill_value=0.0,
            margins=True,
            margins_name="Total",
        )
        print(piv_recent.to_string())

    return out.drop(columns=["_weight", "_row_pct_w"])


def create_weighted_cross_tab(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create a crossed weighted table across fiscal_year_period, demo_group
    (INDIGENOUS x GENDER), origin_label (B17), NAWS region (REGION6),
    Mexican state (B18 when B17 == 3, else 'Not applicable (non-Mexico)'),
    and current immigration/work status (CURRSTAT).

    Excludes:
      - B17 'Not applicable / Missing response' (codes 95-99 / >= 90)
      - Missing or unmapped INDIGENOUS or GENDER records
    """
    work = df.copy()
    work["fiscal_year_period"] = work["FY"].apply(fiscal_period)
    work["weight"] = pd.to_numeric(work[WEIGHT_COLUMN], errors="coerce")

    valid_b17 = work["origin_label"] != "Not applicable / Missing response"
    valid_ind = work["INDIGENOUS"].isin(INDIGENOUS_CODES)
    valid_gen = work["GENDER"].isin(GENDER_CODES)
    valid_region = work["REGION6"].isin(REGION_CODES)
    valid_status = work["CURRSTAT"].isin(STATUS_CODES)
    valid_period = work["fiscal_year_period"].notna()
    valid_weight = work["weight"].notna()

    keep_mask = (
        valid_b17
        & valid_ind
        & valid_gen
        & valid_region
        & valid_status
        & valid_period
        & valid_weight
    )
    dropped = work.loc[~keep_mask]
    if len(dropped):
        print(
            f"\nExcluded from saved cross-tab: {len(dropped):,} respondent records "
            f"(weighted sum: {dropped['weight'].fillna(0.0).sum():,.2f}) - "
            f"B17 non-answer: {(~valid_b17).sum():,}, "
            f"missing/invalid INDIGENOUS: {(~valid_ind).sum():,}, "
            f"missing/invalid GENDER: {(~valid_gen).sum():,}."
        )

    work = work.loc[keep_mask].copy()

    work["indigenous_code"] = work["INDIGENOUS"].astype(int)
    work["indigenous_label"] = work["INDIGENOUS"].map(INDIGENOUS_LABELS)
    work["gender_code"] = work["GENDER"].astype(int)
    work["gender_label"] = work["GENDER"].map(GENDER_LABELS)
    work["demo_group"] = work["indigenous_label"] + " " + work["gender_label"]

    is_mex = work["B17"] == MEXICO_ORIGIN_CODE
    valid_mex_state = is_mex & work["B18"].isin(MEXICAN_STATE_CODES)

    work["mexican_state_code"] = np.where(
        valid_mex_state,
        work["B18"].astype("Int64"),
        pd.NA,
    )
    work["mexican_state"] = np.where(
        valid_mex_state,
        work["B18"].map(MEXICAN_STATE_LABELS),
        np.where(
            is_mex,
            "Unspecified Mexican State",
            "Not applicable (non-Mexico)",
        ),
    )
    work["region_code"] = work["REGION6"].astype(int)
    work["region_label"] = work["REGION6"].map(REGION_LABELS)
    work["status_code"] = work["CURRSTAT"].astype(int)
    work["current_status"] = work["CURRSTAT"].map(STATUS_LABELS)

    grouped = (
        work.groupby(
            [
                "fiscal_year_period",
                "indigenous_code",
                "indigenous_label",
                "gender_code",
                "gender_label",
                "demo_group",
                "origin_label",
                "region_code",
                "region_label",
                "mexican_state_code",
                "mexican_state",
                "status_code",
                "current_status",
            ],
            dropna=False,
            observed=True,
        )["weight"]
        .sum()
        .reset_index(name="weighted_estimate")
        .sort_values(
            [
                "fiscal_year_period",
                "demo_group",
                "origin_label",
                "region_code",
                "mexican_state",
                "status_code",
            ]
        )
        .reset_index(drop=True)
    )

    return grouped


def main():
    DATASETS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    df = merge_data()
    df = print_diagnostics(df)

    results = create_weighted_cross_tab(df)
    results.to_csv(OUTPUT_FILE, index=False)

    print(f"\nSaved weighted NAWS cross-tab to: {OUTPUT_FILE}")
    print(f"Total output rows: {len(results):,}")
    print(f"Total weighted_estimate: {results['weighted_estimate'].sum():,.2f}")


if __name__ == "__main__":
    main()

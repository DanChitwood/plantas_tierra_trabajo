#!/usr/bin/env python3

"""
Create publication-ready 3-layer ENADID Sankey diagrams (8.5 x 11 inches @ 300 DPI)
in English and Spanish, harmonized with NAWS Mexican state groupings, 6 continental
U.S. regions, rounded layer percentages, cross-figure color maps, and trimmed
excess whitespace.

Run from ./scripts:
    python 1_ENADID_sankey.py
"""

from pathlib import Path
from PIL import Image
import numpy as np
import pandas as pd
import plotly.graph_objects as go


# ============================================================
# FIGURE, FONT & LAYOUT SETTINGS (8.5 x 11 INCHES @ 300 DPI)
# ============================================================

FIG_WIDTH_IN = 8.5
FIG_HEIGHT_IN = 11.0
FIG_DPI = 300
FIG_WIDTH_PX = int(round(FIG_WIDTH_IN * FIG_DPI))   # 2550
FIG_HEIGHT_PX = int(round(FIG_HEIGHT_IN * FIG_DPI)) # 3300
FIG_SCALE = 1

TRIM_WHITESPACE = True
TRIM_PAD_PX = 24
WHITE_THRESHOLD = 250

TOP_N_MEX_STATES = 10
MIN_LINK_WEIGHT = 0.0

NODE_PAD = 16
NODE_THICKNESS = 18
FONT_SIZE = 45
FONT_FAMILY = "Arial, sans-serif"
FONT_COLOR = "#111111"
NODE_LINE_COLOR = "rgba(0,0,0,0.25)"
NODE_LINE_WIDTH = 0.6
RIBBON_ALPHA = 0.40

MARGIN_L = 60
MARGIN_R = 60
MARGIN_T = 40
MARGIN_B = 40

OTHER_MEX_LABEL_EN = "Other Mexican States"
OTHER_MEX_LABEL_ES = "Otros estados de México"
OTHER_MEX_COLOR = "#d9d9d9"
RETURN_TO_MEXICO_LABEL_EN = "Return to Mexico"
RETURN_TO_MEXICO_LABEL_ES = "Retorno a México"
DEFAULT_MEXICO_ORIGIN_COLOR = "#e7298a"

OUTPUT_FILENAMES = {
    "en": "FIGURE3_ENGLISH.png",
    "es": "FIGURE3_ESPANOL.png",
}

I18N = {
    "en": {
        "layer_1": "Layer 1: Mexican Origin State",
        "layer_2": "Layer 2: Initial U.S. Region",
        "layer_3": "Layer 3: Current U.S. Region",
        "other_mex": OTHER_MEX_LABEL_EN,
        "return_to_mexico": RETURN_TO_MEXICO_LABEL_EN,
        "regions": {
            "California": "California",
            "Northwest": "Northwest",
            "Midwest": "Midwest",
            "East": "East",
            "Southeast": "Southeast",
            "Southwest": "Southwest",
        },
        "mex_states": {
            "Michoacán de Ocampo": "Michoacán de Ocampo",
            "Guanajuato": "Guanajuato",
            "Oaxaca": "Oaxaca",
            "Jalisco": "Jalisco",
            "Guerrero": "Guerrero",
            "Baja California": "Baja California",
            "Hidalgo": "Hidalgo",
            "Veracruz de Ignacio de la Llave": "Veracruz de Ignacio de la Llave",
            "Sinaloa": "Sinaloa",
            "Chiapas": "Chiapas",
        },
    },
    "es": {
        "layer_1": "Capa 1: Estado de origen en México",
        "layer_2": "Capa 2: Región inicial en EE. UU.",
        "layer_3": "Capa 3: Región actual en EE. UU.",
        "other_mex": OTHER_MEX_LABEL_ES,
        "return_to_mexico": RETURN_TO_MEXICO_LABEL_ES,
        "regions": {
            "California": "California",
            "Northwest": "Noroeste",
            "Midwest": "Medio Oeste",
            "East": "Este",
            "Southeast": "Sureste",
            "Southwest": "Suroeste",
        },
        "mex_states": {
            "Michoacán de Ocampo": "Michoacán de Ocampo",
            "Guanajuato": "Guanajuato",
            "Oaxaca": "Oaxaca",
            "Jalisco": "Jalisco",
            "Guerrero": "Guerrero",
            "Baja California": "Baja California",
            "Hidalgo": "Hidalgo",
            "Veracruz de Ignacio de la Llave": "Veracruz de Ignacio de la Llave",
            "Sinaloa": "Sinaloa",
            "Chiapas": "Chiapas",
        },
    },
}

# Default NAWS Mexican state colors (overridden from color_maps_naws.csv when available)
DEFAULT_NAWS_MEX_COLORS = {
    "Michoacán de Ocampo": "#fb8072",
    "Guanajuato": "#80b1d3",
    "Oaxaca": "#fdb462",
    "Jalisco": "#b3de69",
    "Guerrero": "#bc80bd",
    "Baja California": "#8dd3c7",
    "Hidalgo": "#ffffb3",
    "Veracruz de Ignacio de la Llave": "#bebada",
    "Sinaloa": "#fccde5",
    "Chiapas": "#ccebc5",
    OTHER_MEX_LABEL_EN: OTHER_MEX_COLOR,
}

# 6 NAWS region colors (top-to-bottom palette)
REGION_COLORS = {
    "California": "#66c2a5",
    "Northwest": "#fc8d62",
    "Midwest": "#8da0cb",
    "East": "#e78ac3",
    "Southeast": "#a6d854",
    "Southwest": "#ffd92f",
}

US_REGION_MAP = {
    # California
    "california": "California",
    "ca": "California",
    # Northwest
    "oregon": "Northwest",
    "or": "Northwest",
    "washington": "Northwest",
    "wa": "Northwest",
    "nevada": "Northwest",
    "nv": "Northwest",
    "utah": "Northwest",
    "ut": "Northwest",
    "colorado": "Northwest",
    "co": "Northwest",
    "idaho": "Northwest",
    "id": "Northwest",
    "wyoming": "Northwest",
    "wy": "Northwest",
    "montana": "Northwest",
    "mt": "Northwest",
    # Southwest
    "arizona": "Southwest",
    "az": "Southwest",
    "new mexico": "Southwest",
    "nm": "Southwest",
    "texas": "Southwest",
    "tx": "Southwest",
    "oklahoma": "Southwest",
    "ok": "Southwest",
    # Midwest
    "north dakota": "Midwest",
    "nd": "Midwest",
    "south dakota": "Midwest",
    "sd": "Midwest",
    "nebraska": "Midwest",
    "ne": "Midwest",
    "kansas": "Midwest",
    "ks": "Midwest",
    "minnesota": "Midwest",
    "mn": "Midwest",
    "iowa": "Midwest",
    "ia": "Midwest",
    "missouri": "Midwest",
    "mo": "Midwest",
    "wisconsin": "Midwest",
    "wi": "Midwest",
    "illinois": "Midwest",
    "il": "Midwest",
    "michigan": "Midwest",
    "mi": "Midwest",
    "indiana": "Midwest",
    "in": "Midwest",
    "ohio": "Midwest",
    "oh": "Midwest",
    # Southeast
    "arkansas": "Southeast",
    "ar": "Southeast",
    "louisiana": "Southeast",
    "la": "Southeast",
    "mississippi": "Southeast",
    "ms": "Southeast",
    "alabama": "Southeast",
    "al": "Southeast",
    "georgia": "Southeast",
    "ga": "Southeast",
    "south carolina": "Southeast",
    "sc": "Southeast",
    "florida": "Southeast",
    "fl": "Southeast",
    # East (all remaining continental U.S. states / DC)
    "maine": "East",
    "me": "East",
    "new hampshire": "East",
    "nh": "East",
    "vermont": "East",
    "vt": "East",
    "massachusetts": "East",
    "ma": "East",
    "rhode island": "East",
    "ri": "East",
    "connecticut": "East",
    "ct": "East",
    "new york": "East",
    "ny": "East",
    "pennsylvania": "East",
    "pa": "East",
    "new jersey": "East",
    "nj": "East",
    "delaware": "East",
    "de": "East",
    "maryland": "East",
    "md": "East",
    "district of columbia": "East",
    "dc": "East",
    "virginia": "East",
    "va": "East",
    "west virginia": "East",
    "wv": "East",
    "north carolina": "East",
    "nc": "East",
}

EXCLUDED_US_STATES = {
    "alaska",
    "ak",
    "hawaii",
    "hi",
    "other u.s. states",
    "other us states",
    "other",
    "",
    "nan",
    "none",
    "<na>",
}


def hex_to_rgba(hex_color: str, alpha: float = RIBBON_ALPHA) -> str:
    """Convert a #RRGGBB hex string to an rgba(r, g, b, alpha) string."""
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def trim_png_whitespace(img_path: Path, pad_px: int = TRIM_PAD_PX, threshold: int = WHITE_THRESHOLD) -> None:
    """Trim excess white margins around a rendered PNG while keeping a small border."""
    if not TRIM_WHITESPACE or not img_path.exists():
        return
    with Image.open(img_path) as im:
        rgb = im.convert("RGB")
        arr = np.asarray(rgb)
        non_white = np.any(arr < threshold, axis=-1)
        ys, xs = np.where(non_white)
        if len(xs) == 0 or len(ys) == 0:
            return
        left = max(0, int(xs.min()) - pad_px)
        top = max(0, int(ys.min()) - pad_px)
        right = min(rgb.width, int(xs.max()) + pad_px + 1)
        bottom = min(rgb.height, int(ys.max()) + pad_px + 1)
        cropped = im.crop((left, top, right, bottom))
        cropped.save(img_path)


def load_naws_color_assets(naws_color_map_path: Path) -> tuple[dict[str, str], str]:
    """
    Load NAWS Mexican state colors and the NAWS Layer 2 'Mexico' country color
    from color_maps_naws.csv if available.
    """
    state_colors = dict(DEFAULT_NAWS_MEX_COLORS)
    mexico_origin_color = DEFAULT_MEXICO_ORIGIN_COLOR

    if not naws_color_map_path.exists():
        return state_colors, mexico_origin_color

    naws_df = pd.read_csv(naws_color_map_path)
    prefix_col = naws_df["layer_prefix"].astype(str).str.strip()
    label_col = naws_df["raw_label"].astype(str).str.strip()

    mex_l2 = naws_df[(prefix_col == "L2:") & (label_col == "Mexico")]
    if not mex_l2.empty:
        candidate_hex = str(mex_l2.iloc[0]["hex_color"]).strip()
        if candidate_hex.startswith("#"):
            mexico_origin_color = candidate_hex

    l3_rows = naws_df[
        (prefix_col == "L3:") & (label_col != "Not applicable (non-Mexico)")
    ]
    for _, row in l3_rows.iterrows():
        label = str(row["raw_label"]).strip()
        col = str(row["hex_color"]).strip()
        if label and col.startswith("#"):
            state_colors[label] = col

    state_colors[OTHER_MEX_LABEL_EN] = state_colors.get(OTHER_MEX_LABEL_EN, OTHER_MEX_COLOR)
    return state_colors, mexico_origin_color


def map_us_region(val: object, allow_mexico: bool = False) -> str | None:
    """Map state name/abbreviation to one of the 6 continental U.S. regions, or None if excluded."""
    if val is None or pd.isna(val):
        return None
    s = str(val).strip()
    s_low = s.casefold()
    if s_low in EXCLUDED_US_STATES:
        return None
    if allow_mexico and s_low in {"mexico", RETURN_TO_MEXICO_LABEL_EN.casefold()}:
        return RETURN_TO_MEXICO_LABEL_EN
    return US_REGION_MAP.get(s_low)


def retabulate_mex_origin(
    df: pd.DataFrame,
    col: str,
    weight_col: str,
    naws_state_colors: dict[str, str],
    top_n: int = TOP_N_MEX_STATES,
) -> tuple[pd.Series, dict[str, str]]:
    """
    Retabulate ENADID Mexican origin states using the NAWS Mexican state set/colors
    (top `top_n` states by weight + `OTHER_MEX_LABEL_EN`), returning mapped series and node colors.
    """
    s = df[col].astype(str).str.strip()
    eligible_states = [k for k in naws_state_colors if k != OTHER_MEX_LABEL_EN]

    weights_by_state = (
        df.groupby(s)[weight_col]
        .sum()
        .reindex(eligible_states)
        .dropna()
        .sort_values(ascending=False)
    )
    active_top_states = list(weights_by_state.index[:top_n])
    keep_set = set(active_top_states)

    mapped = s.where(s.isin(keep_set), OTHER_MEX_LABEL_EN)

    color_lookup: dict[str, str] = {}
    for st in active_top_states:
        color_lookup[st] = naws_state_colors.get(st, "#80b1d3")
    color_lookup[OTHER_MEX_LABEL_EN] = naws_state_colors.get(OTHER_MEX_LABEL_EN, OTHER_MEX_COLOR)

    return mapped, color_lookup


def localize_raw_label(raw_label: str, lang: str) -> str:
    loc = I18N[lang]
    if raw_label == OTHER_MEX_LABEL_EN:
        return loc["other_mex"]
    if raw_label == RETURN_TO_MEXICO_LABEL_EN:
        return loc["return_to_mexico"]
    if raw_label in loc["regions"]:
        return loc["regions"][raw_label]
    if raw_label in loc["mex_states"]:
        return loc["mex_states"][raw_label]
    return raw_label


def main() -> None:
    scripts_dir = Path(__file__).resolve().parent
    datasets_dir = scripts_dir / ".." / "outputs" / "datasets"
    figures_dir = scripts_dir / ".." / "outputs" / "figures"

    data_path = datasets_dir / "2_sankey_ready_TMIGRANTE.csv"
    naws_color_map_path = datasets_dir / "color_maps_naws.csv"
    enadid_color_map_path = datasets_dir / "color_maps_enadid.csv"

    datasets_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(data_path, low_memory=False)
    weight_col = "weighted_migrant_estimate"
    df[weight_col] = pd.to_numeric(df[weight_col], errors="coerce").fillna(0.0)

    naws_state_colors, mexico_origin_color = load_naws_color_assets(naws_color_map_path)

    work = df.copy()
    work["l1_cat"], l1_color_lookup = retabulate_mex_origin(
        work,
        col="mex_origin",
        weight_col=weight_col,
        naws_state_colors=naws_state_colors,
        top_n=TOP_N_MEX_STATES,
    )
    work["l2_cat"] = work["init_us_state"].apply(lambda v: map_us_region(v, allow_mexico=False))
    work["l3_cat"] = work["sankey_current_state"].apply(
        lambda v: map_us_region(v, allow_mexico=True)
    )

    # Drop records falling outside the 6 continental U.S. regions (including AK, HI, and Other U.S. States)
    work = work.dropna(subset=["l1_cat", "l2_cat", "l3_cat"]).copy()
    work = work.loc[work[weight_col] > 0].copy()

    total_input_weight = work[weight_col].sum()

    l1_node = "L1: " + work["l1_cat"]
    l2_node = "L2: " + work["l2_cat"]
    l3_node = "L3: " + work["l3_cat"]

    link_12 = (
        pd.DataFrame({"source": l1_node, "target": l2_node, "value": work[weight_col]})
        .groupby(["source", "target"], as_index=False)["value"]
        .sum()
    )
    link_23 = (
        pd.DataFrame({"source": l2_node, "target": l3_node, "value": work[weight_col]})
        .groupby(["source", "target"], as_index=False)["value"]
        .sum()
    )

    links = pd.concat([link_12, link_23], ignore_index=True)
    if MIN_LINK_WEIGHT > 0:
        links = links.loc[links["value"] >= MIN_LINK_WEIGHT].copy()

    src_totals = links.groupby("source")["value"].sum()
    tgt_totals = links.groupby("target")["value"].sum()
    node_weights = src_totals.add(tgt_totals, fill_value=0.0).to_dict()
    all_active_nodes = set(links["source"]).union(set(links["target"]))

    def order_layer_desc(prefix: str) -> list[str]:
        layer_nodes = [n for n in all_active_nodes if n.startswith(prefix)]
        layer_nodes.sort(key=lambda n: node_weights.get(n, 0.0), reverse=True)
        return layer_nodes

    l1_nodes = order_layer_desc("L1: ")
    l2_nodes = order_layer_desc("L2: ")
    l3_nodes = order_layer_desc("L3: ")

    ordered_nodes = l1_nodes + l2_nodes + l3_nodes
    node_to_idx = {name: idx for idx, name in enumerate(ordered_nodes)}

    node_color_map: dict[str, str] = {}
    for node_name in l1_nodes:
        raw_cat = node_name.split(": ", 1)[1]
        node_color_map[node_name] = l1_color_lookup.get(raw_cat, OTHER_MEX_COLOR)

    for node_name in l2_nodes:
        raw_cat = node_name.split(": ", 1)[1]
        node_color_map[node_name] = REGION_COLORS.get(raw_cat, "#80b1d3")

    for node_name in l3_nodes:
        raw_cat = node_name.split(": ", 1)[1]
        if raw_cat == RETURN_TO_MEXICO_LABEL_EN:
            node_color_map[node_name] = mexico_origin_color
        else:
            node_color_map[node_name] = REGION_COLORS.get(raw_cat, "#80b1d3")

    node_x = [
        0.01 if name.startswith("L1: ") else (0.50 if name.startswith("L2: ") else 0.99)
        for name in ordered_nodes
    ]
    node_colors = [node_color_map[name] for name in ordered_nodes]

    return_to_mex_target = f"L3: {RETURN_TO_MEXICO_LABEL_EN}"
    return_to_mex_rgba = hex_to_rgba(mexico_origin_color, alpha=RIBBON_ALPHA)
    link_colors = [
        return_to_mex_rgba if tgt == return_to_mex_target else hex_to_rgba(node_color_map[src], alpha=RIBBON_ALPHA)
        for src, tgt in zip(links["source"], links["target"])
    ]

    color_map_rows: list[dict] = []

    for lang in ("en", "es"):
        loc = I18N[lang]
        layer_groups = [
            (loc["layer_1"], "L1:", l1_nodes),
            (loc["layer_2"], "L2:", l2_nodes),
            (loc["layer_3"], "L3:", l3_nodes),
        ]

        node_display_map: dict[str, str] = {}
        for layer_name, prefix, nodes_in_layer in layer_groups:
            layer_total = sum(float(node_weights.get(n, 0.0)) for n in nodes_in_layer)
            for pos, node_name in enumerate(nodes_in_layer, start=1):
                raw_label = node_name.split(": ", 1)[1]
                disp_raw = localize_raw_label(raw_label, lang)
                w = float(node_weights.get(node_name, 0.0))
                share_exact = (100.0 * w / layer_total) if layer_total > 0 else 0.0
                pct_rounded = int(round(share_exact))
                display_label = f"{disp_raw} ({pct_rounded}%)"
                node_display_map[node_name] = display_label

                hex_col = node_color_map[node_name]
                color_map_rows.append({
                    "language": lang,
                    "layer": layer_name,
                    "layer_prefix": prefix,
                    "layer_order": pos,
                    "raw_label": raw_label,
                    "display_raw_label": disp_raw,
                    "pct_rounded": pct_rounded,
                    "display_label": display_label,
                    "weighted_estimate": round(w, 4),
                    "layer_share_pct": round(share_exact, 4),
                    "hex_color": hex_col,
                    "ribbon_rgba": hex_to_rgba(hex_col, alpha=RIBBON_ALPHA),
                    "is_included": True,
                })

        display_labels = [node_display_map[name] for name in ordered_nodes]

        fig = go.Figure(
            data=[
                go.Sankey(
                    arrangement="snap",
                    textfont=dict(size=FONT_SIZE, color=FONT_COLOR, family=FONT_FAMILY),
                    node=dict(
                        x=node_x,
                        pad=NODE_PAD,
                        thickness=NODE_THICKNESS,
                        line=dict(color=NODE_LINE_COLOR, width=NODE_LINE_WIDTH),
                        label=display_labels,
                        color=node_colors,
                    ),
                    link=dict(
                        source=links["source"].map(node_to_idx),
                        target=links["target"].map(node_to_idx),
                        value=links["value"],
                        color=link_colors,
                    ),
                )
            ]
        )

        fig.update_layout(
            font=dict(size=FONT_SIZE, color=FONT_COLOR, family=FONT_FAMILY),
            width=FIG_WIDTH_PX,
            height=FIG_HEIGHT_PX,
            margin=dict(l=MARGIN_L, r=MARGIN_R, t=MARGIN_T, b=MARGIN_B),
            paper_bgcolor="white",
        )

        out_path = figures_dir / OUTPUT_FILENAMES[lang]
        fig.write_image(
            str(out_path),
            format="png",
            width=FIG_WIDTH_PX,
            height=FIG_HEIGHT_PX,
            scale=FIG_SCALE,
        )
        trim_png_whitespace(out_path, pad_px=TRIM_PAD_PX, threshold=WHITE_THRESHOLD)
        print(f"Saved {lang} figure to: {out_path}")

    color_maps_df = pd.DataFrame(color_map_rows)
    color_maps_df.to_csv(enadid_color_map_path, index=False)

    l1_sum = links.loc[links["source"].str.startswith("L1: "), "value"].sum()
    l2_sum = links.loc[links["target"].str.startswith("L2: "), "value"].sum()
    l3_sum = links.loc[links["target"].str.startswith("L3: "), "value"].sum()

    print("=== ENADID SANKEY SUMMARY (HARMONIZED WITH NAWS) ===")
    print(f"Included sample weight:    {total_input_weight:,.2f}")
    print(f"Layer 1 -> Layer 2 weight: {l1_sum:,.2f} -> {l2_sum:,.2f}")
    print(f"Layer 2 -> Layer 3 weight: {l2_sum:,.2f} -> {l3_sum:,.2f}")
    print(f"Plotted link rows:         {len(links):,}")
    print(f"Nodes in diagram:          {len(ordered_nodes):,}")
    print(f"Saved color maps to:       {enadid_color_map_path}")


if __name__ == "__main__":
    main()

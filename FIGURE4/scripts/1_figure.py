#!/usr/bin/env python3

"""
Create publication-ready 4-layer NAWS Sankey diagrams (8.5 x 11 inches @ 300 DPI)
in English and Spanish for pooled periods 2017-2018, 2019-2020, and 2021-2022.

Run from ./scripts:
    python 1_NAWS_sankey.py
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import pandas as pd
import plotly.graph_objects as go


# ============================================================
# FIGURE, FONT & LAYOUT SETTINGS (ALL UP FRONT)
# ============================================================

FIG_WIDTH_IN = 8.5
FIG_HEIGHT_IN = 11.0
FIG_DPI = 300
FIG_WIDTH_PX = int(round(FIG_WIDTH_IN * FIG_DPI))   # 2550
FIG_HEIGHT_PX = int(round(FIG_HEIGHT_IN * FIG_DPI)) # 3300
FIG_SCALE = 1

TARGET_PERIODS = ["2017-2018", "2019-2020", "2021-2022"]
TOP_N_MEX_STATES = 10
MIN_LINK_WEIGHT = 0.0

NODE_PAD = 18
NODE_THICKNESS = 20
FONT_SIZE = 36.5
FONT_FAMILY = "Arial, sans-serif"
FONT_COLOR = "#111111"
NODE_LINE_COLOR = "rgba(0,0,0,0.25)"
NODE_LINE_WIDTH = 0.6
RIBBON_ALPHA = 0.40

MARGIN_L = 80
MARGIN_R = 80
MARGIN_T = 50
MARGIN_B = 50

TRIM_WHITESPACE = True
TRIM_PAD_PX = 24
WHITE_THRESHOLD = 250

# Layer 1 two-line formatting & collision dodge for small bottom nodes
L1_TWO_LINE_LABELS = False
L1_TEXT_DODGE = True
L1_DODGE_PAD_PX = 8
L1_DODGE_MAX_ITERS = 250

OUTPUT_FILENAMES = {
    "en": "FIGURE4_ENGLISH.png",
    "es": "FIGURE4_ESPANOL.png",
}

# ============================================================
# REUSABLE COLOR MAPS (DEFINED UP FRONT)
# ============================================================

L1_ORDER = [
    "Non-Indigenous Male (Documented)",
    "Non-Indigenous Male (Undocumented)",
    "Non-Indigenous Female (Documented)",
    "Non-Indigenous Female (Undocumented)",
    "Indigenous Male (Documented)",
    "Indigenous Male (Undocumented)",
    "Indigenous Female (Documented)",
    "Indigenous Female (Undocumented)",
]

L1_COLORS = {
    "Non-Indigenous Male (Documented)": "#b8e186",
    "Non-Indigenous Male (Undocumented)": "#4dac26",
    "Non-Indigenous Female (Documented)": "#b2abd2",
    "Non-Indigenous Female (Undocumented)": "#5e3c99",
    "Indigenous Male (Documented)": "#f1b6da",
    "Indigenous Male (Undocumented)": "#d01c8b",
    "Indigenous Female (Documented)": "#fdb863",
    "Indigenous Female (Undocumented)": "#e66101",
}

L2_NAMED_PALETTE = [
    "#e7298a",
    "#1b9e77",
    "#d95f02",
    "#7570b3",
    "#66a61e",
    "#e6ab02",
    "#a6761d",
]
L2_OTHER_LABEL_EN = "Other, including USA"
L2_OTHER_LABEL_ES = "Otro, incluido EE. UU."
L2_OTHER_COLOR = "#b3b3b3"

L3_TOP10_PALETTE = [
    "#fb8072",
    "#80b1d3",
    "#fdb462",
    "#b3de69",
    "#bc80bd",
    "#8dd3c7",
    "#ffffb3",
    "#bebada",
    "#fccde5",
    "#ccebc5",
]
L3_OTHER_MEX_LABEL_EN = "Other Mexican States"
L3_OTHER_MEX_LABEL_ES = "Otros estados de México"
L3_OTHER_MEX_COLOR = "#d9d9d9"
L3_NON_MEX_LABEL_EN = "Not applicable (non-Mexico)"
L3_NON_MEX_LABEL_ES = "No aplica (no México)"
L3_NON_MEX_COLOR = "#b3b3b3"

L4_PALETTE = [
    "#66c2a5",
    "#fc8d62",
    "#8da0cb",
    "#e78ac3",
    "#a6d854",
    "#ffd92f",
]

I18N = {
    "en": {
        "layer_1": "Layer 1: Demographics & Status",
        "layer_2": "Layer 2: Country / Origin",
        "layer_3": "Layer 3: Mexican State",
        "layer_4": "Layer 4: U.S. Region",
        "doc": "Documented",
        "undoc": "Undocumented",
        "demo": {
            "Non-Indigenous Male": "Non-Indigenous Male",
            "Non-Indigenous Female": "Non-Indigenous Female",
            "Indigenous Male": "Indigenous Male",
            "Indigenous Female": "Indigenous Female",
        },
        "other_l2": L2_OTHER_LABEL_EN,
        "other_mex": L3_OTHER_MEX_LABEL_EN,
        "non_mex": L3_NON_MEX_LABEL_EN,
        "regions": {
            "East": "East",
            "Southeast": "Southeast",
            "Midwest": "Midwest",
            "Southwest": "Southwest",
            "Northwest": "Northwest",
            "California": "California",
        },
    },
    "es": {
        "layer_1": "Capa 1: Demografía y estatus",
        "layer_2": "Capa 2: País / origen",
        "layer_3": "Capa 3: Estado de México",
        "layer_4": "Capa 4: Región de EE. UU.",
        "doc": "Documentado",
        "undoc": "Indocumentado",
        "demo": {
            "Non-Indigenous Male": "Hombre no indígena",
            "Non-Indigenous Female": "Mujer no indígena",
            "Indigenous Male": "Hombre indígena",
            "Indigenous Female": "Mujer indígena",
        },
        "other_l2": L2_OTHER_LABEL_ES,
        "other_mex": L3_OTHER_MEX_LABEL_ES,
        "non_mex": L3_NON_MEX_LABEL_ES,
        "regions": {
            "East": "Este",
            "Southeast": "Sureste",
            "Midwest": "Medio Oeste",
            "Southwest": "Suroeste",
            "Northwest": "Noroeste",
            "California": "California",
        },
    },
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
        im.crop((left, top, right, bottom)).save(img_path)


def _load_pil_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def dodge_layer1_labels(img_path: Path, l1_labels: list[str], font_size: int = FONT_SIZE) -> None:
    """
    Detect overlapping Layer 1 text boxes near the left edge of the rendered
    Sankey and re-render colliding bottom labels with vertical repulsion + leader lines.
    """
    if not L1_TEXT_DODGE or not img_path.exists() or not l1_labels:
        return

    with Image.open(img_path) as im:
        rgba = im.convert("RGBA")
        w, h = rgba.size
        arr = np.asarray(rgba.convert("RGB"))

        # Candidate text region on the left margin (to the right of L1 node bars)
        search_x0 = int(MARGIN_L + NODE_THICKNESS + 6)
        search_x1 = int(w * 0.28)
        dark_mask = np.any(arr[:, search_x0:search_x1] < 110, axis=-1)

        # Find contiguous vertical text bands
        row_has_ink = dark_mask.any(axis=1)
        bands = []
        in_band = False
        start = 0
        for y in range(h):
            if row_has_ink[y] and not in_band:
                in_band = True
                start = y
            elif not row_has_ink[y] and in_band:
                in_band = False
                if y - start >= 12:
                    bands.append((start, y - 1))
        if in_band and h - start >= 12:
            bands.append((start, h - 1))

        if len(bands) < 2:
            return

        # Check if any adjacent bands touch or overlap within pad_px
        has_collision = any(
            bands[i + 1][0] - bands[i][1] < L1_DODGE_PAD_PX
            for i in range(len(bands) - 1)
        )
        if not has_collision:
            return

        # Compute dodged vertical centers for the bottom colliding bands
        font = _load_pil_font(max(14, int(round(font_size * 0.42))))
        draw = ImageDraw.Draw(rgba)
        boxes = []
        for y0, y1 in bands:
            xs_ink = np.where(dark_mask[y0:y1 + 1])[1]
            x0 = search_x0 + (int(xs_ink.min()) if len(xs_ink) else 0)
            x1 = search_x0 + (int(xs_ink.max()) if len(xs_ink) else search_x0 + 180)
            boxes.append([x0, y0, x1, y1, (y0 + y1) / 2.0])

        # Iterative downward/upward repulsion to resolve vertical collisions
        for _ in range(L1_DODGE_MAX_ITERS):
            moved = False
            for i in range(len(boxes) - 1):
                _, y0_a, _, y1_a, _ = boxes[i]
                _, y0_b, _, y1_b, _ = boxes[i + 1]
                overlap = (y1_a + L1_DODGE_PAD_PX) - y0_b
                if overlap > 0:
                    shift = overlap / 2.0 + 1.0
                    boxes[i][1] = max(MARGIN_T, boxes[i][1] - shift)
                    boxes[i][3] = max(boxes[i][1] + 16, boxes[i][3] - shift)
                    boxes[i + 1][1] = min(h - MARGIN_B - 16, boxes[i + 1][1] + shift)
                    boxes[i + 1][3] = min(h - MARGIN_B, boxes[i + 1][3] + shift)
                    moved = True
            if not moved:
                break

        # Mask and redraw only the bottom-most colliding cluster cleanly
        last_idx = len(boxes) - 1
        orig_y0, orig_y1 = bands[last_idx]
        new_y0, new_y1 = int(boxes[last_idx][1]), int(boxes[last_idx][3])
        if abs(new_y0 - orig_y0) >= 4:
            # Erase old text in the left label strip for the last band
            draw.rectangle([search_x0, max(0, orig_y0 - 4), search_x1, min(h, orig_y1 + 4)], fill=(255, 255, 255, 255))
            label_text = l1_labels[-1]
            draw.multiline_text(
                (search_x0 + 4, new_y0),
                label_text,
                fill=(17, 17, 17, 255),
                font=font,
                spacing=3,
            )
            rgba.convert("RGB").save(img_path)


def compute_top_mexican_states(
    df: pd.DataFrame,
    state_col: str,
    origin_col: str,
    weight_col: str,
    top_n: int,
    other_label: str = L3_OTHER_MEX_LABEL_EN,
    non_mex_label: str = L3_NON_MEX_LABEL_EN,
) -> tuple[pd.Series, list[str], pd.Series]:
    """
    Explicitly compute Mexican state weighted totals across Mexico-origin rows
    and return (mapped_l3_series, top_n_state_names, all_mex_state_weights).
    """
    state_s = df[state_col].astype("string").str.strip()
    origin_s = df[origin_col].astype("string").str.strip()

    is_mex = origin_s == "Mexico"
    excluded_labels = {
        other_label,
        non_mex_label,
        "Unspecified Mexican State",
        "<NA>",
        "nan",
        "None",
    }

    valid_mex_mask = is_mex & state_s.notna() & (~state_s.isin(excluded_labels))
    mex_weights = (
        df.loc[valid_mex_mask]
        .groupby(state_s[valid_mex_mask])[weight_col]
        .sum()
        .sort_values(ascending=False)
    )

    top_states = list(mex_weights.index[:top_n])
    keep_set = set(top_states)

    def _map_row(orig: str, st: str) -> str:
        if orig != "Mexico":
            return non_mex_label
        if pd.isna(st) or st == "" or st in excluded_labels:
            return other_label
        return st if st in keep_set else other_label

    mapped = pd.Series(
        [_map_row(o, s) for o, s in zip(origin_s, state_s)],
        index=df.index,
    )
    return mapped, top_states, mex_weights


def format_l1_display_label(raw_label: str, pct_rounded: int, lang: str) -> str:
    """Format Layer 1 label, putting Documented/Undocumented on a second line."""
    loc = I18N[lang]
    demo_part = raw_label
    status_part = ""
    if raw_label.endswith(" (Documented)"):
        demo_part = raw_label[: -len(" (Documented)")]
        status_part = loc["doc"]
    elif raw_label.endswith(" (Undocumented)"):
        demo_part = raw_label[: -len(" (Undocumented)")]
        status_part = loc["undoc"]

    demo_disp = loc["demo"].get(demo_part, demo_part)
    if status_part:
        if L1_TWO_LINE_LABELS:
            return f"{demo_disp}<br>{status_part} ({pct_rounded}%)"
        return f"{demo_disp} ({status_part}, {pct_rounded}%)"
    return f"{demo_disp} ({pct_rounded}%)"


def localize_other_layers(raw_label: str, pct_rounded: int, lang: str) -> str:
    loc = I18N[lang]
    if raw_label == L2_OTHER_LABEL_EN:
        disp = loc["other_l2"]
    elif raw_label == L3_OTHER_MEX_LABEL_EN:
        disp = loc["other_mex"]
    elif raw_label == L3_NON_MEX_LABEL_EN:
        disp = loc["non_mex"]
    elif raw_label in loc["regions"]:
        disp = loc["regions"][raw_label]
    else:
        disp = raw_label
    return f"{disp} ({pct_rounded}%)"


def main() -> None:
    scripts_dir = Path(__file__).resolve().parent
    datasets_dir = scripts_dir / ".." / "outputs" / "datasets"
    figures_dir = scripts_dir / ".." / "outputs" / "figures"

    data_path = datasets_dir / "0_weighted_NAWS_Mexico_origin_state_status_region_period.csv"
    if not data_path.exists():
        legacy_path = scripts_dir / ".." / "outputs" / "data" / "0_weighted_NAWS_Mexico_origin_state_status_region_period.csv"
        if legacy_path.exists():
            data_path = legacy_path

    color_maps_path = datasets_dir / "color_maps.csv"
    naws_color_maps_path = datasets_dir / "color_maps_naws.csv"

    datasets_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(data_path, low_memory=False)
    weight_col = "weighted_estimate"
    df[weight_col] = pd.to_numeric(df[weight_col], errors="coerce").fillna(0.0)

    df = df.loc[df["fiscal_year_period"].isin(TARGET_PERIODS)].copy()

    required_cols = [
        "indigenous_label",
        "gender_label",
        "current_status",
        "origin_label",
        "mexican_state",
        "region_label",
    ]
    work = df.dropna(subset=required_cols).copy()
    for col in required_cols:
        work[col] = work[col].astype(str).str.strip()
        work = work.loc[work[col] != ""]

    valid_statuses = {"Citizen", "Green card", "Other work authorization", "Unauthorized"}
    valid_indigenous = {"Indigenous", "Non-Indigenous"}
    valid_gender = {"Male", "Female"}

    work = work.loc[
        work["current_status"].isin(valid_statuses)
        & work["indigenous_label"].isin(valid_indigenous)
        & work["gender_label"].isin(valid_gender)
    ].copy()

    total_input_weight = work[weight_col].sum()

    work["doc_status"] = work["current_status"].map(
        lambda s: "Undocumented" if s == "Unauthorized" else "Documented"
    )
    work["l1_cat"] = (
        work["indigenous_label"]
        + " "
        + work["gender_label"]
        + " ("
        + work["doc_status"]
        + ")"
    )
    work["l2_cat"] = work["origin_label"].replace({"Other": L2_OTHER_LABEL_EN})
    work["l3_cat"], top_10_mex_states, all_mex_state_weights = compute_top_mexican_states(
        work,
        state_col="mexican_state",
        origin_col="origin_label",
        weight_col=weight_col,
        top_n=TOP_N_MEX_STATES,
        other_label=L3_OTHER_MEX_LABEL_EN,
        non_mex_label=L3_NON_MEX_LABEL_EN,
    )
    work["l4_cat"] = work["region_label"]

    print("\n=== CALCULATED TOP 10 MEXICAN STATES (2017-2022 POOLED) ===")
    for rank, st_name in enumerate(top_10_mex_states, start=1):
        w = float(all_mex_state_weights.get(st_name, 0.0))
        pct = round(100.0 * w / total_input_weight) if total_input_weight > 0 else 0
        print(f"  {rank:2d}. {st_name}: {w:,.2f} ({pct}% of total sample weight)")

    l1_node = "L1: " + work["l1_cat"]
    l2_node = "L2: " + work["l2_cat"]
    l3_node = "L3: " + work["l3_cat"]
    l4_node = "L4: " + work["l4_cat"]

    link_12 = pd.DataFrame({"source": l1_node, "target": l2_node, "value": work[weight_col]}).groupby(["source", "target"], as_index=False)["value"].sum()
    link_23 = pd.DataFrame({"source": l2_node, "target": l3_node, "value": work[weight_col]}).groupby(["source", "target"], as_index=False)["value"].sum()
    link_34 = pd.DataFrame({"source": l3_node, "target": l4_node, "value": work[weight_col]}).groupby(["source", "target"], as_index=False)["value"].sum()

    links = pd.concat([link_12, link_23, link_34], ignore_index=True)
    links = links.loc[links["value"] > 0].copy()
    if MIN_LINK_WEIGHT > 0:
        links = links.loc[links["value"] >= MIN_LINK_WEIGHT].copy()

    src_totals = links.groupby("source")["value"].sum()
    tgt_totals = links.groupby("target")["value"].sum()
    node_weights = src_totals.add(tgt_totals, fill_value=0.0).to_dict()
    all_active_nodes = set(links["source"]).union(set(links["target"]))

    l1_nodes = [f"L1: {cat}" for cat in L1_ORDER if f"L1: {cat}" in all_active_nodes]
    l2_nodes = sorted([n for n in all_active_nodes if n.startswith("L2: ")], key=lambda n: node_weights.get(n, 0.0), reverse=True)
    l3_nodes = sorted([n for n in all_active_nodes if n.startswith("L3: ")], key=lambda n: node_weights.get(n, 0.0), reverse=True)
    l4_nodes = sorted([n for n in all_active_nodes if n.startswith("L4: ")], key=lambda n: node_weights.get(n, 0.0), reverse=True)

    ordered_nodes = l1_nodes + l2_nodes + l3_nodes + l4_nodes
    node_to_idx = {name: idx for idx, name in enumerate(ordered_nodes)}

    node_color_map: dict[str, str] = {}
    for node_name in l1_nodes:
        node_color_map[node_name] = L1_COLORS[node_name.split(": ", 1)[1]]

    named_idx = 0
    for node_name in l2_nodes:
        cat_name = node_name.split(": ", 1)[1]
        if cat_name == L2_OTHER_LABEL_EN:
            node_color_map[node_name] = L2_OTHER_COLOR
        else:
            node_color_map[node_name] = L2_NAMED_PALETTE[min(named_idx, len(L2_NAMED_PALETTE) - 1)]
            named_idx += 1

    top10_idx = 0
    for node_name in l3_nodes:
        cat_name = node_name.split(": ", 1)[1]
        if cat_name == L3_OTHER_MEX_LABEL_EN:
            node_color_map[node_name] = L3_OTHER_MEX_COLOR
        elif cat_name == L3_NON_MEX_LABEL_EN:
            node_color_map[node_name] = L3_NON_MEX_COLOR
        else:
            node_color_map[node_name] = L3_TOP10_PALETTE[min(top10_idx, len(L3_TOP10_PALETTE) - 1)]
            top10_idx += 1

    for idx, node_name in enumerate(l4_nodes):
        node_color_map[node_name] = L4_PALETTE[min(idx, len(L4_PALETTE) - 1)]

    layer_x = {"L1: ": 0.01, "L2: ": 0.34, "L3: ": 0.67, "L4: ": 0.99}
    node_x = [next(x for prefix, x in layer_x.items() if name.startswith(prefix)) for name in ordered_nodes]
    node_colors = [node_color_map[name] for name in ordered_nodes]
    link_colors = [hex_to_rgba(node_color_map[src], alpha=RIBBON_ALPHA) for src in links["source"]]

    color_map_rows: list[dict] = []
    naws_harmony_rows: list[dict] = []

    for lang in ("en", "es"):
        loc = I18N[lang]
        layer_groups = [
            (loc["layer_1"], "L1:", l1_nodes),
            (loc["layer_2"], "L2:", l2_nodes),
            (loc["layer_3"], "L3:", l3_nodes),
            (loc["layer_4"], "L4:", l4_nodes),
        ]

        node_display_map: dict[str, str] = {}
        l1_plain_lines: list[str] = []

        for layer_name, prefix, nodes_in_layer in layer_groups:
            layer_total = sum(float(node_weights.get(n, 0.0)) for n in nodes_in_layer)
            for pos, node_name in enumerate(nodes_in_layer, start=1):
                raw_label = node_name.split(": ", 1)[1]
                w = float(node_weights.get(node_name, 0.0))
                share_exact = (100.0 * w / layer_total) if layer_total > 0 else 0.0
                pct_rounded = int(round(share_exact))

                if prefix == "L1:":
                    display_label = format_l1_display_label(raw_label, pct_rounded, lang)
                    l1_plain_lines.append(display_label.replace("<br>", "\n"))
                else:
                    display_label = localize_other_layers(raw_label, pct_rounded, lang)

                node_display_map[node_name] = display_label
                hex_col = node_color_map[node_name]

                color_map_rows.append({
                    "language": lang,
                    "layer": layer_name,
                    "layer_prefix": prefix,
                    "layer_order": pos,
                    "raw_label": raw_label,
                    "pct_rounded": pct_rounded,
                    "display_label": display_label,
                    "weighted_estimate": round(w, 4),
                    "layer_share_pct": round(share_exact, 4),
                    "hex_color": hex_col,
                    "ribbon_rgba": hex_to_rgba(hex_col, alpha=RIBBON_ALPHA),
                    "is_included": True,
                })

                if lang == "en":
                    naws_harmony_rows.append({
                        "layer_prefix": prefix,
                        "raw_label": raw_label,
                        "hex_color": hex_col,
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
        dodge_layer1_labels(out_path, l1_plain_lines, font_size=FONT_SIZE)
        trim_png_whitespace(out_path, pad_px=TRIM_PAD_PX, threshold=WHITE_THRESHOLD)
        print(f"Saved {lang} figure to: {out_path}")

    pd.DataFrame(color_map_rows).to_csv(color_maps_path, index=False)
    pd.DataFrame(naws_harmony_rows).to_csv(naws_color_maps_path, index=False)
    print(f"Saved color maps to: {color_maps_path} and {naws_color_maps_path}")


if __name__ == "__main__":
    main()

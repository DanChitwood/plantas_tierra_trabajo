import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D

# Ensure output directory exists (relative to ./scripts/)
output_dir = "../outputs/figures"
os.makedirs(output_dir, exist_ok=True)

OUTPUT_FILES = {
    "en": os.path.join(output_dir, "FIGURE5_ENGLISH.png"),
    "es": os.path.join(output_dir, "FIGURE5_ESPANOL.png"),
}

# Color palette (Panel A)
COLOR_MEX = "#d95f02"
COLOR_US = "#7570b3"

YEAR_MIN, YEAR_MAX = 1891, 2024
YEARS = list(range(YEAR_MIN, YEAR_MAX + 1))

# Vertical marker years in exact requested order -> rotated year labels above panels
MARKER_YEARS = [1929, 1939, 1942, 1964, 1952, 1986, 1994]
MARKER_LABEL_ROTATION = 45  # Set to 90 for vertical labels
MARKER_LABEL_FONTSIZE = 6.5

PANEL_LABEL_FONT = FontProperties(family=["Arial", "DejaVu Sans", "Helvetica"], weight="bold", size=14)
PANEL_LABEL_X = -0.11

I18N = {
    "en": {
        "maize_ylabel": "Million Tonnes\n(signed log scale)",
        "maize_legend_title": "Maize",
        "us": "US",
        "mexico": "Mexico",
        "production": "Production",
        "overall_net_export": "Overall Net Export",
        "bilateral_net_export": "Bilateral Net Export",
        "people_log_ylabel": "People (log scale)",
        "people_lin_ylabel": "People (linear scale)",
        "immigration_legend_title": "Immigration",
        "removals": "All non-citizen removals",
        "admin_returns": "All non-citizen admin. returns",
        "enforce_returns": "All non-citizen enforce. returns",
        "expulsions": "All non-citizen expulsions",
        "bracero": "Mexican Braceros",
        "h2a": "H2A visas issued",
        "stat_abs": "Mexican immigration",
        "mex_exp_app": "Mex. expul. & appreh.",
        "mex_removals": "Mex. removals",
        "mex_enforce": "Mex. enforce. returns",
        "mex_admin": "Mex. admin. returns",
        "xlabel": "Year",
    },
    "es": {
        "maize_ylabel": "Millones de toneladas\n(escala log con signo)",
        "maize_legend_title": "Maíz",
        "us": "EE. UU.",
        "mexico": "México",
        "production": "Producción",
        "overall_net_export": "Exportación neta total",
        "bilateral_net_export": "Exportación neta bilateral",
        "people_log_ylabel": "Personas (escala log)",
        "people_lin_ylabel": "Personas (escala lineal)",
        "immigration_legend_title": "Migración",
        "removals": "Deportaciones (no ciudadanos)",
        "admin_returns": "Retornos adm. (no ciudadanos)",
        "enforce_returns": "Retornos forz. (no ciudadanos)",
        "expulsions": "Expulsiones (no ciudadanos)",
        "bracero": "Braceros mexicanos",
        "h2a": "Visas H-2A emitidas",
        "stat_abs": "Inmigración mexicana",
        "mex_exp_app": "Expuls. y apreh. (Méx.)",
        "mex_removals": "Deportaciones (Méx.)",
        "mex_enforce": "Retornos forz. (Méx.)",
        "mex_admin": "Retornos adm. (Méx.)",
        "xlabel": "Año",
    },
}

# ---------------------------------------------------------
# PANEL A: Maize Production & Net Exports (1961-2024 on 1891-2024 axis)
# ---------------------------------------------------------
prod_df = pd.read_csv("../data/FAOSTAT_production.csv")
prod_df = prod_df[
    (prod_df["Item"] == "Maize (corn)") &
    (prod_df["Element"] == "Production") &
    (prod_df["Year"].between(YEAR_MIN, YEAR_MAX))
]
prod_piv = prod_df.pivot_table(
    index="Year", columns="Area", values="Value", aggfunc="sum"
).reindex(YEARS)

mex_prod = prod_piv.get("Mexico", pd.Series(np.nan, index=YEARS)) / 1e6
us_prod = prod_piv.get("United States of America", pd.Series(np.nan, index=YEARS)) / 1e6

ie_df = pd.read_csv("../data/FAOSTAT_import_export.csv")
ie_df = ie_df[
    (ie_df["Item"] == "Maize (corn)") &
    (ie_df["Element"].isin(["Import quantity", "Export quantity"])) &
    (ie_df["Year"].between(YEAR_MIN, YEAR_MAX))
]
ie_piv = ie_df.pivot_table(
    index=["Area", "Year"], columns="Element", values="Value", aggfunc="sum"
)


def get_overall_net_export(area):
    if area not in ie_piv.index.get_level_values(0):
        return pd.Series(np.nan, index=YEARS)
    sub = ie_piv.loc[area].reindex(YEARS)
    exp = sub.get("Export quantity", pd.Series(np.nan, index=YEARS))
    imp = sub.get("Import quantity", pd.Series(np.nan, index=YEARS))
    both_missing = exp.isna() & imp.isna()
    net = exp.fillna(0.0) - imp.fillna(0.0)
    net[both_missing] = np.nan
    return net / 1e6


mex_net_exp = get_overall_net_export("Mexico")
us_net_exp = get_overall_net_export("United States of America")

tm_df = pd.read_csv("../data/FAOSTAT_trade_matrix.csv")
tm_df = tm_df[
    (tm_df["Item"] == "Maize (corn)") &
    (tm_df["Element"].isin(["Import quantity", "Export quantity"])) &
    (tm_df["Year"].between(YEAR_MIN, YEAR_MAX))
]


def get_paired_bilateral_net_export(reporter, partner):
    sub = tm_df[
        (tm_df["Reporter Countries"] == reporter) &
        (tm_df["Partner Countries"] == partner)
    ]
    if sub.empty:
        return pd.Series(np.nan, index=YEARS)
    piv = sub.pivot_table(
        index="Year", columns="Element", values="Value", aggfunc="sum"
    )
    if "Export quantity" not in piv.columns or "Import quantity" not in piv.columns:
        return pd.Series(np.nan, index=YEARS)
    paired = piv.dropna(subset=["Export quantity", "Import quantity"])
    net = (paired["Export quantity"] - paired["Import quantity"]) / 1e6
    return net.reindex(YEARS)


us_bilat_net_exp = get_paired_bilateral_net_export("United States of America", "Mexico")
mex_bilat_net_exp = get_paired_bilateral_net_export("Mexico", "United States of America")

LINTHRESH = 0.1


def symlog_series(s, linthresh=LINTHRESH):
    return np.sign(s) * np.log10(1.0 + np.abs(s) / linthresh)


def format_symlog_ticks(ax, values_mt, linthresh=LINTHRESH):
    ticks = [symlog_series(v, linthresh) for v in values_mt]
    labels = [f"{v:g}" for v in values_mt]
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels)


# ---------------------------------------------------------
# PANEL B & PANEL C DATA: People / Migration & Enforcement (1891-2024)
# ---------------------------------------------------------
t39_path = "../data/table39_noncitizen_removals_returns_expulsions_1892_2022.csv"
t39 = pd.read_csv(t39_path, na_values=["NA", ""])
t39["Year"] = pd.to_numeric(t39["Year"], errors="coerce")
t39 = t39[t39["Year"].between(YEAR_MIN, YEAR_MAX)].set_index("Year").reindex(YEARS)

t39_cols = [
    "Removals",
    "Administrative_Returns",
    "Enforcement_Returns",
    "Expulsions",
    "T34d_MX_NonCz_Expulsions_and_Apprehensions",
    "T40d_MX_NonCZ_Administrative_Returns",
    "T41d_MX_NonCZ_Enforcement_Returns",
    "T42d_MX_Removals_Total",
]
for col in t39_cols:
    if col in t39.columns:
        t39[col] = pd.to_numeric(
            t39[col].astype(str).str.replace(",", "", regex=False),
            errors="coerce"
        )

bracero = pd.read_csv("../data/bracero_by_year.csv", na_values=["NA", ""])
bracero["Year"] = pd.to_numeric(bracero["Year"], errors="coerce")
bracero = bracero[bracero["Year"].between(YEAR_MIN, YEAR_MAX)].set_index("Year").reindex(YEARS)
bracero["Mexicans"] = pd.to_numeric(
    bracero["Mexicans"].astype(str).str.replace(",", "", regex=False),
    errors="coerce"
)

# Use guestworkers_visa_H2A.csv (starts in 1987)
h2a_path = "../data/guestworkers_visa_H2A.csv"
h2a = pd.read_csv(h2a_path, na_values=["NA", ""])
year_col = "Fiscal Year" if "Fiscal Year" in h2a.columns else "Year"
h2a[year_col] = pd.to_numeric(h2a[year_col].astype(str).str.extract(r"(\d{4})")[0], errors="coerce")
h2a = h2a.dropna(subset=[year_col]).drop_duplicates(subset=[year_col])
h2a = h2a[h2a[year_col].between(YEAR_MIN, YEAR_MAX)].set_index(year_col).reindex(YEARS)
h2a_vals = pd.to_numeric(
    h2a["H-2A Visas Issued"].astype(str).str.replace(",", "", regex=False),
    errors="coerce"
)

stat_abs = pd.read_csv("../data/Statistical_Abstract_US_1943.csv", na_values=["NA", ""])
stat_abs["Year"] = pd.to_numeric(stat_abs["Year"], errors="coerce")
stat_abs = stat_abs[stat_abs["Year"].between(YEAR_MIN, YEAR_MAX)].set_index("Year").reindex(YEARS)
stat_abs["No111_p103_Mexico_immigration"] = pd.to_numeric(
    stat_abs["No111_p103_Mexico_immigration"].astype(str).str.replace(",", "", regex=False),
    errors="coerce"
)


def plot_people_panel(ax, people_lines, mex_dotted_specs, line_colors=None, assign_colors=False):
    colors_out = {} if line_colors is None else dict(line_colors)
    legend_handles = []

    for key, label, series in people_lines:
        positive = series.where(series > 0)
        if assign_colors:
            line, = ax.plot(positive.index, positive.values, ls="-", lw=1.6, zorder=3)
            color = line.get_color()
            colors_out[key] = color
        else:
            color = colors_out[key]
            ax.plot(positive.index, positive.values, color=color, ls="-", lw=1.6, zorder=3)
        legend_handles.append(Line2D([0], [0], color=color, lw=1.6, ls="-", label=label))

    for col, label, ref_key in mex_dotted_specs:
        if col not in t39.columns:
            continue
        color = colors_out[ref_key]
        series = t39[col].where(t39[col] > 0)
        ax.plot(series.index, series.values, color=color, ls=":", lw=1.8, zorder=3.5)
        legend_handles.append(Line2D([0], [0], color=color, lw=1.8, ls=":", label=label))

    return colors_out, legend_handles


def build_figure(lang: str, save_path: str) -> None:
    txt = I18N[lang]

    plt.rcParams.update({
        "font.sans-serif": "DejaVu Sans",
        "axes.edgecolor": "#333333",
        "axes.linewidth": 0.8,
    })

    fig, (ax1, ax2, ax3) = plt.subplots(
        nrows=3, ncols=1, figsize=(8.5, 10.4), sharex=True,
        gridspec_kw={"hspace": 0.34}
    )

    # --- Panel A: Maize Production & Net Exports ---
    ax1.plot(us_prod.index, symlog_series(us_prod.values), color=COLOR_US, ls="-", lw=1.8, zorder=3)
    ax1.plot(mex_prod.index, symlog_series(mex_prod.values), color=COLOR_MEX, ls="-", lw=1.8, zorder=3)

    ax1.plot(us_net_exp.index, symlog_series(us_net_exp.values), color=COLOR_US, ls=":", lw=1.8, zorder=3)
    ax1.plot(mex_net_exp.index, symlog_series(mex_net_exp.values), color=COLOR_MEX, ls=":", lw=1.8, zorder=3)

    ax1.plot(us_bilat_net_exp.index, symlog_series(us_bilat_net_exp.values), color=COLOR_US, ls="--", lw=1.7, zorder=3)
    ax1.plot(mex_bilat_net_exp.index, symlog_series(mex_bilat_net_exp.values), color=COLOR_MEX, ls="--", lw=1.7, zorder=3)

    ax1.axhline(symlog_series(0.0), color="#555555", lw=0.7, alpha=0.5, zorder=1)
    ax1.set_ylabel(txt["maize_ylabel"], fontsize=9.5)
    format_symlog_ticks(ax1, [-50, -10, -1, 0, 1, 10, 100, 400])
    ax1.set_ylim(symlog_series(-60), symlog_series(500))
    ax1.grid(True, which="major", ls="--", alpha=0.3, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.text(PANEL_LABEL_X, 1.06, "A", transform=ax1.transAxes, ha="left", va="bottom", fontproperties=PANEL_LABEL_FONT, color="#111111")

    legend_1 = [
        Line2D([0], [0], color=COLOR_US, lw=2, ls="-", label=txt["us"]),
        Line2D([0], [0], color=COLOR_MEX, lw=2, ls="-", label=txt["mexico"]),
        Line2D([0], [0], color="#333333", lw=1.8, ls="-", label=txt["production"]),
        Line2D([0], [0], color="#333333", lw=1.8, ls=":", label=txt["overall_net_export"]),
        Line2D([0], [0], color="#333333", lw=1.7, ls="--", label=txt["bilateral_net_export"]),
    ]
    ax1.legend(
        handles=legend_1, title=txt["maize_legend_title"], title_fontsize=9.0,
        loc="center left", bbox_to_anchor=(1.02, 0.5),
        frameon=False, fontsize=8.2
    )

    people_lines = [
        ("Removals", txt["removals"], t39["Removals"]),
        ("Administrative_Returns", txt["admin_returns"], t39["Administrative_Returns"]),
        ("Enforcement_Returns", txt["enforce_returns"], t39["Enforcement_Returns"]),
        ("Expulsions", txt["expulsions"], t39["Expulsions"]),
        ("Bracero", txt["bracero"], bracero["Mexicans"]),
        ("H2A", txt["h2a"], h2a_vals),
        ("StatAbs", txt["stat_abs"], stat_abs["No111_p103_Mexico_immigration"]),
    ]

    mex_dotted_specs = [
        ("T42d_MX_Removals_Total", txt["mex_removals"], "Removals"),
        ("T40d_MX_NonCZ_Administrative_Returns", txt["mex_admin"], "Administrative_Returns"),
        ("T41d_MX_NonCZ_Enforcement_Returns", txt["mex_enforce"], "Enforcement_Returns"),
        ("T34d_MX_NonCz_Expulsions_and_Apprehensions", txt["mex_exp_app"], "Expulsions"),
    ]

    # --- Panel B: People (log scale) ---
    line_colors, legend_b_handles = plot_people_panel(
        ax2, people_lines, mex_dotted_specs, assign_colors=True
    )
    ax2.set_yscale("log")
    ax2.set_ylabel(txt["people_log_ylabel"], fontsize=9.5)
    ax2.grid(True, which="major", ls="--", alpha=0.3, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.text(PANEL_LABEL_X, 1.06, "B", transform=ax2.transAxes, ha="left", va="bottom", fontproperties=PANEL_LABEL_FONT, color="#111111")
    ax2.legend(
        handles=legend_b_handles,
        title=txt["immigration_legend_title"], title_fontsize=9.0,
        loc="center left", bbox_to_anchor=(1.02, 0.5),
        frameon=False, fontsize=7.8
    )

    # --- Panel C: Non-log (linear) version of Panel B ---
    _, legend_c_handles = plot_people_panel(
        ax3, people_lines, mex_dotted_specs, line_colors=line_colors, assign_colors=False
    )
    ax3.set_ylabel(txt["people_lin_ylabel"], fontsize=9.5)
    ax3.set_xlabel(txt["xlabel"], fontsize=10)
    ax3.yaxis.set_major_formatter(ticker.StrMethodFormatter("{x:,.0f}"))
    ax3.grid(True, which="major", ls="--", alpha=0.3, zorder=0)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)
    ax3.text(PANEL_LABEL_X, 1.06, "C", transform=ax3.transAxes, ha="left", va="bottom", fontproperties=PANEL_LABEL_FONT, color="#111111")
    ax3.legend(
        handles=legend_c_handles,
        title=txt["immigration_legend_title"], title_fontsize=9.0,
        loc="center left", bbox_to_anchor=(1.02, 0.5),
        frameon=False, fontsize=7.8
    )

    # ---------------------------------------------------------
    # Vertical Reference Lines (black) + Rotated Year Labels Above Every Panel
    # ---------------------------------------------------------
    ha_align = "left" if MARKER_LABEL_ROTATION == 45 else "center"
    for yr in MARKER_YEARS:
        for ax in (ax1, ax2, ax3):
            ax.axvline(yr, color="black", linestyle="-", linewidth=0.75, zorder=1.5)
            ax.text(
                yr, 1.03, str(yr),
                transform=ax.get_xaxis_transform(),
                ha=ha_align, va="bottom", rotation=MARKER_LABEL_ROTATION,
                fontsize=MARKER_LABEL_FONTSIZE, color="#111111",
                clip_on=False
            )

    # ---------------------------------------------------------
    # X-Axis Ticks: 20-yr labels, 10-yr medium ticks, 1-yr minor ticks
    # ---------------------------------------------------------
    major_20_ticks = [y for y in range(1900, 2025, 20)]
    decade_10_ticks = [y for y in range(1900, 2025, 10) if y % 20 != 0]

    for ax in (ax1, ax2, ax3):
        ax.set_xlim(YEAR_MIN, YEAR_MAX)
        ax.set_xticks(major_20_ticks)
        ax.set_xticklabels([str(y) for y in major_20_ticks], fontsize=8.5)
        ax.xaxis.set_minor_locator(ticker.MultipleLocator(1))

        ax.tick_params(axis="x", which="major", bottom=True, labelbottom=True, length=6.5, width=0.9)
        ax.tick_params(axis="x", which="minor", bottom=True, length=2.2, width=0.5)

        ax_dec = ax.twiny()
        ax_dec.set_xlim(YEAR_MIN, YEAR_MAX)
        ax_dec.xaxis.set_ticks_position("bottom")
        ax_dec.xaxis.set_label_position("bottom")
        ax_dec.spines["top"].set_visible(False)
        ax_dec.spines["left"].set_visible(False)
        ax_dec.spines["right"].set_visible(False)
        ax_dec.spines["bottom"].set_visible(False)
        ax_dec.set_xticks(decade_10_ticks)
        ax_dec.set_xticklabels([])
        ax_dec.tick_params(axis="x", which="major", bottom=True, labelbottom=False, length=4.5, width=0.75)

    fig.subplots_adjust(left=0.15, right=0.66, top=0.93, bottom=0.07)
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Figure successfully saved to {save_path}")


for lang_code, path in OUTPUT_FILES.items():
    build_figure(lang_code, path)


"""Forest plot of genetic correlations with risk tolerance (Figure 1 of the article).

Our two estimates are read from the logs written by run_genetic_correlation.sh,
so the figure always matches the LDSC output. The previously published
estimates are point values taken from the literature; their standard errors are
not reported in the main text of those articles, so they are drawn without
confidence intervals.

Usage (from this directory):
    conda run -n figs python make_forest_plot.py OUTPUT_DIR
Writes OUTPUT_DIR/forest_rg_en.pdf and OUTPUT_DIR/forest_rg_es.pdf.
"""
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
Z95 = 1.959964


def read_rg(log_name):
    text = (HERE / log_name).read_text()
    m = re.search(r"^Genetic Correlation: (-?[\d.]+) \(([\d.]+)\)$", text, re.M)
    return float(m.group(1)), float(m.group(2))


OURS = [
    # key, log file
    ("neb", "risk_tolerance_x_number_children.log"),
    ("afb", "risk_tolerance_x_age_first_birth.log"),
]

# Published point estimates (no SE in the main text of the source articles).
LITERATURE = [
    ("afb_mills", -0.25),  # Mills et al. (2021): "AFB ~-0.25"
    ("afs_linner", -0.33),  # Karlsson Linner et al. (2019)
    ("teen_linner", 0.25),  # Karlsson Linner et al. (2019)
    ("partners_linner", 0.52),  # Karlsson Linner et al. (2019)
]

LABELS = {
    "en": {
        "neb": "Number of children ever born",
        "afb": "Age at first birth",
        "afb_mills": "Age at first birth (Mills et al., 2021)",
        "afs_linner": "Age at first sexual intercourse (Linnér et al., 2019)",
        "teen_linner": "Teenage conception (Linnér et al., 2019)",
        "partners_linner": "Number of sexual partners (Linnér et al., 2019)",
        "ours": "This study",
        "lit": "Previous studies",
        "xlabel": "Genetic correlation with risk tolerance ($r_g$)",
        "legend_ours": "Estimate and 95% confidence interval",
        "legend_lit": "Published point estimate",
        "dec": ".",
    },
    "es": {
        "neb": "Número de hijos",
        "afb": "Edad al primer hijo",
        "afb_mills": "Edad al primer hijo (Mills et al., 2021)",
        "afs_linner": "Edad en la primera relación sexual (Linnér et al., 2019)",
        "teen_linner": "Embarazo adolescente (Linnér et al., 2019)",
        "partners_linner": "Número de parejas sexuales (Linnér et al., 2019)",
        "ours": "Este estudio",
        "lit": "Estudios previos",
        "xlabel": "Correlación genética con la tolerancia al riesgo ($r_g$)",
        "legend_ours": "Estimación e intervalo de confianza del 95 %",
        "legend_lit": "Estimación puntual publicada",
        "dec": ",",
    },
}


def fmt(x, dec, nd):
    s = f"{x:.{nd}f}".replace("-", "−")
    return s.replace(".", dec)


def plot(lang, out_dir):
    L = LABELS[lang]
    ours = [(k, *read_rg(f)) for k, f in OURS]

    plt.rcParams.update({"font.family": "serif", "font.size": 9,
                         "mathtext.fontset": "dejavuserif"})
    fig, ax = plt.subplots(figsize=(6.3, 3.2))

    # Rows from top to bottom: header, ours, gap, header, literature.
    rows = []
    y = 0
    rows.append(("header", L["ours"], y)); y -= 1
    for k, rg, se in ours:
        rows.append(("ours", (k, rg, se), y)); y -= 1
    y -= 0.4
    rows.append(("header", L["lit"], y)); y -= 1
    for k, rg in LITERATURE:
        rows.append(("lit", (k, rg), y)); y -= 1

    ax.axvline(0, color="0.5", lw=0.8, zorder=0)
    yticks, ylabels = [], []
    for kind, payload, yy in rows:
        if kind == "header":
            yticks.append(yy)
            ylabels.append(payload)
            continue
        if kind == "ours":
            k, rg, se = payload
            lo, hi = rg - Z95 * se, rg + Z95 * se
            ax.errorbar(rg, yy, xerr=Z95 * se, fmt="o", color="black",
                        ms=5, capsize=2.5, lw=1)
            txt = (f"{fmt(rg, L['dec'], 3)} [{fmt(lo, L['dec'], 3)}; "
                   f"{fmt(hi, L['dec'], 3)}]")
        else:
            k, rg = payload
            ax.plot(rg, yy, "o", mfc="white", mec="black", ms=5)
            txt = ("≈ " if k == "afb_mills" else "") + fmt(rg, L["dec"], 2)
        ax.text(1.02, yy, txt, va="center", transform=ax.get_yaxis_transform())
        yticks.append(yy)
        ylabels.append("    " + L[k])

    ax.set_yticks(yticks)
    ax.set_yticklabels(ylabels, ha="left")
    ax.tick_params(axis="y", pad=250)
    headers = {L["ours"], L["lit"]}
    for t in ax.get_yticklabels():
        if t.get_text() in headers:
            t.set_fontweight("bold")
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(y + 0.4, 0.6)
    ax.set_xlim(-0.7, 0.7)
    ticks = [-0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6]
    ax.set_xticks(ticks)
    ax.set_xticklabels([fmt(t, L["dec"], 1) if t else "0" for t in ticks])
    ax.set_xlabel(L["xlabel"])
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)

    h1 = ax.errorbar([], [], xerr=[], fmt="o", color="black", ms=5,
                     capsize=2.5, lw=1)
    (h2,) = ax.plot([], [], "o", mfc="white", mec="black", ms=5)
    ax.legend([h1, h2], [L["legend_ours"], L["legend_lit"]], loc="upper center",
              bbox_to_anchor=(0.5, -0.22), ncol=2, frameon=False, fontsize=8)

    out = Path(out_dir) / f"forest_rg_{lang}.pdf"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    for lang in ("en", "es"):
        plot(lang, out_dir)

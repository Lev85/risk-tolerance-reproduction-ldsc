"""Forest plot of genetic correlations with risk tolerance (Figure 2 of the article, Discussion).

Our estimates are read from the logs written by run_genetic_correlation.sh
(sexes combined) and run_sex_specific.sh (by sex),
so the figure always matches the LDSC output. The previously published
estimates and their standard errors are taken from the supplementary tables of
the source articles (see LITERATURE below).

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
    # Sex-specific analysis (run_sex_specific.sh).
    ("neb_f", "risk_tolerance_x_number_children_female.log"),
    ("neb_m", "risk_tolerance_x_number_children_male.log"),
    ("afb_f", "risk_tolerance_x_age_first_birth_female.log"),
    ("afb_m", "risk_tolerance_x_age_first_birth_male.log"),
]

# Published estimates: key, rg, SE.
# Song & Zhang (2024), Sci Adv 10:eadj6958, Results text (UK Biobank, by sex).
# Mills et al. (2021), Nat Hum Behav, Supplementary Table 11 (sex-specific AFB).
# Karlsson Linner et al. (2019), Nat Genet, Supplementary Table 9.
LITERATURE = [
    ("neb_song_f", 0.144, 0.038),
    ("neb_song_m", 0.366, 0.037),
    ("afb_mills_f", -0.2508, 0.0261),
    ("afb_mills_m", -0.2911, 0.0670),
    ("afs_linner", -0.3323, 0.0318),
    ("teen_linner", 0.2461, 0.0490),
    ("partners_linner", 0.5201, 0.0186),
]

LABELS = {
    "en": {
        "neb": "Number of children, sexes combined",
        "afb": "Age at first birth, sexes combined",
        "neb_f": "Number of children, women",
        "neb_m": "Number of children, men",
        "afb_f": "Age at first birth, women",
        "afb_m": "Age at first birth, men",
        "neb_song_m": "Number of children, men (Song and Zhang, 2024)",
        "neb_song_f": "Number of children, women (Song and Zhang, 2024)",
        "afb_mills_f": "Age at first birth, women (Mills et al., 2021)",
        "afb_mills_m": "Age at first birth, men (Mills et al., 2021)",
        "afs_linner": "Age at first sexual intercourse (Karlsson Linnér et al., 2019)",
        "teen_linner": "Teenage conception (Karlsson Linnér et al., 2019)",
        "partners_linner": "Number of sexual partners (Karlsson Linnér et al., 2019)",
        "ours": "This study",
        "lit": "Previous studies",
        "xlabel": "Genetic correlation with risk tolerance ($r_g$)",
        "dec": ".",
    },
    "es": {
        "neb": "Número de hijos, ambos sexos",
        "afb": "Edad al primer hijo, ambos sexos",
        "neb_f": "Número de hijos, mujeres",
        "neb_m": "Número de hijos, hombres",
        "afb_f": "Edad al primer hijo, mujeres",
        "afb_m": "Edad al primer hijo, hombres",
        "neb_song_m": "Número de hijos, hombres (Song y Zhang, 2024)",
        "neb_song_f": "Número de hijos, mujeres (Song y Zhang, 2024)",
        "afb_mills_f": "Edad al primer hijo, mujeres (Mills et al., 2021)",
        "afb_mills_m": "Edad al primer hijo, hombres (Mills et al., 2021)",
        "afs_linner": "Edad en la primera relación sexual (Karlsson Linnér et al., 2019)",
        "teen_linner": "Embarazo adolescente (Karlsson Linnér et al., 2019)",
        "partners_linner": "Número de parejas sexuales (Karlsson Linnér et al., 2019)",
        "ours": "Este estudio",
        "lit": "Estudios previos",
        "xlabel": "Correlación genética con la tolerancia al riesgo ($r_g$)",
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
    fig, ax = plt.subplots(figsize=(6.3, 5.3))

    # Rows from top to bottom: header, ours, gap, header, literature.
    rows = []
    y = 0
    rows.append(("header", L["ours"], y)); y -= 1
    for k, rg, se in ours:
        rows.append(("ours", (k, rg, se), y)); y -= 1
    y -= 0.4
    rows.append(("header", L["lit"], y)); y -= 1
    for k, rg, se in LITERATURE:
        rows.append(("lit", (k, rg, se), y)); y -= 1

    ax.axvline(0, color="0.5", lw=0.8, zorder=0)
    yticks, ylabels = [], []
    for kind, payload, yy in rows:
        yticks.append(yy)
        if kind == "header":
            ylabels.append(payload)
            continue
        k, rg, se = payload
        lo, hi = rg - Z95 * se, rg + Z95 * se
        # Filled circles: this study; open circles: previous studies.
        mfc = "black" if kind == "ours" else "white"
        ax.errorbar(rg, yy, xerr=Z95 * se, fmt="o", color="black", mfc=mfc,
                    ms=5, capsize=2.5, lw=1)
        ax.text(1.02, yy,
                f"{fmt(rg, L['dec'], 3)} [{fmt(lo, L['dec'], 3)}; "
                f"{fmt(hi, L['dec'], 3)}]",
                va="center", transform=ax.get_yaxis_transform())
        ylabels.append("    " + L[k])

    ax.set_yticks(yticks)
    ax.set_yticklabels(ylabels, ha="left")
    ax.tick_params(axis="y", length=0, pad=250)
    headers = {L["ours"], L["lit"]}
    for t in ax.get_yticklabels():
        if t.get_text() in headers:
            t.set_fontweight("bold")
    ax.set_ylim(y + 0.4, 0.6)
    ax.set_xlim(-0.7, 0.7)
    ticks = [-0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6]
    ax.set_xticks(ticks)
    ax.set_xticklabels([fmt(t, L["dec"], 1) if t else "0" for t in ticks])
    ax.set_xlabel(L["xlabel"])
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)

    out = Path(out_dir) / f"forest_rg_{lang}.pdf"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    for lang in ("en", "es"):
        plot(lang, out_dir)

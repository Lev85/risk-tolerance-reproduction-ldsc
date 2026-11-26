"""Binned LD Score regression plot (Figure 1 of the article, Results 3.1).

For each trait, the SNPs used in the corresponding genetic-correlation analysis
(risk tolerance and NEB: the risk x NEB pair; AFB: the risk x AFB pair) are
grouped into NBINS bins of equal size by LD score, and the mean chi^2 (= Z^2) of
each bin is plotted against its mean LD score. The line is the LDSC fit,
E[chi^2] = intercept + N * h2 / M * L2, using the intercept and h2 reported in
the logs of run_genetic_correlation.sh.

Only bin means are written to the figure: no per-SNP value from the SSGAC
files leaves this directory.

Usage (from this directory):
    conda run -n figs python make_ldsc_plot.py OUTPUT_DIR
Writes OUTPUT_DIR/ldsc_bins_en.pdf and OUTPUT_DIR/ldsc_bins_es.pdf.
"""
import gzip
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
NBINS = 50
COMPLEMENT = str.maketrans("ACGT", "TGCA")

PAIRS = {
    "neb": ("number_children.sumstats.gz", "risk_tolerance_x_number_children.log"),
    "afb": ("age_first_birth.sumstats.gz", "risk_tolerance_x_age_first_birth.log"),
}
# panel key, pair whose SNPs are used, phenotype number in that log
PANELS = [("risk", "neb", 1), ("neb", "neb", 2), ("afb", "afb", 2)]

LABELS = {
    "en": {"risk": "Risk tolerance", "neb": "Number of children ever born",
           "afb": "Age at first birth", "x": "LD score (bin mean)",
           "y": r"Mean $\chi^2$ in bin", "icpt": "intercept", "dec": "."},
    "es": {"risk": "Tolerancia al riesgo", "neb": "Número de hijos",
           "afb": "Edad al primer hijo", "x": "LD score (media del tramo)",
           "y": r"$\chi^2$ medio del tramo", "icpt": "intercepto", "dec": ","},
}


def read_sumstats(name):
    out = {}
    with gzip.open(HERE / name, "rt") as f:
        next(f)
        for line in f:
            p = line.split()
            # munge_sumstats.py --merge-alleles keeps every HapMap3 SNP;
            # those removed by QC have empty fields.
            if len(p) != 5 or "NA" in p:
                continue
            snp, a1, a2, z, n = p
            out[snp] = (a1, a2, float(z), float(n))
    return out


def read_ldscores():
    l2, m = {}, 0
    for c in range(1, 23):
        with gzip.open(HERE / "eur_w_ld_chr" / f"{c}.l2.ldscore.gz", "rt") as f:
            next(f)
            for line in f:
                p = line.split()
                l2[p[1]] = float(p[5])
        m += int((HERE / "eur_w_ld_chr" / f"{c}.l2.M_5_50").read_text().split()[0])
    return l2, m


def compatible(x, y):
    ax, ay = {x[0], x[1]}, {y[0], y[1]}
    return ax == ay or ax == {a.translate(COMPLEMENT) for a in ay}


def read_fit(log_name, pheno):
    text = (HERE / log_name).read_text()
    block = text.split("Heritability of phenotype")[pheno]
    h2 = float(re.search(r"Total Observed scale h2: (-?[\d.]+)", block).group(1))
    icpt = float(re.search(r"Intercept: (-?[\d.]+)", block).group(1))
    return h2, icpt


def binned(l2_vals, chi2):
    order = np.argsort(l2_vals)
    groups = np.array_split(order, NBINS)
    return (np.array([l2_vals[g].mean() for g in groups]),
            np.array([chi2[g].mean() for g in groups]))


def compute():
    l2, m = read_ldscores()
    risk = read_sumstats("risk_tolerance.sumstats.gz")
    data = {}
    for pair, (fname, log) in PAIRS.items():
        other = read_sumstats(fname)
        snps = [s for s in risk if s in l2 and s in other
                and compatible(risk[s], other[s])]
        print(pair, "SNPs:", len(snps))
        data[pair] = (snps, other)
    panels = []
    for key, pair, pheno in PANELS:
        snps, other = data[pair]
        src = risk if key == "risk" else other
        x = np.array([l2[s] for s in snps])
        chi2 = np.array([src[s][2] ** 2 for s in snps])
        n = np.mean([src[s][3] for s in snps])
        h2, icpt = read_fit(PAIRS[pair][1], pheno)
        bx, by = binned(x, chi2)
        panels.append((key, bx, by, h2, icpt, n * h2 / m))
    return panels


def fmt(x, dec, nd):
    return f"{x:.{nd}f}".replace("-", "−").replace(".", dec)


def plot(panels, lang, out_dir):
    L = LABELS[lang]
    plt.rcParams.update({"font.family": "serif", "font.size": 9,
                         "mathtext.fontset": "dejavuserif"})
    fig, axes = plt.subplots(1, 3, figsize=(6.5, 2.4), sharex=True)
    for ax, (key, bx, by, h2, icpt, slope) in zip(axes, panels):
        ax.plot(bx, by, "o", ms=3, mfc="white", mec="black", mew=0.7)
        xs = np.array([0, bx.max() * 1.03])
        ax.plot(xs, icpt + slope * xs, "-", color="black", lw=1)
        ax.axhline(1, color="0.6", lw=0.7, ls=":")
        ax.set_title(L[key], fontsize=9)
        ax.text(0.04, 0.96,
                f"$h^2_{{SNP}}$ = {fmt(h2, L['dec'], 3)}\n"
                f"{L['icpt']} = {fmt(icpt, L['dec'], 4)}",
                transform=ax.transAxes, va="top", fontsize=8)
        ax.set_xlim(0, xs[1])
        lo = min(0.9, by.min() - 0.05)
        ax.set_ylim(lo, by.max() + 0.1)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        if L["dec"] == ",":
            ax.xaxis.set_major_formatter(
                matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
            ax.yaxis.set_major_formatter(
                matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    axes[0].set_ylabel(L["y"])
    axes[1].set_xlabel(L["x"])
    fig.tight_layout()
    out = Path(out_dir) / f"ldsc_bins_{lang}.pdf"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    panels = compute()
    for lang in ("en", "es"):
        plot(panels, lang, out_dir)

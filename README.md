# Genetic correlation between risk tolerance and reproductive behavior

Scripts for the LD Score Regression (LDSC) analysis reported in the
accompanying article: genetic correlations between risk tolerance
(Linnér et al., 2019) and number of children ever born / age at first birth
(Barban et al., 2016).

**The GWAS summary statistics are not included.** Under the SSGAC terms of
use they cannot be redistributed. Register at the SSGAC data portal
(<https://thessgac.com>), download the three files below, and place them,
uncompressed, in this directory:

- `RISK_GWAS_MA_UKBreplication.txt`
- `NumberChildrenEverBorn_Pooled.txt`
- `AgeFirstBirth_Pooled.txt`

## Pipeline

1. `check_data.sh` – checks that the three files are present and identical
   (SHA-256) to those analyzed in the article (and the four sex-specific
   files, if present).
2. `setup_ldsc.sh` – clones LDSC (Python 3 port, `CBIIT/ldsc`, branch
   `ldsc39`, pinned to commit `6c67395`), creates the `ldsc39` conda environment (Python 3.9) and
   downloads the European 1000 Genomes LD scores from Zenodo (record 8182036);
   the same archive includes the HapMap3 SNP list (`eur_w_ld_chr/w_hm3.snplist`)
   used by `munge_sumstats.py`.
3. `munge_sumstats.sh` – runs `munge_sumstats.py` on each file.
4. `run_genetic_correlation.sh` – runs `ldsc.py --rg` for each trait pair.
5. `run_sex_specific.sh` – repeats steps 3 and 4 for the four sex-specific
   NEB and AFB files, each paired with the sex-combined risk tolerance file
   already processed in step 3 (optional; needs the four files listed below).

The `.log` files are the LDSC outputs behind the results in the article.

## Sex-specific files (step 5)

Step 5 uses the NEB and AFB summary statistics estimated separately in women
and in men; the risk tolerance GWAS is available only for both sexes
combined. It needs four more files from the same section of the SSGAC portal
(Barban et al., 2016), uncompressed here:

- `NumberChildrenEverBorn_Female.txt`
- `NumberChildrenEverBorn_Male.txt`
- `AgeFirstBirth_Female.txt`
- `AgeFirstBirth_Male.txt`

(On the portal the two `_Male` files are described as "Female only" by
mistake; the file names are correct.) The sample sizes used, and how they were
derived, are documented in the script.

## Figures

The two figures of the article are produced by two Python scripts, run in a
separate conda environment (the article used Python 3.11.18, matplotlib
3.11.2 and NumPy 2.4.6):

```bash
conda create -y -n figs python=3.11 matplotlib
conda run -n figs python make_ldsc_plot.py OUTPUT_DIR    # Figure 1
conda run -n figs python make_forest_plot.py OUTPUT_DIR  # Figure 2
```

- `make_ldsc_plot.py` – binned LD Score regression for each trait: mean
  chi-squared statistic in 50 equal-sized bins of SNPs ordered by LD score,
  with the LDSC fit. It needs the `.sumstats.gz` files from step 3 and the
  LD scores from step 2, and reads the fitted intercepts and heritabilities
  from the logs of step 4. Only bin means are written to the figure.
- `make_forest_plot.py` – forest plot of the genetic correlations, read
  from the logs of steps 4 and 5, next to previously published estimates
  (Karlsson Linnér et al., 2019, Supplementary Table 9; Mills et al., 2021,
  Supplementary Table 11; Song and Zhang, 2024).

Each script writes an English and a Spanish version of its figure as PDF.

## License

The code in this repository is released under the MIT License (see
`LICENSE`). The license does not cover the GWAS summary statistics, which are
subject to the SSGAC terms of use, nor LDSC, which is downloaded by
`setup_ldsc.sh` and distributed under its own license (GPL-3.0).

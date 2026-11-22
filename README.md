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
   (SHA-256) to those analyzed in the article.
2. `setup_ldsc.sh` – clones LDSC (Python 3 port, `CBIIT/ldsc`, branch
   `ldsc39`, pinned to commit `6c67395`), creates the `ldsc39` conda environment (Python 3.9) and
   downloads the European 1000 Genomes LD scores from Zenodo (record 8182036);
   the same archive includes the HapMap3 SNP list (`eur_w_ld_chr/w_hm3.snplist`)
   used by `munge_sumstats.py`.
3. `munge_sumstats.sh` – runs `munge_sumstats.py` on each file.
4. `run_genetic_correlation.sh` – runs `ldsc.py --rg` for each trait pair.

The `.log` files are the LDSC outputs behind the results in the article
(the munge logs show `/content/` input paths because the original run was
done on Google Colab).

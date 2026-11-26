#!/bin/bash
set -e

# Limpia (munge) el archivo de tolerancia al riesgo (UKB + replicación, sin 23andMe)
# N = 431,126 (UKB) + 35,445 (replicación) = 466,571
conda run -n ldsc39 python ldsc/munge_sumstats.py \
  --sumstats RISK_GWAS_MA_UKBreplication.txt \
  --snp MarkerName --a1 A1 --a2 A2 --p Pval \
  --frq EAF_A1 \
  --signed-sumstats Beta,0 \
  --N 466571 \
  --merge-alleles eur_w_ld_chr/w_hm3.snplist \
  --out risk_tolerance

# Limpia (munge) el archivo de número de hijos (Barban et al. 2016)
# N = 343,072 (metaanálisis publicado) - 13,635 (23andMe, excluido de los
# archivos públicos; Barban et al. 2016, Supplementary Table 1) = 329,437
conda run -n ldsc39 python ldsc/munge_sumstats.py \
  --sumstats NumberChildrenEverBorn_Pooled.txt \
  --snp SNPID --a1 A1 --a2 A2 --p Pvalue \
  --frq Freq_HapMap \
  --signed-sumstats Zscore,0 \
  --N 329437 \
  --merge-alleles eur_w_ld_chr/w_hm3.snplist \
  --out number_children

# Limpia (munge) el archivo de edad al primer hijo (Barban et al. 2016)
# N = 251,151 (metaanálisis publicado) - 9,370 (23andMe, excluido de los
# archivos públicos; Barban et al. 2016, Supplementary Table 1) = 241,781
conda run -n ldsc39 python ldsc/munge_sumstats.py \
  --sumstats AgeFirstBirth_Pooled.txt \
  --snp SNPID --a1 A1 --a2 A2 --p Pvalue \
  --frq Freq_HapMap \
  --signed-sumstats Zscore,0 \
  --N 241781 \
  --merge-alleles eur_w_ld_chr/w_hm3.snplist \
  --out age_first_birth

echo "Munge completo para los tres archivos."

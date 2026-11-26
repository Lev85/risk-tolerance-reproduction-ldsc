#!/bin/bash
set -e

# Análisis por sexo (complementario a los pasos 3 y 4): correlación genética
# entre la tolerancia al riesgo (GWAS conjunto de ambos sexos) y NEB/AFB
# estimados por separado en mujeres y en hombres (Barban et al. 2016).
#
# Requiere, además de los archivos del pipeline principal, cuatro archivos
# del portal del SSGAC (sección Barban et al. 2016), descomprimidos aquí:
#   - NumberChildrenEverBorn_Female.txt
#   - NumberChildrenEverBorn_Male.txt
#   - AgeFirstBirth_Female.txt
#   - AgeFirstBirth_Male.txt
# (en el portal, los dos archivos _Male aparecen descritos por error como
# "Female only"; el nombre del archivo es el correcto).
#
# N = metaanálisis publicado por sexo (Barban et al. 2016, Supplementary Note)
#     menos 23andMe, que los archivos públicos excluyen (Supplementary Table 1):
#   NEB mujeres 225,230 - 13,635 = 211,595
#   NEB hombres 103,909 - 10,974 =  92,935
#   AFB mujeres 189,656 -  9,370 = 180,286
#   AFB hombres  48,408 -      0 =  48,408

munge() {  # $1 archivo de entrada, $2 N, $3 prefijo de salida
  conda run -n ldsc39 python ldsc/munge_sumstats.py \
    --sumstats "$1" \
    --snp SNPID --a1 A1 --a2 A2 --p Pvalue \
    --frq Freq_HapMap \
    --signed-sumstats Zscore,0 \
    --N "$2" \
    --merge-alleles eur_w_ld_chr/w_hm3.snplist \
    --out "$3"
}

munge NumberChildrenEverBorn_Female.txt 211595 number_children_female
munge NumberChildrenEverBorn_Male.txt    92935 number_children_male
munge AgeFirstBirth_Female.txt          180286 age_first_birth_female
munge AgeFirstBirth_Male.txt             48408 age_first_birth_male

for t in number_children_female number_children_male \
         age_first_birth_female age_first_birth_male; do
  conda run -n ldsc39 python ldsc/ldsc.py \
    --rg risk_tolerance.sumstats.gz,$t.sumstats.gz \
    --ref-ld-chr eur_w_ld_chr/ \
    --w-ld-chr eur_w_ld_chr/ \
    --out risk_tolerance_x_$t
done

echo "Análisis por sexo completo."

#!/bin/bash
set -e

# Paso 1 del pipeline (check_data.sh): comprobar las estadísticas resumen de GWAS.
#
# Los tres archivos se distribuyen SOLO a través del portal de datos del
# SSGAC (https://thessgac.com). Sus condiciones de uso prohíben volver a
# publicar o compartir los datos (ni siquiera con coautores): cada persona
# que vaya a reproducir el análisis debe registrarse, aceptar las
# condiciones y descargar los archivos por su cuenta. Por eso este script
# NO descarga nada: solo comprueba que los archivos están en este directorio
# y que son idénticos a los usados en el artículo (suma SHA-256).
#
# Archivos a descargar manualmente del portal del SSGAC y descomprimir aquí:
#   - RISK_GWAS_MA_UKBreplication.txt    Linnér et al. (2019), tolerancia al
#                                        riesgo, UKB + replicación (sin 23andMe)
#   - NumberChildrenEverBorn_Pooled.txt  Barban et al. (2016), número de hijos
#   - AgeFirstBirth_Pooled.txt           Barban et al. (2016), edad al primer hijo
#
# Opcionales, solo para el análisis por sexo (run_sex_specific.sh):
#   - NumberChildrenEverBorn_Female.txt, NumberChildrenEverBorn_Male.txt
#   - AgeFirstBirth_Female.txt, AgeFirstBirth_Male.txt
#   Si están, se comprueban también; si no, se avisa y se sigue.

SUMS_FILE=$(mktemp)
trap 'rm -f "$SUMS_FILE"' EXIT
cat > "$SUMS_FILE" <<'SUMS'
e3bcb6ee3c8d7a337314c1c10de84744d652461ca2df85a50d6690e91d9d82e1  RISK_GWAS_MA_UKBreplication.txt
7598aed89518387cfa9324e9b4c6acfcc8a75db11b06df2f120150e1327a8f9e  NumberChildrenEverBorn_Pooled.txt
63b7d8a9343c9dc635ff75decf157e4a1048d70a03a42ce0338bcab6fb2ce8bf  AgeFirstBirth_Pooled.txt
SUMS

SEX_SUMS=(
  "3fc686fecfd76901792ac91101fa2d8e15648232c590b33064978328c19101cb  NumberChildrenEverBorn_Female.txt"
  "b1c9f4e2a2aefa1ae35df36c6f3d48887c4edb3970b2eebcd3a7162f0831b2b2  NumberChildrenEverBorn_Male.txt"
  "a8ee3e83550f0ce18554cf03015b7e96c9877bf50776ebc1472764f8f5b6563a  AgeFirstBirth_Female.txt"
  "505f527fa2a917fcb29ecf68bc0c258a0bdb081f0dbeba361d857a1229828424  AgeFirstBirth_Male.txt"
)
sex_present=0
for line in "${SEX_SUMS[@]}"; do
  f=${line##* }
  if [ -f "$f" ]; then
    echo "$line" >> "$SUMS_FILE"; sex_present=$((sex_present + 1))
  fi
done
if [ "$sex_present" -lt ${#SEX_SUMS[@]} ]; then
  echo "Nota: faltan archivos por sexo ($sex_present de ${#SEX_SUMS[@]}); run_sex_specific.sh necesita los cuatro."
fi

missing=0
while read -r _ f; do
  if [ ! -f "$f" ]; then
    echo "FALTA: $f (descárgalo del portal del SSGAC: https://thessgac.com)"
    missing=1
  fi
done < "$SUMS_FILE"
[ "$missing" -eq 0 ] || exit 1

if sha256sum -c "$SUMS_FILE"; then
  echo "Los archivos presentes coinciden con los del artículo."
else
  echo "AVISO: algún archivo no coincide con la versión usada en el artículo."
  echo "Puede ser otra versión publicada por el SSGAC; los resultados podrían variar."
  exit 1
fi

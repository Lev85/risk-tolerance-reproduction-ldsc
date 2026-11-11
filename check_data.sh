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

SUMS_FILE=$(mktemp)
trap 'rm -f "$SUMS_FILE"' EXIT
cat > "$SUMS_FILE" <<'SUMS'
e3bcb6ee3c8d7a337314c1c10de84744d652461ca2df85a50d6690e91d9d82e1  RISK_GWAS_MA_UKBreplication.txt
7598aed89518387cfa9324e9b4c6acfcc8a75db11b06df2f120150e1327a8f9e  NumberChildrenEverBorn_Pooled.txt
63b7d8a9343c9dc635ff75decf157e4a1048d70a03a42ce0338bcab6fb2ce8bf  AgeFirstBirth_Pooled.txt
SUMS

missing=0
while read -r _ f; do
  if [ ! -f "$f" ]; then
    echo "FALTA: $f (descárgalo del portal del SSGAC: https://thessgac.com)"
    missing=1
  fi
done < "$SUMS_FILE"
[ "$missing" -eq 0 ] || exit 1

if sha256sum -c "$SUMS_FILE"; then
  echo "Los tres archivos están presentes y coinciden con los del artículo."
else
  echo "AVISO: algún archivo no coincide con la versión usada en el artículo."
  echo "Puede ser otra versión publicada por el SSGAC; los resultados podrían variar."
  exit 1
fi

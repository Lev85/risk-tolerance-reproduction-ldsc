#!/bin/bash
set -e

# Clona la adaptación a Python 3 de LDSC (CBIIT/ldsc, rama ldsc39), si no existe ya,
# y la fija en el commit exacto usado en el artículo (LDSC 3.0.1, 2026-01-16),
# para que futuros cambios en la rama no alteren los resultados.
LDSC_COMMIT=6c673952cee74bd5c57aef1555a03b1c015399a0
[ -d ldsc ] || git clone -b ldsc39 https://github.com/CBIIT/ldsc.git
git -C ldsc checkout -q "$LDSC_COMMIT"

# Crea un entorno conda dedicado con Python 3.9, si no existe ya
# Nota: no se usa requirements.txt porque fija versiones de 2017
# (pandas 0.20.3, numpy 1.16.6) que ya no se pueden compilar con
# pip/setuptools actuales. Se instalan versiones modernas en su lugar.
conda env list | grep -q ldsc39 || conda create -y --name ldsc39 python=3.9
conda run -n ldsc39 pip install numpy pandas scipy bitarray

# Descarga los LD scores de referencia (población europea, 1000 Genomes).
# El mismo paquete incluye eur_w_ld_chr/w_hm3.snplist (la lista de HapMap3 que usa
# munge_sumstats.py), así que no hace falta descargarla por separado.
# Nota: los enlaces originales de data.broadinstitute.org ya no funcionan
# (devuelven 404 tras redirigir); se usa el mirror en Zenodo en su lugar.
# Sin -q, para que un fallo de descarga se vea en el log en vez de morir en silencio.
[ -d eur_w_ld_chr ] || { wget https://zenodo.org/records/8182036/files/eur_w_ld_chr.tar.gz?download=1 -O eur_w_ld_chr.tar.gz && tar -xzf eur_w_ld_chr.tar.gz; }

echo "LDSC preparado: código descargado, entorno conda creado y LD scores de referencia descargados."

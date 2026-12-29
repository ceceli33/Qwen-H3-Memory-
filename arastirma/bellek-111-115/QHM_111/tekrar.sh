#!/bin/sh
set -eu
umask 077
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 -B dogrula.py
: "${QHM_T170:?Önce AVUL T170 kaynak dizinini mutlak yol ile belirtin.}"
test -f "$QHM_T170/t170.py"
gecici=$(mktemp -d)
trap 'rm -rf -- "$gecici"' EXIT
cp -R deney KILIT.json PLAN.md EK_KILIT.json EK_PLAN.md ek*.py gozlem.py "$gecici/"
(
cd "$gecici"
python3 -B deney/akis111.py taban
python3 -B deney/akis111.py gelistir
python3 -B deney/akis111.py sinama
python3 -B deney/son111.py hesap
python3 -B ek.py
python3 -B ek_veri.py egitim
python3 -B ek_veri.py sinama
python3 -B ek_ogren.py son
python3 -B gozlem.py
)
python3 -B - "$gecici" <<'PY'
from pathlib import Path
import json,sys
def ayir(z):
    if isinstance(z,list):return [ayir(v) for v in z]
    if isinstance(z,dict):return {k:ayir(v) for k,v in z.items() if k not in ('okuma_sn','amac','adim')}
    return z
for f in ('SONUC.json','EK.json','EK_SON.json','GOZLEM.json'):
    a,b=(json.loads((p/f).read_text()) for p in [Path.cwd(),Path(sys.argv[1])])
    assert ayir(a)==ayir(b), f
    print(f,'toplu sonuçları eşleşti.')
PY

"""Özgün koşu için yerel ve önceden doğrulanmış arşiv konumlarını okur."""
from pathlib import Path
import json
import os
import re


def kaynak(ad, *alanlar):
    if not os.environ.get("QHM_ARSIV"):
        raise ValueError("Özgün deney için QHM_ARSIV gerekli. Açık sayıları dogrula.py ile denetleyin.")
    yol = Path(os.environ["QHM_ARSIV"]).expanduser()
    kayit = json.loads(yol.read_text(encoding="utf-8"))[ad]
    dizin = Path(kayit["dizin"]).expanduser()
    if not dizin.is_absolute() or not dizin.is_dir():
        raise ValueError(ad + " için mutlak yerel arşiv yolu gerekli")
    ozet = {k: kayit[k] for k in alanlar}
    if not all(isinstance(x, str) and re.fullmatch("[a-f0-9]{64}", x) for x in ozet.values()):
        raise ValueError(ad + " için beklenen SHA-256 eksik veya geçersiz")
    return dizin, ozet

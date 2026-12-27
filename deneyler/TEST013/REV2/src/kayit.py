"""QHM TEST013. Tam durum dosyası: şema, kimlik, her dizinin özeti. Eksik, bozuk, yarım veya başka kaynağa ait kayıt açılmaz; hiçbir alan varsayılanla doldurulmaz."""
import hashlib
import io
import json
import zipfile
import numpy as np

DOSYA_SEMA = "QHM13-DURUM-1"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def dizi_ozeti(v):
    v = np.ascontiguousarray(v)
    return sha(f"{v.dtype.str}{v.shape}".encode() + v.tobytes())


def ozet(d):
    """Durumun içerik özeti; dosya biçiminden ve süreden bağımsız."""
    return sha(json.dumps({k: dizi_ozeti(np.asarray(d[k])) for k in sorted(d)}, sort_keys=True).encode())


def paketle(d, kimlik):
    """d: 'ogrenci/', 'cevre/', 'okur/' önekli diziler. kimlik: köken, dünya, kaynak özetleri, yaşanan tur, durum adı."""
    d = {k: np.asarray(v) for k, v in d.items()}
    if any(v.dtype.hasobject for v in d.values()):
        raise ValueError("Nesne dizisi kaydedilemez")
    ust = {"sema": DOSYA_SEMA, "kimlik": kimlik, "diziler": {k: dizi_ozeti(v) for k, v in sorted(d.items())}}
    ust["imza"] = sha(json.dumps(ust, sort_keys=True).encode())
    b = io.BytesIO()
    np.savez(b, **{k: d[k] for k in sorted(d)}, ust=np.frombuffer(json.dumps(ust, sort_keys=True).encode(), np.uint8))
    return b.getvalue()


def ac(b, beklenen=None):
    """beklenen: kimliğin tutması gereken alanları. Dönen: (diziler, kimlik)."""
    try:
        with np.load(io.BytesIO(b), allow_pickle=False) as z:
            d = {k: z[k] for k in z.files}
    except (zipfile.BadZipFile, ValueError, OSError, EOFError, KeyError, NotImplementedError) as exc:
        raise ValueError("Durum dosyası okunamadı (bozuk veya yarım)") from exc
    if "ust" not in d:
        raise ValueError("Durum dosyasında üst bilgi yok")
    ust = json.loads(d.pop("ust").tobytes())
    imza = ust.pop("imza", None)
    if ust.get("sema") != DOSYA_SEMA or imza != sha(json.dumps(ust, sort_keys=True).encode()):
        raise ValueError("Durum dosyasının şeması veya imzası geçersiz")
    if set(d) != set(ust["diziler"]):
        raise ValueError("Durum dosyasında eksik veya fazla alan: " + ", ".join(sorted(set(d) ^ set(ust["diziler"])))[:200])
    for k, v in d.items():
        if dizi_ozeti(v) != ust["diziler"][k]:
            raise ValueError("Bozuk alan " + k)
    for k, v in (beklenen or {}).items():
        if ust["kimlik"].get(k) != v:
            raise ValueError(f"Durum başka bir kaynağa ait: {k}")
    return d, ust["kimlik"]


def parca(d, on):
    return {k[len(on):]: v for k, v in d.items() if k.startswith(on)}

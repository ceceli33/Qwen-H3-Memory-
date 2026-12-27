"""TEST014 için yükleyici. TEST013'ün son tam durumunu açar ve yeni olaylarla sürdürür; hiçbir eski deneyi yeniden koşturmaz.
Örnek: python yukleyici.py PROJE_KOKU TEST013_KOSU_DIZINI KOPYA YENI_KLASOR [DEVRE] [TOHUM]"""
import sys
sys.dont_write_bytecode = True
import json
import os
from pathlib import Path
os.environ["OPENBLAS_CORETYPE"] = "Haswell"
for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import numpy as np
import deney12 as d12
import kayit
import veri as V
import yasam
from devam import DevreOkuru


def yukle(proje, kosu, kopya):
    """Dönen: (yaşam hattı, okur, imleç, kimlik). Koşu tamamlanmamışsa, dosya damgayla uyuşmuyorsa veya donmuş ağ başkaysa durur."""
    kosu = Path(kosu)
    tamam, liste = [json.loads((kosu / a).read_bytes()) for a in ("TAMAM.json", "ozel/TEST014_BASLANGIC.json")]
    V.kontrol(kayit.sha((kosu / "ozel/TEST014_BASLANGIC.json").read_bytes()) == tamam["ozetler"]["ozel/TEST014_BASLANGIC.json"], "Başlangıç listesi damgayla uyuşmuyor")
    b = (kosu / liste["ogrenciler"][kopya]["dosya"]).read_bytes()
    V.kontrol(kayit.sha(b) == liste["ogrenciler"][kopya]["sha256"] == tamam["ozel"][f"Y_{kopya}_0_3"], "Son durum dosyası damgayla uyuşmuyor")
    w = V.ag_sec(kopya, "ILK", d12.hazirla(proje))                    # yalnız donmuş ağ kaynakları okunur ve özetleri doğrulanır
    d, kim = kayit.ac(b, {"kopya": kopya, "ad": "Y_3", "ag": kayit.ozet(w)})
    h, imlec = yasam.Hat.durumdan(d, kim["dunya"])
    return h, yasam.okur_kur(w, kayit.parca(d, "okur/")), imlec, kim


def kaydet(yol, h, okur, imlec, kim, ad):
    """Yeni duruma yeni ad verilir; var olan dosyanın üstüne yazılmaz. Geri okunup açılmadan kayıt başarılı sayılmaz."""
    yol, d = Path(yol), h.durum(okur, imlec)
    b = kayit.paketle(d, {**kim, "ad": ad, "tur": 16 * h.no})
    yol.parent.mkdir(parents=True, exist_ok=True)
    with yol.open("xb") as f:
        f.write(b)
        f.flush()
        os.fsync(f.fileno())
    g, _ = kayit.ac(yol.read_bytes(), {"kopya": kim["kopya"], "ad": ad, "ag": kim["ag"]})
    yasam.Hat.durumdan(g, kim["dunya"])
    V.kontrol(kayit.ozet(g) == kayit.ozet(d), "Kayıt geri okunamadı")
    return kayit.ozet(d)


def izsiz(h):
    """Kalıcı davranışı sınamak için ayrı kopya: geçici ağ, geçici kapı ve bekleyen yaşantı okunmaz. Asıl hat değişmez."""
    return yasam.kopya(h).N.kalici


def main(proje, kosu, kopya, hedef, devre=16, tohum=1510013):
    h, okur, imlec, kim = yukle(proje, kosu, kopya)
    b = V.bolum(DevreOkuru(okur), kim["koken"], int(tohum), 90, "N", 16 * int(devre))      # yeni olaylar; tohumu yeni deney belirler
    v = izsiz(h)(b["m"][0].ravel(), b["z"][0].reshape(-1, 192), b["x"][0].reshape(-1, 24))
    n0 = h.no
    h.yasa(b)
    oz = kaydet(Path(hedef) / f"{kopya}_devam.npz", h, okur, {"onceki": imlec, "tohum": int(tohum), "devre": h.no}, kim, "TEST014_ORNEK")
    print(f"{kopya}: {16 * n0} turdan {16 * h.no} tura sürdü (önceki 1168 tur hariç) · izsiz ilk karar farkı {float(np.asarray(v).ravel()[0]):+.3f} · yeni ödül {np.mean(h.odul[n0:]):+.3f} · durum {oz[:12]}")


if __name__ == "__main__":
    main(*sys.argv[1:7])

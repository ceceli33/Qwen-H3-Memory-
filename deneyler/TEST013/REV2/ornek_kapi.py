"""Arşivsiz CPU örneği. Üç sentetik tohumda kalıcı kapının etkisini ölçer."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
import numpy as np
from orgu import Orgu
from ogrenci import Ogrenci


def birim(x):
    return x / (1e-8 + np.linalg.norm(x, axis=1, keepdims=True))


def ornek(tohum, sure):
    """Tersleme 5 ya da 28 devre sürer. İki kolda aynı dış rastgelelik kullanılır."""
    r = np.random.default_rng(tohum)
    merkez = np.c_[birim(r.normal(size=(24, 16))), birim(r.normal(size=(24, 8)))]
    yon = r.choice([-1., 1.], len(merkez))
    ag = Orgu()
    ag.dogur(merkez, np.full((24, 2), 4.))
    gecmis = [np.empty((0, 24)), np.empty((0, 3)), np.empty(0), np.empty((0, len(ag.w)))]
    ogr = Ogrenci(ag, gecmis, tohum, yapi=None, uyku="GERIYE", tavan=24)
    for t in range(88):
        # Öğrenci örneği görür. Çevrenin doğru yönünü veya değişim anını görmez.
        k = r.choice(len(merkez), 48)
        x = merkez[k] + .05 * r.normal(size=(48, 24))
        x = np.c_[birim(x[:, :16]), birim(x[:, 16:])]
        v = ogr.karar(np.zeros(48), np.zeros((48, 192)), x)
        e = np.where(r.random(48) < .1, r.choice([-1., 1.], 48),
                     np.where(v > 0, 1., -1.)).reshape(16, 3)
        hedef = -yon if 60 <= t < 60 + sure else yon
        p = .5 + .15 * (e * hedef[k].reshape(16, 3)).sum(1)
        ogr.sonuc(e, np.where(r.random(16) < p, 1., -1.))
    panel = (np.zeros(24), np.zeros((24, 192)), merkez)
    ag_cikisi = ogr.k.oku(*panel)
    kalici = ogr.kalici(*panel)
    np.testing.assert_array_equal(kalici, ag_cikisi * ogr.kalici_carpan(merkez))
    def puan(v):
        return float(100 * np.mean((v > 0) == (hedef > 0)))
    return len(ogr.kk), puan(kalici), puan(ag_cikisi)


def goster():
    print("Küçük sentetik deney · Resmî Colab ölçümlerinden ayrı")
    print("24 merkez, 60 devre öğrenme, 28 devre sınama")
    for ad, sure in (("Geçici değişim", 5), ("Kalıcı değişim", 28)):
        satirlar = [ornek(t, sure) for t in (3, 7, 12)]
        kapili, notr = np.mean(satirlar, axis=0)[1:]
        print(f"{ad}   kapılı %{kapili:.2f}   nötr %{notr:.2f}   fark {kapili-notr:+.2f} puan")
    print("Merkezler önceden verildi. Bu örnek öğrenilen yönün okunmasını sınar.")


if __name__ == "__main__":
    goster()

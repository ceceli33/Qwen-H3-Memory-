"""TEST015 · Yapay dört kural. Python 3.10+, NumPy, aynı dizinde memory15.py.

Dört ayrı dönüşün doğruluğunu ve aynı öğrenci son iki yola kısıtlanınca
oluşan farkı ölçer. Tüm girdiler burada üretilir. Bu küçük gösterim
resmî deneyin verilerini, başlangıç öğrencilerini veya sonuçlarını kullanmaz.
"""
from copy import deepcopy

import numpy as np

from memory15 import Area


def panel():
    # Sekiz erken işaret ve iki geç yön, toplam 16 olası girdi.
    erken = np.repeat(np.arange(8), 2)
    gec = np.tile([-1.0, 1.0], 8)
    x = np.column_stack((np.eye(16)[erken], gec))
    # Her iki kural 16 örneğin sekizinde farklı cevap ister.
    hedef = np.array([gec * (1 - 2 * ((erken & maske) > 0))
                      for maske in (0, 1, 2, 4)])
    if not np.array_equal(hedef @ hedef.T, 16 * np.eye(4)):
        raise ValueError("Dört kuralın dengesi bozuldu")
    return x, hedef


def akis(rng, adet):
    # Her devrede 16 tur, her turda üç eylem. Tekil teslimler çevrede kalır.
    boyut = (adet, 16, 3)
    girdiler = rng.integers(0, 16, size=boyut)
    kesif = rng.random(boyut)
    sans = rng.random(boyut)
    return list(zip(girdiler, kesif, sans))


def devre(alan, x, hedef, olay, sira=None):
    i, kesif, sans = olay
    gozlem = x[i.ravel()]
    F = alan.F(gozlem)
    puan = alan.read(F, "SECIM" if sira is None else "TAM")
    # %10 olasılıkla seçilen yön ters çevrilir.
    e = np.where(puan.reshape(16, 3) > 0, 1.0, -1.0)
    e *= np.where(kesif < 0.10, -1.0, 1.0)
    olasilik = np.where(e == hedef[i], 0.80, 0.20)
    y = np.where((sans < olasilik).sum(axis=1) >= 2, 1.0, -1.0)
    if sira is None:
        alan.select(F, e, y)
    else:
        alan.update(F, gozlem, e, y, sira)


def ogren(x, hedefler, rng):
    alan = Area(x, [np.zeros(len(x))], 0, "full")
    sayac = 0
    for hedef in hedefler:
        for olay in akis(rng, 24):
            devre(alan, x, hedef, olay, sayac)
            sayac += 1
        # Bu örnekte eğitim bölümlerinin bittiği an açıkça verilir.
        alan.finish(sayac)
    return alan


def son_iki(alan):
    kopya = deepcopy(alan)
    son = sorted(range(len(kopya.W)), key=lambda i: (kopya.birth[i], i),
                 reverse=True)[:2]
    kopya.cur = son.index(kopya.cur) if kopya.cur in son else 0
    for ad in ("W", "tags", "birth", "source"):
        setattr(kopya, ad, [getattr(kopya, ad)[i] for i in son])
    kopya.reset()
    return kopya


def donus(kayit, x, hedef, olaylar):
    alan = deepcopy(kayit)
    ilk = np.stack(alan.W).copy()
    F = alan.F(x)
    puanlar = []
    for t in range(len(olaylar) + 1):
        if t:
            devre(alan, x, hedef, olaylar[t - 1])
        if t in (0, 1, 4):
            karar = np.where(alan.read(F, "SECIM") > 0, 1.0, -1.0)
            puanlar.append(np.mean(karar == hedef))
    if not np.array_equal(ilk, np.stack(alan.W)):
        raise ValueError("Dönüş sırasında katsayılar değişti")
    return puanlar


def ornek(tohum=4003):
    x, hedefler = panel()
    rng = np.random.default_rng(tohum)
    ilk = ogren(x, hedefler, rng)
    if len(ilk.W) < 3:
        raise ValueError("Karşılaştırma için en az üç yol gerekli")
    olaylar = akis(rng, 4)
    print("Yapay CPU örneği · 16 girdide dört ayrı geri dönüş")
    print("Eğitim sınırları verildi. Dönüşte yalnız seçim açık.")
    for ad, kayit in (("Tüm yollar", ilk), ("Son iki yol", son_iki(ilk))):
        sonuc = np.array([donus(kayit, x, y, olaylar) for y in hedefler])
        if sonuc.shape != (4, 3) or not ((sonuc >= 0) & (sonuc <= 1)).all():
            raise ValueError("Ölçüm aralığı bozuldu")
        print(f"\n{ad} · {len(kayit.W)} seçenek")
        print("Kural        İlk      16 tur      64 tur")
        for i, satir in enumerate(sonuc, 1):
            print(f"{i:5d} " + " ".join(f"{p:10.2%}" for p in satir))
        print("Ort.  " + " ".join(f"{p:10.2%}" for p in sonuc.mean(0)))
    print("\nPuanlar yalnızca bu yapay örneğe aittir.")


if __name__ == "__main__":
    ornek()

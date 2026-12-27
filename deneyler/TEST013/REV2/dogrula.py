"""TEST013 REV2 · Eşli köken ortalamalarından kararları ve ek tanıyı denetler."""
import json
import math
import sys
from pathlib import Path
from statistics import mean, median


def kontrol(kosul, alan):
    if not kosul:
        raise ValueError(f"Beklenmeyen değer · {alan}")


def sayilar(x, alan):
    kontrol(isinstance(x, list) and len(x) == 3, alan)
    kontrol(all(type(t) in (int, float) and math.isfinite(t) for t in x), alan)
    return x


def fark(t, a, b, alan):
    x, y = (sayilar(t[k][alan], alan) for k in (a, b))
    return [i - j for i, j in zip(x, y)]


def sinirlar(t, a, b):
    return [mean(fark(t, a, b, "eski")) >= -2 - 1e-9,
            mean(fark(t, a, b, "odul")) >= -0.02 - 1e-9,
            mean(fark(t, a, b, "olum")) <= 0.5 + 1e-9]


def karar(ana, yan):
    """Ana karşılaştırmaların her birine uygulanan iki puanlık eşik."""
    if all(yan) and all(mean(v) >= 2 - 1e-9 and sum(x > 0 for x in v) >= 2 for v in ana):
        return "desteklendi"
    for v in ana:
        # Bir kökeni tek tek çıkardığımızda kalan iki kökenin ortalamaları.
        sil = [mean(v[:i] + v[i+1:]) for i in range(3)]
        if max([mean(v)] + sil) < 2 - 1e-9:
            return "olumsuz"
    return "belirsiz"


def dogrula(veri):
    kontrol(veri["surum"] == "TEST013 REV2", "sürüm")
    n, d, z = (veri[k] for k in ("kokenler", "dunya", "zamanlama"))
    kontrol((n, d, z) == (3, 2, 2), "deney düzeni")
    c, sure, dev = (veri[k] for k in ("kontrol", "sure", "devam"))
    kontrol(c["eslesme"] == n*d*z and c["erken_ayrisma"] == 0, "eşleşme")
    kontrol(c["en_az_dogum"] > 0 and c["birlesik_ustun"] == 11, "yapı ve dönüş")
    kontrol(c["bekleyen_tanik"] == n*d*z, "bekleyen tanık")
    kontrol(dev["asama"] == 86 and dev["baslangic_sayisi"] == n*d, "kapsam")
    kontrol(dev["olcum_sayisi"] == n*d*110, "başlangıç ölçümleri")
    for alan in ("olcum_farki", "temel_devam_farki"):
        kontrol(0 <= dev[alan] <= 1e-9, alan)
    for tip, adet in (("kesme", 24), ("son", n*d)):
        r = dev[tip]
        kontrol(r["adet"] == r["tam_esit"] == adet, tip)
        kontrol(r["ayrik"] == 0 and 0 <= r["en_buyuk_fark"] <= 1e-9, tip)
        kontrol(256 <= r["en_kisa"] <= r["en_uzun"], tip)

    A, B, C, Y = (veri[k] for k in ("A", "B", "C", "Y"))
    for t in [A, B, Y, *C.values()]:
        for kol in t.values():
            for alan, deger in kol.items():
                for x in sayilar(deger, alan):
                    if alan not in ("odul", "olum"):
                        kontrol(0 <= x <= 100, alan)

    H = {"DEVAM": "desteklendi"}
    ana = {"A": [fark(A, "KAPI", "GUVEN", "once_60")]}
    H["A"] = karar(ana["A"], sinirlar(A, "KAPI", "GUVEN") +
                   [mean(fark(A, "KAPI", "GUVEN", "sabit_60")) >= -1 - 1e-9])
    for soru, a, b, k in (("B", "KANIT", "RAST_ESIT", "KUCUK"),
                          ("B_EK", "KANIT_288", "RAST_288", "KUCUK_288")):
        ana[soru] = [fark(B, a, rakip, "donus16") for rakip in ("DEGISIMSIZ", b, k)]
        H[soru] = karar(ana[soru], sinirlar(B, a, "DEGISIMSIZ"))

    def izsiz(akislar):
        return [fark(C[u], "GERIYE", kol, "izsiz") for u in akislar
                for kol in ("DOGRUDAN", "ODUL", "SECILMIS")]

    ana["C"] = izsiz(["DON"])
    ana["C_KALICI"] = izsiz(["KAL", "TEHLIKE"])
    H["C"] = karar(ana["C"], sinirlar(C["DON"], "GERIYE", "DOGRUDAN") +
                   [mean(v) >= -1 - 1e-9 for v in izsiz(["DUZ", "KAL", "TEHLIKE"])])
    H["C_KALICI"] = karar(ana["C_KALICI"], sinirlar(C["KAL"], "GERIYE", "DOGRUDAN")
                          + sinirlar(C["TEHLIKE"], "GERIYE", "DOGRUDAN"))
    ana["Y"] = [fark(Y, "BIRLESIK", "YALIN", "donus16")]
    H["Y"] = karar(ana["Y"], sinirlar(Y, "BIRLESIK", "YALIN") +
                   [mean(fark(Y, "BIRLESIK", k, "yasam")) >= -1 - 1e-9
                    for k in ("A_KAPALI", "B_KAPALI", "C_KAPALI")])
    kontrol(H == veri["hukum"], "kararlar")
    hedef = {"A": [-0.351], "B": [6.481, 4.125, 6.160], "B_EK": [6.494, 4.039, 6.011],
             "C": [0.773, -0.290, -0.308], "Y": [12.758],
             "C_KALICI": [60.194, 61.041, 60.303, 12.264, 13.574, 13.867]}
    for k, vs in ana.items():
        kontrol(len(vs) == len(hedef[k]) and
                all(abs(mean(v) - x) <= 0.000500001 for v, x in zip(vs, hedef[k])), k)
        print(k, H[k], "·", " / ".join(f"{mean(v):+.3f}" for v in vs), "puan")

    def yayin(x, beklenen, alan, basamak=2):
        kontrol(abs(x - beklenen) <= 0.5 * 10**(-basamak) + 1e-9, alan)
        print(alan, f"{x:.{basamak}f}")

    for k, hedef in (("YALIN", 68.03), ("BIRLESIK", 67.51)):
        yayin((mean(Y[k]["N"]) + mean(Y[k]["U"])) / 2, hedef, k + " · N/U")
    yayin(mean(fark(Y, "BIRLESIK", "YALIN", "uzun_izsiz")), 1.46, "İzsiz U farkı")
    yayin(mean(fark(B, "KANIT_288", "KANIT", "donus16")), 0.01, "32 ek hücre farkı")
    kontrol(sure["tur"] == 1280, "CPU ölçüm süresi")
    cpu = sure["saniye"]
    for a, v in cpu.items():
        kontrol(min(sayilar(v, a)) > 0, "işlem zamanı")
    for f, hedef in ((min, 11.90), (median, 11.48)):
        yayin(f(cpu["BIRLESIK"]) / f(cpu["YALIN"]), hedef, "CPU oranı · " + f.__name__)
    print("Devam", H["DEVAM"], "·", dev["kesme"]["adet"], "kesme")
    print("Ek tanı · resmî hükümlerin dışında")
    ek = veri["ek_tani"]
    for u in ("KAL", "DON", "TEHLIKE"):
        kontrol(ek[u]["son"] == C[u]["GERIYE"]["izsiz"], "kapılı " + u)
        farklar = [x-y for x, y in zip(ek[u]["son"], sayilar(ek[u]["son_kapisiz"], u))]
        yayin(mean(farklar), {"KAL": 66.98, "DON": 0., "TEHLIKE": 13.27}[u],
              u + " · kapılı ve kapısız fark")
    kontrol(ek["KAL"]["kapi_olusan"] == ek["KAL"]["kapi_ustun"] == n*d*z, "KAL")
    yayin(mean(sayilar(ek["KAL"]["once_son_kapi"], "KAL")), 81.60, "Önceki ağ ve son kapı")
    t = ek["tek_zamanlama"]
    for alan, beklenen in (("N_kapili", 56.84), ("N_kapisiz", 81.57),
                           ("U_kapili", 76.63), ("U_kapisiz", 56.54),
                           ("cift_dogru_celiski", 47.41), ("cift_dogru_ortak", 82.67)):
        yayin(mean(sayilar(t[alan], alan)), beklenen, alan)
    return H


if __name__ == "__main__":
    yol = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("sonuc.json")
    dogrula(json.loads(yol.read_text(encoding="utf-8")))

"""TEST012 REV1. Açık köken özetlerinden altı kararı çevrimdışı hesaplar."""
import json
import math
from pathlib import Path
from statistics import mean
import sys

GURULTU = ("degisim_60_once", "degisim_60_es", "degisim_60_sonra")


def denetle(ok, neden):
    if not ok:
        raise ValueError(neden)


def vektor(x):
    denetle(len(x) == 3 and all(math.isfinite(v) for v in x), "Üç sonlu değer gerekli")
    return x


def fark(tablo, aday, rakip):
    return [a - b for a, b in zip(vektor(tablo[aday]), vektor(tablo[rakip]))]


def karar(ana, yan=True, gecerli=True):
    # Her ölçüt, iyi yönü pozitif olacak biçimde dönüştürüldü.
    # Son alan köken koşulu. 'yon' iyileşmeyi, 'esik' eşiği sayar.
    if not gecerli:
        return "geçersiz"
    ok = yan
    for d, esik, kip in ana:
        if isinstance(d, (float, int)):
            if d < esik:
                return "olumsuz"
            continue
        vektor(d)
        if mean(d) < esik - 1e-9:
            if max((sum(d) - v) / 2 for v in d) < esik - 1e-9:
                return "olumsuz"
            ok = False
        if kip == "yon" and sum(v > 0 for v in d) < 2:
            ok = False
        if kip == "esik" and sum(v >= esik - 1e-9 for v in d) < 2:
            ok = False
    return "desteklendi" if ok else "belirsiz"


def bekleme(c, kol, dallar=GURULTU):
    # Her köken ve dal için ikişer dünya, üçer takvim.
    toplam = [vektor(c[kol][d]["bekleme_toplami"]) for d in dallar]
    return [sum(satir) / (6 * len(dallar)) for satir in zip(*toplam)]


def dogrula(s):
    denetle(s["surum"] == "TEST012 REV1" and s["asama"] == 76, "Koşu kapsamı")
    denetle(s["duzen"] == dict(koken=3, dunya=2, takvim=3, ufuk_tur=320), "Deney düzeni")
    a, b, c, d = (s[k] for k in ("A_O2", "B_donus16", "C_akis", "D_izsiz"))
    cpu = {k: min(vektor(v)) for k, v in s["cpu_s"].items()}
    denetle(min(cpu.values()) > 0, "Geçersiz CPU süresi")
    t = s["teknik"]
    a_ok = (0 <= t["butce_sapma_max"] < .03 and 0 <= t["ozdeslik_max"] < 1e-8
            and 0 <= t["ozdeslik_puan_max"] < .1 and 0 <= t["dogum_farki_max"] < 1e-12
            and 0 <= t["geri_takma_max"] < 1e-8)
    denetle(t["dogumlu_kosu"] == 36, "Doğum denetimi")
    h = {}

    def koru(k):
        x = s["koruma"][k]
        return (mean(vektor(x["eski"])) >= -2 and mean(vektor(x["olum"])) <= .5
                and mean(vektor(x["odul"])) >= -.02
                and (k not in ("A", "D") or mean(vektor(x["erken"])) >= -2))

    h["A"] = karar([(fark(a, "KULLANIM", r), 2, "yon") for r in ("HEMEN_DAR", "RAST_ESIT")],
                   koru("A") and mean(vektor(s["A_ses_farki"])) >= -2, a_ok)
    h["A_verim"] = karar([(fark(a, "KULLANIM", "HEMEN"), -1, None),
                          (-cpu["A_KULLANIM"] / cpu["A_HEMEN"], -.75, None)], koru("A"), a_ok)
    h["B"] = karar([(fark(b, "KANIT", "KUCUK"), 2, "yon")], koru("B"))
    h["D_tasarruf"] = karar([(-cpu["B_KANIT"] / cpu["B_YOK"], -.85, None),
                             (fark(b, "KANIT", "YOK"), -2, None)], koru("D_tasarruf"))
    for dal in (*GURULTU, "degisim_80"):
        for kol in c.values():
            for n, sure in zip(vektor(kol[dal]["yakalanan"]), vektor(kol[dal]["bekleme_toplami"])):
                denetle(0 <= n <= 6 and sure % 16 == 0 and
                        16*n + 320*(6-n) <= sure <= 320*6, "Yakalama sayısı veya süre")

    bek = {k: bekleme(c, k) for k in c}
    basari = {}
    for kol in ("GUVEN", "ODUL"):
        yakala = [sum(v) * 100 / 18 for v in zip(*(c[kol][x]["yakalanan"] for x in GURULTU))]
        temiz = [n * 100 / 6 for n in c[kol]["degisim_80"]["yakalanan"]]
        acik = [-x for x in s["C_acik"][kol]]
        basari[kol] = [(yakala, 70, "esik"), (acik, -15, "esik"), (temiz, 85, "esik"),
                       (fark(bek, "SABIT48", kol), 0, "yon")]
    h["C"] = karar(basari["GUVEN"], koru("C") and mean(fark(s["C_sabit"], "GUVEN", "DONUK")) >= -2)
    gecikme = mean(fark(bek, "GUVEN", "ODUL"))
    eski = {k: bekleme(c, k, (*GURULTU, "degisim_80")) for k in c}
    karisik = mean(fark(eski, "GUVEN", "ODUL"))
    denetle(round(gecikme, 2) == -47.41 and round(karisik, 2) == -57.11, "Bekleme farkı")
    denetle(gecikme <= -32 and mean(fark(s["C_acik"], "GUVEN", "ODUL")) <= 5, "Bekleme hedefi")
    denetle(all(mean(v) >= esik for v, esik, _ in basari["ODUL"]), "Ödül kontrolü")
    for kol in ("SECILMIS", "ODUL", "ODUL_ESIT"):
        ana = [(fark(d["BOZ"], kol, r), 2, "yon") for r in ("RASTGELE", "TEKRARSIZ")]
        yan = all(mean(fark(d[x], kol, "TEKRARSIZ")) >= -1 for x in ("DUZ", "KAL"))
        if kol == "SECILMIS":
            h["D"] = karar(ana, yan and koru("D"), 0 <= t["temiz_fark_max"] < .02)
        else:
            denetle(yan and all(mean(v) >= e for v, e, _ in ana), "Basit yazım kontrolü")

    # Sonuç tabloları ile uyuşmazlıkları, hüküm aynı kalsa bile bildir.
    for tablo, beklenen in [
        (a, {"BUYUMEZ": 77.62, "HUCRESIZ_TEKRAR": 77.62, "HEMEN_TEKRARSIZ": 79.94,
             "HEMEN": 83.04, "HEMEN_256": 82.54, "KULLANIM": 80.53}),
        (b, {"KANIT": 79.29, "KUCUK": 79.06, "YOK": 80.50}),
        (s["C_son"], {"GUVEN": 52.22, "ODUL": 54.39, "GUVEN_DONUSSUZ": 54.74}),
        (bek, {"GUVEN": 98.37, "ODUL": 145.78, "SABIT48": 192.00}),
        (d["BOZ"], {"SECILMIS": 74.54, "RASTGELE": 71.48, "TEKRARSIZ": 71.73,
                    "ODUL": 74.31, "ODUL_ESIT": 75.00}),
    ]:
        for k, v in beklenen.items():
            denetle(round(mean(vektor(tablo[k])), 2) == v, "Sonuç tablosu uyuşmuyor " + k)
    for pay, payda, oran in [("A_HEMEN_256", "A_HEMEN", .560), ("A_KULLANIM", "A_HEMEN", .737),
                             ("B_KANIT", "B_YOK", .882), ("B_KUCUK", "B_YOK", .678)]:
        denetle(round(cpu[pay] / cpu[payda], 3) == oran, "CPU oranı uyuşmuyor " + pay)
    denetle(h == s["hukumler"], "Hükümler uyuşmuyor")
    print("TEST012 REV1 · 76 aşama · köken özetlerinden hesaplanan sonuçlar")
    for k in ("A", "A_verim", "B", "C", "D", "D_tasarruf"):
        print(k, h[k])
    print("O2 doğruluğu (%)", {k: round(mean(vektor(v)), 4) for k, v in a.items()})
    print("CPU oranı (256 / 384)", round(cpu["A_HEMEN_256"] / cpu["A_HEMEN"], 3))
    print("Nadir dönüş farkı (puan)", round(mean(fark(b, "KANIT", "KUCUK")), 2))
    print("Gürültüde bekleme (tur)", {k: round(mean(v), 2) for k, v in bek.items()})
    print("GÜVEN − ÖDÜL (tur)", round(gecikme, 2), "· temiz dal eklenirse", round(karisik, 2))
    print("Bozulma sonrası izsiz doğruluk (%)", {k: round(mean(v), 2) for k, v in d["BOZ"].items()})
    return h


if __name__ == "__main__":
    yol = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("sonuc.json")
    dogrula(json.loads(yol.read_text(encoding="utf-8")))

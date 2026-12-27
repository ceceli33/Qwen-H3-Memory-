"""TEST011 REV1. Python 3 ile çalıştırın. İsteğe bağlı argüman açık JSON dosyasıdır."""
import json
import math
import sys
from pathlib import Path
from statistics import mean


def kontrol(dogru, mesaj):
    if not dogru:
        raise ValueError(mesaj)


def dogrula(veri):
    """Köken bazında eşli özetlerden dört araştırma hükmünü yeniden hesapla."""
    kontrol(veri["deney"] == "TEST011 REV1", "Sürüm")
    kontrol(veri["asamalar"] == {"denetim": 1, "tekrar": 2, "mekanizmalar": 72}, "Aşamalar")
    kok = veri["kokenler"]
    kontrol(len(kok) == 3, "Üç bağımsız köken bekleniyor")

    def sonlu(y):
        if isinstance(y, dict):
            for v in y.values():
                sonlu(v)
        else:
            kontrol(type(y) in (int, float) and math.isfinite(y), "Geçersiz sayı")

    for k in kok:
        sonlu(k)
        kontrol(k["M1"]["esit_okuma"] == k["M4"]["geri_esit"] == 12, "Okuma ve geri alma")
        kontrol(k["M1"]["ozdeslik_maks"] < 1e-9 and k["M1"]["butce_sapma_maks"] < .02, "Aktarım")
        kontrol(k["M4"]["geri_fark_maks"] < 1e-9, "Budama")
        for kol in ("YON48", "SABIT48", "HATA48"):
            d = k["M2"][kol]
            kontrol(0 <= d["acik_yuzde"] <= 100 and 0 <= d["gecikme_tur"] <= 320, "Dedektör")
            kontrol(all(d[a] in range(7) for a in ("yakalama", "gurultulu_yakalama")), "Yakalama")
        for p in ("duz", "bozulma"):
            d = k["M1"][p]
            kontrol(d["ONERI"] == d["iz_sifir"] == d["temiz_surec"], "İzsiz okuma")
        kontrol(k["M3"]["ayirt_edici"] in range(13), "Ayırt edici koşu")
        kontrol(k["M4"]["YOK"]["etkin_oran"] == 1, "Oran tabanı")

    def al(m, f):
        return [f(k[m]) for k in kok]

    def fark(m, paneller, a, b):
        return al(m, lambda r: mean(r[p][a] - r[p][b] for p in paneller))

    def korundu(m):
        sinir = (("eski", -2, 1), ("ilk", -2, 1), ("olum", .5, -1), ("odul", -.02, 1))
        return all(yon * (mean(al(m, lambda r: r["koruma_farklari"][ad])) - esik) >= -1e-9
                   for ad, esik, yon in sinir)

    def karar(m, olcutler, ek=True, yon_ara=True):
        uygun = True
        for ad, x, esik, yon in olcutler:
            ort = mean(x)
            haric = [mean(x[:i] + x[i+1:]) for i in range(3)]
            gecti = yon * (ort - esik) >= -1e-9
            print(f"{m} {ad} {ort:+.5f}  |  bir köken dışarıda",
                  " / ".join(f"{z:+.3f}" for z in haric))
            if not gecti and all(yon * (z - esik) < -1e-9 for z in haric):
                uygun = False
            ek = ek and gecti and (not yon_ara or sum(yon * z > 0 for z in x) >= 2)
        if not uygun:
            return "olumsuz"
        return "desteklendi" if ek and korundu(m) else "belirsiz"

    h = {}
    h["M1"] = karar("M1", [
        (f"ONERI − {c}", fark("M1", ("duz", "bozulma"), "ONERI", c), 2, 1)
        for c in ("SECIMSIZ", "DOGRUDAN")])
    for p in ("duz", "bozulma"):
        print("M1", p, "izsiz ve geri alınmış", *(
            round(mean(al("M1", lambda r: r[p][f])), 3) for f in ("iz_sifir", "aktarim_geri")))

    def det(f):
        return al("M2", lambda r: r["YON48"][f] - r["SABIT48"][f])

    yakala = 100 * mean(det("yakalama")) / 6
    gecikme = mean(det("gecikme_tur"))
    h["M2"] = karar("M2", [("Açık kalma", det("acik_yuzde"), -15, -1)],
                    yakala >= -5 and gecikme <= 32)
    print(f"M2 yakalama farkı {yakala:+.2f} puan, gecikme farkı {gecikme:+.2f} tur")
    for kol in ("YON48", "SABIT48", "HATA48"):
        print(kol, "yakalanan değişim, temiz ve gürültülü", *(
            f"{sum(al('M2', lambda r: r[kol][f]))}/18" for f in ("yakalama", "gurultulu_yakalama")))

    secim = sum(al("M3", lambda r: r["ayirt_edici"]))
    aday, baz = [sum(al("M3", lambda r: r["gurultude_kabul"][kol])) for kol in ("ONAY", "BUYU10")]
    print(f"M3 ayırt edici {secim}/36, gürültüde kabul {aday}/{baz}")
    h["M3"] = karar("M3", [
        (f"ONAY − {c}", fark("M3", ("ILK", "UYUM"), "ONAY", c), 2, 1)
        for c in ("RAST", "SABIT")], aday <= .5 * baz) if baz and secim else "belirsiz"

    def budama(kol):
        oran = al("M4", lambda r: r[kol]["etkin_oran"])
        nadir = al("M4", lambda r: r[kol]["nadir"] - r["YOK"]["nadir"])
        toplam = mean(al("M4", lambda r: r[kol]["golge_dahil_oran"]))
        print(f"M4 {kol} gölge dahil {toplam:.5f}, etkin azalma %{100*(1-mean(oran)):.2f}")
        return [("Etkin oran", oran, .80, -1), ("Nadir görev", nadir, -2, 1)]

    h["M4"] = karar("M4", budama("ONERI"), yon_ara=False)
    basit = all(y * (mean(x) - e) >= -1e-9 for _, x, e, y in budama("KUCUK"))
    print("M4 basit kontrol de iki ana hedefi sağlıyor" if basit else "Basit kontrol hedef dışı")
    kontrol(h == veri["hukumler"], "Yeniden hesaplanan hükümler farklı")
    for m, sonuc in h.items():
        print(m, sonuc)
    return h


if __name__ == "__main__":
    dosya = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("sonuc.json")
    dogrula(json.loads(dosya.read_text(encoding="utf-8")))

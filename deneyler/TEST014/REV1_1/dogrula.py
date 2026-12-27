"""TEST014 REV1.1. Yayımlanan toplu sayılardan karar mantığını sınar."""
import json
from math import isfinite


def kontrol(kosul, ad):
    if not kosul:
        raise ValueError("Tutarsız toplu veri " + ad)


def dogrula(veri):
    kontrol(veri["deney"] == "TEST014 REV1.1", "sürüm")
    kontrol((veri["bagimsiz_koken"], veri["dunya_sayisi"], veri["zamanlama_sayisi"]) == (3, 2, 2), "örneklem")
    kontrol((veri["asama"], veri["olcum_satiri"], veri["cift_olcum"]) == (62, 54245, 2916), "kapsam")
    panel = veri["karsilastirmalar"]
    a = [(5, 1), (-2, 0), (-2, 0), (-2, 0)] * 2
    c = [(2, 1)] * 2
    plan = {"A1": a, "A2": a, "A1_YENI": a, "A2_YENI": a,
            "B": [(5, 1), (-2, 1), (-2, 1)], "C1": c, "C2": c,
            "D1": [(-1, 1)] * 4,
            "Y": [(2, 1), (-2, 0), (-0.02, 0), (-0.5, 0)] * 2}
    kontrol(plan.keys() == panel.keys(), "paneller")
    karar = {}
    for k, tasarim in plan.items():
        satirlar = panel[k]
        kontrol(len(satirlar) == len(tasarim), k)
        gecti, olumsuz = True, False
        for satir, esik in zip(satirlar, tasarim):
            ad, aday, rakip, fark, alt, ana, olumlu, en_iyi_iki = satir
            kontrol((alt, ana) == esik and olumlu in range(4), k)
            kontrol(all(map(isfinite, (aday, rakip, fark, en_iyi_iki))), ad)
            # Üç sayı ayrı ayrı beş ondalığa yuvarlandı.
            kontrol(abs(aday - rakip - fark) <= 0.0000151, ad)
            kontrol(en_iyi_iki >= fark - 0.00001, ad)
            if fark < alt or (ana and alt > 0 and olumlu < 2):
                gecti = False
            if ana and max(fark, en_iyi_iki) < alt:
                olumsuz = True
        karar[k] = "desteklendi" if gecti else "olumsuz" if olumsuz else "belirsiz"

    for k, ust in (("D1", 0.5), ("D2", 4.0)):
        cpu = veri["cpu"][k]
        alt, oran, en_cok = (cpu[j] for j in ("en_kucuk_tekrar_orani", "oran", "en_buyuk_tekrar_orani"))
        kontrol(0 < alt <= oran <= en_cok and isfinite(en_cok), k)
        hiz = "desteklendi" if en_cok <= ust else "olumsuz" if alt > ust else "belirsiz"
        if k == "D1" and hiz == "desteklendi" and karar[k] != "desteklendi":
            hiz = "belirsiz"
        karar[k] = hiz

    d = veri["devam"]
    kontrol(d["kesme"] == d["esit"] >= 24 and d["son_kayit"] == d["son_esit"] == 6, "devam")
    kontrol(0 <= d["surekli_fark"] <= 1e-9 and d["en_az_tur"] >= 256, "yeniden başlama")
    karar["DEVAM"] = "desteklendi"
    kontrol(karar == veri["kararlar"], "kararlar")
    return karar


if __name__ == "__main__":
    from pathlib import Path

    veri = json.loads(Path(__file__).with_name("sonuc.json").read_text(encoding="utf-8"))
    for ad, sonuc in dogrula(veri).items():
        print(f"{ad:9} {sonuc}")

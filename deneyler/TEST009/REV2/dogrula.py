"""TEST009 REV2 açık sayılarından ortalamaları ve dokuz ölçütü denetler."""
import json
import math
from statistics import mean


def denetle(veri):
    if set(veri) != {"D1", "D2"}:
        raise ValueError("D1 veya D2 eksik")
    durum = {}
    for z, kollar in veri.items():
        v = kollar["KAPI"]
        esler = v["esler"]
        if len(esler) != 6:
            raise ValueError("Altı eşleştirilmiş ölçüm gerekiyor")
        ort = {a: mean(e[a] for e in esler) for a in ("N1", "O2", "h_N1", "h_O2")}
        ort["unutma"] = ort["O2"] - ort["N1"]
        ort["h_unutma"] = ort["h_O2"] - ort["h_N1"]
        for a in ("N1", "O2", "unutma"):
            ort[a + "_fark"] = ort[a] - ort["h_" + a]
        for a, sayi in ort.items():
            if not math.isclose(v[a], sayi, abs_tol=1e-10, rel_tol=0):
                raise ValueError(f"{z} yanlış ortalama {a}")
        k = {
            "unutma": ort["unutma"] >= -3,
            "unutma_fark": ort["unutma_fark"] >= 3,
            "O2_fark": ort["O2_fark"] >= 3,
            "N1_geri": ort["N1_fark"] >= -2,
            "O6_D0": v["O6_D0"] >= -3,
            "O6_HEPSI": v["O6_HEPSI"] >= -3,
            "yasam": v["yasam"] >= -5,
            "TEST001": v["TEST001"] >= 60,
            "uyum": min(v["uyum_ilk_fark"], v["uyum_son_fark"]) >= -3
                    if v["HEPSI_uyum_kazanci"] >= 5 else None,
        }
        if k != v["kapi"]:
            raise ValueError(f"{z} kayıtlı ölçütler tutmuyor")
        n = sum(e["O2"] > e["h_O2"] for e in esler)
        kalan = [a for a, ok in k.items() if ok is not True]
        durum[z] = (n, kalan)
        print(f"{z} | O2 farkı {ort['O2_fark']:+.3f} puan | {n}/6 üstün | "
              f"{len(k)-len(kalan)}/9 geçti | eksik {', '.join(kalan)}")
    print("Kısa doğrulama tamamlandı. Tam planın 30 ek aşaması bu hesapta yok.")
    return durum


if __name__ == "__main__":
    from pathlib import Path
    denetle(json.loads(Path(__file__).with_name("sonuc.json").read_text(encoding="utf-8")))

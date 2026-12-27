"""TEST013 REV2 sonuç paketini salt okunur denetler. Python 3, ek bağımlılık yok.
Kullanım: python denetle.py KOŞU_KLASÖRÜ
Kayıtların iç tutarlılığını ölçer. Kötü niyetli değişiklikler için dış imza sağlamaz.
"""
import hashlib
import json
import sys
from pathlib import Path
from statistics import mean

KOK = (431, 719, 1013)
KOPYA = [f"{n}_{w}" for n in KOK for w in "AB"]


def kontrol(ok, neden):
    if not ok:
        raise ValueError(neden)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def dosya(path):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else sha(fp.read())


def esle(x, y):
    return abs(x - y) <= 1e-9


def durum(d):
    kontrol(d["tam_durum_esit"] is True and len(d["tam_durum_ozeti"]) == 64, "Tam durum")
    kontrol(d["ayrik_fark"] == 0 and d["okuyucu_fark"] == 0, "Ayrık iz veya ham okur")
    for a in ("surekli_fark", "son_panel_fark", "izsiz_panel_fark"):
        kontrol(0 <= d[a] <= 1e-9, a)


def denetle(root):
    root = Path(root)
    oku = lambda x: json.loads((root / x).read_bytes())
    t, kim = oku("TAMAM.json"), oku("kimlik.json")
    kontrol(kim["surum"] == "TEST013 REV2" and dosya(root / "kimlik.json") == t["deney"], "Kimlik")
    kontrol(t["kaynaklar_korundu"] is True, "Kaynak")
    kontrol(len(kim["isler"]) == t["asama"] == 86, "Aşama")
    kontrol(len(set(kim["isler"])) == 86 and set(kim["isler"]) == set(t["birimler"]) == set(t["ozel"]), "Dizin")
    for ad, val in t["ozetler"].items():
        yol = (root / ad).resolve()
        kontrol(root.resolve() in yol.parents and dosya(yol) == val, ad)
    rap = oku("TEST013.json")
    kontrol(rap["surum"] == kim["surum"], "Sürüm")
    S, H = rap["birimler"], rap["hukumler"]
    kontrol(set(S) == set(t["birimler"]), "Eksik birim")
    for ad, h in t["birimler"].items():
        f = root / "birimler" / (ad + ".json")
        kontrol(f.parent.resolve() == (root / "birimler").resolve() and dosya(f) == h, ad)
        data = json.loads(f.read_bytes())
        i = data["icerik"]
        kontrol(i["ad"] == ad and i["deney"] == t["deney"] and i["olcum"] == S[ad], ad)
        kontrol(i["sure"] == rap["sureler"]["asamalar"][ad], ad)
        metin = json.dumps(i, ensure_ascii=False, sort_keys=True, allow_nan=False, indent=1) + "\n"
        kontrol(sha(metin.encode()) == data["sha256"], ad)
        kontrol(i["ag"] == t["ozel"][ad] == dosya(root / "ozel" / (ad + ".npz")), ad)
    D, L = oku("devam_denetimi.json"), oku("ozel/TEST014_BASLANGIC.json")["ogrenciler"]
    kontrol(D["son_kayit"] == L and set(L) == set(KOPYA), "TEST014 listesi")
    kesme, sure, sayi = set(), [], 0
    for k in KOPYA:
        r = S["R_" + k]["olcum"]
        kontrol(r["isaret"] == "TEST012_RECONSTRUCTED" and r["karsilastirilan"] >= 110, k)
        kontrol(max(r["en_buyuk_fark"], r["ilk_karar_farki"], r["temel_devam_farki"]) <= 1e-9, k)
        for ad, g in D["devam"][k].items():
            kontrol(S["S_" + k]["olcum"][ad] == g, ad)
            durum(g)
            sure.append(g["karsilastirilan_tur"])
            if ad == "yedek_ag":
                kontrol(g["yedek_ag_var"], "Yedek ağ yok")
            if ad == "bekleyen_sonuc":
                kontrol(g["bekleyen_sonuc"], "Bekleyen sonuç yok")
            kesme.add(ad)
        durum(L[k])
        kontrol(L[k]["yeni_olay_turu"] >= 256 and L[k]["yasanan_tur"] == 1920, k)
        kontrol(t["ozel"][f"Y_{k}_0_3"] == L[k]["sha256"], k)
        y = [S[f"Y_{k}_0_{p}"]["olcum"] for p in (1, 2, 3)]
        kontrol(all(y[i]["onceki_ozeti"] == y[i-1]["durum_ozeti"] for i in (1, 2)), k)
        kontrol(y[-1]["durum_ozeti"] == L[k]["durum_ozeti"] == S[f"K_{k}_0"]["olcum"]["BIRLESIK"]["durum_ozeti"], k)
        for z in (0, 1):
            a = S[f"A_{k}_{z}"]["olcum"]
            for x in a.values():
                for col in ("GUVEN", "DONUSSUZ", "ODUL", "KAPI"):
                    e = x[col]
                    kontrol(e["acilis"] - e["kapanis"] == int(e["suruyor"]), "Açık pencere " + k)
            b = S[f"B_{k}_{z}"]["olcum"]
            for col in ("DEGISIMSIZ", "KANIT", "RAST_ESIT", "KUCUK", "TUR_ESIT"):
                e = b[col]
                kontrol(e["etkin_min"] == e["etkin_max"] == 256, col)
                kontrol(e["hucre_tur"] == 256 * 16 * (84 if z == 0 else 86), col)
            kontrol(b["KANIT"]["dogum_turleri"] == b["TUR_ESIT"]["dogum_turleri"], k)
            for u, v in (("KANIT", "RAST_ESIT"), ("KANIT_288", "RAST_288")):
                kontrol(b[u]["say"]["dogan"] == b[v]["say"]["dogan"], k)
            c = S[f"C_{k}_{z}"]["olcum"]
            kontrol(c["erken_ayrisma"] == 0, k)
            for ak in ("DON", "KAL", "DUZ", "TEHLIKE", "DON_60"):
                p = c[ak]
                y = "uyku_yazim_sayilari"
                kontrol(p["SECILMIS"][y] == p["RASTGELE"][y] == p["ODUL_ESIT"][y], ak)
                if ak in ("DON", "KAL"):
                    kontrol(p["GERIYE"]["ayri_surec_tam_esit"], k)
                sayi += 1
    kontrol(kesme.issuperset({"normal", "yedek_ag", "bekleyen_sonuc", "hucre_degisimi", "uyku_oncesi", "uyku_sonrasi"}), "Kesme türleri")
    kontrol(min(sure) >= 256 and H["DEVAM"]["kesme"] == len(sure), "Süre")
    print(f"86/86 aşama, 6 başlangıç ve 6 son kayıt doğrulandı. {len(sure)} kesme, {min(sure)}–{max(sure)} tur. {sayi} eşli yazım kontrolü.")
    # Üç köken eşit ağırlıklıdır. Her birinde iki dünya ve iki zamanlama vardır.
    sorular = [
        ("A", "A", "KAPI", ["GUVEN"], lambda a,x: a["once_60"][x]["dogruluk"]["320"]),
        ("B", "B", "KANIT", ["DEGISIMSIZ","RAST_ESIT","KUCUK"], lambda a,x: a[x]["donus"]["16"]),
        ("B_EK", "B", "KANIT_288", ["DEGISIMSIZ","RAST_288","KUCUK_288"], lambda a,x: a[x]["donus"]["16"]),
        ("C", "C", "GERIYE", ["DOGRUDAN","ODUL","SECILMIS"], lambda a,x: a["DON"][x]["izsiz"][0]),
        ("Y", "K", "BIRLESIK", ["YALIN"], lambda a,x: a[x]["evreler"]["nadir_donus"]["ilk16"]),
    ]
    for soru, panel, aday, kontroller, olc in sorular:
        for i, kontrol_adi in enumerate(kontroller):
            def fark(k):
                return mean(olc(r, aday) - olc(r, kontrol_adi) for w in "AB" for z in (0, 1)
                            for r in [S[f"{panel}_{k}_{w}_{z}"]["olcum"]])
            kok = [fark(k) for k in KOK]
            kayit = H[soru]["birincil"][i]
            kontrol(esle(mean(kok), kayit["ortalama"]) and all(esle(u,v) for u,v in zip(kok,kayit["kokenler"])), soru)
            print(f"{soru}  {aday} − {kontrol_adi}  {mean(kok):+.3f} puan")
    return True


if __name__ == "__main__":
    denetle(sys.argv[1])

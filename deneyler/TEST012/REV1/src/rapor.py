"""QHM TEST012. Ölçümlerden kilitli sözleşmeye göre hüküm, tablo ve eğriler. Ağları görmez."""
import csv
import io
import numpy as np
import veri as V
from sozlesme import SOZLESME as K

TAKVIM = (0, 1, 2)


def al(S, mek, f):
    """f(iş ölçümü) -> sayı veya None. Dönen: {(kopya, takvim): değer}"""
    return {(a, t): f(S[f"{mek}_{a}_{t}"]) for a in V.KOPYALAR for t in TAKVIM}


def topla(d):
    """Eşli fark -> köken ortalaması. Tanımsız değerler düşer; bir köken tümüyle boşsa sonuç tanımsızdır."""
    k = []
    for t in V.KOKENLER:
        dunya = [[d[(f"{t}_{x}", c)] for c in TAKVIM if d[(f"{t}_{x}", c)] is not None] for x in "AB"]
        dunya = [np.mean(v) for v in dunya if v]
        k.append(float(np.mean(dunya)) if dunya else None)
    if any(v is None for v in k):
        return {"ortalama": None, "kokenler": k, "en_kotu": None, "cikarma": None}
    return {"ortalama": float(np.mean(k)), "kokenler": k, "en_kotu": min(k), "cikarma": [float(np.mean([v for j, v in enumerate(k) if j != i])) for i in range(3)]}


def ol(ad, d, sinir, yon):
    """Ölçüt: yon=+1 en az sinir, -1 en çok sinir."""
    z = topla(d)
    v = z["ortalama"]
    z.update(ad=ad, sinir=sinir, yon=yon, gecti=None if v is None else bool(v * yon >= sinir * yon - 1e-9))
    z["cikarma_gecti"] = None if v is None else [bool(c * yon >= sinir * yon - 1e-9) for c in z["cikarma"]]
    z["olumlu"] = None if v is None else int(sum(a * yon > 0 for a in z["kokenler"]))
    return z


def mutlak(ad, d, sinir, yon):
    """Mutlak hedef: olumlu köken = sınırı kendisi tutan köken."""
    z = ol(ad, d, sinir, yon)
    z["olumlu"] = None if z["ortalama"] is None else int(sum(v * yon >= sinir * yon - 1e-9 for v in z["kokenler"]))
    z["yonlu"] = True
    return z


def tek(ad, v, sinir, yon):
    """Tek donanım ölçümü; köken dağılımı yoktur."""
    g = bool(v * yon >= sinir * yon)
    return {"ad": ad, "sinir": sinir, "yon": yon, "ortalama": float(v), "kokenler": [None] * 3, "en_kotu": None, "cikarma": None, "gecti": g, "cikarma_gecti": [g], "olumlu": None}


def hukum(birincil, diger, sinirlar, gecerli=True):
    hep = birincil + diger + sinirlar
    if not gecerli:
        return "geçersiz"
    if any(b["gecti"] is None for b in hep):
        return "belirsiz"
    if all(b["gecti"] for b in hep) and all(b["olumlu"] >= K["ortak_sinir"]["olumlu_koken"] for b in birincil if b.get("yonlu")):
        return "desteklendi"
    if any(not b["gecti"] and not any(b["cikarma_gecti"]) for b in birincil):
        return "olumsuz"
    return "belirsiz"


def sinir(S, mek, aday, kontrol_, eski, erken):
    """Ortak sınırlar: eski görev, ilk öğrenme, ölüm, ödül. erken=None: ön geçmiş ortak, ilk öğrenme aynı."""
    o = K["ortak_sinir"]
    f = lambda g: al(S, mek, lambda r: float(np.mean([g(a) - g(b) for a, b in zip(aday(r), kontrol_(r))])))
    return [ol("eski görev farkı", f(eski), o["eski_gorev"], 1)] + ([ol("ilk öğrenme farkı", f(erken), o["ilk_ogrenme"], 1)] if erken else []) + [
        ol("koşu başına ölüm farkı", f(lambda e: e["olum"]), o["olum_artisi"], -1), ol("ödül farkı", f(lambda e: e["odul"]), o["odul"], 1)]


def yon(x):
    return {**x, "yonlu": True}


def degerlendir(S):
    H, P = {}, ("ILK", "UYUM")
    cpu = S["Z_sure"]["cpu"]
    # A
    k = K["A"]

    def fark(x, y_, ps=P, i=2, j=0):
        def f(r):
            v = [r[p][x][f"son{i}"][j] - r[p][y_][f"son{i}"][j] for p in ps if x in r[p] and y_ in r[p]]
            return float(np.mean(v)) if v else None                  # hiç hücre doğmadıysa eş bütçeli kontrol yoktur
        return al(S, "A", f)
    A = k["aday"]
    b = [yon(ol(f"O2, {A} - {C}", fark(A, C), k["en_az_fark"], 1)) for C in k["kontroller"]]
    dg = [ol("gürültü bölümü sonunda eski görev, KULLANIM - BUYUMEZ", fark(A, "BUYUMEZ", ("SES",), 1), k["gurultude_eski"], 1)]
    s = sinir(S, "A", lambda r: [r[p][A] for p in P + ("SES",)], lambda r: [r[p]["BUYUMEZ"] for p in P + ("SES",)], lambda e: e["son2"][1], lambda e: e["erken"])
    isler = [S[f"A_{a}_{t}"] for a in V.KOPYALAR for t in TAKVIM]
    dogan = sum(r[p][A]["hucre"]["dogan"] > 0 for r in isler for p in P)
    gec = all(abs(r[p]["butce_orani"] - 1) < .03 and r[p]["tekrar_ozdeslik"][0] < 1e-8 and r[p]["tekrar_ozdeslik"][1] < .1 and r[p][A]["hucre"]["dogum_ani_fark"] < 1e-12 and r[p].get("geri_takma", 0) < 1e-8 for r in isler for p in P)
    e2 = {}
    for ad, i, j in (("O2 yeni görev", 2, 0), ("N1 yeni görev", 1, 0), ("O2 eski görev", 2, 1)):
        h = lambda f: topla(al(S, "A", lambda r: float(np.mean([f({c: r[p][c][f"son{i}"][j] for c in ("BUYUMEZ", "HUCRESIZ_TEKRAR", "HEMEN_TEKRARSIZ", "HEMEN")}) for p in P]))))
        e2[ad] = {"yeni hücre": h(lambda v: (v["HEMEN_TEKRARSIZ"] - v["BUYUMEZ"] + v["HEMEN"] - v["HUCRESIZ_TEKRAR"]) / 2), "geçmişi yeniden işleme": h(lambda v: (v["HUCRESIZ_TEKRAR"] - v["BUYUMEZ"] + v["HEMEN"] - v["HEMEN_TEKRARSIZ"]) / 2),
                  "etkileşim": h(lambda v: v["HEMEN"] - v["HEMEN_TEKRARSIZ"] - v["HUCRESIZ_TEKRAR"] + v["BUYUMEZ"])}
    H["A"] = {"hukum": hukum(b, dg, s, gec) if dogan else "belirsiz", "birincil": b, "diger": dg, "sinirlar": s, "gecerli": gec, "ustunluk": None, "iki_kare": e2, "aday_dogan_kosu": [dogan, 36],
              "ek": {**{f"{p}: {A} - {c}": topla(fark(A, c, (p,))) for p in P for c in ("BUYUMEZ", "HEMEN_DAR", "RAST_ESIT", "SABIT", "KORUMASIZ", "YAS", "ONAY", "HEMEN")}, "kullanım koruması - korumasız": topla(fark(A, "KORUMASIZ")), "yaş koruması - korumasız": topla(fark("YAS", "KORUMASIZ")),
                     "RAST_ESIT - HEMEN_DAR": topla(fark("RAST_ESIT", "HEMEN_DAR"))}}
    k = K["A_verim"]
    oran = lambda x: cpu["A_" + x] / cpu["A_HEMEN"]
    v = lambda x: [ol(f"O2, {x} - HEMEN", fark(x, "HEMEN"), -k["en_cok_kayip"], 1), tek(f"CPU oranı, {x} / HEMEN", oran(x), k["cpu_orani"], -1)]
    bb = v(k["basit"])
    H["A_verim"] = {"hukum": hukum(v(A), [], s, gec), "birincil": v(A), "diger": [], "sinirlar": s, "gecerli": gec, "ustunluk": not all(x["gecti"] for x in bb), "basit_kontrol": bb}
    # B
    k = K["B"]
    f = lambda x, y_, g: al(S, "B", lambda r: g(r[x]) - g(r[y_]))
    d16 = lambda e: e["donus16"]
    b = [yon(ol("nadir dönüşte 16. tur, KANIT - KUCUK", f("KANIT", "KUCUK", d16), k["en_az_fark"], 1))]
    s = sinir(S, "B", lambda r: [r["KANIT"]], lambda r: [r["KUCUK"]], lambda e: e["uzun"][1], None)
    e2 = {}
    for ad, g in (("dönüşte 16. tur", d16), ("uzun O sonunda eski görev", lambda e: e["uzun"][1])):
        h = lambda q_: topla(al(S, "B", lambda r: q_({(a, c): g(r[f"{a}_{c}"]) for a in ("DOGUM", "OLGUN") for c in ("RASTGELE", "KANIT")})))
        e2[ad] = {"olgunlaşma": h(lambda v: (v["OLGUN", "KANIT"] - v["DOGUM", "KANIT"] + v["OLGUN", "RASTGELE"] - v["DOGUM", "RASTGELE"]) / 2), "deneyime göre seçim": h(lambda v: (v["OLGUN", "KANIT"] - v["OLGUN", "RASTGELE"] + v["DOGUM", "KANIT"] - v["DOGUM", "RASTGELE"]) / 2),
                  "etkileşim": h(lambda v: v["OLGUN", "KANIT"] - v["OLGUN", "RASTGELE"] - v["DOGUM", "KANIT"] + v["DOGUM", "RASTGELE"])}
    H["B"] = {"hukum": hukum(b, [], s), "birincil": b, "diger": [], "sinirlar": s, "gecerli": True, "ustunluk": None, "iki_kare": e2,
              "ek": {**{f"16. tur, {a} - YOK": topla(f(a, "YOK", d16)) for a in ("KANIT", "KUCUK", "RASTGELE", "KANIT_16", "KUCUK_16")}, "16. tur, KANIT_16 - KUCUK_16": topla(f("KANIT_16", "KUCUK_16", d16)), "16. tur, KANIT - RASTGELE": topla(f("KANIT", "RASTGELE", d16)),
                     "16. tur, KANIT_DONUS - KANIT": topla(f("KANIT_DONUS", "KANIT", d16)), "256. tur, KANIT - KUCUK": topla(f("KANIT", "KUCUK", lambda e: e["donus256"])),
                     "kural değişince çözülmeyen koruma, DONUK - OGRENIR": topla(al(S, "B", lambda r: r["KANIT"]["kural_DONUK"][2] - r["KANIT"]["kural_OGRENIR"][2]))}}
    # C
    k = K["C"]
    G6 = [f"degisim_60_{x}" for x in ("once", "es", "sonra")]
    kos = lambda c, ds, g: al(S, "C", lambda r: float(np.mean([g(r[d][c]) for d in ds])))
    ya = lambda e: 100. * e["yakaladi"]

    def hedef(c):
        return [mutlak(f"0,60/0,40 gürültülü değişimi yakalama %, {c}", kos(c, G6, ya), k["gurultulu_yakalama"], 1), mutlak(f"0,60/0,40 yalnız gürültüde açık %, {c}", kos(c, ["sabit_60"], lambda e: e["acik"]), k["gurultude_acik"], -1),
                mutlak(f"temiz değişimi yakalama %, {c}", kos(c, ["degisim_80"], ya), k["temiz_yakalama"], 1),
                yon(ol(f"kaçanı 320 sayan bekleme farkı (tur), {c} - SABIT48", al(S, "C", lambda r: float(np.mean([r[d][c]["bekleme"] - r[d]["SABIT48"]["bekleme"] for d in G6]))), k["bekleme_farki"], -1))]
    b, bb = hedef("GUVEN"), hedef("ODUL")
    DS = ["sabit_80", "sabit_60", "degisim_80"] + G6
    s = sinir(S, "C", lambda r: [r[d]["GUVEN"] for d in DS], lambda r: [r[d]["SABIT48"] for d in DS], lambda e: e["son"][1], None)
    s.append(ol("sabit ve gürültülü görevde son doğruluk farkı, GUVEN - DONUK", al(S, "C", lambda r: r["sabit_60"]["GUVEN"]["son"][0] - r["sabit_60"]["DONUK"]["son"][0]), K["ortak_sinir"]["eski_gorev"], 1))
    ek = {"bekleme (0,60), GUVEN - ODUL": topla(al(S, "C", lambda r: float(np.mean([r[d]["GUVEN"]["bekleme"] - r[d]["ODUL"]["bekleme"] for d in G6])))), "gürültüde açık (0,60), GUVEN - ODUL": topla(al(S, "C", lambda r: r["sabit_60"]["GUVEN"]["acik"] - r["sabit_60"]["ODUL"]["acik"])),
          "güvenli dönüşün etkisi, yalnız gürültü (0,60)": topla(al(S, "C", lambda r: r["sabit_60"]["GUVEN"]["son"][0] - r["sabit_60"]["GUVEN_DONUSSUZ"]["son"][0])), "güvenli dönüşün etkisi, gürültülü değişim (0,60)": topla(al(S, "C", lambda r: float(np.mean([r[d]["GUVEN"]["son"][0] - r[d]["GUVEN_DONUSSUZ"]["son"][0] for d in G6])))),
          "değişim sonrası doğruluk (temiz), GUVEN - ESIT_ADIM": topla(al(S, "C", lambda r: r["degisim_80"]["GUVEN"]["son"][0] - r["degisim_80"]["ESIT_ADIM"]["son"][0])), "değişim sonrası doğruluk (0,60), GUVEN - ESIT_ADIM": topla(al(S, "C", lambda r: float(np.mean([r[d]["GUVEN"]["son"][0] - r[d]["ESIT_ADIM"]["son"][0] for d in G6])))),
          "değişim sonrası doğruluk (0,60), GUVEN - SUREKLI": topla(al(S, "C", lambda r: float(np.mean([r[d]["GUVEN"]["son"][0] - r[d]["SUREKLI"]["son"][0] for d in G6])))),
          **{f"güncelleme sırası, {c} açık % (önce - özgün), {d}": topla(al(S, "C", lambda r: r[d][c + "_ONCE"]["acik"] - r[d][c]["acik"])) for c in ("YON48", "SABIT48") for d in ("sabit_60", "degisim_60_es")}}
    H["C"] = {"hukum": hukum(b, [], s), "birincil": b, "diger": [], "sinirlar": s, "gecerli": True, "basit_kontrol": bb + hedef("SABIT48")[:3] + hedef("HATA48")[:3] + hedef("YON48")[:3], "ek": ek,
              "ustunluk": not all(x["gecti"] for x in bb) or (ek["bekleme (0,60), GUVEN - ODUL"]["ortalama"] <= -32 and ek["gürültüde açık (0,60), GUVEN - ODUL"]["ortalama"] <= 5)}
    # D
    k = K["D"]
    f = lambda x, y_, p, i=2: al(S, "D", lambda r: r[p][x][f"son{i}"][0] - r[p][y_][f"son{i}"][0])
    b = [yon(ol(f"bozulmalı akış, izsiz uzun O2, SECILMIS - {c}", f("SECILMIS", c, "BOZ"), k["en_az_fark"], 1)) for c in k["guclu_kontroller"]]
    zarar = lambda x: [ol(f"{ {'DUZ': 'düz akış', 'KAL': 'kalıcı kural değişimi'}[p]}, {x} - TEKRARSIZ", f(x, "TEKRARSIZ", p), k["diger_akis_kaybi"], 1) for p in ("DUZ", "KAL")]
    s = sinir(S, "D", lambda r: [r[p]["SECILMIS"] for p in ("DUZ", "BOZ", "KAL")], lambda r: [r[p]["RASTGELE"] for p in ("DUZ", "BOZ", "KAL")], lambda e: e["son2"][1], lambda e: e["erken"])
    isler = [S[f"D_{a}_0"] for a in V.KOPYALAR]
    gec = all(abs(r[p]["SECILMIS"]["temiz_surec"] - r[p]["SECILMIS"]["son2"][0]) < .02 for r in isler for p in ("DUZ", "BOZ", "KAL"))
    grup = [[yon(ol(f"bozulmalı akış, izsiz uzun O2, {x} - {c}", f(x, c, "BOZ"), k["en_az_fark"], 1)) for c in k["guclu_kontroller"]] + zarar(x) for x in k["basit"]]
    bb = sum(grup, [])
    h = lambda i, j, q_: topla(al(S, "D", lambda r: q_({c: r["BOZ"][c][f"son{i}"][j] for c in ("SECILMIS", "RASTGELE", "SECILMIS_BUDAMA", "RASTGELE_BUDAMA")})))
    e2 = {ad: {"seçilmiş aktarım": h(i, j, lambda v: (v["SECILMIS"] - v["RASTGELE"] + v["SECILMIS_BUDAMA"] - v["RASTGELE_BUDAMA"]) / 2), "budama": h(i, j, lambda v: (v["SECILMIS_BUDAMA"] - v["SECILMIS"] + v["RASTGELE_BUDAMA"] - v["RASTGELE"]) / 2),
               "etkileşim": h(i, j, lambda v: v["SECILMIS_BUDAMA"] - v["SECILMIS"] - v["RASTGELE_BUDAMA"] + v["RASTGELE"])} for ad, i, j in (("bozulmalı akış, izsiz O2 yeni görev", 2, 0), ("bozulmalı akış, izsiz O2 eski görev", 2, 1))}
    H["D"] = {"hukum": hukum(b, zarar("SECILMIS"), s, gec), "birincil": b, "diger": zarar("SECILMIS"), "sinirlar": s, "gecerli": gec, "ustunluk": not any(all(x["gecti"] for x in g_) for g_ in grup), "basit_kontrol": bb, "iki_kare": e2,
              "ek": {**{f"{p}: SECILMIS - {c}": topla(f("SECILMIS", c, p)) for p in ("DUZ", "BOZ", "KAL") for c in ("TEKRARSIZ", "RASTGELE", "CEVRIMICI", "SON_HATA", "ODUL_ESIT", "ODUL")}, **{f"{p}: SON_HATA - RASTGELE": topla(f("SON_HATA", "RASTGELE", p)) for p in ("DUZ", "BOZ", "KAL")},
                     "BOZ: aktarım açık - kapalı, izsiz O2": topla(al(S, "D", lambda r: r["BOZ"]["SECILMIS"]["son2"][0] - r["BOZ"]["SECILMIS"]["aktarim_kapali_O2"][0])), "BOZ: N1 sonunda tek uyku, izsiz N": topla(al(S, "D", lambda r: r["BOZ"]["SECILMIS"]["uyku_oncesi_sonrasi"][1][0] - r["BOZ"]["SECILMIS"]["uyku_oncesi_sonrasi"][0][0]))}}
    k = K["D_tasarruf"]
    v = lambda x: [tek(f"CPU oranı, {x} / YOK", cpu["B_" + x] / cpu["B_YOK"], k["cpu_orani"], -1)] + ([ol(f"nadir dönüşte 16. tur, {x} - YOK", al(S, "B", lambda r: r[x]["donus16"] - r["YOK"]["donus16"]), k["nadir_kayip"], 1)] if x != "GOLGE11" else [])
    s = sinir(S, "B", lambda r: [r["KANIT"]], lambda r: [r["YOK"]], lambda e: e["uzun"][1], None)
    bb = v(k["basit"])
    H["D_tasarruf"] = {"hukum": hukum(v("KANIT"), [], s), "birincil": v("KANIT"), "diger": [], "sinirlar": s, "gecerli": True, "ustunluk": not all(x["gecti"] for x in bb), "basit_kontrol": bb + v("GOLGE11")}
    for h_ in H.values():
        h_["ana_aga_aktarildi"] = False
    return H


def ort(S, mek, yol):
    """Kol ortalaması (köken düzeyinde toplanmış). Bir kökende hiç tanımlı değer yoksa kalan kökenlerin ortalaması."""
    z = topla(al(S, mek, yol))
    k = [v for v in z["kokenler"] if v is not None]
    return float(np.mean(k)) if k else None


def y(v, n=1, isaret=False):
    return "–" if v is None else (f"{v:+.{n}f}" if isaret else f"{v:.{n}f}").replace(".", ",")


def tablo(bas, sat):
    return ["|" + "|".join(bas) + "|", "|---|" + "---:|" * (len(bas) - 1)] + ["|" + "|".join(map(str, s)) + "|" for s in sat] + [""]


AD = {"A": "A · Serbest doğum ve olgunlaşma, dar bütçe", "A_verim": "A · Aynı düşünce, hesap verimi", "B": "B · Kanıtla rekabet ve budama", "C": "C · Gürültü içinde gerçek değişim", "D": "D · Uykuda seçilmiş kalıcılaşma", "D_tasarruf": "D · Kısa bakımla budamanın CPU tasarrufu"}


def olcut_satir(x):
    n = 3 if "ödül" in x["ad"] or "CPU" in x["ad"] else 1 if "%" in x["ad"] or "tur)" in x["ad"] else 2
    i = "oran" not in x["ad"] and "%" not in x["ad"]
    f = lambda v: y(v, n, i)
    return [x["ad"], f(x["ortalama"]), ("≥ " if x["yon"] > 0 else "≤ ") + y(x["sinir"], n), " / ".join(map(f, x["kokenler"])) if any(v is not None for v in x["kokenler"]) else "tek ölçüm", "–" if not x["cikarma"] else " / ".join(map(f, x["cikarma"])), "tanımsız" if x["gecti"] is None else "tuttu" if x["gecti"] else "tutmadı"]


BASLIK = ["Ölçüt", "Değer", "Sınır", "Köken 431 / 719 / 1013", "Biri çıkarılınca", "Sonuç"]


def metin(S, H, sure):
    d0, cpu = S["D0_sayilar"], S["Z_sure"]["cpu"]
    L = ["# QHM TEST012 REV1 · doğum, olgunlaşma, gürültüde değişim ve uyku", "",
         "Üç köken (431, 719, 1013), köken başına iki dünya ve üç takvim. Kökenler bağımsız birimdir; dünya ve takvimler tekrar sayılmaz. Keşif taramasıdır, anlamlılık iddiası yoktur. Qwen çağrılmadı, ana ağlar ve eski deneyler değişmedi.", "", "## Hükümler", ""]
    L += tablo(["Soru", "Hüküm", "Basit kuraldan üstün mü?"], [[AD[m], h["hukum"], "basit kontrol zaten birincil ölçütte" if h["ustunluk"] is None else "iddia yok" if h["hukum"] != "desteklendi" else ("yalnız bekleme süresinde" if m == "C" and all(b["gecti"] for b in h["basit_kontrol"][:4]) else "evet") if h["ustunluk"] else "hayır, basit kural da aynı hedefi tutturdu"] for m, h in H.items()])
    L += ["Hiçbir kol ana öğrenciye aktarılmadı veya terfi ettirilmedi.", ""]
    ek = lambda m: tablo(["Ek karşılaştırma", "Ortalama", "Kökenler", "En kötü köken"], [[a, y(x["ortalama"], 2, True), " / ".join(y(v, 2, True) for v in x["kokenler"]), y(x["en_kotu"], 2, True)] for a, x in H[m].get("ek", {}).items()])
    iki = lambda m: ["2×2", ""] + tablo(["Ölçüt", "Etki", "Ortalama", "Kökenler"], [[a, b, y(v["ortalama"], 2, True), " / ".join(y(c, 2, True) for c in v["kokenler"])] for a, z in H[m]["iki_kare"].items() for b, v in z.items()])
    for m, h in H.items():
        L += [f"## {AD[m]} · {h['hukum']}", ""] + tablo(BASLIK, [olcut_satir(x) for x in h["birincil"] + h["diger"] + h["sinirlar"]])
        if h.get("basit_kontrol"):
            L += ["Basit ve eski yöntemler aynı ölçütlerde", ""] + tablo(BASLIK, [olcut_satir(x) for x in h["basit_kontrol"]])
        if m == "A":
            for p, ad in (("ILK", "İlk öğrenme"), ("UYUM", "Kural değişimi"), ("SES", "Kural sabit, ikinci bölüm 0,55/0,45 gürültülü (sayılar eski görevdir)")):
                g = lambda k, f: ort(S, m, lambda r: f(r[p][k]) if k in r[p] else None)
                hc = lambda n: lambda e: e["hucre"].get(n)
                kol = [k for k in ("BUYUMEZ", "HUCRESIZ_TEKRAR", "HEMEN_TEKRARSIZ", "HEMEN", "HEMEN_256", "HEMEN_DAR", "SABIT", "RAST_ESIT", "KORUMASIZ", "YAS", "KULLANIM", "ONAY") if k in S[f"A_{V.KOPYALAR[0]}_0"][p]]
                L += [ad, ""] + tablo(["Kol", "erken", "N1", "O2", "eski görev", "doğan", "etkin", "arşivde", "bekleyen", "hiç etkinleşmeyen", "ilk katkı (devre)", "ömür (devre)", "hücre x tur (bin)", "CPU (sn)", "ölüm", "ödül"],
                    [[k] + [y(g(k, f), n) for f, n in ((lambda e: e["erken"], 1), (lambda e: e["son1"][0], 1), (lambda e: e["son2"][0], 1), (lambda e: e["son2"][1], 1), (hc("dogan"), 0), (hc("etkin"), 0), (hc("arsivde"), 0), (hc("bekleyen"), 0), (hc("hic_etkinlesmeyen"), 0), (hc("ilk_katki"), 1), (hc("omur"), 1),
                        (lambda e: e["hucre"]["hucre_tur"] / 1000 if "hucre_tur" in e["hucre"] else None, 1), (hc("cpu"), 3), (lambda e: e["olum"], 2), (lambda e: e["odul"], 3))] for k in kol])
            g = lambda f: ort(S, m, lambda r: float(np.mean([f(r[p]) for p in P_A])))
            P_A = ("ILK", "UYUM")
            L += [f"Hücresiz tekrar bir özdeşlik kontrolüdür: ağ aynı kayıtla boştan kurulunca ağırlık farkı en çok {max(r[p]['tekrar_ozdeslik'][0] for r in [S[f'A_{a}_{t}'] for a in V.KOPYALAR for t in TAKVIM] for p in P_A):.1e}. Ek kanıt sayılmaz.",
                  f"Doğum anında kararlar değişmez (en büyük fark {max(r[p]['KULLANIM']['hucre']['dogum_ani_fark'] for r in [S[f'A_{a}_{t}'] for a in V.KOPYALAR for t in TAKVIM] for p in P_A):.1e}); geçmişle eğitilince karar farkı ortalama {y(g(lambda r: r['KULLANIM']['hucre']['egitim_fark']), 3)} oynar. Aday ağın hücreleri çıkarılınca kaybedilen puan {y(ort(S, m, lambda r: float(np.mean([r[p].get('cikarma', 0.) for p in P_A]))), 2, True)}.",
                  "CPU sütunu iki eşzamanlı işçi altında ölçüldü, kabaca okunmalıdır; hükümdeki oran en sondaki yalnız süre ölçümündendir. ONAY satırında etkin = kabul edilen, bekleyen = koşu bittiğinde hâlâ sınanan demettir.", ""]
            o_ = lambda a, b: topla({(k, t): S[f"A_{k}_0"]["YALNIZ_O"][a][0] - S[f"A_{k}_0"]["YALNIZ_O"][b][0] for k in V.KOPYALAR for t in TAKVIM})["ortalama"]
            o2 = lambda a, b: topla({(k, t): S[f"A_{k}_0"]["ILK"][a]["son2"][0] - S[f"A_{k}_0"]["ILK"][b]["son2"][0] for k in V.KOPYALAR for t in TAKVIM})["ortalama"]
            L += [f"N ön maruziyeti denetimi (takvim 0, ILK): ölçekleme yalnız O'dan kurulunca KULLANIM − BUYUMEZ {y(o_('KULLANIM', 'BUYUMEZ'), 2, True)}, HEMEN − BUYUMEZ {y(o_('HEMEN', 'BUYUMEZ'), 2, True)}; O+N ile {y(o2('KULLANIM', 'BUYUMEZ'), 2, True)} ve {y(o2('HEMEN', 'BUYUMEZ'), 2, True)}.", ""]
        if m == "B":
            g = lambda k, f: ort(S, m, lambda r: f(r[k]))
            L += tablo(["Kol", "uzun O sonunda N", "dönüş 16. tur", "256. tur", "eski görev", "dönüş süresi (tur)", "etkin hücre", "arşiv geri takılsa N", "etkin bellek (bin)", "arşiv belleği (bin)", "CPU (sn)", "bakım CPU", "ölüm", "ödül"],
                [[k] + [y(g(k, f), n, i) for f, n, i in ((lambda e: e["uzun"][0], 1, 0), (d16, 1, 0), (lambda e: e["donus256"], 1, 0), (lambda e: e["uzun"][1], 1, 0), (lambda e: e["donus_suresi"], 0, 0), (lambda e: e["etkin"], 0, 0), (lambda e: e["sonradan"][0] if "sonradan" in e else None, 2, 1),
                    (lambda e: e["bellek"] / 1000, 1, 0), (lambda e: e["arsiv_bellek"] / 1000, 1, 0), (lambda e: e["cpu"], 3, 0), (lambda e: e["cpu_bakim"], 3, 0), (lambda e: e["olum"], 2, 0), (lambda e: e["odul"], 3, 0))] for k in ("YOK", "KUCUK", "RASTGELE", "KANIT", "KANIT_DONUS", "KUCUK_16", "KANIT_16", "DOGUM_RASTGELE", "DOGUM_KANIT", "OLGUN_RASTGELE", "OLGUN_KANIT")])
            u = lambda f: ort(S, m, lambda r: f(r["fayda"]))
            uz = lambda f: topla(al(S, m, lambda r: f(r["fayda"])))
            L += ["Fayda puanı gerçek kaybı öngörüyor mu? 12 hücre grubunda puan ile grubu çıkarınca kaybedilen doğruluğun sıra bağıntısı: " + ", ".join(f"{a} {y(u(lambda e: e['bagint'][k]), 2, True)}" for k, a in (("kanit", "kanıt"), ("buyukluk", "|ağırlık|"), ("etkinlik", "etkinlik"))) + ".",
                  f"Yaşamların rastgele yarısında susturma (12 devre, stok eşli): en düşük kanıtlı 48 hücrenin gerçek ödül katkısı {y(u(lambda e: e['nedensel_dusuk'][0]), 3, True)}, en yükseklerinki {y(u(lambda e: e['nedensel_yuksek'][0]), 3, True)}; koşu içi standart hata yaklaşık {y(u(lambda e: e['nedensel_yuksek'][1]), 3)}. Dış ölçüde çıkarma kaybı {y(u(lambda e: e['cikarma_dusuk']), 2, True)} ve {y(u(lambda e: e['cikarma_yuksek']), 2, True)} puan.",
                  "Dönüş süresi, N'nin budama öncesi puanın 1 altına ulaştığı ilk ölçüm turu; 0 kayıp olmadığını gösterir, ulaşmayan koşular ortalamaya girmez.", ""]
            ku = lambda k, i: y(g(k, lambda e: e["kural_OGRENIR"][i]), 1)
            L += ["Nadir görev yerine kuralı değişmiş N gelirse (UYUM doğruluğu)", ""] + tablo(["Kol", "gelişte", "16. tur", "256. tur"], [[k, ku(k, 0), ku(k, 1), ku(k, 2)] for k in ("YOK", "KUCUK", "KANIT")] + [["KANIT, koruma hiç çözülmez"] + [y(g("KANIT", lambda e: e["kural_DONUK"][i]), 1) for i in range(3)]])
        if m == "C":
            for d in S[f"C_{V.KOPYALAR[0]}_0"]:
                if not d.startswith(("sabit", "degisim")):
                    continue
                g = lambda k, f: ort(S, m, lambda r: f(r[d][k]))
                sat, deg, kn = [], d.startswith("degisim"), len(V.KOPYALAR) * len(TAKVIM)
                for k in S[f"C_{V.KOPYALAR[0]}_0"][d]:
                    ka = sum(not S[f"C_{a}_{t}"][d][k]["yakaladi"] for a in V.KOPYALAR for t in TAKVIM)
                    sat.append([k, y(g(k, lambda e: e["erken_alarm"]), 2), y(g(k, lambda e: e["acik"]), 1)] + ([f"{kn - ka}/{kn}", f"{ka}/{kn}", y(g(k, lambda e: e["gecikme"]), 0), y(g(k, lambda e: e["bekleme"]), 0)] if deg else ["–"] * 4) + [y(g(k, lambda e: e["son"][0]), 1), y(g(k, lambda e: e["son"][1]), 1), y(g(k, lambda e: e["odul"]), 3), y(g(k, lambda e: e["olum"]), 2), y(g(k, lambda e: e["adim"]), 1), y(g(k, lambda e: e.get("geri_alinan", 0)), 2) if k == "GUVEN" else "–"])
                x = d.split("_")
                L += [("Kural değişiyor" if deg else "Kural sabit") + f", teslim 0,{x[1]}/0,{100 - int(x[1])}" + {"once": ", gürültü önce", "es": ", aynı anda", "sonra": ", değişim önce"}.get(x[2] if len(x) > 2 else "", ""), ""]
                L += tablo(["Kol", "yanlış alarm", "açık %", "yakalanan", "kaçan", "gecikme", "bekleme (kaçan 320)", "görev", "eski görev", "ödül", "ölüm", "adım", "geri alınan açılış"], sat)
            L += ["Bütün dallar aynı öğrenilmiş durumdan ve aynı rastgele sayılardan ayrılır. Yanlış alarm: değişim öncesi alarm; kural sabitse bütün alarmlar. Yakalama: değişimden sonraki 320 turda gelen ilk alarm. SUREKLI ve DONUK alarm vermez, kaçan sütunları bu yüzden doludur. KAHIN48 değişim anını, ESIT_ADIM güncelleme sayısını bilir; ikisi de aday değildir. Geri alınan açılış: kapanışta öğrenilen eskisinden iyi olmadığı için eski ağa dönülen kapı sayısı; bu devrelerin hesabı ve ödül bedeli sayılmıştır. YON48_ONCE ve SABIT48_ONCE, TEST011 dedektörünün güncellemeden önceki ağla hesaplanmış halidir.",
                  "0,55/0,45 düzeyinde ağın öngörüsünün payı yaklaşık 1/6'ya iner, GUVEN'in tasarım sınırı 1/3'tür. Bu düzeyde yanlış alarm artışı yöntemin bilinen sınırıdır.", ""]
        if m == "D":
            for p, ad in (("DUZ", "Düz akış"), ("BOZ", "N1'in son 80 turunda doğru yön geçici olarak ters"), ("KAL", "N1'in ortasında kural kalıcı değişiyor")):
                g = lambda k, f: ort(S, m, lambda r: f(r[p][k]))
                L += [ad, ""] + tablo(["Kol", "erken (canlı)", "N1 canlı", "N1 izsiz", "O2 canlı", "O2 izsiz", "dönüş 16. tur", "dönüş 256", "eski görev", "yazılan devre", "bekleyen", "CPU (sn)", "uyku CPU", "ölüm", "ödül"],
                    [[k] + [y(g(k, f), n) for f, n in ((lambda e: e["erken"], 1), (lambda e: e["canli1"][0], 1), (lambda e: e["son1"][0], 1), (lambda e: e["canli2"][0], 1), (lambda e: e["son2"][0], 1), (lambda e: e["donus16"], 1), (lambda e: e["canli3"][0], 1), (lambda e: e["son2"][1], 1), (lambda e: e["yazilan"], 0), (lambda e: e["bekleyen"], 1), (lambda e: e["cpu"], 3), (lambda e: e["cpu_uyku"], 3), (lambda e: e["olum"], 2), (lambda e: e["odul"], 3))] for k in S[f"D_{V.KOPYALAR[0]}_0"][p]])
                L += [f"Aynı uyku öncesi durumdan: N1 sonunda izsiz N {y(g('SECILMIS', lambda e: e['uyku_oncesi_sonrasi'][0][0]), 1)}, tek uykudan sonra {y(g('SECILMIS', lambda e: e['uyku_oncesi_sonrasi'][1][0]), 1)}. Aktarım N1 sonunda kapanırsa izsiz O2 {y(g('SECILMIS', lambda e: e['aktarim_kapali_O2'][0]), 1)}, açıkken {y(g('SECILMIS', lambda e: e['son2'][0]), 1)}.", ""]
            mb = lambda a: y(ort(S, m, lambda r: r["BOZ"]["SECILMIS"]["bellek"][a] / 1000), 0)
            L += ["Yeni süreçte yalnız kalıcı ağ, hücre merkezleri, donmuş ağ ve ölçekleme okundu; altı takvim 0 işinin hepsinde izsiz puan aynı çıktı." if H["D"]["gecerli"] else "Yeni süreç okuması uyuşmadı, sonuç geçersiz.",
                  f"Bellek (bin sayı): kalıcı {mb('kalici')} (ağırlık, belirsizlik, merkez), geçici ağ {mb('gecici')}, banka en çok {mb('banka')}. TEKRARSIZ kolunda geçici ağ ve banka yoktur.", ""]
        if h.get("iki_kare"):
            L += iki(m)
        if h.get("ek"):
            L += ek(m)
    L += ["## Süre ölçümü", "", "Aynı donanımda, aynı akışta üç tekrarın en küçüğü (sn, yalnız öğrencinin CPU süresi).", ""] + tablo(["Kol", "CPU", "üç tekrar"], [[k, y(v, 3), " / ".join(y(x, 3) for x in S["Z_sure"]["cpu_tekrarlar"][k])] for k, v in cpu.items()])
    L += ["## TEST011 denetimi", "", "75 aşama kaydı sayı dosyasından bayt bayt yeniden kurulup damgayla eşlendi. Talimattaki değerler ham kayıttan yeniden hesaplandı.", ""]
    L += tablo(["Değer", "Hesaplanan", "Talimat"], [[a, y(v[0], 3 if "oran" in a or "gölge" in a else 2), y(v[1], 3 if "oran" in a or "gölge" in a else 2)] for a, v in d0["degerler"].items()])
    L += ["ONAY muhasebesi: doğan = kabul + ret + koşu bittiğinde hâlâ sınanan demet.", ""] + tablo(["Akış", "doğan", "kabul", "ret", "bekleyen"], [[p] + [y(v[k], 1) for k in ("dogan", "kabul", "ret", "sinanan_kalan")] for p, v in d0["onay_muhasebe"].items()])
    L += tablo(["Aynı motorla yeniden üretim", "karşılaştırılan sayı", "en büyük fark", "tolerans"], [[k[3:], S[k]["karsilastirilan"], f"{S[k]['en_buyuk_fark']:.1e}", f"{S[k]['tolerans']:.0e}"] for k in S if k.startswith("D1_")])
    L += ["## Okuma notu", "", "- Erken: 16, 64, 128 ve 256. turlardaki canlı doğruluk ortalaması. N1, O2: bölüm sonu. O2 puanı eski göreve dönüldükten sonraki yeni görev doğruluğudur. Ölçüm, eğitimde hiç geçmeyen öneklerdir.",
          f"- Süre: birikimli aşama hesabı {y(sure['birikimli'], 0)} sn, en uzun tek aşama {y(sure['en_uzun'], 1)} sn.", ""]
    return "\n".join(L)


d16 = lambda e: e["donus16"]


def csv_yaz(S, H):
    f, g = io.StringIO(newline=""), io.StringIO(newline="")
    a, b = csv.writer(f, lineterminator="\n"), csv.writer(g, lineterminator="\n")
    a.writerow(["soru", "rol", "olcut", "ortalama", "sinir", "gecti", "koken_431", "koken_719", "koken_1013", "en_kotu", "eksi_431", "eksi_719", "eksi_1013"])
    for m, h in H.items():
        kay = [(rol, x["ad"], x) for rol in ("birincil", "diger", "sinirlar", "basit_kontrol") for x in h.get(rol, [])] + [("ek", ad, x) for ad, x in h.get("ek", {}).items()] + [("2x2", f"{o_}: {e}", x) for o_, z in h.get("iki_kare", {}).items() for e, x in z.items()]
        for rol, ad, x in kay:
            a.writerow([m, rol, ad, x["ortalama"], x.get("sinir"), x.get("gecti"), *x["kokenler"], x["en_kotu"], *(x["cikarma"] or [None] * 3)])
    b.writerow(["deney", "koken", "dunya", "takvim", "panel", "kol", "olcut", "deger"])

    def duz(on, v):
        if isinstance(v, dict):
            for k, w in v.items():
                yield from duz(on + [k], w)
        elif isinstance(v, (list, tuple)):
            if len(v) <= 4 and all(isinstance(w, (int, float)) for w in v):
                for i, w in enumerate(v):
                    yield from duz(on + [i], w)
        elif isinstance(v, (int, float)):
            yield on, int(v) if isinstance(v, bool) else v
    for k, r in S.items():
        if k[0] not in "ABCD" or k[1] != "_":
            continue
        m, t, d, tk = k.split("_")
        for on, v in duz([], {"NADIR": r} if m == "B" else r):
            if len(on) >= 3 and "olay" not in on:
                b.writerow([m, t, d, tk, on[0], on[1], ".".join(map(str, on[2:])), v])
    return f.getvalue().encode(), g.getvalue().encode()


_R = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac")
RENK = {k: _R[i] for i, ad in enumerate((("KULLANIM", "KANIT", "SECILMIS"), ("HEMEN", "RASTGELE"), ("KORUMASIZ", "KUCUK", "TEKRARSIZ"), ("HEMEN_DAR", "YOK", "ODUL"), ("SON_HATA",))) for k in ad}      # renk kola aittir; aday her çizimde mavidir


def nokta(baslik, alt, noktalar, xad, yad):
    """Dağılım: noktalar {ad: (x, y)}; ad ve değer noktanın yanında yazılır."""
    G, Y, sol, sag, ust, taban = 820, 420, 62, 150, 78, 54
    X, Z = zip(*noktalar.values())
    ad_ = lambda v, n: next(a for a in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 5000, 20000) if v / a <= n)
    ax, az = ad_(max(X), 7), ad_(max(Z) - min(Z), 7)
    ux, lo, hi = ax * np.ceil(max(X) / ax), az * np.floor(min(Z) / az), az * np.ceil(max(Z) / az + 1e-9)
    px, py = lambda x: sol + (G - sol - sag) * x / ux, lambda z: ust + (Y - ust - taban) * (hi - z) / max(hi - lo, 1e-9)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {G} {Y}" font-family="system-ui,sans-serif" font-size="12" fill="#666"><rect width="{G}" height="{Y}" fill="#fff"/>', f'<text x="{sol}" y="26" font-size="16" font-weight="600" fill="#191919">{baslik}</text>', f'<text x="{sol}" y="46">{alt}</text>', f'<text x="{sol}" y="{ust - 12}">{yad}</text>', f'<text x="{(sol + G - sag) / 2}" y="{Y - 10}" text-anchor="middle">{xad}</text>']
    for z in np.arange(lo, hi + az / 2, az):
        o += [f'<line x1="{sol}" x2="{G - sag}" y1="{py(z):.1f}" y2="{py(z):.1f}" stroke="#e6e6e6"/>', f'<text x="{sol - 8}" y="{py(z) + 4:.1f}" text-anchor="end">{z:g}</text>']
    o += [f'<text x="{px(x):.1f}" y="{Y - taban + 20}" text-anchor="middle">{x:g}</text>' for x in np.arange(0, ux + ax / 2, ax)]
    kutu = []
    for ad, (a, z) in sorted(noktalar.items(), key=lambda t: py(t[1][1])):
        yy = py(z) + 4
        while any(abs(yy - b) < 15 and abs(px(a) - c) < 150 for c, b in kutu):
            yy += 3
        kutu.append((px(a), yy))
        o += [f'<circle cx="{px(a):.1f}" cy="{py(z):.1f}" r="5" fill="{_R[0]}" stroke="#fff" stroke-width="2"/>', f'<text x="{px(a) + 10:.1f}" y="{yy:.1f}" fill="#191919">{ad} {y(z)}</text>']
    return ("\n".join(o) + "\n</svg>\n").encode()


def svg(baslik, alt, xs, seriler, xad, yad, xet=None):
    """Bağımlılıksız çizgi grafiği. seriler: {ad: değerler}. Adlar hem göstergede hem çizgi ucunda yazılır."""
    G, Y, sol, sag, ust, taban = 820, 420, 62, 190, 78, 54
    v = [a for s in seriler.values() for a in s]
    lo, hi = min(v), max(v)
    adim = next(a for a in (1, 2, 5, 10, 20, 50, 100, 200, 500) if (hi - lo) / a <= 7)
    lo, hi = adim * np.floor(lo / adim), adim * np.ceil(hi / adim + 1e-9)
    px = lambda x: sol + (G - sol - sag) * (x - xs[0]) / (xs[-1] - xs[0])
    py = lambda z: ust + (Y - ust - taban) * (hi - z) / max(hi - lo, 1e-9)
    yz = lambda x, y_, t, **k: f'<text x="{x:.1f}" y="{y_:.1f}" ' + " ".join(f'{a.replace("_", "-")}="{b}"' for a, b in k.items()) + f">{t}</text>"
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {G} {Y}" font-family="system-ui,sans-serif" font-size="12" fill="#666"><rect width="{G}" height="{Y}" fill="#fff"/>', yz(sol, 26, baslik, font_size=16, font_weight=600, fill="#191919"), yz(sol, 46, alt)]
    for z in np.arange(lo, hi + adim / 2, adim):
        o += [f'<line x1="{sol}" x2="{G - sag}" y1="{py(z):.1f}" y2="{py(z):.1f}" stroke="#e6e6e6"/>', yz(sol - 8, py(z) + 4, f"{z:g}", text_anchor="end")]
    for x, t in (xet or [(a, a) for a in xs]):
        o.append(yz(px(x), Y - taban + 20, t, text_anchor="middle"))
    o += [yz((sol + G - sag) / 2, Y - 10, xad, text_anchor="middle"), yz(sol, ust - 12, yad)]
    uc = sorted(((py(s[-1]), i, ad) for i, (ad, s) in enumerate(seriler.items())))
    son = -99
    for y0, i, ad in uc:
        y1 = max(y0, son + 16)
        son = y1
        o += [f'<line x1="{G - sag + 6}" y1="{y0:.1f}" x2="{G - sag + 18}" y2="{y1:.1f}" stroke="{RENK[ad]}"/>', yz(G - sag + 22, y1 + 4, f"{ad} {y(list(seriler.values())[i][-1])}", fill="#191919")]
    for ad, s in seriler.items():
        o.append(f'<polyline fill="none" stroke="{RENK[ad]}" stroke-width="2" stroke-linejoin="round" points="' + " ".join(f"{px(a):.1f},{py(z):.1f}" for a, z in zip(xs, s)) + '"/>')
        if len(xs) <= 12:
            o += [f'<circle cx="{px(a):.1f}" cy="{py(z):.1f}" r="4" fill="{RENK[ad]}" stroke="#fff" stroke-width="2"/>' for a, z in zip(xs, s)]
    return ("\n".join(o) + "\n</svg>\n").encode()


def egriler(S):
    W = {m: [S[f"{m}_{a}_{t}"] for a in V.KOPYALAR for t in TAKVIM] for m in "ABCD"}
    c, alt = {}, "Üç köken, iki dünya, üç takvim ortalaması"
    n = min(len(r["UYUM"]["HEMEN"]["egri"]) for r in W["A"])
    xs = [16 * (i + 1) for i in range(n)]
    c["gelisim_hucre.svg"] = svg("Etkin örüntü hücresi, kural değişimi akışı", alt + "; en kısa takvime kadar", xs, {k: np.mean([r["UYUM"][k]["egri"][:n] for r in W["A"]], 0).tolist() for k in ("HEMEN", "HEMEN_DAR", "KORUMASIZ", "KULLANIM")}, "tur", "hücre", [(a, a) for a in xs[7::8]])
    c["gelisim_gurultu.svg"] = svg("Etkin örüntü hücresi, yalnız gürültü akışı", "İkinci bölümde teslim 0,55/0,45; yeni görev yok", xs, {k: np.mean([r["SES"][k]["egri"][:n] for r in W["A"]], 0).tolist() for k in ("HEMEN", "KORUMASIZ", "KULLANIM")}, "tur", "hücre", [(a, a) for a in xs[7::8]])
    x, et = [0, 1, 2], ["uzun O sonu", "dönüş 16. tur", "dönüş 256. tur"]
    c["nadir_donus.svg"] = svg("Nadir görev dönünce doğruluk", alt, x, {k: [float(np.mean([f(r[k]) for r in W["B"]])) for f in (lambda e: e["uzun"][0], d16, lambda e: e["donus256"])] for k in ("YOK", "KUCUK", "RASTGELE", "KANIT")}, "ölçüm anı", "doğruluk, %", list(zip(x, et)))
    et = ["O1", "N1", "uzun O2", "N2"]
    c["uyku_bozulma.svg"] = svg("İzsiz kalıcı ağda yeni görev, geçici bozulma akışı", alt, [0, 1, 2, 3], {k: [float(np.mean([r["BOZ"][k][f"son{i}"][0] for r in W["D"]])) for i in range(4)] for k in ("TEKRARSIZ", "RASTGELE", "SECILMIS", "ODUL", "SON_HATA")}, "bölüm sonu", "doğruluk, %", list(enumerate(et)))
    s = S["Z_sure"]["cpu"]
    c["maliyet_A.svg"] = nokta("CPU süresi ve doğruluk, büyüme kolları", "Bir koşunun CPU süresi ve O2 yeni görev doğruluğu; ILK ve UYUM ortalaması", {k: (1000 * s["A_" + k], float(np.mean([r[p][k]["son2"][0] for r in W["A"] for p in ("ILK", "UYUM")]))) for k in ("BUYUMEZ", "KULLANIM", "HEMEN_256", "HEMEN")}, "CPU, milisaniye", "doğruluk, %")
    return c


def anonim(S, H):
    """Paylaşılabilir özet: köken numarası, özet değeri, yol ve ağırlık yok."""
    k = lambda x: {a: x[a] for a in ("ad", "ortalama", "sinir", "gecti")} | {"kokenler_sirasiz": None if x["kokenler"][0] is None else sorted(round(v, 3) for v in x["kokenler"])}
    return {"deney": "TEST012", "birim": "3 bağımsız köken, 2 dünya, 3 takvim", "sorular": {AD[m]: {"hukum": h["hukum"], "ustunluk": h["ustunluk"], "olcutler": [k(x) for x in h["birincil"] + h["diger"] + h["sinirlar"]]} for m, h in H.items()}}

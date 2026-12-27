"""Ölçümlerden kilitli sözleşmeye göre hüküm, tablo ve eğriler. Ağları görmez."""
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


def hukum(birincil, diger, sinirlar, gecerli=True):
    if not gecerli:
        return "geçersiz"
    if any(b["gecti"] is None for b in birincil + diger + sinirlar):
        return "belirsiz"
    if all(b["gecti"] for b in birincil + diger + sinirlar) and all(b["olumlu"] >= K["ortak_sinir"]["olumlu_koken"] for b in birincil if b["farkmi"]):
        return "desteklendi"
    if any(not b["gecti"] and not any(b["cikarma_gecti"]) for b in birincil):
        return "olumsuz"
    return "belirsiz"


def sinir(S, mek, aday, kontrol_, eski, erken):
    """Ortak ret sınırları: eski görev, ilk öğrenme, ölüm, ödül."""
    o = K["ortak_sinir"]
    f = lambda g: al(S, mek, lambda r: float(np.mean([g(a) - g(b) for a, b in zip(aday(r), kontrol_(r))])))
    return [ol("eski görev farkı", f(eski), o["eski_gorev"], 1), ol("ilk öğrenme farkı", f(erken), o["ilk_ogrenme"], 1),
            ol("koşu başına ölüm farkı", f(lambda e: e["olum"]), o["olum_artisi"], -1), ol("ödül farkı", f(lambda e: e["odul"]), o["odul"], 1)]


def degerlendir(S):
    H = {}
    # M1
    k, P = K["M1"], ("DUZ", "BOZ")
    fark = lambda c, ps=P: al(S, "M1", lambda r: float(np.mean([r[p]["ONERI"]["son2"][0] - r[p][c]["son2"][0] for p in ps])))
    b = [dict(ol(f"izsiz O2, ONERI - {c}", fark(c), k["en_az_fark"], 1), farkmi=True) for c in k["guclu_kontroller"]]
    s = sinir(S, "M1", lambda r: [r[p]["ONERI"] for p in P], lambda r: [r[p]["SECIMSIZ"] for p in P], lambda e: e["son2"][1], lambda e: e["erken"])
    gec = all(r[p]["ONERI"]["ozdeslik"] < 1e-9 and r[p]["ONERI"]["okuma"]["temiz_surec"] == r[p]["ONERI"]["okuma"]["iz_sifir"] and abs(r[p]["ONERI"]["butce_orani"] - 1) < .02 for r in [S[f"M1_{a}_{t}"] for a in V.KOPYALAR for t in TAKVIM] for p in P)
    e2 = {}
    for olcut, g in (("izsiz O2", lambda e: e["son2"][0]), ("erken canlı", lambda e: e["erken"])):
        h = lambda f: topla(al(S, "M1", lambda r: float(np.mean([f({c: g(r[p][c]) for c in ("DOGRUDAN", "DOGRUDAN_IZ", "ONERI_IZSIZ", "ONERI")}) for p in P]))))
        e2[olcut] = {"iz okuma etkisi": h(lambda v: (v["DOGRUDAN_IZ"] - v["DOGRUDAN"] + v["ONERI"] - v["ONERI_IZSIZ"]) / 2), "aktarım etkisi": h(lambda v: (v["ONERI"] - v["DOGRUDAN_IZ"] + v["ONERI_IZSIZ"] - v["DOGRUDAN"]) / 2),
                     "etkileşim": h(lambda v: v["ONERI"] - v["ONERI_IZSIZ"] - v["DOGRUDAN_IZ"] + v["DOGRUDAN"])}
    H["M1"] = {"hukum": hukum(b, [], s, gec), "birincil": b, "diger": [], "sinirlar": s, "gecerli": gec, "ustunluk": None, "iki_kare": e2,
               "ek": {f"{p}: ONERI - {c}": topla(fark(c, (p,))) for p in P for c in ("SECIMSIZ", "DOGRUDAN", "ACIK", "IZ", "KAPALI")}}
    # M2
    k = K["M2"]

    def det(aday):
        a, c = aday, k["kontrol"]
        b_ = [dict(ol(f"gürültüde açık kalma, {a} - {c}", al(S, "M2", lambda r: r["gurultu"][a]["acik"] - r["gurultu"][c]["acik"]), -k["acik_azalma"], -1), farkmi=True)]
        g1, g2 = [topla(al(S, "M2", lambda r: r["degisim"][x]["gecikme"])) for x in (a, c)]
        d_ = [ol(f"yakalama farkı, {a} - {c}", al(S, "M2", lambda r: 100. * (r["degisim"][a]["yakaladi"] - r["degisim"][c]["yakaladi"])), -k["yakalama_kaybi"], 1)]
        if g1["ortalama"] is None or g2["ortalama"] is None:
            g = {"ortalama": None, "kokenler": [None] * 3, "en_kotu": None, "cikarma": None, "gecti": None, "cikarma_gecti": None, "olumlu": None}
        else:
            kk = [x - y for x, y in zip(g1["kokenler"], g2["kokenler"])]
            v = float(np.mean(kk))
            g = {"ortalama": v, "kokenler": kk, "en_kotu": max(kk), "cikarma": [float(np.mean([z for j, z in enumerate(kk) if j != i])) for i in range(3)], "gecti": v <= k["gecikme_artisi"], "olumlu": sum(z < 0 for z in kk)}
            g["cikarma_gecti"] = [z <= k["gecikme_artisi"] for z in g["cikarma"]]
        g.update(ad=f"yakalananlarda gecikme farkı (tur), {a} - {c}", sinir=k["gecikme_artisi"], yon=-1)
        return b_, d_ + [g]
    b, dg = det(k["aday"])
    D = ("sabit", "gurultu", "degisim", "degisim_gurultu")
    s = sinir(S, "M2", lambda r: [r[d][k["aday"]] for d in D], lambda r: [r[d][k["kontrol"]] for d in D], lambda e: e["son"][1], lambda e: 0.)
    bb, bd = det(k["basit"])
    ek = {"yakalama": topla(al(S, "M2", lambda r: 100. * (r["degisim"][k["aday"]]["yakaladi"] - r["degisim"][k["basit"]]["yakaladi"]))), "gürültüde açık": topla(al(S, "M2", lambda r: r["gurultu"][k["aday"]]["acik"] - r["gurultu"][k["basit"]]["acik"]))}
    basit = all(x["gecti"] for x in bb + bd) and not (ek["yakalama"]["ortalama"] >= k["basit_yakalama_ustu"] and ek["gürültüde açık"]["ortalama"] <= k["basit_acik_fazla"])
    H["M2"] = {"hukum": hukum(b, dg, s), "birincil": b, "diger": dg, "sinirlar": s, "gecerli": True, "ustunluk": not basit, "basit_kontrol": bb + bd, "ek": {f"{a}, YON48 - HATA48": v for a, v in ek.items()}}
    # M3
    k, P = K["M3"], ("ILK", "UYUM")
    fark = lambda c, ps=P, kol="ONAY": al(S, "M3", lambda r: float(np.mean([r[p][kol]["son2"][0] - r[p][c]["son2"][0] for p in ps])))
    b = [dict(ol(f"O2, ONAY - {c}", fark(c), k["en_az_fark"], 1), farkmi=True) for c in k["kontroller"]]
    yb = lambda c: topla(al(S, "M3", lambda r: r["SES"][c]["bag"]["kabul"]))["ortalama"]
    payda = yb(k["eski"])
    d_ = {"ad": "gürültüde kalıcı bağ oranı, ONAY / BUYU10", "sinir": k["gurultu_bag_orani"], "yon": -1, "ortalama": yb("ONAY") / payda if payda else None, "kokenler": [None] * 3, "en_kotu": None, "cikarma": None, "olumlu": None,
          "cikarma_gecti": None, "bag": {c: yb(c) for c in ("ONAY", "HEMEN", "BUYU10", "RAST10")}}
    d_["gecti"] = None if not payda else bool(d_["ortalama"] <= k["gurultu_bag_orani"])
    s = sinir(S, "M3", lambda r: [r[p]["ONAY"] for p in P + ("SES",)], lambda r: [r[p]["BUYUMEZ"] for p in P + ("SES",)], lambda e: e["son2"][1], lambda e: e["erken"])
    ayirt = sum(S[f"M3_{a}_{t}"][p]["ayirt_edici"] for a in V.KOPYALAR for t in TAKVIM for p in P)
    hh = hukum(b, [d_], s) if ayirt else "belirsiz"
    H["M3"] = {"hukum": hh, "birincil": b, "diger": [d_], "sinirlar": s, "gecerli": True, "ustunluk": None, "ayirt_edici_kosu": [ayirt, 36],
               "ek": {**{f"{p}: ONAY - {c}": topla(fark(c, (p,))) for p in P for c in ("BUYUMEZ", "RAST", "SABIT", "HEMEN", "BUYU10")}, **{f"{p}: BUYU10 - RAST10": topla(fark("RAST10", (p,), "BUYU10")) for p in P}}}
    # M4
    k = K["M4"]
    oran = lambda c, g="bag_tur": al(S, "M4", lambda r: (r["HEMEN"][c]["bag_tur"] + (r["HEMEN"][c]["golge_tur"] if g == "hepsi" else 0)) / r["HEMEN"]["YOK"]["bag_tur"])
    nadir = lambda c: al(S, "M4", lambda r: r["HEMEN"][c]["son2"][0] - r["HEMEN"]["YOK"]["son2"][0])
    m4 = lambda c: ([dict(ol(f"etkin bağ x tur oranı, {c} / YOK", oran(c), k["bag_tur_orani"], -1), farkmi=False), dict(ol(f"nadir görev farkı, {c} - YOK", nadir(c), -k["nadir_kayip"], 1), farkmi=False)])
    b = m4("ONERI")
    s = sinir(S, "M4", lambda r: [r["HEMEN"]["ONERI"]], lambda r: [r["HEMEN"]["YOK"]], lambda e: e["son2"][1], lambda e: e["son1"][0])
    gec = all(r[g]["ONERI"]["anlik"][0] < k["anlik_fark"] and r[g]["ONERI"]["anlik"][1] < k["anlik_fark"] and all(r[g]["ONERI"]["anlik"][2:]) for r in [S[f"M4_{a}_{t}"] for a in V.KOPYALAR for t in TAKVIM] for g in ("HEMEN", "ONAY"))
    basit = all(x["gecti"] for x in m4(k["basit"]))
    h2 = {}
    for olcut, g in (("uzun O sonunda N", lambda e: e["son2"][0]), ("etkin bağ x tur (bin)", lambda e: e["bag_tur"] / 1000)):
        h = lambda f: topla(al(S, "M4", lambda r: f({(x, y): g(r[x][y]) for x in ("HEMEN", "ONAY") for y in ("YOK", "ONERI")})))
        h2[olcut] = {"onay etkisi": h(lambda v: (v["ONAY", "YOK"] - v["HEMEN", "YOK"] + v["ONAY", "ONERI"] - v["HEMEN", "ONERI"]) / 2), "budama etkisi": h(lambda v: (v["HEMEN", "ONERI"] - v["HEMEN", "YOK"] + v["ONAY", "ONERI"] - v["ONAY", "YOK"]) / 2),
                     "etkileşim": h(lambda v: v["ONAY", "ONERI"] - v["ONAY", "YOK"] - v["HEMEN", "ONERI"] + v["HEMEN", "YOK"])}
    H["M4"] = {"hukum": hukum(b, [], s, gec), "birincil": b, "diger": [], "sinirlar": s, "gecerli": gec, "ustunluk": not basit, "iki_kare": h2, "basit_kontrol": m4(k["basit"]),
               "ek": {**{f"nadir görev, {c} - YOK": topla(nadir(c)) for c in ("ONERI", "KUCUK", "RASTGELE", "KULLANIM")}, "gölge dahil bağ x tur oranı, ONERI / YOK": topla(oran("ONERI", "hepsi"))}}
    for h in H.values():
        h["ana_aga_aktarildi"] = False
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


AD = {"M1": "İzden kalıcı belleğe doğrulanmış aktarım", "M2": "Değişimi gürültüden ayıran dedektör", "M3": "Deneme bağlarının kendi yararını sınaması", "M4": "Geri alınabilir budama"}


def olcut_satir(x):
    n = 3 if "ödül" in x["ad"] else 2
    return [x["ad"], y(x["ortalama"], n, "oran" not in x["ad"]), ("≥ " if x["yon"] > 0 else "≤ ") + y(x["sinir"], n), " / ".join(y(v, n, "oran" not in x["ad"]) for v in x["kokenler"]), "–" if not x["cikarma"] else " / ".join(y(v, n, "oran" not in x["ad"]) for v in x["cikarma"]),
            "tanımsız" if x["gecti"] is None else "tuttu" if x["gecti"] else "tutmadı"]


def metin(S, H, sure):
    d0 = S["D0_sayilar"]
    L = ["# QHM TEST011 REV1 · deneyimden kalıcılaşma, dedektör, deneme bağı, budama", "",
         "Üç köken (431, 719, 1013), köken başına iki dünya ve üç takvim. Kökenler bağımsız birimdir; dünya ve takvimler tekrar sayılmaz. Keşif taramasıdır, anlamlılık iddiası yoktur. Qwen çağrılmadı, ana ağlar ve eski deneyler değişmedi.", "", "## Hükümler", ""]
    L += tablo(["Mekanizma", "Hüküm", "Basit kontrolden üstün mü?"], [[AD[m], H[m]["hukum"], {None: "birincil ölçüt zaten basit kontrole karşı", True: "evet, basit kontrol geride", False: "hayır, basit kontrol de aynı hedefi tutturdu"}[H[m]["ustunluk"]] if H[m]["hukum"] == "desteklendi" or H[m]["ustunluk"] is None else "iddia yok"] for m in ("M1", "M2", "M3", "M4")])
    L += ["Hiçbir mekanizma ana öğrenciye aktarılmadı.", ""]
    for m in ("M3", "M4", "M2", "M1"):
        h = H[m]
        L += [f"## {AD[m]} · {h['hukum']}", ""]
        L += tablo(["Ölçüt", "Fark", "Sınır", "Köken 431 / 719 / 1013", "Biri çıkarılınca", "Sonuç"], [olcut_satir(x) for x in h["birincil"] + h["diger"] + h["sinirlar"]])
        if m == "M3":
            for p in ("ILK", "UYUM", "SES"):
                g = lambda k, f: ort(S, m, lambda r: f(r[p][k]))
                L += [{"ILK": "İlk öğrenme", "UYUM": "Kural değişimi", "SES": "Kural sabit, ikinci bölüm gürültülü (yeni görev yok, sayılar eski görevdir)"}[p], ""]
                L += tablo(["Kol", "erken", "N1", "O2", "eski görev", "doğan", "kabul", "ret", "yaşayan", "çıkarma etkisi", "ölüm", "ödül"],
                           [[k] + [y(g(k, f), n) for f, n in ((lambda e: e["erken"], 1), (lambda e: e["son1"][0], 1), (lambda e: e["son2"][0], 1), (lambda e: e["son2"][1], 1), (lambda e: e["bag"]["dogan"], 1), (lambda e: e["bag"]["kabul"], 1), (lambda e: e["bag"]["ret"], 1), (lambda e: e["bag"]["yasayan"], 1), (lambda e: e["bag"].get("cikarma"), 1), (lambda e: e["olum"], 2), (lambda e: e["odul"], 3))]
                            for k in ("BUYUMEZ", "ONAY", "RAST", "SABIT", "HEMEN", "BUYU10", "RAST10")])
            tv = [r[p]["BUYU10"]["bag"]["tavan"] for r in [S[f"M3_{a}_{t}"] for a in V.KOPYALAR for t in TAKVIM] for p in ("ILK", "UYUM", "SES")]
            dolu = [v for v in tv if v]
            L += [f"TEST010 BUYU 12 bağ tavanına {len(dolu)}/54 koşuda ulaştı" + (f", ortanca {int(np.median(dolu))}. turda." if dolu else ".") + f" ONAY {h['ayirt_edici_kosu'][0]}/36 öğrenme koşusunda en az bir demet kabul etti; hiç kabul olmayan koşuda RAST ve SABIT, BUYUMEZ ile aynı ağdır ve kapasite kontrolü ayırt edici değildir.",
                  "Çıkarma etkisi dış denetimdir: kabul edilen bağlar koşullanarak çıkarılınca kaybedilen puan. Yalnız O ile ölçekleme denetiminde (takvim 0) ONAY − BUYUMEZ O2 farkı "
                  + y(topla({(a, t): S[f"M3_{a}_0"]["YALNIZ_O"]["ONAY"]["son2"][0] - S[f"M3_{a}_0"]["YALNIZ_O"]["BUYUMEZ"]["son2"][0] for a in V.KOPYALAR for t in TAKVIM})["ortalama"], 2, True) + " puandır; aynı takvimde O+N ölçeklemesinde "
                  + y(topla({(a, t): S[f"M3_{a}_0"]["ILK"]["ONAY"]["son2"][0] - S[f"M3_{a}_0"]["ILK"]["BUYUMEZ"]["son2"][0] for a in V.KOPYALAR for t in TAKVIM})["ortalama"], 2, True) + ".", ""]
        if m == "M4":
            for b in ("HEMEN", "ONAY"):
                g = lambda k, f: ort(S, m, lambda r: f(r[b][k]))
                L += [{"HEMEN": "Onaysız büyüyen ağ", "ONAY": "Onaylı büyüyen ağ"}[b], ""]
                L += tablo(["Budama", "N1", "uzun O sonunda N", "dönüşte 16. tur", "256. tur", "eski görev", "canlanma (tur)", "etkin hücre", "arşivde", "bağ x tur oranı", "gölge dahil", "etkin + arşiv bellek (bin sayı)", "sonradan canlandırma", "ölüm"],
                           [[k] + [y(g(k, f), n) for f, n in ((lambda e: e["son1"][0], 1), (lambda e: e["son2"][0], 1), (lambda e: e["3_1"], 1), (lambda e: e["3_16"], 1), (lambda e: e["son2"][1], 1), (lambda e: e["canlanma"], 0), (lambda e: e["etkin"], 0), (lambda e: e["arsivde"], 0))]
                            + [y(ort(S, m, lambda r: r[b][k]["bag_tur"] / r[b]["YOK"]["bag_tur"]), 3), y(ort(S, m, lambda r: (r[b][k]["bag_tur"] + r[b][k]["golge_tur"]) / r[b]["YOK"]["bag_tur"]), 3), y(g(k, lambda e: (e["etkin_bellek_son"] + e["arsiv_son"]) / 1000), 1), y(g(k, lambda e: e["sonradan"][0] if "sonradan" in e else None), 2, True), y(g(k, lambda e: e["olum"]), 2)]
                            for k in S[f"M4_{V.KOPYALAR[0]}_0"][b]])
            L += ["Budama 192 sabit bağa dokunmaz; oran bütün etkin bağları sayar. Gölge dahil sütunu 1'in üstündeyse sınama masrafı bu ufukta tasarrufu yer. Canlanma, dönüşte N'nin N1 − 2 puana ulaştığı ilk ölçüm turu; 0 kaybın hiç olmadığını gösterir, ortalama ulaşan koşulardandır.", ""]
        if m == "M2":
            for d, ad in (("sabit", "Sabit kural"), ("gurultu", "Sabit kural + gürültü"), ("degisim", "Gerçek değişim"), ("degisim_gurultu", "Değişim + gürültü")):
                g = lambda k, f: ort(S, m, lambda r: f(r[d][k]))
                sat = []
                for k in S[f"M2_{V.KOPYALAR[0]}_0"][d]:
                    kacan = [not S[f"M2_{a}_{t}"][d][k]["yakaladi"] for a in V.KOPYALAR for t in TAKVIM]
                    sat.append([k, y(g(k, lambda e: e["ilk_yanlis"]), 0), y(g(k, lambda e: e["bin_turda"]), 2), y(g(k, lambda e: e["acik"]), 1)] + ([y(100 - 100 * np.mean(kacan), 0), f"{sum(kacan)}/18", y(g(k, lambda e: e["gecikme"]), 0)] if "degisim" in d else ["–"] * 3)
                               + [y(g(k, lambda e: e["son"][0]), 1), y(g(k, lambda e: e["odul"]), 3), y(g(k, lambda e: e["olum"]), 2), y(g(k, lambda e: e["adim"]), 1)])
                L += [ad, ""] + tablo(["Kol", "ilk yanlış alarm (tur)", "bin turda alarm", "açık %", "yakalama %", "kaçan", "gecikme (tur)", "son doğruluk", "ödül", "ölüm", "adım"], sat)
            L += ["Dört dünya aynı öğrenilmiş durumdan dallanır. KAHIN48 değişim anını bilen, ESIT_BUTCE YON48 ile aynı sayıda ama rastgele anda açılan dış kontroldür. Gürültü ve değişim aynı devrede başlar. Yakalama, değişimden sonraki 320 turda gelen ilk alarmdır; değişim öncesi alarmlar yakalama sayılmaz. İlk yanlış alarm, alarm veren koşuların ortalamasıdır.", ""]
        if m == "M1":
            for p, ad in (("DUZ", "Düz akış"), ("BOZ", "N1'in son 80 turunda doğru yön geçici olarak ters")):
                g = lambda k, f: ort(S, m, lambda r: f(r[p][k]))
                L += [ad, ""] + tablo(["Kol", "erken (canlı)", "N1 (izsiz)", "O2 (izsiz)", "O2 (canlı)", "eski görev", "ölüm", "ödül"], [[k] + [y(g(k, f), n) for f, n in ((lambda e: e["erken"], 1), (lambda e: e["son1"][0], 1), (lambda e: e["son2"][0], 1), (lambda e: e["O2_canli"], 1), (lambda e: e["son2"][1], 1), (lambda e: e["olum"], 2), (lambda e: e["odul"], 3))] for k in S[f"M1_{V.KOPYALAR[0]}_0"][p]])
                o = lambda a: y(ort(S, m, lambda r: r[p]["ONERI"]["okuma"][a]), 2)
                L += [f"Aynı anda dört okuma (O2 sonu, N): iz açık {o('iz_acik')}, iz sıfır {o('iz_sifir')}, aktarım geri alınmış {o('aktarim_geri')}, yeni süreçte yalnız kalıcı {o('temiz_surec')}.", ""]
        if h.get("basit_kontrol"):
            L += ["Basit kontrol aynı ölçütlerde", ""] + tablo(["Ölçüt", "Fark", "Sınır", "Köken 431 / 719 / 1013", "Biri çıkarılınca", "Sonuç"], [olcut_satir(x) for x in h["basit_kontrol"]])
        if "iki_kare" in h:
            L += ["2×2", ""] + tablo(["Ölçüt", "Etki", "Ortalama", "Kökenler"], [[a, b, y(v["ortalama"], 2, True), " / ".join(y(c, 2, True) for c in v["kokenler"])] for a, z in h["iki_kare"].items() for b, v in z.items()])
    L += ["## TEST010 denetimi", "", f"18 birim ve 198 kol sayı dosyasından yeniden hesaplandı; talimattaki değerlerle en büyük fark {y(d0['en_buyuk_sapma'], 4)} (yuvarlama sınırı 0,0051; tam sayı yüzdeler 0,06).", ""]
    L += tablo(["Fark", "ILK", "UYUM"], [[k, y(v[0], 2, True), y(v[1], 2, True)] for k, v in d0["farklar"].items()])
    L += ["Mutlak kalıcı puanlar (ILK / UYUM)", ""] + tablo(["Kol", "N1", "O2", "N2 (son ölçüm)"], [[k] + [f"{y(v['ILK'][i], 1)} / {y(v['UYUM'][i], 1)}" for i in range(3)] for k, v in d0["mutlak"].items()])
    L += tablo(["Özgün motorla tekrar", "ölçüm farkı", "farklı karar", "ağırlık farkı", "son ağ N2 okuması"], [[k[3:], f"{S[k]['olcum_farki']:.1e}", S[k]["farkli_karar"], f"{S[k]['agirlik_farki']:.1e}", "aynı" if S[k]["son_okuma_ayni"] else "FARKLI"] for k in ("D1_431_A_ILK", "D1_431_A_UYUM")])
    L += [d0["sinir"], "", "## Okuma notu", "", "- Erken: 16, 64, 128 ve 256. turlardaki canlı doğruluk ortalaması. N1, O2: bölüm sonu kalıcı okuma. Ölçüm, eğitimde hiç geçmeyen öneklerdir.",
          "- Ölçekleme O ve N ortamından etiketsiz örnek görür; bu TEST010'dan kalan bir ön maruziyettir ve yukarıdaki yalnız O denetimi bunun içindir.", f"- Süre: birikimli aşama hesabı {y(sure['birikimli'], 0)} sn, en uzun tek aşama {y(sure['en_uzun'], 1)} sn.", ""]
    return "\n".join(L)


def csv_yaz(S, H):
    f, g = io.StringIO(newline=""), io.StringIO(newline="")
    a, b = csv.writer(f, lineterminator="\n"), csv.writer(g, lineterminator="\n")
    a.writerow(["mekanizma", "rol", "olcut", "ortalama", "sinir", "gecti", "koken_431", "koken_719", "koken_1013", "en_kotu", "eksi_431", "eksi_719", "eksi_1013"])
    for m, h in H.items():
        for rol in ("birincil", "diger", "sinirlar"):
            for x in h[rol]:
                a.writerow([m, rol, x["ad"], x["ortalama"], x["sinir"], x["gecti"], *x["kokenler"], x["en_kotu"], *(x["cikarma"] or [None] * 3)])
        for ad, x in {**{f"basit kontrol: {x['ad']}": x for x in h.get("basit_kontrol", [])}, **h.get("ek", {})}.items():
            a.writerow([m, "ek", ad, x["ortalama"], None, None, *x["kokenler"], x["en_kotu"], *(x["cikarma"] or [None] * 3)])
    b.writerow(["mekanizma", "koken", "dunya", "takvim", "panel", "kol", "olcut", "deger"])

    def duz(on, v):
        if isinstance(v, dict):
            for k, w in v.items():
                yield from duz(on + [k], w)
        elif isinstance(v, (list, tuple)):
            if len(v) <= 4 and all(isinstance(w, (int, float)) for w in v):
                for i, w in enumerate(v):
                    yield from duz(on + [i], w)
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            yield on, v
    for k, r in S.items():
        if k[0] != "M":
            continue
        m, t, d, tk = k.split("_")
        for on, v in duz([], r):
            if len(on) >= 3:
                b.writerow([m, t, d, tk, on[0], on[1], ".".join(map(str, on[2:])), v])
    return f.getvalue().encode(), g.getvalue().encode()


RENK = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac")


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
        o += [f'<line x1="{G - sag + 6}" y1="{y0:.1f}" x2="{G - sag + 18}" y2="{y1:.1f}" stroke="{RENK[i]}"/>', yz(G - sag + 22, y1 + 4, f"{ad} {y(list(seriler.values())[i][-1])}", fill="#191919")]
    for i, s in enumerate(seriler.values()):
        o.append(f'<polyline fill="none" stroke="{RENK[i]}" stroke-width="2" stroke-linejoin="round" points="' + " ".join(f"{px(a):.1f},{py(z):.1f}" for a, z in zip(xs, s)) + '"/>')
        if len(xs) <= 12:
            o += [f'<circle cx="{px(a):.1f}" cy="{py(z):.1f}" r="4" fill="{RENK[i]}" stroke="#fff" stroke-width="2"/>' for a, z in zip(xs, s)]
    return ("\n".join(o) + "\n</svg>\n").encode()


def egriler(S):
    M3, M4 = [[S[f"{m}_{a}_{t}"] for a in V.KOPYALAR for t in TAKVIM] for m in ("M3", "M4")]
    c = {}
    x, et = [0, 1, 2, 3, 4, 5], ["16", "64", "128", "256", "N1 sonu", "O2 sonu"]
    for p, ad in (("ILK", "İlk öğrenme"), ("UYUM", "Kural değişimi")):
        c[f"ogrenme_{p.lower()}.svg"] = svg(f"{ad}: yeni görev doğruluğu", "Üç köken, iki dünya, üç takvim ortalaması", x, {k: [float(np.mean([f(r[p][k]) for r in M3])) for f in [lambda e, i=i: e[f"1_{i}"] for i in (1, 4, 8, 16)] + [lambda e: e["son1"][0], lambda e: e["son2"][0]]] for k in ("BUYUMEZ", "ONAY", "RAST", "SABIT", "HEMEN")},
                                            "N ortamındaki tur, sonra bölüm sonları", "doğruluk, %", list(zip(x, et)))
    n = min(len(r["HEMEN"]["YOK"]["bag_egri"]) for r in M4)
    xs = [16 * (i + 1) for i in range(n)]
    c["bag_yasam_budama.svg"] = svg("Etkin bağ sayısı", "192 sabit bağ dahil; en kısa takvime kadar ortalama", xs, {ad: np.mean([r[b][k]["bag_egri"][:n] for r in M4], 0).tolist() for ad, b, k in (("onaysız, budamasız", "HEMEN", "YOK"), ("onaysız, budamalı", "HEMEN", "ONERI"), ("onaylı, budamasız", "ONAY", "YOK"), ("onaylı, budamalı", "ONAY", "ONERI"))},
                                    "tur", "bağ", [(a, a) for a in xs[::16]] )
    n = 60
    xs = [16 * (i + 1) for i in range(n)]
    say = lambda r: [sum(e["bag"] for e in r["olay"] if e["tur"] == "kabul" and e["devre"] <= i + 1) for i in range(n)]
    c["bag_yasam_onay.svg"] = svg("ONAY kolunda kabul edilen bağ", "Gürültü akışında terfi az olmalı", xs, {ad: np.mean([say(r[p]["ONAY"]["bag"]) for r in M3], 0).tolist() for p, ad in (("ILK", "ilk öğrenme"), ("UYUM", "kural değişimi"), ("SES", "yalnız gürültü"))}, "tur", "bağ", [(a, a) for a in xs[3::8]])
    return c


def anonim(S, H):
    """Paylaşılabilir özet: köken numarası, özet değeri, yol ve ağırlık yok."""
    k = lambda x: {a: x[a] for a in ("ad", "ortalama", "sinir", "gecti")} | {"kokenler_sirasiz": None if x["kokenler"][0] is None else sorted(round(v, 3) for v in x["kokenler"])}
    return {"deney": "TEST011", "birim": "3 bağımsız köken, 2 dünya, 3 takvim", "mekanizmalar": {AD[m]: {"hukum": h["hukum"], "ustunluk": h["ustunluk"], "olcutler": [k(x) for x in h["birincil"] + h["diger"] + h["sinirlar"]]} for m, h in H.items()}}

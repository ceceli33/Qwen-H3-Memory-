"""QHM TEST013. Ölçümlerden kilitli sözleşmeye göre hüküm, tablo ve eğriler. Ağları görmez."""
import csv
import io
import json
import numpy as np
import veri as V
from sozlesme import SOZLESME as K

ZAMAN = (0, 1)
B_ = K["ortak_sinir"]


def al(S, m, f):
    """f(ölçüm) -> sayı. Dönen: {(kopya, zamanlama): değer}"""
    return {(a, z): f(S[f"{m}_{a}_{z}"]["olcum"]) for a in V.KOPYALAR for z in ZAMAN}


def ort(S, m, f):
    return topla(al(S, m, f))["ortalama"]


def topla(d):
    """Eşli fark -> köken ortalaması. Tanımsız değerler düşer; bir köken tümüyle boşsa sonuç tanımsızdır."""
    k = []
    for t in V.KOKENLER:
        dunya = [[d[(f"{t}_{x}", c)] for c in ZAMAN if d[(f"{t}_{x}", c)] is not None] for x in "AB"]
        dunya = [np.mean(v) for v in dunya if v]
        k.append(float(np.mean(dunya)) if dunya else None)
    if any(v is None for v in k):
        return {"ortalama": None, "kokenler": k, "en_kotu": None, "cikarma": None}
    return {"ortalama": float(np.mean(k)), "kokenler": k, "en_kotu": min(k), "cikarma": [float(np.mean([v for j, v in enumerate(k) if j != i])) for i in range(3)]}


def ol(ad, d, sinir, yon):
    """Ölçüt: yon=+1 en az sinir, -1 en çok sinir."""
    z = topla(d)
    v = z["ortalama"]
    if yon < 0 and v is not None:
        z["en_kotu"] = max(z["kokenler"])
    z.update(ad=ad, sinir=sinir, yon=yon, gecti=None if v is None else bool(v * yon >= sinir * yon - 1e-9))
    z["cikarma_gecti"] = None if v is None else [bool(c * yon >= sinir * yon - 1e-9) for c in z["cikarma"]]
    z["olumlu"] = None if v is None else int(sum(a * yon > 0 for a in z["kokenler"]))
    return z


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


def yon(x):
    return {**x, "yonlu": True}


def y(v, n=1, isaret=False):
    return "–" if v is None else (f"{v:+.{n}f}" if isaret else f"{v:.{n}f}").replace(".", ",")


def tablo(bas, sat):
    return ["|" + "|".join(bas) + "|", "|---|" + "---:|" * (len(bas) - 1)] + ["|" + "|".join(map(str, s)) + "|" for s in sat] + [""]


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


def svg(baslik, alt, xs, seriler, xad, yad, xet=None, renk=None):
    """Bağımlılıksız çizgi grafiği. seriler: {ad: değerler}. Adlar hem göstergede hem çizgi ucunda yazılır."""
    G, Y, sol, sag, ust, taban = 820, 420, 62, 190, 78, 54
    RENK = {**globals()["RENK"], **(renk or {})}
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


_R = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#7a5fd0")
RENK = {k: _R[i] for i, ad in enumerate((("KAPI", "KANIT", "GERIYE", "BIRLESIK"), ("GUVEN", "RAST_ESIT", "ODUL", "A_KAPALI"), ("DONUSSUZ", "KUCUK", "DOGRUDAN", "B_KAPALI"), ("SUREKLI", "DEGISIMSIZ", "SECILMIS", "YALIN"), ("ODUL_A", "TUR_ESIT", "C_KAPALI"))) for k in ad}      # renk kola aittir; aday her çizimde mavidir
AD = {"A": "A · Değişimi fark etmek ve eskiye dönmemek", "B": "B · İhtiyaç duyulan bağlantı, 256 yer", "B_EK": "B · Aynı soru, 32 ek yer", "C": "C · Geçici bozulmadan sonra kalıcı hafıza", "C_KALICI": "C · Kalıcı değişimi hafızaya geçirme (ikincil)", "Y": "Birleşik yaşam · aynı öğrenci", "DEVAM": "Kaldığı yerden devam"}
G6 = ("once_60", "es_60", "sonra_60")


def genel(r):
    """Yaşam boyunca, o an geçerli kural ve eski görevde ortalama canlı doğruluk."""
    return float(np.mean([(e["canli"][{"N": 0, "U": 1}[e["hedef"]]] + e["canli"][2]) / 2 for e in r["evreler"].values()]))


def ortak(S, m, aday, temel, eski, odul, olum):
    f = lambda g, x: al(S, m, lambda r: g(r, x))
    d = lambda g: {k: f(g, aday)[k] - f(g, temel)[k] for k in f(g, aday)}
    return [ol(f"eski görev, {aday} - {temel}", d(eski), B_["eski_gorev"], 1), ol(f"doğal ödül, {aday} - {temel}", d(odul), B_["odul"], 1), ol(f"ölüm, {aday} - {temel}", d(olum), B_["olum"], -1)]


def gecerlilik(S, D):
    """Yanlış veri akışı veya bozuk devam, etkilenen karşılaştırmayı geçersiz kılar."""
    h = []
    for a in V.KOPYALAR:
        oz = {S[k]["baslangic_ozeti"] for k in S if isinstance(S[k], dict) and "baslangic_ozeti" in S[k] and f"_{a}" in k and k[0] != "O"}
        if len(oz) != 1:
            h.append(a + ": kollar aynı başlangıçtan çıkmadı")
        p = [S[f"Y_{a}_0_{i}"]["olcum"] for i in (1, 2, 3)]
        if not (p[1]["onceki_ozeti"] == p[0]["durum_ozeti"] and p[2]["onceki_ozeti"] == p[1]["durum_ozeti"] and p[2]["durum_ozeti"] == S[f"K_{a}_0"]["olcum"]["BIRLESIK"]["durum_ozeti"]):
            h.append(a + ": parçalı yaşam kesintisiz yaşamla aynı değil")
    if not D or len(D.get("son_kayit", {})) != len(V.KOPYALAR):
        h.append("Altı son kayıt doğrulanamadı")
    return h


def degerlendir(S, D):
    H, bozuk = {}, gecerlilik(S, D)
    g = not bozuk
    f = lambda m, x, c, y_: al(S, m, lambda r: y_(r, x) - y_(r, c))
    # A
    k = K["A"]
    s320 = lambda dn: lambda r, x: r[dn][x]["dogruluk"]["320"]
    b = [yon(ol(f"gürültü önce, 320. tur, {k['aday']} - {k['kontrol']}", f("A", k["aday"], k["kontrol"], s320("once_60")), k["en_az_fark"], 1))]
    s = ortak(S, "A", k["aday"], k["kontrol"], lambda r, x: r["once_60"][x]["eski"], lambda r, x: r["once_60"][x]["odul"], lambda r, x: r["once_60"][x]["olum"]) + [ol("sabit kural + gürültü 0,60, KAPI - GUVEN", f("A", "KAPI", "GUVEN", s320("sabit_60")), k["sabit_gurultu"], 1)]
    bb = [yon(ol(f"gürültü önce, 320. tur, KAPI - {c}", f("A", "KAPI", c, s320("once_60")), k["en_az_fark"], 1)) for c in k["basit"]]
    H["A"] = {"hukum": hukum(b, [], s, g), "birincil": b, "sinirlar": s, "basit_kontrol": bb, "ustunluk": all(x["gecti"] for x in bb),
              "ek": {**{f"{dn}, 320. tur, KAPI - {c}": topla(f("A", "KAPI", c, s320(dn))) for dn in ("sabit_80", "sabit_60", "sabit_55", "temiz", "es_60", "sonra_60", "once_55", "kisa_60", "capraz", "capraz_60") for c in ("GUVEN", "DONUSSUZ", "ODUL", "SUREKLI", "KAPI_TANIKSIZ")},
                     **{f"aynı alarm ve fırsat, {dn}, {x} - CIZELGE_GERIAL": topla(f("A", x, "CIZELGE_GERIAL", s320(dn))) for dn in ("once_60", "sabit_60", "temiz") for x in ("CIZELGE_GERIALMASIZ", "CIZELGE_KAPI")}}}
    # B
    e16 = lambda r, x: r[x]["donus"]["16"]
    for m in ("B", "B_EK"):
        k = K[m]
        b = [yon(ol(f"nadir dönüş ilk 16 tur, {k['aday']} - {c}", f("B", k["aday"], c, e16), k["en_az_fark"], 1)) for c in k["kontroller"]]
        s = ortak(S, "B", k["aday"], "DEGISIMSIZ", lambda r, x: r[x]["uzun"][1], lambda r, x: r[x]["odul"], lambda r, x: r[x]["olum"])
        H[m] = {"hukum": hukum(b, [], s, g), "birincil": b, "sinirlar": s, "ustunluk": None}
    t = ol("nadir dönüş ilk 16 tur, KANIT - TUR_ESIT (aynı türler, rastgele merkez)", f("B", "KANIT", "TUR_ESIT", e16), 2., 1)
    for m in ("B", "B_EK"):
        ad = K[m]["aday"]
        if any(S[f"B_{a}_{z}"]["olcum"][ad]["say"]["dogan"] == 0 for a in V.KOPYALAR for z in ZAMAN):
            H[m]["hukum"] = "geçersiz"
    H["B"].update(basit_kontrol=[t], ustunluk=H["B"]["hukum"] == "desteklendi", ek={"nadir dönüş, KANIT - KANIT_ESKI_TUR": topla(f("B", "KANIT", "KANIT_ESKI_TUR", e16)), "nadir dönüş, KANIT - DOGRULAMASIZ": topla(f("B", "KANIT", "DOGRULAMASIZ", e16)), "nadir dönüş, KANIT_288 - KANIT": topla(f("B", "KANIT_288", "KANIT", e16)),
                   "gürültü 0,55, KANIT_55 - DEGISIMSIZ_55": topla(f("B", "KANIT_55", "DEGISIMSIZ_55", e16)),
                   "2x2, geçmişle eğitim etkisi, seçilmiş": topla(f("B", "KANIT", "KANIT_TEKRARSIZ", e16)), "2x2, geçmişle eğitim etkisi, rastgele": topla(f("B", "RAST_ESIT", "RAST_TEKRARSIZ", e16)), "2x2, seçim etkisi, eğitimli": topla(f("B", "KANIT", "RAST_ESIT", e16)), "2x2, seçim etkisi, eğitimsiz": topla(f("B", "KANIT_TEKRARSIZ", "RAST_TEKRARSIZ", e16))})
    # C
    k = K["C"]
    iz = lambda ak: lambda r, x: r[ak][x]["izsiz"][0]
    b = [yon(ol(f"geçici terslenme, izsiz, GERIYE - {c}", f("C", "GERIYE", c, iz("DON")), k["en_az_fark"], 1)) for c in k["kontroller"]]
    s = ortak(S, "C", "GERIYE", "DOGRUDAN", lambda r, x: r["DON"][x]["izsiz"][1], lambda r, x: r["DON"][x]["odul"], lambda r, x: r["DON"][x]["olum"]) + [ol(f"zararsızlık, {ak}, GERIYE - {c}", f("C", "GERIYE", c, iz(ak)), k["zararsiz"], 1) for ak in k["zararsiz_akis"] for c in k["kontroller"]]
    H["C"] = {"hukum": hukum(b, [], s, g), "birincil": b, "sinirlar": s, "basit_kontrol": [], "ustunluk": all(x["gecti"] for x in b),
              "ek": {**{f"{ak}, izsiz, GERIYE - {c}": topla(f("C", "GERIYE", c, iz(ak))) for ak in ("DUZ", "DON", "KAL", "TEHLIKE", "DON_60") for c in ("RASTGELE", "ODUL_ESIT", "KAPI_DOGRUDAN")}, **{f"{ak}, canlı, GERIYE - {c}": topla(f("C", "GERIYE", c, lambda r, x, ak=ak: r[ak][x]["canli"])) for ak in ("KAL", "TEHLIKE") for c in ("DOGRUDAN", "ODUL")},
                     **{f"aktarım açık - kapalı, izsiz, {ak}": topla(al(S, "C", lambda r, ak=ak: r[ak]["GERIYE"]["aktarim"]["acik"][0] - r[ak]["GERIYE"]["aktarim"]["kapali"][0])) for ak in ("DUZ", "DON", "KAL", "TEHLIKE")}}}
    k = K["C_KALICI"]
    b = [yon(ol(f"{ak}, izsiz, GERIYE - {c}", f("C", "GERIYE", c, iz(ak)), k["en_az_fark"], 1)) for ak in k["akislar"] for c in k["kontroller"]]
    s = [ol(f"eski görev, {ak}, GERIYE - DOGRUDAN", f("C", "GERIYE", "DOGRUDAN", lambda r, x, ak=ak: r[ak][x]["izsiz"][1]), B_["eski_gorev"], 1) for ak in k["akislar"]]
    for ak in k["akislar"]:
        for field, direction in (("odul", 1), ("olum", -1)):
            difference = f("C", "GERIYE", "DOGRUDAN", lambda r, x, ak=ak, field=field: r[ak][x][field])
            s.append(ol(f"{field}, {ak}, GERIYE - DOGRUDAN", difference, B_[field], direction))
    H["C_KALICI"] = {"hukum": hukum(b, [], s, g), "birincil": b, "sinirlar": s, "ustunluk": None}
    # Y
    k = K["Y"]
    n16 = lambda r, x: r[x]["evreler"]["nadir_donus"]["ilk16"]
    b = [yon(ol("nadir dönüş ilk 16 tur, BIRLESIK - YALIN", f("K", "BIRLESIK", "YALIN", n16), k["en_az_fark"], 1))]
    s = ortak(S, "K", "BIRLESIK", "YALIN", lambda r, x: r[x]["son"]["eski"], lambda r, x: r[x]["son"]["odul"], lambda r, x: r[x]["son"]["olum"]) + [ol(f"yaşam ortalaması, BIRLESIK - {c}", f("K", "BIRLESIK", c, lambda r, x: genel(r[x])), k["bozma"], 1) for c in ("A_KAPALI", "B_KAPALI", "C_KAPALI")]
    H["Y"] = {"hukum": hukum(b, [], s, g), "birincil": b, "sinirlar": s, "ustunluk": None, "ek": {**{f"nadir dönüş ilk 16 tur, BIRLESIK - {c}": topla(f("K", "BIRLESIK", c, n16)) for c in ("A_KAPALI", "B_KAPALI", "C_KAPALI")}, **{f"izsiz geçerli kural, uzun eski görev sonu, BIRLESIK - {c}": topla(f("K", "BIRLESIK", c, lambda r, x: r[x]["evreler"]["uzun_eski"]["izsiz"][1])) for c in ("YALIN", "A_KAPALI", "B_KAPALI", "C_KAPALI")}}}
    # Devam
    L = [(a, ad, v) for a in V.KOPYALAR for ad, v in S[f"S_{a}"]["olcum"].items() if ad != "son"]
    en, ay, tur = max(max(v[k] for k in ("surekli_fark", "okuyucu_fark", "son_panel_fark", "izsiz_panel_fark")) for *_, v in L), sum(v["ayrik_fark"] for *_, v in L), min(v["karsilastirilan_tur"] for *_, v in L)
    tamam = g and D is not None and ay == 0 and en <= K["DEVAM"]["surekli_fark"] and tur >= K["DEVAM"]["en_az_tur"]
    H["DEVAM"] = {"hukum": "desteklendi" if tamam else "geçersiz", "birincil": [], "sinirlar": [], "ustunluk": None, "kesme": len(L), "en_buyuk_surekli": en, "ayrik": ay, "en_kisa_tur": tur, "bozuk": bozuk}
    return H


def olcut_satir(x):
    return [x["ad"], y(x["ortalama"], 2, True), ("≥ " if x["yon"] > 0 else "≤ ") + y(x["sinir"], 2), " / ".join(y(v, 2, True) for v in x["kokenler"]), y(x["en_kotu"], 2, True), " / ".join(y(v, 2, True) for v in x["cikarma"]) if x["cikarma"] else "–", {True: "tuttu", False: "tutmadı", None: "tanımsız"}[x["gecti"]]]


BAS = ["Ölçüt", "Fark", "Sınır", "431 / 719 / 1013", "En kötü", "Bir köken çıkınca", ""]


def ek_tablo(e):
    return tablo(["Karşılaştırma", "Fark", "431 / 719 / 1013", "En kötü"], [[a, y(x["ortalama"], 2, True), " / ".join(y(v, 2, True) for v in x["kokenler"]), y(x["en_kotu"], 2, True)] for a, x in e.items()])


def metin(S, H, sure, D, sozlesme):
    o, c = [], S["Z_sure"]["cpu"]
    A = lambda dn, k, f=lambda e: e["dogruluk"]["320"]: ort(S, "A", lambda r: f(r[dn][k]))
    Bm = lambda k, f=lambda e: e["donus"]["16"]: ort(S, "B", lambda r: f(r[k]))
    C = lambda ak, k, f=lambda e: e["izsiz"][0]: ort(S, "C", lambda r: f(r[ak][k]))
    Y = lambda k, f: ort(S, "K", lambda r: f(r[k]))
    nd = lambda k: Y(k, lambda e: e["evreler"]["nadir_donus"]["ilk16"])
    fark = lambda x: x["ortalama"]
    v = H["DEVAM"]
    o += ["# QHM TEST013 REV2 · Aynı öğrenci yaşamaya devam edebiliyor mu?", "", "Üç bağımsız köken, iki dünya, iki zamanlama. Sayılar yalnız bu yapay görev içindir. Hiçbir kol ana öğrenci olmaz.", "", "## Hükümler", ""]
    o += tablo(["Soru", "Hüküm", "En güçlü basit rakipten ayrıldı mı"], [[AD[m], f"**{h['hukum']}**", {True: "evet", False: "hayır", None: "–"}[h["ustunluk"]]] for m, h in H.items()])
    te, tur = fark(H["B"]["basit_kontrol"][0]), H["B"]["birincil"]
    o += ["## Sade özet", "",
          f"**Ne öğrendi?** Gürültü varken kural değişince yeni kuralı 320 tur sonunda %{y(A('once_60', 'KAPI'))} doğrulukla uyguladı; TEST012 düzeneği %{y(A('once_60', 'GUVEN'))}, geri alması kapalı hali %{y(A('once_60', 'DONUSSUZ'))}, basit ödül kuralı %{y(A('once_60', 'ODUL'))}. Bağlantılarını kendi kanıtıyla değiştirince nadir görev döndüğünde ilk 16 turda %{y(Bm('KANIT'))} doğruydu; hiç değiştirmeyen %{y(Bm('DEGISIMSIZ'))}, aynı sayıda rastgele değiştiren %{y(Bm('RAST_ESIT'))}.", "",
          f"**Kazanç nereden geldi?** Aynı türde hücreleri rastgele yerlere koyan dış denetim ile fark {y(te, 2, True)} puan, aynı sayıda ama türü de rastgele olanla {y(fark(tur[1]), 2, True)} puan. Bu dış kontrol her öneri anında aynı hücre türlerini kullanır. İki ağın sonraki kararları ve eğitim geçmişi farklılaşabilir. Tek başına bu fark kazancın nedenini göstermez. 32 ek yer, 256 yerlik değişime {y(fark(H['B']['ek']['nadir dönüş, KANIT_288 - KANIT']), 2, True)} puan ekledi. Yeni hücreyi sonraki olaylarla sınayıp geri alma adımının katkısı {y(fark(H['B']['ek']['nadir dönüş, KANIT - DOGRULAMASIZ']), 2, True)} puandı. A'daki kazancın köken dağılımı {' / '.join(y(v_, 1, True) for v_ in H['A']['birincil'][0]['kokenler'])}{'; yarıdan fazlasını tek köken taşıdı' if max(H['A']['birincil'][0]['kokenler']) > .5 * sum(max(v_, 0) for v_ in H['A']['birincil'][0]['kokenler']) else ''}.", "",
          f"**Neyi korudu?** Bütün yaşam dizisinin sonunda eski görev birleşik öğrencide %{y(Y('BIRLESIK', lambda e: e['son']['eski']))}, yalın 256 hücreli öğrencide %{y(Y('YALIN', lambda e: e['son']['eski']))}; başlangıçta %{y(Y('BIRLESIK', lambda e: e['bas']['eski']))}. Değişim kalıcıysa, geçici izler silinip uzun eski görev geçtikten sonra yeni kural kalıcı hafızada %{y(C('KAL', 'GERIYE'))}; doğrudan yazımda %{y(C('KAL', 'DOGRUDAN'))}, ödül kuralında %{y(C('KAL', 'ODUL'))}. Üç mekanizma birlikte yaşarken C'nin bedeli de görünür: kapatılırsa nadir dönüşteki canlı doğruluk {y(-fark(H['Y']['ek']['nadir dönüş ilk 16 tur, BIRLESIK - C_KAPALI']), 1, True)}, izsiz kalıcı hafıza {y(-fark(H['Y']['ek']['izsiz geçerli kural, uzun eski görev sonu, BIRLESIK - C_KAPALI']), 1, True)} puan değişiyor.", "",
          f"**Hangi durumda yanıldı?** Kural sabitken gürültü sürünce her zaman öğrenen yalın öğrenciye göre {y(fark(H['A']['ek']['sabit_60, 320. tur, KAPI - SUREKLI']), 1, True)} (0,60) ve {y(fark(H['A']['ek']['sabit_55, 320. tur, KAPI - SUREKLI']), 1, True)} puan (0,55) aldı; 0,60'ta {sum(S[f'A_{a}_{z}']['olcum']['sabit_60']['KAPI']['erken_alarm'] > 0 for a in V.KOPYALAR for z in ZAMAN)}/{len(V.KOPYALAR) * len(ZAMAN)} koşu en az bir yanlış değişim kuşkusu yaşadı. Kısa süreli yanıltıcı sonuçta basit ödül kuralını {'geçemedi' if fark(H['C']['birincil'][1]) < 2 else 'geçti'}: izsiz doğruluk %{y(C('DON', 'GERIYE'))} ve %{y(C('DON', 'ODUL'))}. En zayıf noktasını sınayan çapraz değişimde %{y(A('capraz', 'KAPI'))} doğruydu (tanık ağ kapalıyken %{y(A('capraz', 'KAPI_TANIKSIZ'))}, GÜVEN %{y(A('capraz', 'GUVEN'))}, basit ödül kuralı %{y(A('capraz', 'ODUL'))}); aynı değişim gürültü içinde gelince %{y(A('capraz_60', 'KAPI'))}, GÜVEN %{y(A('capraz_60', 'GUVEN'))}.", "",
          f"**Maliyeti ne oldu?** {S['Z_sure']['tur']} turda öğrencinin CPU süresi {y(c['BIRLESIK'], 2)} sn, yalın öğrencinin {y(c['YALIN'], 2)} sn. Sürenin çoğu bağlantı değişimindedir; değişim kendini koruyan bir yedek ağ da taşır. Kapı tek başına {y(c['KAPI'], 2)} sn.", "",
          f"**Kaldığı yerden gerçekten devam etti mi?** {v['kesme']} gerçek kesmenin tümünde ayrı bir Python süreci, yalnız kayıt, donmuş ağ ve sonraki olaylarla sürdü. Ayrık alanlarda fark {v['ayrik']}, sürekli alanlarda en çok {v['en_buyuk_surekli']:.1e}; en kısa karşılaştırma {v['en_kisa_tur']} tur." + (" Bozukluk: " + "; ".join(v["bozuk"]) if v["bozuk"] else " Parçalar halinde diskten sürdürülen yaşam, kesintisiz yaşamla aynı sonuca ulaştı."), ""]
    o += ["## Başlangıç öğrencileri", "", "Altı öğrenci TEST012 `A_{köken}_{dünya}_1 / ILK / HEMEN_256` kolundan, özgün kod ve tohumla yeniden kuruldu ve `TEST012_RECONSTRUCTED` diye işaretlendi. TEST012 bu kolun ağını kaydetmediği için P, w ve geçmişin eşliği ispatlanmış değildir; eşlik, kayıtlı ölçümler üzerindendir.", ""]
    o += tablo(["Kopya", "Karşılaştırılan sayı", "En büyük fark", "Yeni motorda ilk karar farkı", "Temel devam farkı", "Yeni panelde yeni / eski görev"], [[a, r["karsilastirilan"], f"{r['en_buyuk_fark']:.1e}", f"{r['ilk_karar_farki']:.1e}", f"{r['temel_devam_farki']:.1e}", " / ".join(y(x) for x in r["panel"]["yeni_panel"])] for a in V.KOPYALAR for r in [S[f"R_{a}"]["olcum"]]])
    # A
    KA = ("GUVEN", "DONUSSUZ", "ODUL", "SUREKLI", "KAPI", "KAPI_TANIKSIZ", "KAHIN")
    o += [f"## {AD['A']} · {H['A']['hukum']}", ""] + tablo(BAS, [olcut_satir(x) for x in H["A"]["birincil"] + H["A"]["sinirlar"] + H["A"]["basit_kontrol"]])
    o += ["320. turda doğruluk (sabit ve kısa terslenmede geçerli olan eski kural). `capraz`, tasarımın en zayıf noktasını çürütmek için kuruldu: yön, iki ipucunun birbirinden farklı olduğu bağlamlarda döner; doğrusal kapı bunu ifade edemez, geriye yalnız tanık ağ kalır. `capraz_60` aynı değişimi gürültü içinde sınar. KAPI_TANIKSIZ, tanığı kapatılmış aynı öğrencidir. KAHİN değişim anını dışarıdan bilir, aday değildir.", ""] + tablo(["Durum"] + list(KA), [[dn] + [y(A(dn, k)) for k in KA] for dn in ("sabit_80", "sabit_60", "sabit_55", "temiz", "once_60", "es_60", "sonra_60", "once_55", "kisa_60", "capraz", "capraz_60")])
    o += ["Gürültü önce başlamışken gelişim ve bedel:", ""] + tablo(["Kol", "64", "128", "320", "eski görev", "ödül", "ölüm", "açık %, tüm akış", "açık %, gürültülü aralık"], [[k] + [y(A("once_60", k, lambda e, t=t: e["dogruluk"][t])) for t in ("64", "128", "320")] + [y(A("once_60", k, lambda e: e["eski"])), y(A("once_60", k, lambda e: e["odul"]), 3), y(A("once_60", k, lambda e: e["olum"]), 2), y(A("once_60", k, lambda e: e["acik"])), y(A("once_60", k, lambda e: e["acik_gurultu"]))] for k in KA])
    T = [S[f"A_{a}_{z}"]["olcum"] for a in V.KOPYALAR for z in ZAMAN]
    n = len(T)
    sat = []
    for dn in ("sabit_60", "temiz", "once_60", "es_60", "sonra_60"):
        for k in ("GUVEN", "DONUSSUZ", "ODUL", "KAPI"):
            L = [r[dn][k] for r in T]
            ge = [e["gecikme"] for e in L if e["yakaladi"]]
            sat.append([dn, k, sum(e["alarm"] for e in L), f"{sum(e['erken_alarm'] > 0 for e in L)}/{n}", "–" if "sabit" in dn else f"{sum(e['yakaladi'] for e in L)}/{n}", y(float(np.mean(ge)), 0) if ge else "–", sum(e["acilis"] for e in L), sum(e["kapanis"] for e in L), sum(e["geri"] for e in L), sum(bool(e["suruyor"]) for e in L)])
    o += ["Sayımlar (koşu toplamı). Yanlış alarm: değişim yokken veya değişimden önce. Sürüyor: akış sonunda henüz karara bağlanmamış pencere, korunmuş başarı sayılmaz. KAPI'da alarm, değişim olasılığının yarıyı geçmesidir; geri alma yoktur, karar ağırlıklı ortalamadır.", ""] + tablo(["Durum", "Kol", "alarm", "yanlış alarm yaşayan koşu", "yakalayan koşu", "gecikme (tur)", "açılış", "kapanış", "geri alma", "sürüyor"], sat)
    W = [(dn, w) for r in T for dn in r for w in r[dn]["GUVEN"].get("kapanis_denetimi", [])]
    sat = []
    for ad, sec in (("kural sabit", lambda d: d.startswith("sabit")), ("kural değişti", lambda d: d in ("temiz", "once_60", "es_60", "sonra_60", "once_55", "capraz", "capraz_60")), ("kısa terslenme", lambda d: d == "kisa_60")):
        L = [w for d, w in W if sec(d)]
        G = [w for w in L if w["geri"]]
        T_ = [w for w in L if not w["geri"]]
        q = [w["yeni_odul"] - w["eski_odul"] for w in L if "yeni_odul" in w]
        sat.append([ad, len(G), sum(w["yararli"] for w in G), len(G) - sum(w["yararli"] for w in G), len(T_), sum(w["yararli"] for w in T_), len(T_) - sum(w["yararli"] for w in T_), y(float(np.mean([w["yeni"] - w["eski"] for w in L])), 2, True) if L else "–", y(float(np.mean(q)), 3, True) if q else "–"])
    o += ["GÜVEN kapanınca iki ağ aynı anda ölçüldü. İlk kapanıştan sonra kalan en fazla 160 turda her ağ kendi eylemlerinin sonucunu gördü.", ""] + tablo(["Akış", "geri aldı", "yararlı", "zararlı", "yeniyi tuttu", "yararlı", "zararlı", "yeni - eski doğruluk", "yeni - eski ödül"], sat)
    o += ek_tablo(H["A"]["ek"])
    # B
    o += [f"## {AD['B']} · {H['B']['hukum']}", ""] + tablo(BAS, [olcut_satir(x) for x in H["B"]["birincil"] + H["B"]["basit_kontrol"] + H["B"]["sinirlar"]]) + [f"### 32 ek yer · {H['B_EK']['hukum']}", ""] + tablo(BAS, [olcut_satir(x) for x in H["B_EK"]["birincil"] + H["B_EK"]["sinirlar"]])
    KB = ("DEGISIMSIZ", "KANIT", "RAST_ESIT", "KUCUK", "TUR_ESIT", "KANIT_ESKI_TUR", "DOGRULAMASIZ", "KANIT_TEKRARSIZ", "RAST_TEKRARSIZ", "KANIT_288", "RAST_288", "KUCUK_288", "DEGISIMSIZ_55", "KANIT_55")
    o += tablo(["Kol", "yeni görev sonu", "uzun eski görevden sonra", "dönüş 16", "dönüş 256", "eski görev", "deneme", "geri alınan", "doğan hücre", "CPU (sn)", "hesap (milyar)"], [[k, y(Bm(k, lambda e: e["yeni_sonu"][0])), y(Bm(k, lambda e: e["uzun"][0])), y(Bm(k)), y(Bm(k, lambda e: e["donus"]["256"])), y(Bm(k, lambda e: e["uzun"][1])), y(Bm(k, lambda e: e["say"]["deneme"])), y(Bm(k, lambda e: e["say"]["geri"])), y(Bm(k, lambda e: e["say"]["dogan"]), 0), y(Bm(k, lambda e: e["cpu"]), 2), y(Bm(k, lambda e: e["hesap"] / 1e9), 1)] for k in KB])
    TT = [S[f"B_{a}_{z}"]["olcum"] for a in V.KOPYALAR for z in ZAMAN]
    say = {}
    for r in TT:
        for a, b, c_ in r["KANIT"]["tur"]:
            say[a, b] = say.get((a, b), 0) + c_
    top = sum(say.values())
    o += ["KANIT'ın son hücre türleri (erken anahtar keskinliği / geç anahtar keskinliği, etkin hücrelerin payı). Başlangıçta bütün hücreler 4 / 4'tür:", "", ", ".join(f"{a:g}/{b:g}: %{y(100 * n_ / top, 0)}" for (a, b), n_ in sorted(say.items(), key=lambda t: -t[1])[:8]) + ".", "", f"Doğum anında, eğitimden önce, eski kararlardaki en büyük değişim {max(r[k]['dogum_ani_fark'] for r in TT for k in KB):.1e}. Uzun eski görev sonunda KANIT, bu bölüme girerken etkin olan hücrelerin ortalama {y(Bm('KANIT', lambda e: e['eski_gorevde_giden']), 0)} tanesini bırakmıştı; yeni görev doğruluğu bu sırada {y(Bm('KANIT', lambda e: e['uzun'][0] - e['yeni_sonu'][0]), 2, True)} puan değişti.", ""]
    o += ["Hücre maliyeti, her karar devresinde etkin hücre sayısının tur sayısıyla çarpılıp toplanmasıyla hesaplandı. İlk dönüş ölçümü 16 tur tamamlandıktan sonra alınır.", ""]
    o += tablo(["Kol", "Hücre × tur", "Sondaki hücre", "Yedek belleği (son, sayı)"], [[k, y(Bm(k, lambda e: e["hucre_tur"]), 0), y(Bm(k, lambda e: e["hucre"])), y(Bm(k, lambda e: e["bellek"]["yedek"]), 0)] for k in KB])
    o += ek_tablo(H["B"]["ek"])
    # C
    KC = ("DOGRUDAN", "SECILMIS", "ODUL", "RASTGELE", "ODUL_ESIT", "KAPI_DOGRUDAN", "GERIYE")
    o += [f"## {AD['C']} · {H['C']['hukum']}", ""] + tablo(BAS, [olcut_satir(x) for x in H["C"]["birincil"] + H["C"]["sinirlar"]]) + [f"### {AD['C_KALICI']} · {H['C_KALICI']['hukum']}", ""] + tablo(BAS, [olcut_satir(x) for x in H["C_KALICI"]["birincil"] + H["C_KALICI"]["sinirlar"]])
    ax = ("DUZ", "DON", "KAL", "TEHLIKE", "DON_60")
    o += ["İzsiz doğruluk / canlı doğruluk, uzun eski görevin sonunda, o akışta geçerli kurala göre. RASTGELE ve ODUL_ESIT yazım sayısını SECILMIS'ten alır.", ""] + tablo(["Kol"] + list(ax), [[k] + [f"{y(C(ak, k))} / {y(C(ak, k, lambda e: e['canli']))}" for ak in ax] for k in KC])
    o += ["Yazım (devre): yazılan / silinen / yön düzeltilerek yazılan / kalıcılaşan kapı", ""] + tablo(["Kol"] + list(ax), [[k] + [" / ".join(y(C(ak, k, lambda e, s_=s_: e["yazim"][s_])) for s_ in ("yazilan", "silinen", "ters_yazilan", "kapi_kalici")) for ak in ax] for k in KC])
    kal = [S[f"C_{a}_{z}"]["olcum"]["KAL"]["GERIYE"]["izsiz"][0] for a in V.KOPYALAR for z in ZAMAN]
    o += [f"KAL akışında {sum(x > 50 for x in kal)}/{len(kal)} koşuda izsiz doğruluk %50’yi aştı. DON ve KAL akışlarında bütün kolların kararları, gözlenebilir bilgi ayrışana kadar aynıydı (denetlendi).", ""]
    o += ek_tablo(H["C"]["ek"])
    # Y
    KY = ("YALIN", "BIRLESIK", "A_KAPALI", "B_KAPALI", "C_KAPALI")
    o += [f"## {AD['Y']} · {H['Y']['hukum']}", ""] + tablo(BAS, [olcut_satir(x) for x in H["Y"]["birincil"] + H["Y"]["sinirlar"]])
    ge = lambda k: Y(k, lambda e: genel(e))
    o += tablo(["Kopya", "nadir dönüş ilk 16", "geçerli kural, son", "eski görev, son", "yaşam ortalaması", "izsiz geçerli kural, uzun eski sonu", "ödül", "ölüm", "CPU (sn)", "bellek (milyon sayı)"], [[k, y(nd(k)), y(Y(k, lambda e: e["son"]["uyum"])), y(Y(k, lambda e: e["son"]["eski"])), y(ge(k)), y(Y(k, lambda e: e["evreler"]["uzun_eski"]["izsiz"][1])), y(Y(k, lambda e: e["son"]["odul"]), 3), y(Y(k, lambda e: e["son"]["olum"]), 2), y(Y(k, lambda e: e["son"]["cpu"]), 2), y(Y(k, lambda e: e["son"]["bellek_sayi"] / 1e6), 1)] for k in KY])
    o += ["Başlangıç ve bitiş, aynı ölçüm paneli:", ""] + tablo(["Öğrenci", "an", "eski görev", "ilk yeni görev", "değişen kural", "yaşanan tur", "ölüm", "hücre", "kalıcı kapı"], [[k, an] + [y(Y(k, lambda e, s_=s_: e[an_][s_]), n_) for s_, n_ in (("eski", 1), ("yeni", 1), ("uyum", 1), ("tur", 0), ("olum", 2), ("hucre", 0), ("kalici_kapi", 2))] for k in ("YALIN", "BIRLESIK") for an, an_ in (("başlangıç", "bas"), ("bitiş", "son"))])
    o += ek_tablo(H["Y"]["ek"])
    # Devam
    o += ["Her kesmede okur yeni ham olayları yeniden işler. Son durumun bütün kayıt alanları ayrıca karşılaştırılır. Yaşam sayacı TEST013 boyunca geçen turları gösterir. TEST012’deki 1.168 tur bu sayaca dahil değildir.", ""]
    o += [f"## {AD['DEVAM']} · {v['hukum']}", ""] + tablo(["Kopya", "Kesme anı", "devre", "yedek ağ", "bekleyen sonuç", "karşılaştırılan tur", "ayrık fark", "sürekli fark", "son panel farkı", "dosya (MB)"], [[a, ad, e["kesilen_devre"], "var" if e["yedek_ag_var"] else "yok", "var" if e["bekleyen_sonuc"] else "yok", e["karsilastirilan_tur"], e["ayrik_fark"], f"{e['surekli_fark']:.1e}", f"{e['son_panel_fark']:.1e}", y(e["dosya_bayt"] / 1e6)] for a in V.KOPYALAR for ad, e in S[f"S_{a}"]["olcum"].items() if ad != "son"])
    if D:
        o += ["TEST014 için son kayıtlar geri okundu ve ayrı süreçte 256 yeni turla sınandı: " + ", ".join(f"{a} ({e['yasanan_tur']} tur yaşadı, fark {e['surekli_fark']:.1e})" for a, e in D["son_kayit"].items()) + ". Yükleme örneği kaynak paketindeki `src/yukleyici.py` ve `DEVAM_SEMASI.md` dosyalarındadır.", ""]
    # O
    O = [S[f"O_{a}"]["olcum"] for a in V.KOPYALAR]
    m_ = lambda k: float(np.mean([r[k] for r in O]))
    o += ["## Yalnız eski ortamla ölçeklenmiş ayrı kontrol", "", "Ana öğrencilerin okuyucusu, yaşamdan önce her iki ortamın etiketsiz örneklerini görmüştü. Burada okuyucu yalnız eski ortamdan kuruldu ve öğrenci baştan yaşadı; altı kopya, tek zamanlama.", ""] + tablo(["Soru", "Aday", "Rakipler"], [["A, 320. tur", "KAPI " + y(m_("A_KAPI")), ", ".join(f"{k} {y(m_('A_' + k))}" for k in ("GUVEN", "DONUSSUZ", "ODUL"))], ["B, dönüş 16", "KANIT " + y(m_("B_KANIT")), ", ".join(f"{k} {y(m_('B_' + k))}" for k in ("DEGISIMSIZ", "RAST_ESIT", "KUCUK"))]])
    # T12
    dg = S["D0_dayanak"]["degerler"]
    o += ["## TEST012 hesap düzeltmesi", "", f"TEST012 raporundaki “bekleme (0,60), GUVEN - ODUL” hesabı üç gürültülü dala gürültüsüz dalı da katmıştı. Yalnız gürültülü dallarda bekleme {y(dg['bekleme GUVEN (gürültülü)'][0], 2)} ve {y(dg['bekleme ODUL (gürültülü)'][0], 2)} tur, fark {y(dg['bekleme farkı, düzeltilmiş'][0], 2, True)} (eski değer {y(dg['bekleme farkı, eski hesap'][0], 2, True)}). TEST012 dosyaları değiştirilmedi. Talimattaki {len(dg)} dayanak ham kayıttan yeniden hesaplandı.", ""]
    o += ["## Okuma sınırları", "", "- Bağımsız birim üç kökendir. Dünya ve zamanlama yinelemeleri yeni genelleme değildir.", "- Eğitim olayları önceki deneylerle aynı 128 eğitim önekini kullanır. Ölçüm paneli eğitimde geçmeyen öneklerdendir ve TEST009–012 panelleriyle kesişmez; daha eski deneylerde ölçülmüş örnekler içerebilir.", "- TUR_ESIT, CIZELGE, KAHIN, RAST_ESIT, RASTGELE ve ODUL_ESIT dış bilgi alan denetimlerdir.", "- Kapı, değişimin bağlamla doğrusal ilişkili olduğu durumda güçlüdür; bütünüyle yeni bir görev ağırlıklarla öğrenilir.", f"- Birikimli aşama hesabı {y(sure['birikimli'], 0)} sn, en uzun aşama {y(sure['en_uzun'], 1)} sn. Geçen gerçek süre yürütücü çıktısında ayrı gösterilir.", ""]
    return "\n".join(o).replace("; ", ". ")


def csv_yaz(S, H):
    f = io.StringIO(newline="")
    a = csv.writer(f, lineterminator="\n")
    a.writerow(["soru", "rol", "olcut", "ortalama", "sinir", "gecti", "koken_431", "koken_719", "koken_1013", "en_kotu", "eksi_431", "eksi_719", "eksi_1013"])
    for m, h in H.items():
        for rol, ad, x in [(rol, x["ad"], x) for rol in ("birincil", "sinirlar", "basit_kontrol") for x in h.get(rol, [])] + [("ek", ad, x) for ad, x in h.get("ek", {}).items()]:
            a.writerow([m, rol, ad, x["ortalama"], x.get("sinir"), x.get("gecti"), *x["kokenler"], x["en_kotu"], *(x["cikarma"] or [None] * 3)])
    g = io.StringIO(newline="")
    b = csv.writer(g, lineterminator="\n")
    b.writerow(["deney", "koken", "dunya", "zamanlama", "olcut", "deger"])

    def duz(on, v):
        if isinstance(v, dict):
            for k, w in v.items():
                yield from duz(on + [str(k)], w)
        elif isinstance(v, list) and len(v) <= 4 and all(isinstance(w, (int, float)) for w in v):
            for i, w in enumerate(v):
                yield from duz(on + [str(i)], w)
        elif isinstance(v, (int, float)):
            yield ".".join(on), int(v) if isinstance(v, bool) else v
    for k, r in S.items():
        p = k.split("_")
        if p[0] in "ABCKO" and len(p) >= 3:
            for on, v in duz([], r["olcum"]):
                b.writerow([p[0], p[1], p[2], p[3] if len(p) > 3 else 0, on, v])
    return f.getvalue().encode(), g.getvalue().encode()


def egriler(S):
    c, alt = {}, "Üç köken, iki dünya, iki zamanlama ortalaması"
    A = lambda dn, k, t: ort(S, "A", lambda r: r[dn][k]["dogruluk"][t])
    x = [0, 64, 128, 320]
    c["A_gurultu_once.svg"] = svg("Gürültü sürerken kural değişti", alt + "; yeni kuralda, görülmemiş örnekler", x, {k: [A("once_60", k, str(t)) for t in x] for k in ("GUVEN", "DONUSSUZ", "SUREKLI", "ODUL", "KAPI")}, "değişimden sonraki tur", "doğruluk, %", [(t, str(t)) for t in x], {"ODUL": _R[4]})
    c["A_temiz.svg"] = svg("Gürültüsüz kural değişimi", alt, x, {k: [A("temiz", k, str(t)) for t in x] for k in ("GUVEN", "DONUSSUZ", "SUREKLI", "ODUL", "KAPI")}, "değişimden sonraki tur", "doğruluk, %", [(t, str(t)) for t in x], {"ODUL": _R[4]})
    B = lambda k, f: ort(S, "B", lambda r: f(r[k]))
    c["B_nadir_donus.svg"] = svg("Nadir görev dönünce doğruluk, 256 yer", alt, [0, 1, 2, 3], {k: [B(k, f) for f in (lambda e: e["yeni_sonu"][0], lambda e: e["uzun"][0], lambda e: e["donus"]["16"], lambda e: e["donus"]["256"])] for k in ("DEGISIMSIZ", "KUCUK", "RAST_ESIT", "TUR_ESIT", "KANIT")}, "ölçüm anı", "doğruluk, %", list(enumerate(("görev sonu", "uzun eski görev", "dönüş 16", "dönüş 256"))))
    C = lambda ak, k: ort(S, "C", lambda r: r[ak][k]["izsiz"][0])
    ax = ("DUZ", "DON", "KAL", "TEHLIKE")
    c["C_izsiz.svg"] = svg("Geçici izler silindikten sonra kalıcı hafıza", alt + "; her akışta o an geçerli kural. Çizgi yalnız kolu izletir", [0, 1, 2, 3], {k: [C(ak, k) for ak in ax] for k in ("SECILMIS", "ODUL", "DOGRUDAN", "GERIYE")}, "akış", "doğruluk, %", list(enumerate(("bozulmasız", "geçici terslenme", "kalıcı terslenme", "kalıcı yerel değişim"))))
    ev = ["tanidik", "gurultu_degisim", "uzun_eski", "nadir_donus", "kisa_ters", "eski_kapanis"]      # yaşanma sırası; kayıt dosyası anahtarları alfabetik tutar
    V.kontrol(set(ev) == set(S[f"K_{V.KOPYALAR[0]}_0"]["olcum"]["YALIN"]["evreler"]), "Evre listesi uyuşmuyor")
    W = [S[f"K_{a}_0"]["olcum"] for a in V.KOPYALAR]
    tur = np.cumsum([W[0]["YALIN"]["evreler"][e]["tur"] for e in ev]).tolist()
    c["yasam_uyum.svg"] = svg("Tek öğrencinin kesintisiz yaşamı: değişen kuralda doğruluk", "Zamanlama 0, altı kopya ortalaması; evre sonlarında", tur, {k: [float(np.mean([r[k]["evreler"][e]["canli"][1] for r in W])) for e in ev] for k in ("YALIN", "A_KAPALI", "B_KAPALI", "C_KAPALI", "BIRLESIK")}, "yaşanan tur", "doğruluk, %", [(t, str(int(t))) for t in tur])
    c["yasam_eski.svg"] = svg("Tek öğrencinin kesintisiz yaşamı: eski görevde doğruluk", "Zamanlama 0, altı kopya ortalaması; evre sonlarında", tur, {k: [float(np.mean([r[k]["evreler"][e]["canli"][2] for r in W])) for e in ev] for k in ("YALIN", "BIRLESIK")}, "yaşanan tur", "doğruluk, %", [(t, str(int(t))) for t in tur])
    s = S["Z_sure"]["cpu"]
    c["maliyet.svg"] = nokta("CPU süresi ve nadir dönüş doğruluğu", "Tek işçide ölçülen CPU; B deneyinin ilk 16 turu", {k: (1000 * s[z], B(k, lambda e: e["donus"]["16"])) for k, z in (("DEGISIMSIZ", "YALIN"), ("KANIT", "YAPI"), ("RAST_ESIT", "RAST_ESIT"), ("KUCUK", "KUCUK"))}, "CPU, milisaniye", "doğruluk, %")
    return c


def anonim(S, H):
    """Yeniden denetlenebilir kimliksiz özet: köken numarası, özet değeri, yol, durum ve ağırlık yok."""
    k = lambda x: {a: x[a] for a in ("ad", "ortalama", "sinir", "gecti")} | {"kokenler_sirasiz": sorted(round(v, 3) for v in x["kokenler"])}
    v = H["DEVAM"]
    return {"deney": "TEST013", "birim": "3 bağımsız köken, 2 dünya, 2 zamanlama", "sorular": {AD[m]: {"hukum": h["hukum"], "ustunluk": h["ustunluk"], "olcutler": [k(x) for x in h["birincil"] + h["sinirlar"]]} for m, h in H.items()}, "devam": {a: v[a] for a in ("kesme", "ayrik", "en_buyuk_surekli", "en_kisa_tur")}}


def uret(S, sureler, sozlesme, korundu, D):
    """Dönen: {dosya: bayt}. acik/ altı kimliksiz özettir ve yayımlanmaz."""
    kod = lambda v: (json.dumps(v, ensure_ascii=False, sort_keys=True, allow_nan=False, indent=1) + "\n").encode()
    H = degerlendir(S, D)
    if H["DEVAM"]["hukum"] != "desteklendi":
        raise ValueError("Tam devam denetimi başarısız. Son durumlar TEST014 için onaylanmadı.")
    sure = {"birikimli": float(sum(sureler.values())), "en_uzun": float(max(sureler.values())), "asamalar": sureler}
    a, b = csv_yaz(S, H)
    c = {"TEST013.json": kod({"surum": "TEST013 REV2", "sozlesme": sozlesme, "hukumler": H, "sureler": sure, "kaynaklar_korundu": korundu, "birimler": S}), "rapor.md": metin(S, H, sure, D, sozlesme).encode(), "karsilastirma.csv": a, "olcumler.csv": b, "devam_denetimi.json": kod(D),
         "ozel/TEST014_BASLANGIC.json": kod({"sema": "ozel/Y_{kopya}_0_3.npz, bkz. kaynak ZIP DEVAM_SEMASI.md", "ogrenciler": D["son_kayit"] if D else None}), "acik/ozet.json": kod(anonim(S, H)), **{"egriler/" + k: x for k, x in egriler(S).items()}}
    print("Hükümler")
    for m, h in H.items():
        print(f"  {AD[m]}: {h['hukum']}")
    return c

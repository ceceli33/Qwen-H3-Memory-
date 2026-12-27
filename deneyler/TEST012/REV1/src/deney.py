"""QHM TEST012 REV1. Dört eşli deney: A serbest doğum ve olgunlaşma, B kanıtla rekabet ve budama, C gürültüde değişim, D uyku.
Her iş = deney x köken x dünya x takvim. Bütün kollar aynı olayları, teslim şansını ve keşfi görür. Dış ölçü ve eşleme bilgisi öğrenciye geri dönmez."""
import copy
import json
from pathlib import Path
import numpy as np
import deney10 as t10
import deney11 as d11
import gelisim as g
import oruntu as o
import veri as V

q, kontrol = V.q, V.kontrol
TOHUM = 821971                                                      # son sınama. TEST011 son sınaması 111971, TEST012 geliştirmesi 600000-799999, provası 910000.
TAKVIM = (0, 1, 2)
A_T = d11.BAG_T                                                     # O1, N1, O2
B_T = d11.BUDAMA_T                                                  # O1, N1, uzun O2, N2
C_T, C_AN, C_N, C_KAYMA = d11.DEGISIM_T, (8, 12, 16), 44, 6
D_T = ((96, 528, 512, 256), (144, 640, 576, 256), (192, 752, 640, 256))
BOZUK, UFUK = 5, 20                                                 # D: ters devre sayısı. C: yakalama ufku 20 devre = 320 tur
KAPASITE = (32, 16)                                                 # B: eş etkin hücre kapasiteleri; ilki birincil
ADAY_A = dict(uret="IHTIYAC", demet=32, ara=6, esik=.4)
ADAY = dict(koruma="KULLANIM", olgun=1.5)
YAS = dict(koruma="YAS", olgun=ADAY_A["ara"] + 1)                        # denetim aralığından uzun olmalı; yoksa koruma hiçbir hücreyi korumaz
HEMEN = dict(uret="KAPSAMA", demet=64, ara=2, esik=None, koruma=None)
MEK = {"A": 1, "B": 2, "C": 3, "D": 4}
ISLER = ["D0_sayilar", "D1_M3_431_A_1", "D1_M2_431_A_0"] + [f"{m}_{a}_{t}" for t in TAKVIM for m in "ABCD" for a in V.KOPYALAR] + ["Z_sure"]
JOBS = ISLER


def tohum(mek, kopya, takvim, panel=0):
    """A ve B dünyaları aynı olayları paylaşır; deney, köken, takvim ve panel ayrı akıştır."""
    return TOHUM + 1000 * MEK[mek] + 100 * V.KOKENLER.index(int(kopya.split("_")[0])) + 10 * takvim + panel


def oyna(net, S, d, cv=None, olc=None, son=None, ilk=None, bas=0):
    """Bölümleri sırayla yaşat. olc(i, r, net): r. devreden ÖNCE dış ölçü. son(i, net): bölüm sonu. Dönen: yaşam özeti."""
    cv, odul, olum = cv or q.q6.Cevre6(16), [], 0
    for i, b in enumerate(S, bas):
        for r in range(len(b["m"])):
            if olc:
                olc(i, r, net)
            m, z, x = b["m"][r], b["z"][r], b["x"][r]
            a = V.sec(b, r, net.karar(m, z, x, cv.stok))
            if ilk is not None and not odul:
                ilk.add(a.tobytes())
            y, k = V.yasat(cv, b, r, d, a)
            olum += k
            odul.append(float(y.mean()))
            net.ogren(m, z, x, 2. * a - 1, y)
        if son:
            son(i, net)
    return {"olum": olum, "odul": float(np.mean(odul)), "tur": 16 * len(odul)}


def hizli(a):
    return lambda m, z, x: g.oku(a, m, z, x)


def iki(oku, T, h="N"):
    return [V.puan(oku, T, h), V.puan(oku, T, "O")]


# ───────── A ─────────
def dar_tavan(hucre_devre, L):
    """HEMEN takvimiyle doğup toplam etkin hücre x devre bütçesi verilen sayıya en yakın olan tavan."""
    return min(range(1, 385), key=lambda c: abs(sum(min(c, 64 * (1 + max(0, (n - 16) // 2))) for n in range(16, L + 1)) - hucre_devre))


class Hucresiz(g.Gelisen):
    """Yeni hücre kapalı, geçmişi yeniden işleme açık: aynı devrelerde ağ boştan bütün geçmişle yeniden kurulur."""

    def bak(self, m, z, x):
        a, X, s = self.a, self.H.satir(), g.AYAR["gurultu"]
        P = np.linalg.inv(np.eye(a.n) / g.AYAR["p_dogrusal"] + X.T @ X / s)
        w = P @ (X.T @ self.H.artik()) / s
        self.ozdes = max(getattr(self, "ozdes", 0.), float(np.abs(w - a.w).max()), float(np.abs(P - a.P).max()))
        a.w, a.P = w, .5 * (P + P.T)
        a.hesap += len(X) * a.n ** 2 + a.n ** 3


def buyume(w, okur, t, d, sira, takvim, T, durum, wu):
    R, n = {}, A_T[takvim]
    L = sum(n) // 16
    for p, ad in enumerate(("ILK", "UYUM", "SES")):
        ok, T_ = (okur, T) if ad == "ILK" else wu
        hedef = {"ILK": "N", "UYUM": "U", "SES": "O"}[ad]
        if ad == "SES":
            S = [V.bolum(ok, t, sira + p, 60 + i, "O", n[i], gurultu=(.55, .45) if i == 1 else None) for i in range(3)]
        else:
            S = [V.bolum(ok, t, sira + p, 60 + i, "ONO"[i], n[i], ad) for i in range(3)]
        r, ilk = {}, set()

        def kos(kol, N):
            e = r[kol] = {}

            def olc(i, j, net):
                if i == 1 and j in (1, 4, 8, 16):
                    e.setdefault("erken_", []).append(V.puan(net.oku, T_, hedef))

            def son(i, net):
                e[f"son{i}"] = iki(net.oku, T_, hedef)
            e.update(oyna(N, S, d, olc=olc, son=son, ilk=ilk))
            e["erken"] = float(np.mean(e.pop("erken_")))
            if isinstance(N, g.Gelisen):
                e["hucre"] = N.ozet()
                e["egri"] = N.egri
            else:
                k = [x["bag"] for x in N.olay if x["tur"] == "kabul"]
                e["hucre"] = {"dogan": N.dogan, "etkin": len(N.a.kid), "ret": sum(x["bag"] for x in N.olay if x["tur"] == "ret"), "kabul": sum(k), "bekleyen": N.d["bag"] if N.d else 0, "hesap": N.a.hesap + (N.d["a"].hesap - N.d["h0"] if N.d else 0)}
            return N
        kos("BUYUMEZ", g.Gelisen(None, koruma=None, esik=None))
        A = kos("KULLANIM", g.Gelisen(tohum=sira, **ADAY_A, **ADAY))
        g_ = r["KULLANIM"]["hucre"]
        durum.update({f"{ad}/KULLANIM/{k}": v for k, v in A.a.durum().items() if k != "P"})
        plan = {x["devre"]: x["bag"] for x in A.olay if x["tur"] == "dogdu"}
        kos("HEMEN", g.Gelisen(tohum=sira, **HEMEN))
        tavan = dar_tavan(g_["hucre_tur"] / 16, L)
        kos("HEMEN_DAR", g.Gelisen(tohum=sira, **{**HEMEN, "tavan": tavan}))
        r["butce_orani"] = r["HEMEN_DAR"]["hucre"]["hucre_tur"] / max(1, g_["hucre_tur"])
        kos("KORUMASIZ", g.Gelisen(tohum=sira, **ADAY_A, koruma=None))
        if ad != "SES":
            kos("YAS", g.Gelisen(tohum=sira, **ADAY_A, **YAS))
            kos("HEMEN_256", g.Gelisen(tohum=sira, **{**HEMEN, "tavan": 256}))
            if plan:
                kos("RAST_ESIT", g.Gelisen(tohum=sira, **{**ADAY_A, "uret": "RASTGELE"}, **ADAY, plan=plan))
                kontrol(r["RAST_ESIT"]["hucre"]["dogan"] == g_["dogan"], "Doğum bütçesi eşit değil")
            kk = max(1, len(A.a.kid))
            x = np.concatenate([V.bolum(ok, t, V.KAL_TOHUM + 1, 40 + i, a, 256)["x"].reshape(-1, 24) for i, a in enumerate("ON")])
            kos("SABIT", g.Gelisen(None, koruma=None, esik=None, merkez=x[np.random.default_rng([sira, 4]).permutation(len(x))[:kk]]))
            N = Hucresiz(None, koruma=None, esik=None, ara=2)
            kos("HUCRESIZ_TEKRAR", N)
            r["tekrar_ozdeslik"] = [N.ozdes, max(abs(a - b) for i in range(3) for a, b in zip(r["HUCRESIZ_TEKRAR"][f"son{i}"], r["BUYUMEZ"][f"son{i}"]))]
            kos("HEMEN_TEKRARSIZ", g.Gelisen(tohum=sira, **HEMEN, tekrar=False))
            kos("ONAY", o.Buyur("ONAY", tohum=sira, **d11.ONAY))
        if len(A.a.kid):                                             # dış denetim: aday ağın hücreleri çıkarılırsa ne kaybedilir; anlık geri takma özdeş mi
            a = A.a.kopya()
            ars = a.sustur(a.kid.copy())
            r["cikarma"] = V.puan(A.oku, T_, hedef) - V.puan(hizli(a), T_, hedef)
            a.geri_tak(ars)
            r["geri_takma"] = float(max(np.abs(a.w - A.a.w).max(), np.abs(a.P - A.a.P).max()))
        kontrol(len(ilk) == 1, "İlk kararlar eşit değil")
        R[ad] = r
    return R


def yalniz_o(w, t, d, sira, takvim):
    """N ortamı ön maruziyeti denetimi: ölçekleme yalnız O örneklerinden."""
    ok, n = V.Okur(w, t, "O"), A_T[takvim]
    T = V.olcu(ok, t, d, TOHUM)
    S = [V.bolum(ok, t, sira, 60 + i, "ONO"[i], n[i], "ILK") for i in range(3)]
    c = {}
    for k, kw in (("BUYUMEZ", dict(uret=None, koruma=None, esik=None)), ("KULLANIM", {**ADAY_A, **ADAY}), ("HEMEN", HEMEN)):
        N = g.Gelisen(tohum=sira, **kw)
        oyna(N, S, d)
        c[k] = iki(N.oku, T)
    return c


# ───────── B ─────────
class Yasayan(g.Hizli):
    """Büyümesi bitmiş ağ: yaşar, öğrenir, belirli devrelerde bakım görür. Bakım takvimi devre sayacıdır, evre bilgisi değildir."""

    def __init__(self, a, kol, plan, tohum, H=None, demet=8, olgun=None, sinir=24, yokla=False):
        self.a, self.kol, self.plan, self.r, self.H, self.demet, self.olgun, self.sinir, self.yokla = a, kol, plan, np.random.default_rng([tohum, 21]), H, demet, olgun, sinir, yokla
        self.n, self.arsiv, self.cpu, self.bakim_cpu, self.olay, self.egri, self.yeni, self.d = 0, [], 0., 0., [], [], {}, None

    def oku(self, m, z, x):
        return g.oku(self.a, m, z, x)

    def karar(self, m, z, x, stok):
        t = g._saat()
        v = self.ileri(self.a, m, z, x)
        self.cpu += g._saat() - t
        return v

    def ogren(self, m, z, x, e, y):
        t, a = g._saat(), self.a
        if self.d:                                                   # kısa yoklama: arşivdeki grup geri takılsaydı bu yeni devreler daha iyi öngörülür müydü
            self.d[1] += self.d[0].ongoru(m, z, x, e, y) - a.ongoru(m, z, x, e, y)
            self.d[0].ogren(m, z, x, e, y)
            self.d[2] += 1
        X, h = self.satir(a, m, z, x, e, y)
        if self.H:
            self.H.yaz(x, e, h, X)
            for k, v in zip(a.kid.tolist(), (X[:, a.n:] ** 2).sum(0) / g.AYAR["pay"] ** 2):
                if k in self.yeni:
                    self.yeni[k][1] += v
        g.adim(a, X, h)
        self.n += 1
        if self.d and self.d[2] == 2:
            if self.d[1] >= 1.:
                self.olay.append({"tur": "dondu", "devre": self.n, "bag": len(self.d[0].kid) - len(a.kid)})
                self.a, self.arsiv = self.d[0], []
            self.d = None
        elif self.yokla and self.arsiv and self.n % 8 == 0:
            b = self.a.kopya()
            for h in self.arsiv[::-1]:
                b.geri_tak(h)
            self.d = [b, 0., 0]
        if self.n in self.plan and self.kol != "YOK":
            u = g._saat()
            self.bak(self.plan[self.n])
            self.bakim_cpu += g._saat() - u
        self.cpu += g._saat() - t
        self.egri.append(len(self.a.w))

    def bak(self, tavan):
        a = self.a
        if self.H:
            C, G = g.ihtiyac(self.H, a, self.demet, self.r)
            kid = g.dogur(a, C, G, self.H.satir(), self.H.artik())
            if len(C):
                self.H.ekle(G)
            self.yeni.update({int(k): [self.n, 0.] for k in kid})
        k = len(a.kid) - tavan
        if k <= 0:
            return
        u = np.ones(len(a.kid), bool)
        if self.olgun:
            u = np.array([k_ not in self.yeni or self.yeni[k_][1] >= self.olgun or self.n - self.yeni[k_][0] >= self.sinir for k_ in a.kid.tolist()])
            u = u if u.sum() >= k else np.ones(len(u), bool)
        if self.kol == "KANIT":
            kid = g.ele(a, u, en_cok=k, blok=8)
        elif self.kol == "RASTGELE":
            kid = np.sort(self.r.permutation(a.kid[u])[:k])
        else:
            kid = o.budama_sec(a, k, "KUCUK", self.r)
        yer = np.setdiff1d(np.arange(len(a.w)), a.yer(kid))
        self.arsiv.append(a.sustur(kid))
        if self.H:
            self.H.tut(yer)
        self.olay.append({"tur": "sustu", "devre": self.n, "bag": len(kid)})


def siralama(a, b):
    """Sıra bağıntısı (Spearman); eşitlik yoktur."""
    r = lambda v: np.argsort(np.argsort(v)).astype(float)
    return float(np.corrcoef(r(a), r(b))[0, 1])


def fayda_denetimi(a, T, S, d, cv, sira):
    """Dış denetim. 12 rastgele hücre grubu: kanıt, |ağırlık| ve etkinlik puanı, grubu çıkarınca gerçekten kaybedilen puanı öngörüyor mu?
    Ayrıca en düşük ve en yüksek kanıtlı 48 hücre, stokları eşlenmiş yaşamların rastgele yarısında susturulur; gerçek toplu sonuç farkı ölçülür. Ağ bu sırada öğrenmez, seçilmeyen eyleme ödül yazılmaz."""
    r, n = np.random.default_rng([sira, 31]), a.n
    p = r.permutation(len(a.kid))
    F = np.abs(o.hucre(T["O"][2], a.C)).mean(0)
    s = {"kanit": [], "buyukluk": [], "etkinlik": [], "kayip": []}
    for i in range(12):
        j = np.sort(p[i::12])
        W, P = a.w[n + j], a.P[np.ix_(n + j, n + j)]
        s["kanit"].append(float(.5 * W @ np.linalg.solve(P, W) + .5 * np.linalg.slogdet(P)[1]))
        s["buyukluk"].append(float(np.abs(W).sum()))
        s["etkinlik"].append(float(F[j].sum()))
        b = a.kopya()
        b.sustur(a.kid[j])
        s["kayip"].append(float(np.mean(np.subtract(iki(hizli(a), T), iki(hizli(b), T)))))
    c = {"bagint": {k: siralama(s[k], s["kayip"]) for k in ("kanit", "buyukluk", "etkinlik")}, "grup_kayip": s["kayip"]}
    sira_ = np.argsort(g.log_kanit(a.w[n:], a.P.diagonal()[n:]))
    for ad, j in (("dusuk", sira_[:48]), ("yuksek", sira_[-48:])):
        b, c2, D = a.kopya(), copy.deepcopy(cv), []
        b.sustur(np.sort(a.kid[j]))
        for e in range(len(S["m"])):
            m, z, x = S["m"][e], S["z"][e], S["x"][e]
            l = np.lexsort((r.random(16), c2.stok.sum(1), c2.stok.min(1)))
            k = np.zeros(16, bool)
            k[l[np.arange(0, 16, 2) + r.integers(0, 2, 8)]] = True
            v = np.where(np.repeat(k, 3), b.oku(m, z, x), a.oku(m, z, x))
            y, _ = V.yasat(c2, S, e, d, V.sec(S, e, v))
            D.append(float(y[~k].mean() - y[k].mean()))
        c["nedensel_" + ad] = [float(np.mean(D)), float(np.std(D, ddof=1) / len(D) ** .5)]
        c["cikarma_" + ad] = V.puan(hizli(a), T, "N") - V.puan(hizli(b), T, "N")
    return c


def rekabet(w, okur, t, d, sira, takvim, T, durum):
    n, R = B_T[takvim], {}
    S = [V.bolum(okur, t, sira, 60 + i, "ONON"[i], n[i]) for i in range(4)]
    SU = V.bolum(okur, t, sira, 63, "N", n[3], "UYUM")
    kur, cv0 = g.Gelisen(tohum=sira, **{**HEMEN, "tavan": 256}), q.q6.Cevre6(16)
    oyna(kur, S[:2], d, cv=cv0)
    ana, H0, R["once"] = kur.a, kur.H, iki(kur.oku, T)
    anahtar = d11.durum_ozeti(ana, cv0)
    R["fayda"] = fayda_denetimi(ana, T, V.bolum(okur, t, sira, 64, "N", 192), d, cv0, sira)
    K, K2 = KAPASITE
    plan = lambda k: {4: 256 - (256 - k) // 4, 12: 256 - (256 - k) // 2, 20: 256 - 3 * (256 - k) // 4, 28: k, 36: k, 44: k}
    kol = {"YOK": ("YOK", {}, {}), "KUCUK": ("KUCUK", plan(K), {}), "RASTGELE": ("RASTGELE", plan(K), {}), "KANIT": ("KANIT", plan(K), {}), "KANIT_DONUS": ("KANIT", plan(K), {"yokla": True}),
           "KUCUK_16": ("KUCUK", plan(K2), {}), "KANIT_16": ("KANIT", plan(K2), {}),
           "DOGUM_RASTGELE": ("RASTGELE", plan(K), {"H": 1}), "DOGUM_KANIT": ("KANIT", plan(K), {"H": 1}), "OLGUN_RASTGELE": ("RASTGELE", plan(K), {"H": 1, "olgun": 1.5}), "OLGUN_KANIT": ("KANIT", plan(K), {"H": 1, "olgun": 1.5})}
    ilk = set()
    for ad, (sec, pl, kw) in kol.items():
        kw = {**kw, **({"H": copy.deepcopy(H0)} if kw.get("H") else {})}
        N, cv = Yasayan(ana.kopya(), sec, pl, sira, **kw), copy.deepcopy(cv0)
        kontrol(d11.durum_ozeti(N.a, cv) == anahtar, "Dal başlangıcı farklı")
        e = R[ad] = oyna(N, S[2:3], d, cv=cv, ilk=ilk)
        e.update(uzun=iki(N.oku, T), etkin=len(N.a.kid), arsivde=sum(len(h["kid"]) for h in N.arsiv), bag_tur=int(16 * sum(N.egri)), cpu=N.cpu, cpu_bakim=N.bakim_cpu, hesap=N.a.hesap - ana.hesap,
                 bellek=int(N.a.P.size + len(N.a.w) + N.a.C.size), arsiv_bellek=int(sum(h["P"].size + h["A"].size + h["C"].size + len(h["w"]) for h in N.arsiv)), egri=N.egri)
        if ad in ("KUCUK", "KANIT", "RASTGELE"):                     # yanlış budama: arşiv geri takılsa ne kazanılırdı (aradaki öğrenme silinmez)
            a = N.a.kopya()
            for h in N.arsiv[::-1]:
                a.geri_tak(h)
            e["sonradan"] = [x - y for x, y in zip(iki(hizli(a), T), iki(N.oku, T))]
        if ad in ("YOK", "KUCUK", "KANIT"):                          # nadir dönüş yerine kural değişmiş N; DONUK: korumanın hiç çözülmemesi
            for dn in ("OGRENIR",) + (("DONUK",) if ad == "KANIT" else ()):
                N2, c2 = Yasayan(N.a.kopya(), "YOK", {}, sira), copy.deepcopy(cv)
                if dn == "DONUK":
                    N2.ogren = lambda *v: None
                u = {}
                f = oyna(N2, [SU], d, cv=c2, olc=lambda i, r, net: u.update({r: V.puan(net.oku, T, "U")}) if r in (0, 1) else None)
                e["kural_" + dn] = [u[0], u[1], V.puan(N2.oku, T, "U"), f["odul"], f["olum"]]
        p = {}
        f = oyna(N, S[3:], d, cv=cv, olc=lambda i, r, net: p.update({r: V.puan(net.oku, T, "N")}) if r in (1, 2, 4, 8) else None)
        e.update(donus16=p[1], donus={str(16 * k): v for k, v in p.items()}, donus256=V.puan(N.oku, T, "N"), son=iki(N.oku, T), olum=e["olum"] + f["olum"], odul=(e["odul"] * n[2] + f["odul"] * n[3]) / (n[2] + n[3]), olay=N.olay)
        taban = R["once"][0] - 1
        c = [16 * k for k in (1, 2, 4, 8) if p[k] >= taban] + ([256] if e["donus256"] >= taban else [])
        e["donus_suresi"] = 0 if e["uzun"][0] >= taban else (c[0] if c else None)
        durum.update({f"{ad}/{k}": v for k, v in N.a.durum().items() if k != "P" and ad in ("KUCUK", "KANIT")})
    kontrol(len(ilk) == 1, "İlk kararlar eşit değil")
    for ad in ("KUCUK", "KANIT", "RASTGELE", "DOGUM_RASTGELE", "DOGUM_KANIT", "OLGUN_RASTGELE", "OLGUN_KANIT"):
        kontrol(R[ad]["etkin"] == K, "Etkin kapasite eşit değil")
    return R


# ───────── C ─────────
DUZEY = {"80": .8, "60": .6, "55": .55}
DUNYA = {"sabit_80": (0, "80", 0), "sabit_60": (0, "60", 0), "sabit_55": (0, "55", 0), "degisim_80": (1, "80", 0),
         **{f"degisim_{p}_{ad}": (1, p, k) for p in ("60", "55") for ad, k in (("once", -C_KAYMA), ("es", 0), ("sonra", C_KAYMA))}}      # once: gürültü değişimden önce başlar
KOLLAR = ("GUVEN", "GUVEN_DONUSSUZ", "YON48", "SABIT48", "HATA48", "ODUL", "SUREKLI", "DONUK", "KAHIN48", "ESIT_ADIM", "YON48_ONCE", "SABIT48_ONCE")
SIRA_DUNYA = ("sabit_80", "sabit_60", "degisim_80", "degisim_60_es")            # güncelleme sırası denetimi yalnız bu dallarda


class Kapi11:
    """TEST011 dedektörü aynen. sira='sonra': özgün sıra (önce öğren, sonra kanıt). 'once': kanıt güncellemeden önceki ağla hesaplanır."""

    def __init__(self, tur, sira="sonra"):
        self.D, self.sira = o.Dedektor(tur, 48, **(d11.YON if tur == "YON" else {})), sira


def bolum_c(okur, t, sira, dn, an):
    deg, duz, kay = DUNYA[dn]
    b = V.bolum(okur, t, sira, 62, "N", C_N * 16, "UYUM" if deg else "", an=an)
    if duz != "80":
        p, bas = DUZEY[duz], an + kay
        b["u"][bas:] = .2 + .6 * (b["u"][bas:] - (1 - p)) / (2 * p - 1)
    return b


def yasa_c(a, cv, b, d, kol, ort, r0=0, plan=(), iz=None, D=None):
    """Tek dal. iz verilirse kapalı ağın bütün geçmişi (durum dahil) kaydedilir; r0 > 0 ise kapalı ortak önekten devam edilir."""
    acik, odul, olum, adim = [], [], [], 0
    for r in range(r0, C_N):
        m, h, z, x = b["m"][r], b["h"][r], b["z"][r], b["x"][r]
        v = a.oku(m, z, x)
        ey = V.sec(b, r, v)
        e = 2. * ey - 1
        if iz is not None:
            iz.append([cv.stok.copy(), cv.dogum.copy(), v, e, None, ort])
        y, k = V.yasat(cv, b, r, d, ey)
        olum.append(k)
        odul.append(float(y.mean()))
        if iz is not None:
            iz[-1][4] = y
        ac = kol == "SUREKLI" or r in plan or (D is not None and D.acik())
        acik.append(ac)
        yeni = False
        if isinstance(D, Kapi11Yurur) and D.sira == "once":
            yeni = D.gor(a, m, h, z, x, b["iz"][r], e, y, ort)
        if ac:
            if isinstance(D, g.Guven):
                D.karsilastir(m, z, x, v, e, y)
            a.ogren(m, z, x, e, y)
            adim += 1
        if D is not None:
            if isinstance(D, g.Guven):
                yeni = D.gor(v, e, y)
                eski = D.kapanis() if ac else None
                a = a if eski is None else eski
            elif D.sira == "sonra":
                yeni = D.gor(a, m, h, z, x, b["iz"][r], e, y, ort)
        if kol == "KAHIN48" and r + 1 in plan and r not in plan or kol == "ESIT_ADIM" and r + 1 in plan and r not in plan:
            yeni = True
        if yeni:
            if isinstance(D, g.Guven):
                D.sakla(a.kopya())
            d11.ac(a)
        ort = .9 * ort + .1 * float(y.mean())
    return acik, odul, olum, adim, a


class Kapi11Yurur(Kapi11):
    def acik(self):
        return self.D.acik()

    def gor(self, *v):
        return self.D.gor(*v)

    @property
    def alarm(self):
        return self.D.alarm


def esit_plan(adet, r):
    """Tam olarak 'adet' güncelleme devresi: 8'lik bitişik pencereler, rastgele yerde, çakışmasız. Zaman çizelgesi kullanan dış kontroldür."""
    par = [8] * (adet // 8) + ([adet % 8] if adet % 8 else [])
    bos = C_N - adet
    kes = np.sort(r.integers(0, bos + 1, len(par)))
    c, y = [], 0
    for u, k in zip(par, kes):
        c += list(range(int(k) + y, int(k) + y + u))
        y += u
    return c


def degisim(w, okur, t, d, sira, takvim, T, durum):
    n, an = C_T[takvim], C_AN[takvim]
    S = [V.bolum(okur, t, sira, 60 + i, "ON"[i], n[i]) for i in range(2)]
    N, cv0 = o.Buyur("RAST", demet=64, zaman=(10, 14, 18), son_buyume=18, tohum=sira), q.q6.Cevre6(16)
    on = d11.oyna(N, S, d, T, "N", cv=cv0)
    ana, anahtar, r0 = N.a, d11.durum_ozeti(N.a, cv0), np.random.default_rng([sira, 5])
    R = {"on_gecmis": on["son1"], "an": an}
    durum.update({"ON_GECMIS/" + k: v for k, v in ana.durum().items() if k != "P"})
    for dn, (deg, duz, kay) in DUNYA.items():
        b = bolum_c(okur, t, sira, dn, an)
        esli = [q.sha(np.ascontiguousarray(b[k]).tobytes()) for k in ("D", "kesif", "U")]
        kontrol(R.setdefault("esli", esli) == esli, "Dallar eşli değil")
        R[dn], iz = {}, []
        cv = copy.deepcopy(cv0)
        kapali = yasa_c(ana.kopya(), cv, b, d, "DONUK", on["odul_son"], iz=iz)
        hedef = "U" if deg else "N"
        donuk = [iki(hizli(ana), T, hedef)]
        for kol in KOLLAR if dn in SIRA_DUNYA else KOLLAR[:-2]:
            plan, D = (), None
            if kol.startswith("GUVEN") or kol == "ODUL":
                D = g.Guven(kol.split("_")[0], donus=kol == "GUVEN")
            elif kol[:4] in ("YON4", "SABI", "HATA"):
                D = Kapi11Yurur({"Y": "YON", "S": "SABIT", "H": "HATA"}[kol[0]], "once" if kol.endswith("ONCE") else "sonra")
            elif kol == "KAHIN48":
                plan = set(range(an + 1, C_N)) if deg else ()
            elif kol == "ESIT_ADIM":
                plan = set(esit_plan(R[dn]["GUVEN"]["adim"], r0))
            a, bas = ana, C_N
            if kol == "SUREKLI":
                bas = 0
            elif plan:
                bas = max(0, min(plan) - 1)
            elif D is not None:                                      # ortak kapalı önek: ilk alarma kadar bütün kollar aynı durumdadır
                for r in range(C_N):
                    s_, _, v, e, y, ort = iz[r]
                    D.gor(v, e, y) if isinstance(D, g.Guven) else D.gor(ana, b["m"][r], b["h"][r], b["z"][r], b["x"][r], b["iz"][r], e, y, ort)
                    if D.acik():
                        bas = r + 1
                        break
            ac, od, olum, adim = [x[:bas] if isinstance(x, list) else 0 for x in kapali[:4]]
            if bas < C_N:
                a, cv = ana.kopya(), copy.deepcopy(cv0)
                cv.stok[:], cv.dogum[:] = iz[bas][0], iz[bas][1]
                kontrol(d11.durum_ozeti(a, cv) == d11.durum_ozeti(ana, cv) and (bas > 0 or d11.durum_ozeti(a, cv) == anahtar), "Ortak önek durumu farklı")
                if D is not None:                                    # alarm devresinin sonunda açılan kapı
                    if isinstance(D, g.Guven):
                        D.sakla(a.kopya())
                    d11.ac(a)
                x = yasa_c(a, cv, b, d, kol, iz[bas][5], bas, plan, D=D)
                a = x[4]
                ac, od, olum, adim = ac + x[0], od + x[1], olum + x[2], x[3]
            al = [] if D is None else D.alarm
            son = [i for i in al if deg and i >= an]
            yak = bool(son and son[0] < an + UFUK)
            R[dn][kol] = {"acik": 100 * float(np.mean(ac)), "alarm": list(map(int, al)), "erken_alarm": sum(i < an for i in al) if deg else len(al), "yakaladi": yak, "gecikme": 16 * (son[0] - an + 1) if yak else None,
                          "bekleme": 16 * min(UFUK, son[0] - an + 1) if yak else 16 * UFUK, "adim": adim, "geri_alinan": getattr(D, "geri", 0), "odul": float(np.mean(od)), "olum": int(sum(olum)), "son": donuk[0] if a is ana else iki(hizli(a), T, hedef)}
        kontrol(R[dn]["ESIT_ADIM"]["adim"] == R[dn]["GUVEN"]["adim"], "Güncelleme sayısı eşit değil")
    return R


# ───────── D ─────────
def uyku(w, okur, t, d, sira, takvim, T, durum, temiz):
    n, R = D_T[takvim], {}
    for p, ad in enumerate(("DUZ", "BOZ", "KAL")):
        ters = range(n[1] // 16 - BOZUK, n[1] // 16) if ad == "BOZ" else ()
        kw = {"kural": "UYUM", "an": n[1] // 32} if ad == "KAL" else {"ters": ters}
        S = [V.bolum(okur, t, sira + p, 60, "O", n[0]), V.bolum(okur, t, sira + p, 61, "N", n[1], **kw), V.bolum(okur, t, sira + p, 62, "O", n[2]), V.bolum(okur, t, sira + p, 63, "N", n[3], "UYUM" if ad == "KAL" else "")]
        hedef, r, ilk, plan = "U" if ad == "KAL" else "N", {}, set(), None
        kollar = [("TEKRARSIZ", "TEKRARSIZ", None), ("SECILMIS", "SECILMIS", None), ("RASTGELE", "RASTGELE", None), ("ODUL_ESIT", "ODUL_ESIT", None), ("SON_HATA", "SON_HATA", None), ("ODUL", "ODUL", None), ("CEVRIMICI", "CEVRIMICI", None)]
        if ad == "DUZ":
            kollar += [("TAM", "TAM", None)]
        if ad == "BOZ":
            kollar += [("SECILMIS_BUDAMA", "SECILMIS", BUDAMA_D), ("RASTGELE_BUDAMA", "RASTGELE", BUDAMA_D)]
        for kol, kip, bud in kollar:
            N = g.Uyuyan(kip, tohum=sira + p, plan=plan, budama=bud)
            e, u = {}, {}

            def olc(i, j, net):
                if i == 1 and j in (1, 4, 8, 16):
                    u.setdefault("erken", []).append(V.puan(net.oku, T, hedef))
                if i == 3 and j == 1:
                    e["donus16"] = V.puan(net.oku, T, hedef)

            def son(i, net):
                e[f"son{i}"], e[f"canli{i}"] = iki(net.kalici, T, hedef), iki(net.oku, T, hedef)
                if i == 1 and kol == "SECILMIS":                     # dış denetim: aynı uyku öncesi durumdan aktarım açık ve kapalı
                    x = copy.deepcopy(net)
                    x.uyu()
                    e["uyku_oncesi_sonrasi"] = [iki(net.kalici, T, hedef), iki(x.kalici, T, hedef)]
                    x = copy.deepcopy(net)
                    x.kip = "KAPALI"
                    u["kapali"] = x
                if i == 2:
                    e["izsiz_ag"] = net.k.kopya()
            e.update(oyna(N, S, d, olc=olc, son=son, ilk=ilk))
            e["erken"] = float(np.mean(u["erken"]))
            if kol == "SECILMIS":
                plan = N.say
                x, cv = u["kapali"], q.q6.Cevre6(16)                 # aktarım N1 sonunda kapanır, uzun O2 yaşanır
                f = oyna(x, S[2:3], d, cv=cv)
                e["aktarim_kapali_O2"] = iki(x.kalici, T, hedef)
                if temiz:
                    e["temiz_surec"] = temiz_surec(okur, e["izsiz_ag"], T["U" if ad == "KAL" else "N"], T["N"][4])
                durum.update({f"{ad}/{k}": v for k, v in e["izsiz_ag"].durum().items() if k != "P"})
                e["olcum_kayit"] = N.kayit
            del e["izsiz_ag"]
            e.update(yazilan=int(sum(N.say)), atilan=N.atilan, bekleyen=len(N.kus), cpu=N.cpu, cpu_uyku=N.uyku_cpu, bellek=N.bellek(), hucre=len(N.k.kid), hesap=N.k.hesap + N.c.hesap)
            r[kol] = e
        kontrol(len(ilk) == 1, "İlk kararlar eşit değil")
        for k in ("RASTGELE", "ODUL_ESIT", "SON_HATA"):
            kontrol(abs(r[k]["yazilan"] - r["SECILMIS"]["yazilan"]) <= 2, "Tekrar bütçesi eşit değil")
        R[ad] = r
    return R


BUDAMA_D = {48: 96, 56: 64, 64: 48}


def temiz_surec(okur, a, T, D):
    """Yalnız kalıcı ağ (ağırlık ve hücre merkezleri), donmuş ağ ve ölçekleme yeni bir Python sürecinde diskten okunur."""
    import subprocess, sys, tempfile
    with tempfile.TemporaryDirectory() as k:
        y = Path(k) / "durum.npz"
        np.savez(y, w=a.w, C=a.C, D=D, **{"ag/" + i: b for i, b in okur.w.items()}, **{"ok/" + i: b for i, b in okur.durum().items()})
        s = subprocess.run([sys.executable, str(Path(__file__).with_name("temiz_oku.py")), str(y)], capture_output=True)
        kontrol(s.returncode == 0, "Temiz süreç açılamadı " + s.stderr.decode()[-300:])
    v = np.frombuffer(s.stdout, np.float64)
    kontrol(np.abs(v - a.oku(*T[:3])).max() < 1e-9, "Temiz süreç okuması farklı")
    return float(100 * np.mean((v > 0) == T[3]))


# ───────── süre ─────────
def sure_olc(veriler):
    """Aynı donanımda, aynı kayıt üzerinde üç tekrar; en küçük süre. Bakım, arşiv, tekrar ve gölge dahil öğrencinin gerçek CPU süresi. Çevre ve dış ölçü sayılmaz."""
    a, t, d, tk, sira = V.KOPYALAR[0], int(V.KOPYALAR[0].split("_")[0]), "A", 1, TOHUM + 9000
    okur, n = V.Okur(V.ag_sec(a, "ILK", veriler), t), B_T[tk]
    S = [V.bolum(okur, t, sira, 60 + i, "ONO"[i], n[i]) for i in range(3)]
    SA = [V.bolum(okur, t, sira, 70 + i, "ONO"[i], k) for i, k in enumerate(A_T[tk])]      # A kolları kendi akışlarının tamamında ölçülür
    K = KAPASITE[0]
    plan = {4: 256 - (256 - K) // 4, 12: 256 - (256 - K) // 2, 20: 256 - 3 * (256 - K) // 4, 28: K}
    c = {}
    for tekrar in range(3):
        kur, cv0 = g.Gelisen(tohum=sira, **{**HEMEN, "tavan": 256}), q.q6.Cevre6(16)
        oyna(kur, S[:2], d, cv=cv0)
        for ad, kw in (("A_HEMEN", HEMEN), ("A_HEMEN_256", {**HEMEN, "tavan": 256}), ("A_KULLANIM", {**ADAY_A, **ADAY}), ("A_BUYUMEZ", dict(uret=None, koruma=None, esik=None))):
            N = g.Gelisen(tohum=sira, **kw)
            oyna(N, SA, d)
            c.setdefault(ad, []).append(N.cpu)
        for ad in ("YOK", "KUCUK", "KANIT"):
            N = Yasayan(kur.a.kopya(), ad, plan, sira)
            oyna(N, S[2:], d, cv=copy.deepcopy(cv0))
            c.setdefault("B_" + ad, []).append(N.cpu)
        N = o.Buyur("YOK", tohum=sira, son_buyume=0, bakim="ONERI")  # TEST011: sürekli gölge ağla sınanan budama
        N.a, N.en_az, s = kur.a.kopya(), K, [0.]
        og, ka = N.ogren, N.karar

        def olc(f):
            def h(*v):
                u = g._saat()
                x = f(*v)
                s[0] += g._saat() - u
                return x
            return h
        N.ogren, N.karar = olc(og), olc(ka)
        oyna(N, S[2:], d, cv=copy.deepcopy(cv0))
        c.setdefault("B_GOLGE11", []).append(s[0])
        say = None
        for ad, kip, bud in (("D_TEKRARSIZ", "TEKRARSIZ", None), ("D_SECILMIS", "SECILMIS", None), ("D_RASTGELE", "RASTGELE", None), ("D_ODUL", "ODUL", None), ("D_SECILMIS_BUDAMA", "SECILMIS", BUDAMA_D)):
            N = g.Uyuyan(kip, tohum=sira, plan=say, budama=bud)
            oyna(N, S, d)
            say = N.say if ad == "D_SECILMIS" else say
            c.setdefault(ad, []).append(N.cpu)
    return {"cpu": {k: min(v) for k, v in c.items()}, "cpu_tekrarlar": c}


# ───────── TEST011 denetimi ─────────
from arsiv import kaynak


def _kodla(v):
    return (json.dumps(v, ensure_ascii=False, sort_keys=True, allow_nan=False, indent=1) + "\n").encode()


def hazirla(proje):
    """Kaynak ağ zinciri (TEST005, TEST009, TEST010) ve TEST011 gerçek koşusu. Özet uyuşmazsa durur, başka koşu aramaz."""
    k, T11 = kaynak("TEST011", "TAMAM.json", "kimlik.json", "TEST011.json")
    v = d11.hazirla(proje)
    x = {a: (k / a).read_bytes() for a in T11}
    for a, b in x.items():
        kontrol(q.sha(b) == T11[a], "TEST011 kaydı beklenenden farklı: " + a)
    t, kim, sayi = [json.loads(x[a]) for a in ("TAMAM.json", "kimlik.json", "TEST011.json")]
    kontrol(t["deney"] == T11["kimlik.json"] and t["ozetler"]["TEST011.json"] == T11["TEST011.json"] and kim["kaynaklar"] == {a: q.sha(b) for a, b in v.items()}, "TEST011 başka kaynakla koşulmuş")
    for a, r in sayi["birimler"].items():                            # 75 aşama kaydı, sayı dosyasından bayt bayt yeniden kurulup damgayla eşlenir
        ic = {"deney": t["deney"], "ad": a, "ag": t["ozel"][a], "olcum": r, "sure": sayi["sureler"]["asamalar"][a]}
        kontrol(q.sha(_kodla({"icerik": ic, "sha256": q.sha(_kodla(ic))})) == t["birimler"][a], a + " kaydı damgayla uyuşmuyor")
    kontrol(len(sayi["birimler"]) == t["asama"] == 75, "TEST011 aşama sayısı")
    v["t11_sayi"] = x["TEST011.json"]
    return v


def denet_sayi(v):
    B = json.loads(v["t11_sayi"])["birimler"]
    top = lambda m, f: float(np.mean([np.mean([np.mean([f(B[f"{m}_{t}_{d}_{k}"]) for k in range(3)]) for d in "AB"]) for t in t10.ORIGINS]))
    M3 = [b for a, b in B.items() if a[:2] == "M3"]
    M2 = [b for a, b in B.items() if a[:2] == "M2"]
    oy = lambda x, y: top("M3", lambda b: np.mean([b[p][x]["son2"][0] - b[p][y]["son2"][0] for p in ("ILK", "UYUM")]))
    s = {"ONAY kabul eden öğrenme koşusu": [sum(b[p]["ONAY"]["bag"]["kabul"] > 0 for b in M3 for p in ("ILK", "UYUM")), 14, 0], "ONAY - RAST O2": [oy("ONAY", "RAST"), 1.02, .0051], "ONAY - SABIT O2": [oy("ONAY", "SABIT"), .92, .0051],
         "SES kabul": [sum(b["SES"]["ONAY"]["bag"]["kabul"] for b in M3), 0, 0],
         "UYUM HEMEN": [top("M3", lambda b: b["UYUM"]["HEMEN"]["son2"][0]), 84.1, .051], "UYUM ONAY": [top("M3", lambda b: b["UYUM"]["ONAY"]["son2"][0]), 81.4, .051], "UYUM BUYUMEZ": [top("M3", lambda b: b["UYUM"]["BUYUMEZ"]["son2"][0]), 78.1, .051],
         "UYUM ONAY hücre": [top("M3", lambda b: b["UYUM"]["ONAY"]["bag"]["yasayan"]), 39.1, .051], "YON48 gürültüde açık %": [top("M2", lambda b: b["gurultu"]["YON48"]["acik"]), .1, .051],
         "YON48 temiz yakalama": [sum(b["degisim"]["YON48"]["yakaladi"] for b in M2), 17, 0], "YON48 gürültü+değişim": [sum(b["degisim_gurultu"]["YON48"]["yakaladi"] for b in M2), 2, 0], "SABIT48 gürültü+değişim": [sum(b["degisim_gurultu"]["SABIT48"]["yakaladi"] for b in M2), 13, 0],
         "ONERI bağ x tur oranı": [top("M4", lambda b: b["HEMEN"]["ONERI"]["bag_tur"] / b["HEMEN"]["YOK"]["bag_tur"]), .748, .00051], "gölge dahil": [top("M4", lambda b: (b["HEMEN"]["ONERI"]["bag_tur"] + b["HEMEN"]["ONERI"]["golge_tur"]) / b["HEMEN"]["YOK"]["bag_tur"]), 1.351, .00051],
         "KUCUK bağ x tur oranı": [top("M4", lambda b: b["HEMEN"]["KUCUK"]["bag_tur"] / b["HEMEN"]["YOK"]["bag_tur"]), .748, .00051], "izsiz ONERI - SECIMSIZ": [top("M1", lambda b: np.mean([b[p]["ONERI"]["son2"][0] - b[p]["SECIMSIZ"]["son2"][0] for p in ("DUZ", "BOZ")])), .09, .0051],
         "izsiz ONERI - DOGRUDAN": [top("M1", lambda b: np.mean([b[p]["ONERI"]["son2"][0] - b[p]["DOGRUDAN"]["son2"][0] for p in ("DUZ", "BOZ")])), 0., .0051]}
    for a, (x, y, h) in s.items():
        kontrol(abs(x - y) <= h, f"TEST011 değeri talimatla uyuşmuyor: {a} {x} {y}")
    f = {p: {k: float(np.mean([b[p]["ONAY"]["bag"][k] for b in M3])) for k in ("dogan", "kabul", "ret", "sinanan_kalan")} for p in ("ILK", "UYUM", "SES")}
    return {"degerler": s, "onay_muhasebe": f}


def duz_fark(a, b, yol=""):
    if isinstance(a, dict):
        kontrol(isinstance(b, dict) and a.keys() == b.keys(), "Yapı farklı " + yol)
        for k in a:
            yield from duz_fark(a[k], b[k], yol + "/" + k)
    elif isinstance(a, list):
        kontrol(isinstance(b, list) and len(a) == len(b), "Yapı farklı " + yol)
        for i, (x, y) in enumerate(zip(a, b)):
            yield from duz_fark(x, y, f"{yol}/{i}")
    elif isinstance(a, (int, float)) and not isinstance(a, bool):
        yield yol, abs(a - b)
    else:
        yield yol, 0. if a == b else float("inf")


TOLERANS = 1e-9


def denet_tekrar(ad, v):
    """Özgün TEST011 motoru, aynı kaynak ve tohum. Puan, olay ve kanıtlar 1e-9 içinde aynı olmalıdır."""
    eski = json.loads(v["t11_sayi"])["birimler"][ad]
    r, _ = d11.kos(ad, {k: x for k, x in v.items() if k != "t11_sayi"})
    f = list(duz_fark(eski, r))
    baytlar = [x for x in f if x[0].startswith("/esli/")]            # ham kayan nokta baytlarının özeti; NumPy sürümüyle son basamak değişebilir, sayı değil
    f = [x for x in f if not x[0].startswith("/esli/")]
    b = max(f, key=lambda x: x[1])
    kontrol(b[1] <= TOLERANS, f"{ad} yeniden üretilemedi {b}")
    return {"karsilastirilan": len(f), "en_buyuk_fark": b[1], "tolerans": TOLERANS, "ham_bayt_ayni": all(x[1] == 0 for x in baytlar)}


# ───────── iş dağıtımı ─────────
def kos(ad, veriler):
    durum = {"bos": np.zeros(1)}
    if ad == "D0_sayilar":
        r = denet_sayi(veriler)
    elif ad.startswith("D1_"):
        r = denet_tekrar(ad[3:], veriler)
    elif ad == "Z_sure":
        r = sure_olc(veriler)
    else:
        m, t, d, tk = ad.split("_")
        a, tk, durum = f"{t}_{d}", int(tk), {}
        w = V.ag_sec(a, "ILK", veriler)
        once = q.ag_ozeti(w)
        ok = V.Okur(w, int(t))
        T, sira = V.olcu(ok, int(t), d, TOHUM), tohum(m, a, tk)
        if m == "A":
            wu = V.ag_sec(a, "UYUM", veriler)
            ou = V.Okur(wu, int(t))
            r = buyume(w, ok, int(t), d, sira, tk, T, durum, (ou, V.olcu(ou, int(t), d, TOHUM)))
            if tk == 0:
                r["YALNIZ_O"] = yalniz_o(w, int(t), d, sira, tk)
        elif m == "D":
            r = uyku(w, ok, int(t), d, sira, tk, T, durum, tk == 0)
        else:
            r = {"B": rekabet, "C": degisim}[m](w, ok, int(t), d, sira, tk, T, durum)
        kontrol(q.ag_ozeti(w) == once, "Başlangıç ağı değişti")
        durum.update({"okur/" + k: x for k, x in ok.durum().items()})
    return json.loads(json.dumps(r)), q.npz_bayt({k: np.asarray(x) for k, x in durum.items()})


def rapor(S, sureler, korundu=None):
    """Dönen: {dosya: bayt}. acik/ altı kimliksiz özettir ve yayımlanmaz."""
    import rapor as R
    from sozlesme import SOZLESME
    kontrol(set(S) == set(ISLER), "Eksik ölçümle rapor üretilmedi")
    H = R.degerlendir(S)
    sure = {"birikimli": float(sum(sureler.values())), "en_uzun": float(max(sureler.values())), "asamalar": sureler}
    a, b = R.csv_yaz(S, H)
    c = {"TEST012.json": _kodla({"surum": "TEST012 REV1", "sozlesme": SOZLESME, "hukumler": H, "sureler": sure, "kaynaklar_korundu": korundu, "birimler": S}), "rapor.md": R.metin(S, H, sure).encode(), "karsilastirma.csv": a, "olcumler.csv": b,
         "acik/ozet.json": _kodla(R.anonim(S, H)), **{"egriler/" + k: x for k, x in R.egriler(S).items()}}
    print("Hükümler")
    for m, h in H.items():
        print(f"  {R.AD[m]}: {h['hukum']}")
    return c

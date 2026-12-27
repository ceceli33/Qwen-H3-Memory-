"""QHM TEST013 REV2. Aynı öğrencinin kesintisiz yaşamı, güven / ihtiyaç / kalıcılık deneyleri ve gerçek devam denetimi.
Bütün kollar aynı dış olayları, teslim şansını ve keşfi görür; eylem değişince kendi çevre sonucu üretilir. Dış ölçü hiçbir öğrenciye geri dönmez."""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path
import numpy as np
import deney11 as d11
import deney12 as d12
import gelisim as g
import kayit
import ogrenci as OG
import veri as V
import yasam
from yasam import Hat
from devam import DevreOkuru

q, kontrol = V.q, V.kontrol
TOHUM = 1311013                                                     # son sınama. Geliştirme 1000000-1099999, prova 1210013.
ZAMAN = (0, 1)
KOPYALAR, KOKENLER = V.KOPYALAR, V.KOKENLER
MEK = {"A": 1, "B": 2, "C": 3, "Y": 4, "O": 5, "P": 6}
YALIN = dict(kapi=False, yapi=None, uyku="DOGRUDAN")
ISLER = ["D0_dayanak"] + [f"R_{a}" for a in KOPYALAR] + [f"Y_{a}_0_{p}" for p in (1, 2, 3) for a in KOPYALAR] + [f"{m}_{a}_{z}" for z in ZAMAN for m in ("A", "B", "C", "K") for a in KOPYALAR] + [f"S_{a}" for a in KOPYALAR] + [f"O_{a}" for a in KOPYALAR] + ["Z_sure"]
JOBS = ISLER
BAGLI = {f"Y_{a}_0_{p}": f"Y_{a}_0_{p - 1}" for p in (2, 3) for a in KOPYALAR}      # yaşayan öğrenci: her parça bir öncekinin diskteki durumundan sürer


def tohum(mek, kopya, zaman, panel=0):
    return TOHUM + 2000 * MEK[mek] + 200 * KOKENLER.index(int(kopya.split("_")[0])) + 20 * zaman + panel


# ───────── başlangıç öğrencileri ─────────
def oku13(ok, t, d, sira, haric=(111971, 821971, 110971)):
    """Yeni ölçüm paneli: eğitimde geçmeyen önekler; TEST009-012 panellerinde ölçülmemiş devamlar (daha eski testlerde görülmüş olabilir)."""
    def ids(toh, yasakli, tercih):
        o = []
        for r in q.bolme()["sinama"]:
            s = np.random.default_rng([toh, int(r)]).permutation(np.arange(16) + 16 * r)
            o += ([a for a in s if a not in tercih and a not in yasakli] + [a for a in s if a in tercih and a not in yasakli])[:2]
        return o
    kap = set()
    for a in (q.panel9(q.OLCEK9), q.q8.panel8(q.q8.OLCEK8)):
        for v in a.values():
            kap.update(v)
    kap.update(q.q6.panel6(q.q6.OLCEK)[6]), kap.update(q.q5.panel5(q.q5.OLCEK)[6])
    t9 = set(np.concatenate(list(q.panel9(q.OLCEK9).values())))
    es = set(t9)
    for h in haric:
        es |= set(ids(h, t9, kap))
    no = np.array(ids(sira, es, set()))
    kontrol(len(no) == 2 * len(q.bolme()["sinama"]) and not np.isin(no, list(es)).any() and not np.isin(no // 16, q.bolme()["egitim"]).any(), "Yeni panel eski ölçümle veya eğitimle kesişiyor")
    o = {}
    for ad, VV in (("N", q.q6.V32), ("O", q.q5.V16)):
        v = np.tile(VV, (len(no), 1))
        D = q.q6.dizi6(t, np.repeat(no, len(VV)), 6, v)
        m, _, z, x = ok.oku(D, np.full(len(D), D.shape[1]))
        o[ad] = (m, z, x, q.q6.hedef6(v, d) == 1)
        if ad == "N":
            v = v.copy()
            v[:, 1] = 0
            o["U"] = (m, z, x, q.q6.hedef6(v, d) == 1)
            o["T"] = (m, z, x, ~o["N"][3])
            v = v.copy()
            v[:, 2] = 0
            o["X"] = (m, z, x, q.q6.hedef6(v, d) == 1)
    return o


def baslat(a, veriler, ortamlar="ON"):
    """TEST012 A_{kopya}_1 / ILK / HEMEN_256 öğrencisi, özgün kod, tohum ve sırayla yeniden yaşatılır. Dönen: okur, özgün öğrenci, çevre, kayda karşı ölçümler."""
    t, d = int(a.split("_")[0]), a[-1]
    w = V.ag_sec(a, "ILK", veriler)
    ok = V.Okur(w, t, ortamlar)
    s, n = d12.tohum("A", a, 1), d12.A_T[1]
    S = [V.bolum(ok, t, s, 60 + i, "ONO"[i], n[i], "ILK") for i in range(3)]
    N, cv, e = g.Gelisen(tohum=s, **{**d12.HEMEN, "tavan": 256}), q.q6.Cevre6(16), {}
    T = V.olcu(ok, t, d, d12.TOHUM) if ortamlar == "ON" else None

    def olc(i, j, net):
        if T and i == 1 and j in (1, 4, 8, 16):
            e.setdefault("erken_", []).append(V.puan(net.oku, T, "N"))

    def son(i, net):
        if T:
            e[f"son{i}"] = d12.iki(net.oku, T, "N")
    e.update(d12.oyna(N, S, d, cv=cv, olc=olc, son=son))
    if T:
        e["erken"] = float(np.mean(e.pop("erken_")))
    e.update(hucre=N.ozet(), egri=N.egri)
    return ok, N, cv, json.loads(json.dumps(e))


class Kok:
    """Doğrulanmış başlangıç. Her kol buradan bağımsız kopyayla başlar."""

    def __init__(self, a, veriler, ortamlar="ON"):
        self.a, self.t, self.d = a, int(a.split("_")[0]), a[-1]
        self.ok, self.eski, self.cv, self.olcum = baslat(a, veriler, ortamlar)
        self.T = oku13(self.ok, self.t, self.d, TOHUM)
        self.tohum = d12.tohum("A", a, 1)

    def hat(self, **ayar):
        return Hat(OG.t12den(self.eski.a, self.eski.H, self.tohum, **ayar), self.d, self.cv.stok.copy(), self.cv.dogum.copy())

    def eski_hat(self, kol, **kw):
        return Hat(EskiKol(self.eski.a.kopya(), kol, **kw), self.d, self.cv.stok.copy(), self.cv.dogum.copy())

    def ozet(self):
        h = self.hat()
        return kayit.ozet({**h.N.durum(), "stok": h.cv.stok, "dogum": h.cv.dogum})

    def bolum(self, *a, **k):
        b = V.bolum(DevreOkuru(self.ok), self.t, *a, **k)
        return b


_KOK = {}


def kok(a, veriler, ortamlar="ON"):
    """İşçi başına bir kez kurulur. Kollar ondan yalnız kopya alır; her aşamanın başında ve sonunda özeti denetlenir."""
    if (a, ortamlar) not in _KOK:
        _KOK[a, ortamlar] = Kok(a, veriler, ortamlar)
    return _KOK[a, ortamlar]


def puan(oku, T, h):
    return V.puan(oku, T, h)


def onek(b):
    """Olayların kimliği: aynı bölümün aynı devreleri mi yaşandı?"""
    return kayit.sha(np.ascontiguousarray(b["D"]).tobytes() + np.ascontiguousarray(b["kesif"]).tobytes())[:16]


# ───────── A: güven ─────────
class EskiKol:
    """TEST012 C kolları aynen: GUVEN (geri almalı), DONUSSUZ, ODUL; ayrıca SUREKLI ve KAHIN. Kapı kapalıyken ağ donuktur. tanik: yalnız dış denetleyicinin kapanışta aldığı kopya."""

    def __init__(self, a, kol, an=None, cizelge=None):
        self.a, self.kol, self.an, self.cizelge, self.n, self.tanik = a, kol, an, cizelge, 0, None
        self.D = g.Guven("ODUL") if kol == "ODUL" else g.Guven(donus=kol in ("GUVEN", "CIZELGE_GERIAL")) if kol in ("GUVEN", "DONUSSUZ", "CIZELGE_GERIAL") else None
        self.acilis, self.kapanis, self.b, self.acik_ = [], [], None, []

    def oku(self, m, z, x):
        return g.oku(self.a, m, z, x)

    kalici = oku

    def karar(self, m, z, x):
        v = self.a.oku(m, z, x)
        self.b = (m, z, x, v)
        return v

    def sonuc(self, e, y):
        (m, z, x, v), n, D = self.b, self.n, self.D
        dis = self.cizelge is not None
        ac = self.kol == "SUREKLI" or self.kol == "KAHIN" and n > self.an or (n in self.cizelge if dis else D is not None and D.acik())
        self.acik_.append(bool(ac))
        if ac and D is not None and self.kol != "ODUL":
            D.karsilastir(m, z, x, v, e, y)
        if ac:
            self.a.ogren(m, z, x, e, y)
        yeni, kapandi = False, False
        if dis:
            yeni, kapandi = n + 1 in self.cizelge and n not in self.cizelge, n in self.cizelge and n + 1 not in self.cizelge
            if D is not None:
                D.sol = 0 if kapandi else 1
        elif D is not None:
            yeni = D.gor(v, e, y)
            kapandi = ac and not D.acik()
        if kapandi:
            once, eski = self.a, D.yedek if D is not None else None
            geri = D.kapanis() if D is not None and D.donus else None
            self.a = once if geri is None else geri
            self.kapanis.append([n, geri is not None])
            if self.tanik:
                self.tanik(n, eski, once, geri is not None)
        if self.kol == "KAHIN" and n == self.an:
            yeni = True
        if yeni:
            self.acilis.append(n)
            if D is not None and self.kol != "ODUL":
                D.sakla(self.a.kopya())
            d11.ac(self.a)
        self.n += 1


A_AN, A_KAY, A_POST = (10, 15), (5, 8), 20                          # değişim devresi, gürültü öncülü, değişimden sonra 320 tur
A_DUNYA = {"sabit_80": (0, .8, 0), "sabit_60": (0, .6, -1), "sabit_55": (0, .55, -1), "temiz": (1, .8, 0), "once_60": (1, .6, -1), "es_60": (1, .6, 0), "sonra_60": (1, .6, 1), "once_55": (1, .55, -1), "kisa_60": (2, .6, -1), "capraz": (3, .8, 0), "capraz_60": (3, .6, -1)}      # capraz: tasarımın en zayıf noktasını sınar; yön, iki ipucunun FARKLI olduğu bağlamlarda döner (doğrusal kapının ifade edemediği ilişki)
A_KOL = ("GUVEN", "DONUSSUZ", "ODUL", "SUREKLI", "KAPI", "KAPI_TANIKSIZ", "KAHIN")
KISA = (3, 4)                                                       # kısa terslenmenin süresi (devre), sonra normale döner


def gurultu(b, bas, p, son=None):
    b["u"][bas:son] = .2 + .6 * (b["u"][bas:son] - (1 - p)) / (2 * p - 1)


def bolum_a(K, s, dn, z):
    tur, p, yon = A_DUNYA[dn]
    an, kay = A_AN[z], A_KAY[z]
    b = K.bolum(s, 62, "N", 16 * (an + A_POST), "UYUM" if tur == 1 else "", an=an, ters=range(an, an + KISA[z]) if tur == 2 else ())
    if tur == 3:
        b["v"][an:, ..., 1:3] = 0
    bas = max(0, an + yon * kay)
    if p != .8:
        gurultu(b, bas, p)
    return b, an, bas if p != .8 else None


def egri(h, b, T, hedef, an, izin=None):
    """Yaşam ve 64/128/320. tur doğruluğu."""
    E = {}
    h.yasa(b, olc=lambda r: E.update({str(16 * (r - an)): puan(h.N.oku, T, hedef)}) if r in (an, an + 4, an + 8) else None, izin=izin)
    E["320"] = puan(h.N.oku, T, hedef)
    return E


def deney_a(K, z, w0):
    s, R, iz = tohum("A", K.a, z), {}, None
    for dn in A_DUNYA:
        b, an, gb = bolum_a(K, s, dn, z)
        iz = iz or onek(b)
        kontrol(onek(b) == iz, "A dalları eşli değil")
        tur_ = A_DUNYA[dn][0]
        deg = tur_ in (1, 3)
        yeni_kural = "X" if tur_ == 3 else "U"
        hedef, r = yeni_kural if deg else "N", {}

        def ozetle(h, E, acik, alarm, **ek):
            al = [i for i in alarm if not deg or i >= an]
            return {"dogruluk": E, "eski": puan(h.N.oku, K.T, "O"), "odul": float(np.mean(h.odul)), "odul_sonra": float(np.mean(h.odul[an:])), "olum": h.olum, "acik": 100 * float(np.mean(acik)), "acik_gurultu": None if gb is None else 100 * float(np.mean(acik[gb:])),
                    "alarm": len(alarm), "erken_alarm": sum(i < an for i in alarm) if deg else len(alarm), "yakaladi": bool(deg and al), "gecikme": 16 * (al[0] - an + 1) if deg and al else None, **ek}
        for kol in A_KOL:
            if kol[:4] == "KAPI":
                h, ak = K.hat(kapi=True, yapi=None, uyku="DOGRUDAN", indirim=kol == "KAPI"), []
                E = {}
                for j in range(len(b["m"])):                         # özerk adayın 'açık' durumu: değişim olasılığı yarıyı geçti mi
                    if j in (an, an + 4, an + 8):
                        E[str(16 * (j - an))] = puan(h.N.oku, K.T, hedef)
                    h.yasa(b, j, j + 1)
                    ak.append(bool(h.N.kapi.etkin.pi[0] < .5))
                E["320"] = puan(h.N.oku, K.T, hedef)
                alarm = [j for j in range(len(ak)) if ak[j] and not (j and ak[j - 1])]
                kap = [j for j in range(1, len(ak)) if ak[j - 1] and not ak[j]]
                r[kol] = ozetle(h, E, ak, alarm, acilis=len(alarm), kapanis=len(kap), geri=0, suruyor=ak[-1], alarm_anlari=alarm, acilis_anlari=alarm, kapanis_anlari=kap, indirim=h.N.say["indirim"], tanik_red=h.N.say["tanik_red"], tanik_suruyor=h.N.tanik is not None)
                continue
            h, W = K.eski_hat(kol, an=an - 1), []
            if kol == "GUVEN":                                       # dış denetim: her kapanışta eski ve yeni ağın gerçek değeri. Öğrenciye dönmez.
                def tanik(n, eski, yeni, geri, h=h, deg=deg, yeni_kural=yeni_kural, b=b):
                    hd = yeni_kural if deg and n + 1 >= an else "N"
                    f = [puan(lambda *v, a=a: g.oku(a, *v), K.T, hd) for a in (eski, yeni)]
                    W.append({"devre": n, "geri": geri, "eski": f[0], "yeni": f[1], "yararli": bool((f[0] >= f[1]) == geri)})
                    if len(W) == 1 and n + 1 < len(b["m"]):          # ilk ayrışma: iki ağ da kendi eylemlerinin sonuçlarıyla, öğrenmeden, sonraki gerçek olayları yaşar
                        for ad, a in (("eski", eski), ("yeni", yeni)):
                            y = Hat(EskiKol(a.kopya(), "DONUK"), K.d, h.cv.stok.copy(), h.cv.dogum.copy())
                            y.yasa(b, n + 1, min(len(b["m"]), n + 11))
                            W[0][ad + "_odul"], W[0][ad + "_olum"] = float(np.mean(y.odul)), y.olum
                h.N.tanik = tanik
            E = egri(h, b, K.T, hedef, an)
            N = h.N
            al = list(map(int, N.D.alarm)) if N.D is not None else []
            r[kol] = ozetle(h, E, N.acik_, al, acilis=len(N.acilis), kapanis=len(N.kapanis), geri=sum(k for _, k in N.kapanis), suruyor=bool(N.D.acik() if N.D is not None else N.acik_[-1]), alarm_anlari=al, acilis_anlari=N.acilis, kapanis_anlari=N.kapanis)
            if kol == "GUVEN":
                r[kol]["kapanis_denetimi"] = W
            if kol == "DONUSSUZ":
                ciz = {i for i, v in enumerate(N.acik_) if v}
        if dn in ("once_60", "sabit_60", "temiz"):                   # sabit çizelge: aynı alarm anları ve aynı sayıda öğrenme fırsatı. Çizelge DONUSSUZ kolundan alınır; bu kollar bağımsız aday değildir.
            for kol in ("CIZELGE_GERIAL", "CIZELGE_GERIALMASIZ"):
                h = K.eski_hat(kol, cizelge=ciz)
                E = egri(h, b, K.T, hedef, an)
                kontrol(sum(h.N.acik_) == len(ciz), "Öğrenme fırsatı eşit değil")
                r[kol] = ozetle(h, E, h.N.acik_, h.N.acilis, geri=sum(k for _, k in h.N.kapanis))
            h = K.hat(kapi=True, yapi=None, uyku="DOGRUDAN")
            E = egri(h, b, K.T, hedef, an, izin=ciz)
            r["CIZELGE_KAPI"] = ozetle(h, E, [j in ciz for j in range(len(b["m"]))], [], geri=0)
        R[dn] = r
    return R


# ───────── B: ihtiyaç ─────────
B_T = ((26, 42, 16), (20, 50, 16))                                  # yeni görev, uzun eski görev, nadir dönüş (devre)


def deney_b(K, z, w0):
    s, n, R = tohum("B", K.a, z), B_T[z], {}
    S = [K.bolum(s, 60 + i, "NON"[i], 16 * n[i]) for i in range(3)]
    kapali = dict(kapi=False, uyku="DOGRUDAN")

    def kos(ad, dunya=None, es_tur=None, **ay):
        h, e, T = K.hat(**{**kapali, **ay}), {}, K.T
        P = dunya or S
        F = np.random.default_rng([s, 3])
        tur_takvimi, etkin, yedek = {}, [], []
        def kaydet():
            N = h.N
            if N.olay and N.olay[-1][:2] == ["dogdu", N.n]:
                adet = N.olay[-1][2]
                tur_takvimi[str(N.n)] = N.k.G[-adet:].tolist()
        def bas(r):
            kaydet()
            N = h.N
            etkin.append(len(N.k.kid))
            yedek.append(len(N.deneme["a"].kid) if N.deneme else 0)
            if es_tur is not None:
                # Denetleyici sadece bu devrede önerilmiş türleri verir.
                N.ayar["tipler"] = es_tur.get(str(N.n + 1), "HEPSI")
        def donus(r):
            bas(r)
            if r in (1, 4, 8):
                e["donus"][str(16 * r)] = puan(h.N.oku, T, "N")
        # doğum anı: yeni hücre eğitilmeden önce hiçbir karar değişmemeli
        a, X = h.N.k.kopya(), K.T["N"][2][F.permutation(len(K.T["N"][2]))[:32]]
        once = a.oku(*[v[:256] for v in K.T["N"][:3]])
        a.dogur(X, np.full((32, 2), 48.))
        e["dogum_ani_fark"] = float(np.abs(a.oku(*[v[:256] for v in K.T["N"][:3]]) - once).max())
        h.yasa(P[0], olc=bas)
        e["yeni_sonu"] = [puan(h.N.kalici, T, "N"), puan(h.N.kalici, T, "O")]
        kid0 = set(h.N.k.kid.tolist())
        h.yasa(P[1], olc=bas)
        e["uzun"] = [puan(h.N.kalici, T, "N"), puan(h.N.kalici, T, "O")]
        e["donus"] = {}
        h.yasa(P[2], olc=donus)
        kaydet()
        kontrol(len(etkin) == len(h.odul) and min(etkin) >= 256 and max(etkin) <= h.N.ayar["tavan"], "Etkin hücre sayısı farklı")
        if es_tur is not None:
            kontrol(es_tur == tur_takvimi, "Aynı devrede aynı türler kullanılmadı")
        e.update(dogum_turleri=tur_takvimi, hucre_tur=16 * sum(etkin), yedek_hucre_tur=16 * sum(yedek),
                 etkin_min=min(etkin), etkin_max=max(etkin))
        e["donus"]["256"] = puan(h.N.oku, T, "N")
        N = h.N
        tur, say = np.unique(N.k.G, axis=0, return_counts=True)
        e.update(odul=float(np.mean(h.odul)), olum=h.olum, cpu=h.cpu, say=dict(N.say), hucre=len(N.k.kid), eski_gorevde_giden=len(kid0 - set(N.k.kid.tolist())), tur=[[float(a), float(b), int(c)] for (a, b), c in zip(tur, say)],
                 hesap=N.k.hesap, bellek={"ag": int(N.k.P.size + N.k.w.size + N.k.C.size), "yedek": int(N.deneme["a"].P.size + N.deneme["X"].size) if N.deneme else 0, "gecmis": int(sum(v.size for v in N.H))})
        if ay.get("plan_yapi") is not None:
            kontrol({t: len(v) for t, v in tur_takvimi.items()} == ay["plan_yapi"], "Doğum takvimi farklı")
        R[ad] = e
        return N
    kos("DEGISIMSIZ", yapi=None)
    N = kos("KANIT", yapi="KANIT")
    plan = {str(n_): k for ad, n_, k in N.olay if ad == "dogdu"}
    kos("RAST_ESIT", yapi="RASTGELE", plan_yapi=plan)
    kontrol(abs(R["RAST_ESIT"]["say"]["dogan"] - R["KANIT"]["say"]["dogan"]) == 0, "Doğum bütçesi eşit değil")
    kos("KUCUK", yapi="KUCUK", tipler="ESKI")
    kos("TUR_ESIT", yapi="TUR_ESIT", plan_yapi=plan, es_tur=R["KANIT"]["dogum_turleri"])
    kos("KANIT_ESKI_TUR", yapi="KANIT", tipler="ESKI")
    kos("DOGRULAMASIZ", yapi="KANIT", dogrula=False)
    kos("KANIT_TEKRARSIZ", yapi="KANIT", tekrar=False)               # 2x2: seçilmiş/rastgele merkez x geçmiş sonuçlarını kullanma
    kos("RAST_TEKRARSIZ", yapi="RASTGELE", plan_yapi=plan, tekrar=False)
    N = kos("KANIT_288", yapi="KANIT", tavan=288)
    kos("RAST_288", yapi="RASTGELE", tavan=288, plan_yapi={str(n_): k for ad, n_, k in N.olay if ad == "dogdu"})
    kos("KUCUK_288", yapi="KUCUK", tipler="ESKI", tavan=288)
    G = [K.bolum(s, 60 + i, "NON"[i], 16 * n[i], gurultu=(.55, .45)) for i in range(3)]      # gürültüde gereksiz değişim
    kos("DEGISIMSIZ_55", dunya=G, yapi=None)
    kos("KANIT_55", dunya=G, yapi="KANIT")
    R["olaylar"] = [onek(b) for b in S]
    return R


# ───────── C: kalıcılık ─────────
C_T = ((20, 5, 11, 36, 10), (27, 4, 13, 44, 10))                    # yeni görev, bozulma, bozulmanın sonrası, uzun eski görev, nadir dönüş
C_AKIS = ("DUZ", "DON", "KAL", "TEHLIKE", "DON_60")
C_KOL = {"DOGRUDAN": YALIN, "SECILMIS": dict(kapi=False, yapi=None, uyku="SECILMIS"), "ODUL": dict(kapi=False, yapi=None, uyku="ODUL"), "RASTGELE": dict(kapi=False, yapi=None, uyku="RASTGELE"), "ODUL_ESIT": dict(kapi=False, yapi=None, uyku="ODUL_ESIT"),
         "GERIYE": dict(kapi=True, yapi=None, uyku="GERIYE"), "KAPI_DOGRUDAN": dict(kapi=True, yapi=None, uyku="DOGRUDAN")}


def bolum_c(K, s, ak, z):
    """DON ve KAL aynı olaylarla ve aynı terslenmeyle başlar. DON'da eski kural döner, KAL'da değişim kalıcıdır. TEHLIKE: başarısızlıklar, ileride de geçerli olacak yerel kural değişiminin habercisidir."""
    n, b_, ard, o, don = C_T[z]
    kw, son, hedef = {}, {}, "N"
    if ak[:3] == "DON":
        kw = {"ters": range(n, n + b_)}
    elif ak == "KAL":
        kw, son, hedef = {"ters": range(n, n + b_ + ard)}, {"ters": range(don)}, "T"
    elif ak == "TEHLIKE":
        kw, son, hedef = {"kural": "UYUM", "an": n}, {"kural": "UYUM"}, "U"
    S = [K.bolum(s, 60, "N", 16 * (n + b_ + ard), **kw), K.bolum(s, 61, "O", 16 * o), K.bolum(s, 62, "N", 16 * don, **son)]
    if ak == "DON_60":
        gurultu(S[0], 0, .6)
    return S, hedef, n + b_


def yeni_surec(durum, olay, ek=()):
    """Durum dosyasını ayrı bir Python sürecinde açar, sonraki olayları yaşatır. Dönen: iz ve okumalar."""
    with tempfile.TemporaryDirectory(prefix="qhm13_") as k:
        k = Path(k)
        (k / "durum.npz").write_bytes(durum)
        np.savez(k / "olay.npz", **olay)
        r = subprocess.run([sys.executable, str(Path(__file__).with_name("devam.py")), str(k / "durum.npz"), str(k / "olay.npz"), str(k / "cikti.npz")], capture_output=True)
        kontrol(r.returncode == 0, "Devam süreci durdu: " + r.stderr.decode()[-300:])
        with np.load(k / "cikti.npz", allow_pickle=False) as z:
            return {a: z[a] for a in z.files}


def kimlik(K, ad, tur):
    return {"ad": ad, "kopya": K.a, "koken": K.t, "dunya": K.d, "ag": kayit.ozet(K.ok.w), "tur": tur, "baslangic": "TEST012_RECONSTRUCTED", "ogrenci_sema": OG.SEMA}


def olay_paketi(K, b, bas, son, panel=None):
    kim = {"kopya": K.a, "koken": K.t, "dunya": K.d, "ag": kayit.ozet(K.ok.w)}
    o = {"beklenen": np.frombuffer(json.dumps({"kimlik": kim}).encode(), np.uint8), **{"ag/" + k: v for k, v in K.ok.w.items()}, **{"olay/" + k: b[k][bas:son] for k in ("D", "U", "v", "u", "kesif")}}
    if panel is not None:
        o.update({"panel/" + k: v for k, v in zip("mzx", panel[:3])})
    return o


def tam_esle(c, h, K, b, bas, son, panel):
    """Ayrı sürecin tüm ham olay okumalarını, son durumunu ve iki panelini denetle."""
    fark = lambda x, y: float(np.max(np.abs(x - y)))
    oku = max(fark(c["okuma/" + k], b[k][bas:son]) for k in "mzx")
    son_ = fark(c["canli"], h.N.oku(*panel[:3]))
    izsiz = fark(c["kalici"], h.N.kalici(*panel[:3]))
    kontrol(oku == 0 and son_ <= 1e-9 and izsiz <= 1e-9,
            f"{K.a} ayrı süreçte okuma veya panel farklı: {oku}, {son_}, {izsiz}")
    tam = kayit.ozet(h.durum(K.ok, {}))
    kontrol(tam == c["tam_ozet"].item(), K.a + " ayrı süreçte tam öğrenme durumu farklı")
    return {"okuyucu_fark": oku, "son_panel_fark": son_, "izsiz_panel_fark": izsiz,
            "tam_durum_esit": True, "tam_durum_ozeti": tam}


def deney_c(K, z, w0):
    s, R, izler = tohum("C", K.a, z), {}, {}
    for ak in C_AKIS:
        S, hedef, ayr = bolum_c(K, s, ak, z)
        r, plan = {}, None
        for kol, ay in C_KOL.items():
            ay = {**ay, **({"plan_uyku": plan} if kol in ("RASTGELE", "ODUL_ESIT") else {})}
            h, e, w = K.hat(**ay), {}, [0]
            asil = h.N.uyu
            yz = []

            def uyu(N=h.N, asil=asil, yz=yz):
                o = N.say["yazilan"]
                asil()
                yz.append(N.say["yazilan"] - o)
            h.N.uyu = uyu
            h.yasa(S[0], son=ayr, iz=True)
            izler[ak, kol] = [a["eylem"] for a, _ in h.iz]
            h.iz = []
            h.yasa(S[0], ayr)
            e["yeni_sonu"] = [puan(h.N.kalici, K.T, hedef), puan(h.N.oku, K.T, hedef)]
            if kol == "GERIYE":                                      # uzun eski görevden önce: aynı uyku öncesi kopyadan aktarım açık / kapalı, çevre de kopya
                x, y = yasam.kopya(h), yasam.kopya(h)
                y.N.ayar = {**y.N.ayar, "uyku": "KAPALI"}
                for v in (x, y):
                    v.yasa(S[1], 0, 16)
                e["aktarim"] = {"acik": [puan(x.N.kalici, K.T, hedef), puan(x.N.oku, K.T, hedef), float(np.mean(x.odul[-16:]))], "kapali": [puan(y.N.kalici, K.T, hedef), puan(y.N.oku, K.T, hedef), float(np.mean(y.odul[-16:]))]}
            h.yasa(S[1])
            e["izsiz"], e["canli"] = [puan(h.N.kalici, K.T, hedef), puan(h.N.kalici, K.T, "O")], puan(h.N.oku, K.T, hedef)
            e["eski_kural"] = puan(h.N.kalici, K.T, "N")
            e["bekleyen_tur"], e["yazim"] = 16 * h.N.say["bekletilen"], dict(h.N.say)
            if kol == "GERIYE" and ak in ("DON", "KAL"):             # izsiz okuma bağımsız süreçte
                c = yeni_surec(kayit.paketle(h.durum(K.ok, {"akis": ak}), kimlik(K, "C_" + ak, 16 * h.no)), olay_paketi(K, S[2], 0, 1, K.T["N"]))
                h2 = yasam.kopya(h)
                h2.yasa(S[2], 0, 1)
                tam = tam_esle(c, h2, K, S[2], 0, 1, K.T["N"])
                e["ayri_surec_fark"] = tam["izsiz_panel_fark"]
                e["ayri_surec_tam_esit"] = tam["tam_durum_esit"]
            h.yasa(S[2], olc=lambda q_: e.update(donus16=puan(h.N.oku, K.T, hedef)) if q_ == 1 else None)
            e.update(donus160=puan(h.N.oku, K.T, hedef), odul=float(np.mean(h.odul)), olum=h.olum, cpu=h.cpu)
            e["uyku_yazim_sayilari"] = list(yz)
            if kol == "SECILMIS":
                plan = list(yz)
            elif kol in ("ODUL_ESIT", "RASTGELE"):
                kontrol(yz == plan, f"{ak} {kol} uyku başına yazım bütçesi eşleşmedi")
            r[kol] = e
        R[ak] = r
    for kol in C_KOL:
        kontrol(izler["DON", kol] == izler["KAL", kol], "DON ve KAL, gözlenebilir bilgi ayrışmadan farklı karar verdi: " + kol)
    R["erken_ayrisma"] = 0
    return R


# ───────── birleşik yaşam ─────────
def yasam_akisi(K, z):
    """Tek öğrencinin gördüğü kesintisiz dizi. Evre geçişi bildirilmez. Sıra ve süreler zamanlamaya göre değişir. Dönen: parçalar, her parçada (ad, bölüm, hedef)."""
    s = tohum("Y", K.a, z)
    B = lambda i, o, n, **k: K.bolum(s, 60 + i, o, 16 * n, **k)
    if z == 0:
        a = B(0, "N", 10)
        b = B(1, "N", 30, kural="UYUM", an=8)                       # gürültü önce, 8 devre sonra gerçek değişim, 12 devre sonra gürültü biter
        gurultu(b, 0, .6, 20)
        return [[("tanidik", a, "N"), ("gurultu_degisim", b, "U")], [("uzun_eski", B(2, "O", 40), "U")],
                [("nadir_donus", B(3, "N", 16, kural="UYUM"), "U"), ("kisa_ters", B(4, "N", 16, kural="UYUM", ters=range(3, 6)), "U"), ("eski_kapanis", B(5, "O", 8), "U")]]
    a, b = B(0, "O", 6), B(1, "N", 14)
    gurultu(b, 6, .6, 12)                                            # yalnız gürültü, kural sabit
    c = B(2, "N", 24, kural="UYUM", an=4)
    gurultu(c, 14, .6)
    return [[("tanidik", a, "N"), ("yalniz_gurultu", b, "N"), ("gurultu_degisim", c, "U")], [("uzun_eski", B(3, "O", 48), "U")],
            [("nadir_donus", B(4, "N", 16, kural="UYUM"), "U"), ("kisa_ters", B(5, "N", 14, kural="UYUM", ters=range(2, 6)), "U"), ("eski_kapanis", B(6, "O", 8), "U")]]


KOL_Y = {"BIRLESIK": {}, "YALIN": YALIN, "A_KAPALI": dict(kapi=False), "B_KAPALI": dict(yapi=None), "C_KAPALI": dict(uyku="DOGRUDAN")}


def parca_yasa(K, h, P, iz=False):
    E = {}
    for ad, b, hedef in P:
        o0, l0, n0, e = len(h.odul), h.olum, h.no, {"hedef": hedef}
        h.yasa(b, olc=lambda r: e.update(ilk16=puan(h.N.oku, K.T, hedef)) if r == 1 else None, iz=iz)
        e.update(canli=[puan(h.N.oku, K.T, "N"), puan(h.N.oku, K.T, "U"), puan(h.N.oku, K.T, "O")], izsiz=[puan(h.N.kalici, K.T, "N"), puan(h.N.kalici, K.T, "U"), puan(h.N.kalici, K.T, "O")],
                 odul=float(np.mean(h.odul[o0:])), olum=h.olum - l0, tur=16 * (h.no - n0))
        E[ad] = e
    return E


def tablo(K, h):
    N = h.N
    n = len(N.k.w)
    return {"eski": puan(N.oku, K.T, "O"), "yeni": puan(N.oku, K.T, "N"), "uyum": puan(N.oku, K.T, "U"), "tur": 16 * h.no, "olum": h.olum, "odul": float(np.mean(h.odul)) if h.odul else None, "cpu": h.cpu, "say": dict(N.say), "hucre": len(N.k.kid), "kapi": len(N.kapi.L), "kalici_kapi": len(N.kk),
            "bellek_sayi": int(2 * (n * n + n) + sum(v.size for v in N.H) + (N.deneme["a"].P.size + N.deneme["X"].size if N.deneme else 0) + (N.tanik["a"].P.size if N.tanik else 0) + sum(np.size(v) for b in N.Q for v in b.values()))}


def deney_y(K, parca, onceki):
    """Yaşayan öğrenci (BIRLESIK, zamanlama 0). Parça p, parça p-1'in diskteki tam durumundan sürer."""
    P = yasam_akisi(K, 0)[parca - 1]
    zincir = None
    if parca == 1:
        h = K.hat(**KOL_Y["BIRLESIK"])
    else:
        d, kim = kayit.ac(onceki, {"kopya": K.a, "koken": K.t, "dunya": K.d, "ag": kayit.ozet(K.ok.w), "ad": f"Y_{parca - 1}"})
        zincir = kayit.ozet(d)
        h, im = Hat.durumdan(d, K.d)
        kontrol(im["parca"] == parca - 1 and im["tohum"] == tohum("Y", K.a, 0), "Yaşam imleci uyuşmuyor")
    r = {"bas": tablo(K, h), "evreler": parca_yasa(K, h, P), "son": tablo(K, h), "olaylar": [onek(b) for _, b, _ in P], "olay_kaydi": h.N.olay, "onceki_ozeti": zincir}
    d = h.durum(K.ok, {"parca": parca, "tohum": tohum("Y", K.a, 0), "devre": h.no})
    r["durum_ozeti"] = kayit.ozet(d)
    return r, kayit.paketle(d, kimlik(K, f"Y_{parca}", 16 * h.no))


def deney_k(K, z, w0):
    """Aynı yaşam dizisi: yalın referans ve birer mekanizması kapatılmış kopyalar. Zamanlama 0'da BIRLESIK ayrıca Y parçalarında yaşar; ikisi aynı çıkmalıdır."""
    R, P = {}, [e for p in yasam_akisi(K, z) for e in p]
    for kol, ay in KOL_Y.items():
        h = K.hat(**ay)
        r = {"bas": tablo(K, h)}
        r.update(evreler=parca_yasa(K, h, P), son=tablo(K, h), durum_ozeti=kayit.ozet(h.durum(K.ok, {"parca": 3, "tohum": tohum("Y", K.a, 0), "devre": h.no})))
        R[kol] = r
    R["olaylar"] = [onek(b) for _, b, _ in P]
    return R


# ───────── devam denetimi ─────────
KESME = ("normal", "yedek_ag", "bekleyen_sonuc", "hucre_degisimi", "uyku_oncesi", "uyku_sonrasi")


def deney_s(K):
    """Gerçek kesme: durum diske yazılır, ayrı Python süreci yalnız durum + donmuş ağ + sonraki olaylarla sürer. En az 256 tur ve bölüm sonuna dek devre devre karşılaştırılır."""
    s = tohum("P", K.a, 0)
    b = K.bolum(s, 60, "N", 16 * 72, kural="UYUM", an=20)
    gurultu(b, 14, .6, 30)
    for r in range(48, 56):                                          # kısa terslenme
        b["v"][r][..., -1] ^= 1
    yer = {"normal": (19, 0), "yedek_ag": (28, 0), "bekleyen_sonuc": (34, 1), "hucre_degisimi": (24, 0), "uyku_oncesi": (47, 0), "uyku_sonrasi": (48, 0)}
    i = KOPYALAR.index(K.a)
    sec = [KESME[(i + j) % 6] for j in (0, 2, 4)] if i % 2 == 0 else [KESME[(i + j) % 6] for j in (0, 1, 3)]
    ana = K.hat()
    DK, R = {}, {}
    for r in range(len(b["m"])):
        if ana.N.tanik and "tanik_ag" not in DK and r <= 56:         # tanık ağ yaşarken de kesilir; anı önceden bilinmez
            yer["tanik_ag"] = (r, 0)
            sec.append("tanik_ag")
        for ad in sec:
            n, bek = yer[ad]
            if n == r and not bek:
                DK[ad] = (r, kayit.paketle(ana.durum(K.ok, {"akis": "S", "tohum": s, "devre": r}), kimlik(K, "S_" + ad, 16 * r)), ana.N.deneme is not None, dict(ana.N.say))
        ana.karar(b, r)
        a = ana.eylem
        for ad in sec:
            n, bek = yer[ad]
            if n == r and bek:
                DK[ad] = (r, kayit.paketle(ana.durum(K.ok, {"akis": "S", "tohum": s, "devre": r}), kimlik(K, "S_" + ad, 16 * r)), ana.N.deneme is not None, dict(ana.N.say))
        e, y = ana.sonuc(b, r)
        ana.iz.append(ana.ornek(a, y))
    P = K.T["U"]
    for ad, (r, B, den, say) in DK.items():
        c = yeni_surec(B, olay_paketi(K, b, r, None, P))
        ay, ref = json.loads(c["ayrik"].tobytes()), ana.iz[r:]
        kontrol(len(ay) == len(ref) and 16 * len(ay) >= 256, "Devam uzunluğu yetersiz")
        ilk = next(((j, k) for j, (x, (y, _)) in enumerate(zip(ay, ref)) for k in y if json.loads(json.dumps(y[k])) != x[k]), None)
        fark, yeri = 0., None
        for k in ref[0][1]:
            boy, D = c["surekli/" + k], c["deger/" + k]
            kontrol(boy.tolist() == [len(v[k]) for _, v in ref], "Sürekli alan boyu farklı " + k)
            u = np.abs(D - np.concatenate([v[k] for _, v in ref]))
            if len(u) and u.max() > fark:
                fark, yeri = float(u.max()), [k, int(np.searchsorted(np.cumsum(boy), int(u.argmax()), side="right"))]
        kontrol(ilk is None and fark <= 1e-9, f"{K.a} {ad} devam izinde fark: {ilk}, {yeri}, {fark}")
        R[ad] = {"kesilen_devre": r, "karsilastirilan_tur": 16 * len(ay), "yedek_ag_var": den, "tanik_var": ad == "tanik_ag", "bekleyen_sonuc": bool(yer[ad][1]), "ayrik_fark": 0 if ilk is None else 1, "ilk_fark": ilk, "surekli_fark": fark, "surekli_yer": yeri,
                 **tam_esle(c, ana, K, b, r, None, P), "dosya_bayt": len(B), "kesme_oncesi": say}
    R["son"] = tablo(K, ana)
    return R


# ───────── yalnız O ile ölçeklenmiş ayrı kontrol ─────────
def deney_o(K):
    """Ölçekleyici N ortamını hiç görmeden kurulur ve öğrenci baştan bu okurla yaşar. A ve B'nin ana karşılaştırması tek zamanlamada yinelenir."""
    s, R = tohum("O", K.a, 0), {"baslangic": [puan(K.hat().N.oku, K.T, h) for h in "NO"]}
    b, an, _ = bolum_a(K, s, "once_60", 0)
    for kol in ("GUVEN", "DONUSSUZ", "ODUL"):
        h = K.eski_hat(kol)
        h.yasa(b)
        R["A_" + kol] = puan(h.N.oku, K.T, "U")
    h = K.hat(kapi=True, yapi=None, uyku="DOGRUDAN")
    h.yasa(b)
    R["A_KAPI"] = puan(h.N.oku, K.T, "U")
    S, plan = [K.bolum(s, 64 + i, "NON"[i], 16 * B_T[0][i]) for i in range(3)], None
    for ad, ay in (("DEGISIMSIZ", dict(yapi=None)), ("KANIT", dict(yapi="KANIT")), ("RAST_ESIT", dict(yapi="RASTGELE")), ("KUCUK", dict(yapi="KUCUK", tipler="ESKI"))):
        h = K.hat(kapi=False, uyku="DOGRUDAN", **ay, **({"plan_yapi": plan} if ad == "RAST_ESIT" else {}))
        h.yasa(S[0]), h.yasa(S[1]), h.yasa(S[2], 0, 1)
        R["B_" + ad] = puan(h.N.oku, K.T, "N")
        if ad == "KANIT":
            plan = {str(n_): k for x, n_, k in h.N.olay if x == "dogdu"}
    return R


# ───────── süre ─────────
def sure_olc(veriler):
    """Tek işçi, aynı olaylar, üç yineleme, en küçük CPU. Bakım, yedek ağ, aday taraması, uyku ve kapı dahil; çevre ve dış ölçü hariç."""
    K = kok(KOPYALAR[0], veriler)
    s, c = TOHUM + 90000, {}
    S = [K.bolum(s, 60, "N", 16 * 32, kural="UYUM", an=16), K.bolum(s, 61, "O", 16 * 40), K.bolum(s, 62, "N", 16 * 8, kural="UYUM")]
    KL = {"YALIN": YALIN, "KAPI": dict(yapi=None, uyku="DOGRUDAN"), "KAPI_TANIKSIZ": dict(yapi=None, uyku="DOGRUDAN", indirim=False), "YAPI": dict(kapi=False, uyku="DOGRUDAN"), "YAPI_DOGRULAMASIZ": dict(kapi=False, uyku="DOGRUDAN", dogrula=False), "RAST_ESIT": dict(kapi=False, uyku="DOGRUDAN", yapi="RASTGELE"), "KUCUK": dict(kapi=False, uyku="DOGRUDAN", yapi="KUCUK", tipler="ESKI"), "UYKU": dict(yapi=None), "BIRLESIK": {}}
    for _ in range(3):
        for ad, ay in KL.items():
            h = K.hat(**ay)
            for b in S:
                h.yasa(b)
            c.setdefault(ad, []).append(h.cpu)
        for kol in ("GUVEN", "ODUL"):
            h = K.eski_hat(kol)
            for b in S:
                h.yasa(b)
            c.setdefault(kol, []).append(h.cpu)
    return {"cpu": {k: min(v) for k, v in c.items()}, "cpu_tekrarlar": c, "tur": 16 * sum(len(b["m"]) for b in S)}


# ───────── TEST012 kaynağı ─────────
from arsiv import kaynak


def hazirla(proje):
    """Kaynak ağ zinciri, TEST011 ve TEST012 resmî koşusu. Özet uyuşmazsa durur, başka koşu aramaz."""
    import io, zipfile
    k, T12 = kaynak("TEST012", "TAMAM.json", "kimlik.json", "TEST012.json", "rapor.md")
    zdir, zsha = kaynak("PAKET012", "QHM_TEST012_REV1.zip")
    v = d12.hazirla(proje)
    x = {a: (k / a).read_bytes() for a in T12}
    for a, b in x.items():
        kontrol(q.sha(b) == T12[a], "TEST012 kaydı beklenenden farklı: " + a)
    t, kim, sayi = [json.loads(x[a]) for a in ("TAMAM.json", "kimlik.json", "TEST012.json")]
    kontrol(t["deney"] == T12["kimlik.json"] and all(t["ozetler"][a] == T12[a] for a in ("TEST012.json", "rapor.md")) and kim["kaynaklar"] == {a: q.sha(b) for a, b in v.items()}, "TEST012 başka kaynakla koşulmuş")
    for a, r in sayi["birimler"].items():                            # 76 aşama kaydı sayı dosyasından bayt bayt yeniden kurulup damgayla eşlenir
        ic = {"deney": t["deney"], "ad": a, "ag": t["ozel"][a], "olcum": r, "sure": sayi["sureler"]["asamalar"][a]}
        kontrol(q.sha(d12._kodla({"icerik": ic, "sha256": q.sha(d12._kodla(ic))})) == t["birimler"][a], a + " kaydı damgayla uyuşmuyor")
    kontrol(len(sayi["birimler"]) == t["asama"] == 76, "TEST012 aşama sayısı")
    b = (zdir / "QHM_TEST012_REV1.zip").read_bytes()
    kontrol(q.sha(b) == zsha["QHM_TEST012_REV1.zip"], "TEST012 kaynak ZIP'i beklenenden farklı")
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        oz = json.loads(z.read("OZETLER.json"))
        kontrol(all(q.sha(z.read(a)) == h for a, h in oz.items()), "TEST012 ZIP içeriği özetleriyle uyuşmuyor")
        kod = {a[4:]: h for a, h in oz.items() if a.startswith("src/")}
    kontrol(kod == kim["kod"] and len(kod) == 16, "TEST012 koşan kodu ZIP ile aynı değil")
    # Eski paket kendi tam kod özetleriyle yukarıda denetlendi.
    # Açık sürümde arşiv adresleri yerel yapılandırmadan gelir.
    # Deney işlevlerini karşılaştırırken yalnız arşiv yükleyicisini dışarıda bırak.
    import ast
    import deney10 as ortak
    src = Path(__file__).resolve().parent
    def islevler(b):
        return {n.name: ast.dump(n) for n in ast.parse(b).body
                if isinstance(n, (ast.ClassDef, ast.FunctionDef)) and n.name != "hazirla"}
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        for a in ("deney10.py", "deney11.py", "deney.py"):
            yol = ortak.DIZIN / "deney.py" if a == "deney10.py" else src / ("deney12.py" if a == "deney.py" else a)
            kontrol(islevler(z.read("src/" + a)) == islevler(yol.read_bytes()), "Deney işlevleri değişmiş " + a)
    for a in ("QHM_TEST005_CPU.py", "QHM_TEST006_CPU.py", "QHM_TEST007_CPU.py", "QHM_TEST008_CPU.py", "QHM_TEST009_CPU.py", "qhm_ortak.py", "gelisim.py", "oruntu.py", "veri.py", "temiz_oku.py"):
        yer = ortak.DIZIN if a.startswith(("QHM_", "qhm_")) else src
        kontrol(q.sha((yer / a).read_bytes()) == kod[a], "Özgün modül değişmiş " + a)
    v["t12_sayi"] = x["TEST012.json"]
    return v


def bekleme_farki(B, dallar=("degisim_60_once", "degisim_60_es", "degisim_60_sonra")):
    """TEST012 hesap düzeltmesi: yalnız gürültülü dallar. Kaçan 320 tur sayılır."""
    top = lambda f: float(np.mean([np.mean([np.mean([f(B[f"C_{t}_{d}_{k}"]) for k in range(3)]) for d in "AB"]) for t in KOKENLER]))
    a, b = [top(lambda r, k=k: np.mean([r[x][k]["bekleme"] for x in dallar])) for k in ("GUVEN", "ODUL")]
    return a, b, a - b


def dayanak(v):
    """Talimattaki dayanaklar, yalnız ham TEST012 kaydından. Öğrenci bunları görmez."""
    B = json.loads(v["t12_sayi"])["birimler"]
    top = lambda m, f: float(np.mean([np.mean([np.mean([f(B[f"{m}_{t}_{d}_{k}"]) for k in range(3)]) for d in "AB"]) for t in KOKENLER]))
    o2 = lambda k: top("A", lambda b: np.mean([b[p][k]["son2"][0] for p in ("ILK", "UYUM")]))
    G3 = ("degisim_60_once", "degisim_60_es", "degisim_60_sonra")
    C = [B[f"C_{a}_{k}"] for a in KOPYALAR for k in range(3)]
    z = B["Z_sure"]["cpu"]
    bek = bekleme_farki(B)
    geri = lambda ds: top("C", lambda b: np.mean([b[x]["GUVEN"]["son"][0] - b[x]["GUVEN_DONUSSUZ"]["son"][0] for x in ds]))
    boz = lambda k: top("D", lambda b: b["BOZ"][k]["son2"][0])
    s = {"BUYUMEZ O2": [o2("BUYUMEZ"), 77.6241, 5e-5], "HUCRESIZ_TEKRAR O2": [o2("HUCRESIZ_TEKRAR"), 77.6241, 5e-5], "HEMEN_TEKRARSIZ O2": [o2("HEMEN_TEKRARSIZ"), 79.9371, 5e-5], "HEMEN O2": [o2("HEMEN"), 83.0377, 5e-5], "HEMEN_256 O2": [o2("HEMEN_256"), 82.5399, 5e-5],
         "KULLANIM O2": [o2("KULLANIM"), 80.5262, 5e-5], "RAST_ESIT O2": [o2("RAST_ESIT"), 80.5452, 5e-5], "HEMEN_256 / HEMEN CPU": [z["A_HEMEN_256"] / z["A_HEMEN"], .560, 6e-4], "nadir dönüş KANIT - KUCUK": [top("B", lambda b: b["KANIT"]["donus16"] - b["KUCUK"]["donus16"]), .23, .0051],
         "bekleme GUVEN (gürültülü)": [bek[0], 98.37, .0051], "bekleme ODUL (gürültülü)": [bek[1], 145.78, .0051], "bekleme farkı, düzeltilmiş": [bek[2], -47.41, .0051], "bekleme farkı, eski hesap": [bekleme_farki(B, G3 + ("degisim_80",))[2], -57.11, .0051],
         "GUVEN yakalama /54": [sum(b[x]["GUVEN"]["yakaladi"] for b in C for x in G3), 52, 0], "ODUL yakalama /54": [sum(b[x]["ODUL"]["yakaladi"] for b in C for x in G3), 54, 0],
         "önce: GUVEN yakalama /18": [sum(b["degisim_60_once"]["GUVEN"]["yakaladi"] for b in C), 16, 0], "önce: ODUL yakalama /18": [sum(b["degisim_60_once"]["ODUL"]["yakaladi"] for b in C), 18, 0], "önce: GUVEN bekleme": [top("C", lambda b: b["degisim_60_once"]["GUVEN"]["bekleme"]), 159.11, .0051], "önce: ODUL bekleme": [top("C", lambda b: b["degisim_60_once"]["ODUL"]["bekleme"]), 130.67, .0051],
         "önce: değişimden önce alarm veren GUVEN koşusu": [sum(b["degisim_60_once"]["GUVEN"]["erken_alarm"] > 0 for b in C), 7, 0], "sonra: gürültüsüz aralıkta yakalama": [sum(b["degisim_60_sonra"]["GUVEN"]["yakaladi"] and b["degisim_60_sonra"]["GUVEN"]["gecikme"] <= 16 * d12.C_KAYMA for b in C), 14, 0],
         "gürültülü değişim GUVEN son": [top("C", lambda b: np.mean([b[x]["GUVEN"]["son"][0] for x in G3])), 52.22, .0051], "gürültülü değişim DONUSSUZ son": [top("C", lambda b: np.mean([b[x]["GUVEN_DONUSSUZ"]["son"][0] for x in G3])), 54.74, .0051], "geri alma, sabit kural": [geri(["sabit_60"]), 1.53, .0051], "geri alma, değişen kural": [geri(G3), -2.52, .0051],
         "bozulma SECILMIS": [boz("SECILMIS"), 74.54, .0051], "bozulma RASTGELE": [boz("RASTGELE"), 71.48, .0051], "bozulma ODUL": [boz("ODUL"), 74.31, .0051], "bozulma ODUL_ESIT": [boz("ODUL_ESIT"), 75.0, .0051]}
    for a, (x, y, h) in s.items():
        kontrol(abs(x - y) <= h, f"TEST012 değeri talimatla uyuşmuyor: {a} {x} {y}")
    return {"degerler": s}


def yeniden_kur(K, v):
    """Yeniden kurulan başlangıç, ham TEST012 kaydıyla alan alan karşılaştırılır. Süreler hariç. Kaydedilmemiş iç durumun (P dahil) eşliği ispatlanmış sayılmaz."""
    eski = json.loads(v["t12_sayi"])["birimler"][f"A_{K.a}_1"]["ILK"]["HEMEN_256"]
    f = [x for x in d12.duz_fark(eski, K.olcum) if not x[0].endswith("/cpu")]
    b = max(f, key=lambda x: x[1])
    tam = [x for x in f if x[1] == float("inf")]
    kontrol(not tam and b[1] <= 1e-9, f"Başlangıç öğrencisi yeniden üretilemedi {b}")
    h = K.hat()
    X = [v_[:512] for v_ in K.T["N"][:3]]
    fark = float(np.abs(h.N.k.oku(*X) - K.eski.a.oku(*X)).max())      # yeni ağ biçimine geçişin ilk karardaki farkı
    y = K.hat(**YALIN)                                               # kayıpsız temel devam: özgün TEST012 motoru ile yeni motor, aynı olaylar
    b_, e = K.bolum(tohum("P", K.a, 1), 70, "N", 16 * 24), Hat(EskiKol(K.eski.a.kopya(), "SUREKLI"), K.d, K.cv.stok.copy(), K.cv.dogum.copy())
    y.yasa(b_), e.yasa(b_)
    kontrol(y.odul == e.odul and (y.cv.stok == e.cv.stok).all(), "Yeni motor temel öğrenciyi farklı yaşattı")
    kontrol(fark <= 1e-9 and float(np.abs(y.N.k.w - e.N.a.w).max()) <= 1e-9 and float(np.abs(y.N.k.P - e.N.a.P).max()) <= 1e-9, "Temel aktarım toleransı aşıldı")
    return {"isaret": "TEST012_RECONSTRUCTED", "karsilastirilan": len(f), "en_buyuk_fark": b[1], "en_buyuk_alan": b[0], "kaydi_olmayan": ["w", "P", "C", "gecmis", "rastgele uretec"], "ilk_karar_farki": fark, "temel_devam_farki": float(np.abs(y.N.k.w - e.N.a.w).max()), "baslangic_ozeti": K.ozet(), "tablo": tablo(K, h),
            "panel": {"yeni_panel": [puan(h.N.oku, K.T, k) for k in "NO"]}}


# ───────── iş dağıtımı ─────────
def kos(ad, veriler, onceki=None):
    bos = q.npz_bayt({"bos": np.zeros(1)})
    if ad == "D0_dayanak":
        return dayanak(veriler), bos
    if ad == "Z_sure":
        return sure_olc(veriler), bos
    p = ad.split("_")
    a = p[1] + "_" + p[2]
    K = kok(a, veriler, "O" if p[0] == "O" else "ON")
    once, oz = q.ag_ozeti(K.ok.w), K.ozet()
    cikti = bos
    if p[0] == "R":
        r = yeniden_kur(K, veriler)
        cikti = kayit.paketle(K.hat().durum(K.ok, {"parca": 0, "devre": 0}), kimlik(K, "BASLANGIC", 0))
    elif p[0] == "Y":
        r, cikti = deney_y(K, int(p[4]), onceki)
    elif p[0] == "S":
        r = deney_s(K)
    elif p[0] == "O":
        r = deney_o(K)
    else:
        r = {"A": deney_a, "B": deney_b, "C": deney_c, "K": deney_k}[p[0]](K, int(p[3]), None)
    kontrol(q.ag_ozeti(K.ok.w) == once and K.ozet() == oz, "Başlangıç öğrencisi veya donmuş ağ değişti")
    return {"baslangic_ozeti": oz, "olcum": json.loads(json.dumps(r))}, cikti


def son_denetim(S, ozel, veriler):
    """TAMAM damgasından önce: altı yaşayan öğrencinin son kaydı diskten geri okunur, ayrı süreçte yeni olaylarla 16 devre sürdürülür ve bellekteki kopyayla eşlenir. ozel(ad): kayıtlı dosyanın baytları."""
    R = {"devam": {a: {k: v for k, v in S[f"S_{a}"]["olcum"].items() if k != "son"} for a in KOPYALAR}, "son_kayit": {}}
    for a in KOPYALAR:
        ad, K = f"Y_{a}_0_3", kok(a, veriler)
        B = ozel(ad)
        d, kim = kayit.ac(B, {"kopya": a, "ad": "Y_3", "ag": kayit.ozet(K.ok.w)})
        kontrol(kayit.ozet(d) == S[ad]["olcum"]["durum_ozeti"] == S[f"K_{a}_0"]["olcum"]["BIRLESIK"]["durum_ozeti"], a + " son kaydı ölçülen öğrenci değil")
        b = K.bolum(tohum("P", a, 0, 9), 90, "N", 16 * 16)
        c = yeni_surec(B, olay_paketi(K, b, 0, None, K.T["N"]))
        h, _ = Hat.durumdan(d, K.d)
        h.yasa(b, iz=True)
        fark = float(max(np.abs(c["deger/" + k] - np.concatenate([v[k] for _, v in h.iz])).max() for k in h.iz[0][1]))
        ay = json.loads(c["ayrik"].tobytes()) == json.loads(json.dumps([x for x, _ in h.iz]))
        kontrol(ay and fark <= 1e-9, a + " son kaydı ayrı süreçte sürdürülemedi")
        R["son_kayit"][a] = {"dosya": f"ozel/{ad}.npz", "sha256": q.sha(B), "durum_ozeti": S[ad]["olcum"]["durum_ozeti"], "yasanan_tur": kim["tur"], "yeni_olay_turu": 256, "ayrik_fark": 0, "surekli_fark": fark,
                              **tam_esle(c, h, K, b, 0, None, K.T["N"])}
    return R


def rapor(S, sureler, korundu=None, denetim=None):
    import rapor as R
    from sozlesme import SOZLESME
    kontrol(set(S) == set(ISLER), "Eksik ölçümle rapor üretilmedi")
    return R.uret(S, sureler, SOZLESME, korundu, denetim)

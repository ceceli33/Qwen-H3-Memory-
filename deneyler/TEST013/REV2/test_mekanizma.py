"""Mekanizma sınamaları. Özel ağ, kayıt veya Drive gerektirmez: donmuş ağ yerine aynı biçimde rastgele ağ kullanılır; olaylar ve stok fiziği gerçek koddandır."""
import copy
import inspect
import io
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
# Ana süreç de devam sınamasındaki OpenBLAS yolunu NumPy açılmadan seçer.
os.environ["OPENBLAS_CORETYPE"] = "Haswell"
for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[k] = "1"
SRC = Path(__file__).parent / "src"
sys.path.insert(0, str(SRC))
import numpy as np
import deney as D
import gelisim as g
import kayit
import ogrenci as OG
import orgu as O
import rapor as RP
import veri as V
import yasam
import yukleyici
from sozlesme import SOZLESME

BICIM = {'E': (8, 16), 'Wz': (16, 48), 'Uz': (48, 48), 'bz': (48,), 'Wr': (16, 48), 'Ur': (48, 48), 'br': (48,), 'Wh': (16, 48), 'Uh': (48, 48), 'bh': (48,), 'Va': (48, 2), 'ba': (2,), 'K': (48, 2), 'c': (2,), 'Yd': (2, 48)}
KIM = {"kopya": "431_A", "koken": 431, "dunya": "A"}


def sahte_ag(s=0):
    r = np.random.default_rng(s)
    return {k: r.normal(size=b) * .5 for k, b in BICIM.items()}


W = sahte_ag()
OKUR = V.Okur(W, 431)


def bolum(s, n, ortam="N", **k):
    return V.bolum(D.DevreOkuru(OKUR), 431, 900000 + s, 60, ortam, 16 * n, **k)


def ilk(tohum=1, hucre=24, tur=20, **ay):
    """TEST012 öğrencisi gibi kurulup yaşamış küçük bir başlangıç."""
    b = bolum(tohum, tur)
    N = g.Gelisen(None, koruma=None, esik=None, merkez=b["x"][0][np.random.default_rng(tohum).permutation(48)[:hucre]])
    cv = V.q.q6.Cevre6(16)
    for r in range(tur):
        v = N.karar(b["m"][r], b["z"][r], b["x"][r], b["U"][r])
        a = V.sec(b, r, v)
        y, _ = V.yasat(cv, b, r, "A", a)
        N.ogren(b["m"][r], b["z"][r], b["x"][r], 2. * a - 1, y)
    return N, cv


KUCUK, KCV = ilk()


def hat(tavan=24, **ay):
    return yasam.Hat(OG.t12den(KUCUK.a, KUCUK.H, 5, tavan=tavan, **ay), "A", KCV.stok.copy(), KCV.dogum.copy())


def durum(h, ad="X"):
    return kayit.paketle(h.durum(OKUR, {"devre": h.no}), {**KIM, "ad": ad, "ag": kayit.ozet(W), "tur": 16 * h.no})


def esit(a, b):
    A, B = a.N.durum(), b.N.durum()
    return set(A) == set(B) and all(np.array_equal(A[k], B[k]) for k in A) and a.odul == b.odul and np.array_equal(a.cv.stok, b.cv.stok)


class Yapay:
    """Olay kümeleri: her kümenin doğru yönü rastgeledir. kural(k) değişince çevre değişir; öğrenci bunu görmez."""

    def __init__(self, s, kume=24):
        self.r = np.random.default_rng(s)
        self.M = np.c_[V.birim(self.r.normal(size=(kume, 16))), V.birim(self.r.normal(size=(kume, 8)))]
        self.hedef = self.r.choice([-1., 1.], kume)

    def yasat(self, N, n, hedef=None, guc=1., m=None):
        h = self.hedef if hedef is None else hedef
        for _ in range(n):
            k = self.r.choice(len(self.M), 48)
            x = self.M[k] + .05 * self.r.normal(size=(48, 24))
            x = np.c_[V.birim(x[:, :16]), V.birim(x[:, 16:])]
            v = N.karar(np.zeros(48), np.zeros((48, 192)), x)
            e = np.where(self.r.random(48) < .1, self.r.choice([-1., 1.], 48), np.where(v > 0, 1., -1.)).reshape(16, 3)
            N.sonuc(e, np.where(self.r.random(16) < .5 + .15 * guc * (e * h[k].reshape(16, 3)).sum(1), 1., -1.))
        return N

    def dogru(self, oku, hedef=None):
        n = len(self.M)
        return float(np.mean((oku(np.zeros(n), np.zeros((n, 192)), self.M) > 0) == ((self.hedef if hedef is None else hedef) > 0)))


def yapay(s, n=60, **ay):
    d = Yapay(s)
    a = O.Orgu()
    a.dogur(d.M, np.full((len(d.M), 2), 4.))
    N = OG.Ogrenci(a, [np.zeros((0, 24)), np.zeros((0, 3)), np.zeros(0), np.zeros((0, len(a.w)))], s, **{"yapi": None, "uyku": "DOGRUDAN", "tavan": 24, **ay})
    return d.yasat(N, n), d


class Ag(unittest.TestCase):
    def veri(self, s=0, T=80, k=10):
        r = np.random.default_rng(s)
        a = O.Orgu(20)
        a.dogur(np.c_[V.birim(r.normal(size=(k, 16))), V.birim(r.normal(size=(k, 8)))], np.full((k, 2), 4.))
        return a, r.normal(size=(T, 20 + k)), r.normal(size=T)

    def test_kesin_ogrenme(self):
        a, X, h = self.veri()
        for i in range(0, 80, 16):
            a.ogren(X[i:i + 16], h[i:i + 16])
        P = np.linalg.inv(np.diag(np.r_[np.full(20, 2.), np.full(10, 1.)]) + X.T @ X / .9)
        self.assertLess(np.abs(P - a.P).max(), 1e-12)
        self.assertLess(np.abs(P @ X.T @ h / .9 - a.w).max(), 1e-12)

    def test_hafiflet_bastan_ogrenmekle_ayni(self):
        """Eski yaşantının ağırlığını sonradan indirmek, o yaşantıyı baştan o ağırlıkla öğrenmekle aynıdır; başkasının yaşantısı indirilemez."""
        a, X, h = self.veri()
        b, k = a.kopya(), np.where(np.arange(80) < 50, .2, 1.)
        a.ogren(X, h)
        b.ogren(X * k[:, None], h * k)
        a.hafiflet(X, h, k)
        self.assertLess(max(np.abs(a.w - b.w).max(), np.abs(a.P - b.P).max()), 1e-11)
        with self.assertRaises(ValueError):
            self.veri()[0].hafiflet(X, h, k)

    def test_dogum_karari_degistirmez_ve_kaniti_iki_kez_saymaz(self):
        N, _ = yapay(1)
        a, H = N.k.kopya(), N.H
        x = H[0][:200]
        v = a.oku(np.zeros(200), np.zeros((200, 192)), x)
        a.dogur(x[:7], np.full((7, 2), 16.))
        self.assertEqual(np.abs(a.oku(np.zeros(200), np.zeros((200, 192)), x) - v).max(), 0.)
        a, F = N.k.kopya(), O.topla3(O.Orgu.etkinlik(H[0], x[:7], np.full((7, 2), 16.)), H[1])
        a.dogur(x[:7], np.full((7, 2), 16.), H[3], F, H[2])
        X = np.c_[H[3], F]
        P = np.linalg.inv(np.diag(np.r_[np.full(192, 2.), np.ones(31)]) + X.T @ X / .9)
        self.assertLess(np.abs(P @ X.T @ H[2] / .9 - a.w).max(), 1e-9)

    def test_sustur_hic_olmamis_gibi(self):
        a, X, h = self.veri()
        a.ogren(X, h)
        kid = a.kid[[2, 5]]
        R = a.sustur(kid)
        P = np.linalg.inv(np.diag(np.r_[np.full(20, 2.), np.ones(8)]) + X[:, R].T @ X[:, R] / .9)
        self.assertLess(np.abs(P @ X[:, R].T @ h / .9 - a.w).max(), 1e-11)
        with self.assertRaises(ValueError):
            a.sustur(kid)

    def test_aday_kaniti_gercek_kanit(self):
        """İlk seçilen adayın puanı, hücreli ve hücresiz ağın bütün geçmişe verdiği log olasılık farkıdır."""
        N, _ = yapay(2)
        a, H = N.k, N.H
        C, G, F = OG.secim(a, H, 1, np.random.default_rng(0))
        L = lambda X, on: O.Orgu(1).ongoru(np.zeros((len(X), 1)), H[2] * 0) if X is None else -.5 * (H[2] @ np.linalg.solve(S := (X * on) @ X.T + .9 * np.eye(len(X)), H[2]) + np.linalg.slogdet(S)[1])
        on = np.r_[np.full(192, .5), np.ones(len(a.kid))]
        g_ = L(np.c_[H[3], F], np.r_[on, 1.]) - L(H[3], on)
        XF = H[3].T @ F[:, 0] / .9
        d, b = 1 + F[:, 0] @ F[:, 0] / .9 - XF @ a.P @ XF, F[:, 0] @ (H[2] - H[3] @ a.w) / .9
        self.assertAlmostEqual(g_, .5 * b * b / d - .5 * np.log(d), 6)
        self.assertGreater(g_, 0)


class Gorme(unittest.TestCase):
    def test_eski_motorla_ayni(self):
        """Yön kapısı, bağlantı değişimi ve seçici uyku kapalıyken yeni motor TEST012 öğrencisidir."""
        b = bolum(3, 24)
        x, y = hat(**D.YALIN), yasam.Hat(D.EskiKol(KUCUK.a.kopya(), "SUREKLI"), "A", KCV.stok.copy(), KCV.dogum.copy())
        self.assertLess(np.abs(x.N.oku(b["m"][0], b["z"][0], b["x"][0]) - KUCUK.a.oku(b["m"][0], b["z"][0], b["x"][0])).max(), 1e-13)
        x.yasa(b), y.yasa(b)
        self.assertEqual(x.odul, y.odul)
        self.assertLess(np.abs(x.N.k.w - y.N.a.w).max(), 1e-10)

    def test_test012_guven_kolu_ayni(self):
        """GUVEN, DONUSSUZ ve ODUL kontrolleri TEST012 yürütücüsüyle devre devre aynı öğrenir."""
        kay = inspect.getsource(D.d12.yasa_c)
        self.assertIn("karsilastir", kay)
        b = bolum(4, 40, kural="UYUM", an=14)
        for kol in ("GUVEN", "DONUSSUZ", "ODUL"):
            h = yasam.Hat(D.EskiKol(KUCUK.a.kopya(), kol), "A", KCV.stok.copy(), KCV.dogum.copy())
            h.yasa(b)
            G = g.Guven("ODUL") if kol == "ODUL" else g.Guven(donus=kol == "GUVEN")      # aynı işlem sırası, bağımsız yazım
            a, cv, od = KUCUK.a.kopya(), V.q.q6.Cevre6(16), []
            cv.stok[:], cv.dogum[:] = KCV.stok, KCV.dogum
            for r in range(40):
                m, z, x, ac = b["m"][r], b["z"][r], b["x"][r], G.acik()
                v = a.oku(m, z, x)
                e_ = V.sec(b, r, v)
                y, _ = V.yasat(cv, b, r, "A", e_)
                e = 2. * e_ - 1
                if ac and kol != "ODUL":
                    G.karsilastir(m, z, x, v, e, y)
                if ac:
                    a.ogren(m, z, x, e, y)
                yeni = G.gor(v, e, y)
                if ac and not G.acik() and G.donus:
                    s = G.kapanis()
                    a = a if s is None else s
                if yeni:
                    if kol != "ODUL":
                        G.sakla(a.kopya())
                    D.d11.ac(a)
                od.append(float(y.mean()))
            self.assertEqual(h.odul, od, kol)
            self.assertLess(np.abs(h.N.a.w - a.w).max(), 1e-12)

    def test_kapi_terslenmeyi_kullanir_ve_geri_doner(self):
        N, d = yapay(3)
        w, once = N.k.w.copy(), d.dogru(N.oku)
        self.assertGreater(once, .9)
        d.yasat(N, 10, -d.hedef)
        self.assertGreater(d.dogru(N.oku, -d.hedef), .85)            # ağırlık silmeden yeni yönde karar
        self.assertGreater(d.dogru(N.c.oku), .8)                     # eski bilgi yerinde
        d.yasat(N, 8)
        self.assertGreater(d.dogru(N.oku), .85)

    def test_hic_degisim_yok(self):
        N, d = yapay(4, 60)
        self.assertGreater(N.kapi.etkin.pi[0], .5)
        self.assertEqual((N.say["indirim"], len(N.kk)), (0, 0))

    def test_indirim_yalniz_o_baglama_ve_eskiye(self):
        """İndirim yalnız kuşkulu bağlamın kuşkudan önceki yaşantısını hafifletir; öbür bağlam ve yeni olaylar tam ağırlıkta kalır. Ağ, ağırlıklı geçmişin kesin sonucu olmayı sürdürür."""
        h = hat(24, uyku="DOGRUDAN", yapi=None)
        h.yasa(bolum(30, 16, "O")), h.yasa(bolum(31, 24))
        N = h.N
        K, e0 = N.kapi.etkin, np.abs(N.H[1]).max(1)
        l = OG.yerel(N.H[0], *K.b).reshape(-1, 3).mean(1)
        bas = 28
        N.indir(K, bas)
        k = np.abs(N.H[1]).max(1) / e0
        yeni = N.Hno >= bas
        self.assertTrue(yeni.any() and np.allclose(k[yeni], 1))
        np.testing.assert_allclose(k[~yeni], np.sqrt(1 - .97 * l[~yeni]), rtol=1e-12)
        self.assertGreater(k[(N.Hno >= 0) & (N.Hno < 16)].mean() - k[(N.Hno >= 16) & ~yeni].mean(), .2)
        X = N.H[3]
        P = np.linalg.inv(np.diag(np.r_[np.full(192, 2.), np.ones(len(N.k.kid))]) + X.T @ X / .9)
        self.assertLess(np.abs(P @ X.T @ N.H[2] / .9 - N.k.w).max(), 1e-9)

    def test_tanik_yalniz_kazaninca_indirim(self):
        """Eski bilgi hiçbir yönde işe yaramayınca indirim gelir; geçici terslenmede ve artan gürültüde eski bilgi silinmez. (Yararın büyüklüğünü deneyin capraz akışı ölçer.)"""
        ind = 0
        for s in range(5, 13):
            N, d = yapay(s)
            d.yasat(N, 40, d.hedef * np.where(np.arange(24) % 2, 1., -1.))      # kapının ifade edemediği yarı yarıya karışık değişim
            ind += N.say["indirim"]
        self.assertGreaterEqual(ind, 3)
        for s in range(9, 13):
            N, d = yapay(s)
            d.yasat(N, 5, -d.hedef)
            d.yasat(N, 20)
            self.assertEqual(N.say["indirim"], 0)
            N, d = yapay(s)
            d.yasat(N, 40, guc=.33)
            self.assertEqual(N.say["indirim"], 0)

    def test_ogrenme_kapali(self):
        h = hat()
        w, n = h.N.k.w.copy(), h.N.n
        h.yasa(bolum(5, 10), izin=set())
        np.testing.assert_array_equal(h.N.c.w, w)
        self.assertEqual((h.N.n, h.N.say["yazilan"], len(h.odul)), (n, 0, 10))

    def test_gelecek_gecmisi_degistirmez(self):
        b = bolum(6, 24)
        c = {k: v.copy() for k, v in b.items()}
        for k in ("m", "z", "x"):
            c[k][12:] = c[k][12:][::-1]
        c["v"][12:] ^= 1
        x, y = hat().yasa(b, 0, 12, iz=True), hat().yasa(c, 0, 12, iz=True)
        self.assertTrue(esit(x, y))
        x.yasa(b, 12), y.yasa(c, 12)
        self.assertFalse(esit(x, y))

    def test_ogrenci_arayuzu(self):
        """Karar yalnız m, z, x; öğrenme yalnız kendi eylemi ve toplu sonuç alır. Öğrenci dosyaları çevreyi ve deneyi içe aktarmaz."""
        self.assertEqual(list(inspect.signature(OG.Ogrenci.karar).parameters), ["self", "m", "z", "x"])
        self.assertEqual(list(inspect.signature(OG.Ogrenci.sonuc).parameters), ["self", "e", "y", "izin"])
        for f in ("ogrenci.py", "orgu.py"):
            ic = set(re.findall(r"^(?:from|import) (\w+)", (SRC / f).read_text(), re.M))
            self.assertLessEqual(ic, {"json", "numpy", "orgu"})
        for f in ("deney.py", "ogrenci.py", "orgu.py", "yasam.py", "devam.py", "yukleyici.py", "calistir.py"):
            self.assertIsNone(re.search(r"\b(torch|transformers|requests|urllib|huggingface)\b", (SRC / f).read_text()))


class Yapi(unittest.TestCase):
    def test_tam_kapasite_ve_muhasebe(self):
        h = hat(24, kapi=False, uyku="DOGRUDAN")
        T = []
        b = bolum(7, 64)
        for r in range(64):
            h.yasa(b, r, r + 1)
            T.append(len(h.N.k.kid))
        s = h.N.say
        self.assertLessEqual(max(T), 24)
        self.assertGreater(s["deneme"], 2)
        self.assertEqual(s["yazilan"], 64)
        tur = [o[0] for o in h.N.olay]
        self.assertEqual(tur.count("dogdu") - tur.count("kaldi") - tur.count("geri"), int(h.N.deneme is not None))
        self.assertEqual(len(set(h.N.k.kid.tolist())), len(h.N.k.kid))
        X = np.c_[h.N.H[3]]
        P = np.linalg.inv(np.diag(np.r_[np.full(192, 2.), np.ones(len(h.N.k.kid))]) + X.T @ X / .9)
        self.assertLess(np.abs(P @ X.T @ h.N.H[2] / .9 - h.N.k.w).max(), 1e-7)      # bütün değişim ve geri almalardan sonra ağ hâlâ geçmişinin kesin sonucudur

    def test_geri_alma_ara_ogrenmeyi_saklar(self):
        """Reddedilen değişimden sonra dönen ağ, değişim hiç yapılmasaydı öğrenilecek ağdır."""
        x, y = hat(24, kapi=False, uyku="DOGRUDAN"), hat(24, kapi=False, uyku="DOGRUDAN", yapi=None)
        b = bolum(8, 16)
        x.yasa(b, 0, 8), y.yasa(b, 0, 8)
        self.assertIsNotNone(x.N.deneme)
        x.N.deneme["L"] = -1e9
        x.N.GRUP = 0
        for r in range(8, 16):
            y.karar(b, r)                                            # iki ağa da y'nin eylemi ve sonucu öğretilir
            x.N.karar(b["m"][r], b["z"][r], b["x"][r])
            e, s = y.sonuc(b, r)
            x.N.sonuc(e, s)
        self.assertEqual(x.N.say["geri"], 1)
        self.assertLess(np.abs(x.N.k.w - y.N.k.w).max(), 1e-10)

    def test_sifir_aday(self):
        N, d = yapay(10, 24, yapi="KANIT", tavan=40)
        H = [v.copy() for v in N.H]
        a = N.k.kopya()
        H[2] = H[3] @ a.w                                            # açıklanmayan hiçbir şey kalmadı
        self.assertEqual(len(OG.secim(a, H, 8, np.random.default_rng(0))[0]), 0)
        N.H, N.deneme, N.k.w = H, None, N.k.w * 0
        N.H[2] = N.H[2] * 0
        n = len(N.k.kid)
        N.hazir = False
        N.yapi([])
        self.assertEqual((N.say["aday_yok"], len(N.k.kid)), (1, n))

    def test_dis_takvim(self):
        h = hat(24, kapi=False, uyku="DOGRUDAN", yapi="RASTGELE", plan_yapi={"8": 5, "24": 3})
        h.yasa(bolum(9, 40))
        self.assertEqual([o[1:] for o in h.N.olay if o[0] == "dogdu"], [[8, 5], [24, 3]])


class Uyku(unittest.TestCase):
    def test_her_olay_bir_kez(self):
        for u in ("DOGRUDAN", "GERIYE", "SECILMIS", "ODUL"):
            h = hat(24, uyku=u, kapi=u == "GERIYE")
            h.yasa(bolum(11, 48, ters=range(20, 25)))
            s = h.N.say
            self.assertEqual(s["yazilan"] + s["silinen"] + len(h.N.Q), 48, u)
            no = h.N.Hno[h.N.Hno >= 0]
            self.assertEqual(len(no), 16 * s["yazilan"])
            self.assertTrue((np.unique(no, return_counts=True)[1] == 16).all())

    def test_kalici_terslenme_kalicilasir_gecici_kalicilasmaz(self):
        N, d = yapay(12, uyku="GERIYE")
        d.yasat(N, 5, -d.hedef)
        d.yasat(N, 19)
        self.assertEqual(len(N.kk), 0)
        self.assertGreater(d.dogru(N.kalici), .85)
        N, d = yapay(12, uyku="GERIYE")
        d.yasat(N, 28, -d.hedef)
        self.assertGreaterEqual(len(N.kk), 1)
        self.assertGreater(d.dogru(N.kalici, -d.hedef), .85)

    def test_yazim_plani_kapali_ve_gecmis_siniri(self):
        h = hat(24, kapi=False, yapi=None, uyku="RASTGELE", plan_uyku=[3, 0, 8])
        h.yasa(bolum(13, 24))
        self.assertLessEqual(h.N.say["yazilan"], 24)
        self.assertGreaterEqual(h.N.say["yazilan"], 11)
        eski, OG.GECMIS = OG.GECMIS, 400
        try:
            h = hat(24)
            h.yasa(bolum(14, 40))
            self.assertEqual((len(h.N.H[2]), len(h.N.H[0]), len(h.N.Hno), h.N.H[3].shape), (400, 1200, 400, (400, len(h.N.k.w))))
            self.assertTrue(esit(h, yasam.kopya(h)))
        finally:
            OG.GECMIS = eski

    def test_izsiz_okuma_asil_hatti_etkilemez(self):
        h, b = hat(24), bolum(15, 20)
        h.yasa(b, 0, 13)
        oz = kayit.ozet(h.durum(OKUR, {}))
        yukleyici.izsiz(h)(b["m"][0], b["z"][0], b["x"][0])
        self.assertEqual(kayit.ozet(h.durum(OKUR, {})), oz)


class Devam(unittest.TestCase):
    def test_her_devrede_kesip_surdurme(self):
        """Her devrede diske yazılıp geri açılan öğrenci, kesintisiz öğrenciyle bit düzeyinde aynıdır."""
        for s, kw in ((16, {"kural": "UYUM", "an": 10}), (17, {"ters": range(12, 20)})):
            b, x, y = bolum(s, 44, **kw), hat(), hat()
            tanik = 0
            for r in range(44):
                y, _ = yasam.Hat.durumdan(kayit.ac(durum(y))[0], "A")
                x.yasa(b, r, r + 1), y.yasa(b, r, r + 1)
                tanik += x.N.tanik is not None
                self.assertTrue(esit(x, y), (s, r))
            self.assertGreater(tanik, 0)

    def test_yeni_surec_ve_bekleyen_sonuc(self):
        b, h = bolum(18, 40), hat()
        h.yasa(b, 0, 21)
        h.karar(b, 21)                                               # karar verildi, sonuç gelmedi
        B = durum(h)

        class K:
            a, t, d, ok = "431_A", 431, "A", OKUR
        ham = D.olay_paketi(K, b, 21, None)
        self.assertEqual(set(k for k in ham if k.startswith("olay/")), {"olay/" + k for k in ("D", "U", "u", "v", "kesif")})
        c = D.yeni_surec(B, ham)
        h.iz = []
        h.yasa(b, 21, iz=True)
        self.assertEqual(c["tam_ozet"].item(), kayit.ozet(h.durum(OKUR, {})))
        for k in "mzx":
            np.testing.assert_array_equal(c["okuma/" + k], b[k][21:])
        self.assertEqual(json.loads(c["ayrik"].tobytes()), json.loads(json.dumps([a for a, _ in h.iz])))
        for k in h.iz[0][1]:
            np.testing.assert_array_equal(c["deger/" + k], np.concatenate([v[k] for _, v in h.iz]))

    def test_uyku_sirasinda_kesinti(self):
        """Atomik devre ortasında kesilirse son sağlam sınırdan yalnız bir kez işlenir."""
        b, x, y = bolum(19, 24), hat(), hat()
        x.yasa(b)
        y.yasa(b, 0, 15)
        B = durum(y)
        eski = OG.Ogrenci.yapi
        try:
            def dur(self, yaz):
                self.yaz(yaz)
                raise KeyboardInterrupt
            OG.Ogrenci.yapi = dur
            with self.assertRaises(KeyboardInterrupt):
                y.yasa(b, 15, 16)
        finally:
            OG.Ogrenci.yapi = eski
        z, im = yasam.Hat.durumdan(kayit.ac(B)[0], "A")
        z.yasa(b, im["devre"])
        self.assertTrue(esit(x, z))

    def test_eksik_veya_gecersiz_sonuc(self):
        h, b = hat(), bolum(20, 4)
        h.yasa(b, 0, 2)
        with self.assertRaises(ValueError):
            h.N.sonuc(np.ones((16, 3)), np.ones(16))                  # karar yokken sonuç
        h.N.karar(b["m"][2], b["z"][2], b["x"][2])
        w = h.N.c.w.copy()
        for y in (np.ones(15), np.r_[np.ones(15), np.nan]):
            with self.assertRaises(ValueError):
                h.N.sonuc(np.ones((16, 3)), y)
        np.testing.assert_array_equal(h.N.c.w, w)
        self.assertIsNotNone(h.N.bekleyen)
        with self.assertRaises(ValueError):
            h.N.karar(b["m"][3], b["z"][3], b["x"][3])

    def test_eksik_alan_doldurulmaz(self):
        """P dahil her alan tek tek çıkarılır; hiçbiri varsayılanla doldurulmaz."""
        h = hat()
        b = bolum(21, 30, kural="UYUM", an=8)
        r = 0
        while r < 29 and not (h.N.tanik and h.N.deneme and h.N.Q):
            h.yasa(b, r, r + 1)
            r += 1
        self.assertTrue(h.N.tanik and h.N.deneme and h.N.Q)
        h.karar(b, r)
        d, kim = kayit.ac(durum(h))
        self.assertIn("ogrenci/k/P", d)
        for k in d:
            if k[:5] == "okur/":
                continue
            with self.assertRaises(ValueError, msg=k):
                yasam.Hat.durumdan({a: v for a, v in d.items() if a != k}, "A")

    def test_bozuk_yarim_baska_kaynak(self):
        h = hat().yasa(bolum(22, 10))
        B = durum(h)
        kayit.ac(B, {"kopya": "431_A", "ag": kayit.ozet(W)})
        for ad, v in (("kopya", "719_A"), ("koken", 719), ("ag", kayit.ozet(sahte_ag(1))), ("ad", "Y")):
            with self.assertRaises(ValueError):
                kayit.ac(B, {ad: v})
        with self.assertRaises(ValueError):
            kayit.ac(B[:len(B) // 2])
        z = np.load(io.BytesIO(B))
        d = {k: z[k].copy() for k in z.files}
        d["ogrenci/k/P"][3, 3] += 1e-12                              # tek sayı oynarsa
        for x in (d, {k: v for k, v in d.items() if k != "ogrenci/k/P"}):
            s = io.BytesIO()
            np.savez(s, **x)
            with self.assertRaises(ValueError):
                kayit.ac(s.getvalue())
        with self.assertRaises(ValueError):
            kayit.paketle({"x": np.array([None])}, {})

    def test_yanlis_agla_surec_durur(self):
        class K:
            a, t, d, ok = "431_A", 431, "A", V.Okur(sahte_ag(2), 431)
        b, h = bolum(23, 20), hat()
        with self.assertRaises(ValueError):
            D.yeni_surec(durum(h), D.olay_paketi(K, b, 0, None))

    def test_yukleyici_kaydeder_ustune_yazmaz(self):
        h, b = hat(), bolum(24, 12)
        h.yasa(b)
        with tempfile.TemporaryDirectory() as t:
            y = Path(t) / "a/x.npz"
            yukleyici.kaydet(y, h, OKUR, {"devre": h.no}, {**KIM, "ag": kayit.ozet(W)}, "YENI")
            g_, _ = yasam.Hat.durumdan(kayit.ac(y.read_bytes(), {"ad": "YENI"})[0], "A")
            self.assertTrue(esit(h, g_))
            with self.assertRaises(FileExistsError):
                yukleyici.kaydet(y, h, OKUR, {}, {**KIM, "ag": kayit.ozet(W)}, "YENI")


class Kopya(unittest.TestCase):
    @staticmethod
    def diziler(o, gor=None):
        gor = set() if gor is None else gor
        if id(o) in gor:
            return
        gor.add(id(o))
        if isinstance(o, np.ndarray):
            yield o
        elif isinstance(o, dict):
            for v in o.values():
                yield from Kopya.diziler(v, gor)
        elif isinstance(o, (list, tuple)):
            for v in o:
                yield from Kopya.diziler(v, gor)
        elif hasattr(o, "__dict__"):
            yield from Kopya.diziler(o.__dict__, gor)

    def test_bellek_paylasmaz(self):
        h, b = hat(), bolum(25, 40, kural="UYUM", an=8)
        h.yasa(b, 0, 21)
        y = yasam.kopya(h)
        A, B = [[a for a in self.diziler(v) if a.size and a.flags.writeable] for v in (h, y)]
        self.assertGreater(len(A), 20)
        self.assertFalse(any(np.shares_memory(a, c) for a in A for c in B))
        oz = kayit.ozet(h.durum(OKUR, {}))
        y.yasa(b, 21)
        self.assertEqual(kayit.ozet(h.durum(OKUR, {})), oz)

    def test_paylasilan_ongecmis_bagimsiz_hesapla_ayni(self):
        """Ortak ön geçmişi bir kez yaşayıp kopyalamak, her kolu baştan yaşatmakla aynı sonucu verir."""
        b, c = bolum(26, 20), bolum(27, 20, "O")
        ortak = hat().yasa(b)
        for u in ("GERIYE", "KAPALI"):
            x = yasam.kopya(ortak)
            y = hat().yasa(b)
            for v in (x, y):
                v.N.ayar = {**v.N.ayar, "uyku": u}
                v.yasa(c)
            self.assertTrue(esit(x, y))


class Denetci(unittest.TestCase):
    def sahte12(self, temiz=100.):
        r = np.random.default_rng(0)
        dal = ("degisim_60_once", "degisim_60_es", "degisim_60_sonra")
        return {f"C_{t}_{d}_{k}": {**{x: {"GUVEN": {"bekleme": float(r.integers(16, 320))}, "ODUL": {"bekleme": float(r.integers(16, 320))}} for x in dal}, "degisim_80": {"GUVEN": {"bekleme": temiz}, "ODUL": {"bekleme": 0.}}} for t in V.KOKENLER for d in "AB" for k in range(3)}

    def test_bekleme_duzeltmesi(self):
        """Temiz dala uç değer verilse de gürültülü bekleme farkı değişmez; eski hesap ise değişirdi."""
        a, b = D.bekleme_farki(self.sahte12()), D.bekleme_farki(self.sahte12(1e9))
        self.assertEqual(a, b)
        e = ("degisim_60_once", "degisim_60_es", "degisim_60_sonra", "degisim_80")
        self.assertGreater(D.bekleme_farki(self.sahte12(1e9), e)[2], 1e7)

    def test_hukum(self):
        al = lambda v: {(f"{t}_{d}", z): v[i] for i, t in enumerate(V.KOKENLER) for d in "AB" for z in (0, 1)}
        f = lambda v, s=2.: [RP.yon(RP.ol("x", al(v), s, 1))]
        self.assertEqual(RP.hukum(f((3, 3, 3)), [], []), "desteklendi")
        self.assertEqual(RP.hukum(f((8, -1, -1)), [], []), "belirsiz")            # ortalama tutar, tek köken taşır
        self.assertEqual(RP.hukum(f((1, 1, 1)), [], []), "olumsuz")
        self.assertEqual(RP.hukum(f((3, 3, 3)), [], [RP.ol("s", al((-3, -3, -3)), -2., 1)]), "belirsiz")
        self.assertEqual(RP.hukum(f((3, 3, 3)), [], [], False), "geçersiz")
        self.assertEqual(RP.hukum(f((None, 3, 3)), [], []), "belirsiz")
        self.assertEqual(RP.topla({**al((1, 2, 3)), ("431_A", 0): 3.})["kokenler"][0], 1.5)

    def test_eksik_olcumle_rapor_yok(self):
        with self.assertRaises(ValueError):
            D.rapor({"D0_dayanak": {}}, {})

    def test_sozlesme_ve_tohum(self):
        self.assertEqual((SOZLESME["A"]["en_az_fark"], SOZLESME["B"]["en_az_fark"], SOZLESME["C"]["en_az_fark"], SOZLESME["A"]["sabit_gurultu"]), (2., 2., 2., -1.))
        self.assertEqual(SOZLESME["ortak_sinir"], {"eski_gorev": -2., "odul": -.02, "olum": .5, "olumlu_koken": 2})
        T = [D.tohum(m, a, z, p) for m in D.MEK for a in V.KOPYALAR[::2] for z in (0, 1) for p in (0, 1)]
        self.assertEqual(len(T), len(set(T)))
        fark = D.TOHUM - 1311013                                     # prova paketinde yalnız tohum farklıdır
        self.assertIn(fark, (0, 1210013 - 1311013))
        self.assertTrue(all(not 1000000 <= t < 1100000 for t in T))
        b = [bolum(s, 3) for s in (1, 2)]
        self.assertNotEqual(D.onek(b[0]), D.onek(b[1]))

    def test_capraz_kural(self):
        """Zayıf nokta akışında yön, tam olarak iki ipucunun farklı olduğu bağlamlarda döner."""
        v = V.q.q6.V32.copy()
        w = v.copy()
        w[:, 1:3] = 0
        for d in "AB":
            np.testing.assert_array_equal(V.q.q6.hedef6(v, d) != V.q.q6.hedef6(w, d), v[:, 1] != v[:, 2])


if __name__ == "__main__":
    unittest.main()

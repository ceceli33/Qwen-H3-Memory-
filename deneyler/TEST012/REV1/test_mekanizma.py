"""Mekanizma sınamaları. Özel ağ, kayıt veya Drive gerektirmez: donmuş ağ yerine aynı biçimde rastgele ağ, olay yerine yapay kümeler kullanılır."""
import copy
import inspect
import os
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[k] = "1"
sys.path.insert(0, str(Path(__file__).parent / "src"))
import numpy as np
import deney as D
import gelisim as g
import oruntu as o
import veri as V

q = V.q
BICIM = {'E': (8, 16), 'Wz': (16, 48), 'Uz': (48, 48), 'bz': (48,), 'Wr': (16, 48), 'Ur': (48, 48), 'br': (48,), 'Wh': (16, 48), 'Uh': (48, 48), 'bh': (48,), 'Va': (48, 2), 'ba': (2,), 'K': (48, 2), 'c': (2,), 'Yd': (2, 48)}


def sahte_ag(s=0):
    r = np.random.default_rng(s)
    return {k: r.normal(size=b) * .5 for k, b in BICIM.items()}


class Kume:
    """Yapay olaylar: doğru yön olay kümesine bağlı rastgele işarettir, z onu ayırmaz. guc: teslim farkı (0,8/0,2 için 1). guc=0: sonuç hiçbir şeye bağlı değildir."""

    def __init__(self, s, kume=24, guc=1., etkin=None):
        self.r = np.random.default_rng(s)
        self.M = np.c_[V.birim(self.r.normal(size=(kume, 16))), V.birim(self.r.normal(size=(kume, 8)))]
        self.hedef, self.guc, self.etkin = self.r.choice([-1., 1.], kume), guc, etkin

    def devre(self):
        k = self.r.choice(len(self.M) if self.etkin is None else self.etkin, 48)
        x = self.M[k] + .05 * self.r.normal(size=(48, 24))
        return np.zeros(48), V.birim(self.r.normal(size=(48, 192))) * .3, np.c_[V.birim(x[:, :16]), V.birim(x[:, 16:])], k

    def sonuc(self, k, e):
        return np.where(self.r.random(16) < .5 + .15 * self.guc * (e * self.hedef[k].reshape(16, 3)).sum(1), 1., -1.)

    def yasat(self, N, n):
        for _ in range(n):
            m, z, x, k = self.devre()
            v = N.karar(m, z, x, np.full((16, 2), 5))
            e = np.where(self.r.random((16, 3)) < .1, self.r.choice([-1., 1.], (16, 3)), np.where(v.reshape(16, 3) > 0, 1., -1.))
            N.ogren(m, z, x, e, self.sonuc(k, e))
        return N

    def dogru(self, oku, kume=slice(None)):
        x = self.M[kume]
        return float(np.mean((oku(np.zeros(len(x)), np.zeros((len(x), 192)), x) > 0) == (self.hedef[kume] > 0)))


def dolu(s, k=24, n=40, **kw):
    d = Kume(s, k, **kw)
    N = g.Gelisen(None, koruma=None, esik=None, merkez=d.M)
    return d.yasat(N, n), d


class Dogum(unittest.TestCase):
    def test_dogum_ani_ozdes_sonra_etkili(self):
        """Doğum ilk karar anında hiçbir kararı değiştirmez; geçmişle eğitilince değiştirir ve bağ ileri hesapta kullanılır."""
        d = Kume(1)
        N = d.yasat(g.Gelisen(tohum=1, ara=4), 40)
        s = N.ozet()
        self.assertGreater(s["dogan"], 0)
        self.assertLess(s["dogum_ani_fark"], 1e-14)
        self.assertGreater(s["egitim_fark"], 1e-3)
        a = N.a.kopya()
        a.w = a.w.copy()
        a.w[a.n:] = 0
        self.assertGreater(np.abs(N.a.oku(np.zeros(24), np.zeros((24, 192)), d.M) - a.oku(np.zeros(24), np.zeros((24, 192)), d.M)).max(), .05)

    def test_blok_ogrenme_bostan_kurmakla_ayni(self):
        """Yeni hücre geçmişten öğrenirken eski ağın kanıtı ikinci kez sayılmaz."""
        d = Kume(2)
        N = d.yasat(g.Gelisen(tohum=2, ara=5, esik=.4), 45)
        X, s = N.H.satir(), o.AYAR["gurultu"]
        on = np.r_[np.full(192, 1 / o.AYAR["p_dogrusal"]), np.full(len(N.a.kid), 1 / o.AYAR["p_hucre"])]
        P = np.linalg.inv(np.diag(on) + X.T @ X / s)
        self.assertGreater(len(N.arsiv), 0)
        self.assertLess(np.abs(P - N.a.P).max(), 1e-8)
        self.assertLess(np.abs(P @ (X.T @ N.H.artik()) / s - N.a.w).max(), 1e-8)

    def test_hucresiz_tekrar_ozdes(self):
        d = Kume(3)
        N = D.Hucresiz(None, koruma=None, esik=None, ara=3)
        d.yasat(N, 40)
        Y = Kume(3).yasat(g.Gelisen(None, koruma=None, esik=None), 40)
        self.assertLess(N.ozdes, 1e-10)
        self.assertLess(np.abs(N.a.w - Y.a.w).max(), 1e-10)

    def test_kanit_kesin_model_karsilastirmasi(self):
        """log_kanit, hücreli ve hücresiz ağın bütün geçmişe verdiği log olasılık farkına eşittir."""
        d, r = Kume(4), np.random.default_rng(0)
        B, a, b = [], o.Ag(merkez=d.M[:6]), o.Ag(merkez=d.M[1:6])
        La = Lb = 0.
        for _ in range(12):
            m, z, x, k = d.devre()
            e = r.choice([-1., 1.], (16, 3))
            y = d.sonuc(k, e)
            La, Lb = La + a.ongoru(m, z, x, e, y), Lb + b.ongoru(m, z, x, e, y)
            a.ogren(m, z, x, e, y), b.ogren(m, z, x, e, y)
        self.assertAlmostEqual(La - Lb, g.log_kanit(a.w[192:], a.P.diagonal()[192:])[0], 8)

    def test_olgunlasma_siniri(self):
        """Koruma kullanım sayısına bağlıdır; hiç etkinleşmeyen hücre takvim sınırında korumasız kalır."""
        for kor, bek in (("KULLANIM", True), ("YAS", True), (None, False)):
            N = g.Gelisen(None, koruma=kor, olgun=2., takvim_sinir=20, merkez=Kume(5).M[:4])
            self.assertEqual(bool((~N.olgunlar()).all()), bek)
        N = g.Gelisen(None, koruma="KULLANIM", olgun=2., takvim_sinir=20, esik=0., bas=1, ara=1, merkez=np.r_[Kume(5).M[:1], -Kume(5).M[:1]])
        d = Kume(5, etkin=np.array([0]))
        d.yasat(N, 1)
        self.assertGreaterEqual(N.hucre[0]["erisim"], 2.)
        self.assertLess(N.hucre[1]["erisim"], 1e-3)
        self.assertEqual(N.olgunlar().tolist()[-1], False)
        d.yasat(N, 25)
        self.assertNotIn(1, N.a.kid.tolist())                                     # sınır geçince elendi
        self.assertIsNone(N.hucre[1]["ilk"])

    def test_koruma_kollari_etkisiz_degil(self):
        """Kümeler seyrek gelirken üç kol gerçekten farklı davranır: her koruma en az bir elemeyi erteler. (İlk provada YAS süresi denetim aralığından kısaydı ve kol KORUMASIZ ile aynıydı.)"""
        el = lambda **k: [x["bag"] for x in Kume(31, 200).yasat(g.Gelisen(tohum=1, **D.ADAY_A, **k), 60).olay if x["tur"] == "elendi"]
        a, b, c = el(koruma=None), el(**D.YAS), el(**D.ADAY)
        self.assertTrue(a != b and a != c and b != c)
        self.assertGreater(D.YAS["olgun"], D.ADAY_A["ara"])

    def test_gercek_yapi_ve_sahte_iliski(self):
        """Yalnız gürültüde sonuç hiçbir şeye bağlı değilken az hücre kalır; gerçek yapıda büyür ve yararlı olur."""
        ger, sah, kaz = [], [], []
        for s in range(6):
            d = Kume(20 + s)
            N = d.yasat(g.Gelisen(tohum=s, **D.ADAY_A, **D.ADAY), 70)
            Y = Kume(20 + s).yasat(g.Gelisen(None, koruma=None, esik=None), 70)
            kaz.append(d.dogru(N.oku) - Kume(20 + s).dogru(Y.oku))
            F = Kume(20 + s, guc=0.).yasat(g.Gelisen(tohum=s, **D.ADAY_A, **D.ADAY), 70)
            olgun = lambda M: int(M.olgunlar().sum()) if len(M.a.kid) else 0
            ger.append(olgun(N)), sah.append(olgun(F))
        self.assertGreater(np.mean(ger), 2 * np.mean(sah))
        self.assertGreater(np.mean(kaz), .15)

    def test_hic_tetiklenmeyen_ve_aday_yok(self):
        d = Kume(6)
        N = d.yasat(g.Gelisen(tohum=1, bas=10 ** 6), 20)
        Y = Kume(6).yasat(g.Gelisen(None, koruma=None, esik=None), 20)
        self.assertEqual((N.ozet()["dogan"], N.olay), (0, []))
        np.testing.assert_array_equal(N.a.w, Y.a.w)
        C, G = g.ihtiyac(sabit_gecmis(), o.Ag(), 8, np.random.default_rng(0))    # açıklanacak hiçbir şey yok: aday reddi
        self.assertEqual((len(C), G.shape[1]), (0, 0))
        self.assertEqual(len(g.dogur(o.Ag(), np.zeros((0, 24)))), 0)

    def test_ust_kapasite_ve_plan(self):
        N = Kume(7).yasat(g.Gelisen("RASTGELE", demet=16, ara=1, bas=4, tavan=40, esik=None, koruma=None), 30)
        self.assertEqual(len(N.a.kid), 40)
        A = Kume(8).yasat(g.Gelisen(tohum=1, ara=4), 40)
        plan = {x["devre"]: x["bag"] for x in A.olay if x["tur"] == "dogdu"}
        R = Kume(8).yasat(g.Gelisen("RASTGELE", tohum=1, ara=4, plan=plan), 40)
        self.assertEqual({x["devre"]: x["bag"] for x in R.olay if x["tur"] == "dogdu"}, plan)

    def test_test011_hemen_ile_ayni(self):
        A, B = Kume(9), Kume(9)
        x = A.yasat(o.Buyur("HEMEN", tohum=3, demet=64, en_cok=6, ara=2), 40)
        y = B.yasat(g.Gelisen(tohum=3, **D.HEMEN), 40)
        self.assertLess(np.abs(x.a.w - y.a.w).max(), 1e-10)
        np.testing.assert_array_equal(x.a.C, y.a.C)

    def test_arsiv_geri_alma_ve_muhasebe(self):
        N, d = dolu(10)
        w, P, kid = N.a.w.copy(), N.a.P.copy(), N.a.kid.copy()
        N.sustur(kid[3:9].copy(), "elendi")
        self.assertEqual((N.ozet()["etkin"], N.ozet()["arsivde"]), (18, 6))
        N.geri_al()
        self.assertLess(max(np.abs(N.a.w - w).max(), np.abs(N.a.P - P).max()), 1e-10)
        np.testing.assert_array_equal(N.a.kid, kid)
        s = N.ozet()
        self.assertEqual((s["dogan"], s["donen"], s["arsivde"]), (24, 6, 0))      # aynı hücre iki kez sayılmadı
        np.testing.assert_allclose(N.H.satir()[:, 192:], N.H.sutun(N.a.C), atol=1e-12)
        N.sustur(kid[:4].copy(), "elendi")
        w0 = N.a.w.copy()
        d.yasat(N, 5)
        f = N.a.w - w0
        N.geri_al()                                                              # aradaki deneyim silinmez
        self.assertGreater(np.abs(f).max(), 1e-4)
        self.assertLess(np.abs(N.a.w[:192] - (w[:192] + f[:192])).max(), .5)
        with self.assertRaises(ValueError):
            N.a.geri_tak({"kid": kid[:1], "C": N.a.C[:1], "w": np.zeros(1), "P": np.eye(1), "A": np.zeros((1, 1)), "kalan": kid, "sira": kid})


def sabit_gecmis():
    """Sonuç, ağın öngördüğüne tam eşit: artık sıfır."""
    H, d = g.Gecmis(192), Kume(0)
    for _ in range(6):
        m, z, x, k = d.devre()
        e = d.r.choice([-1., 1.], (16, 3))
        H.yaz(x, e, np.zeros(16), g.topla3(z, e))
    return H


class Budama(unittest.TestCase):
    def test_sifir_bir_ust_sinir(self):
        N, _ = dolu(11)
        u = np.ones(24, bool)
        for blok in (1, 8):
            self.assertEqual([len(g.ele(N.a, u, en_cok=k, blok=blok)) for k in (0, 1, 24, 99)], [0, 1, 24, 24])
        self.assertEqual(len(g.ele(N.a, np.zeros(24, bool))), 0)
        self.assertEqual(len(g.ele(N.a, u, esik=-1e9)), 0)

    def test_kritik_nadir_hucre(self):
        """BİLİNEN SINIR: nadir hücrenin kanıtı görülmediği sürece artmaz. Kanıt eşiğiyle elemede korunur;
        sabit kapasiteye zorla inişte ise öne geçen hücreler yüzünden ilk gidenlerden olur. Kayıp geri takmayla giderilir."""
        esikle, zorla = 0, 0
        for s in range(8):
            d = Kume(1000 + s, 24)
            N = d.yasat(g.Gelisen(None, koruma=None, esik=None, merkez=d.M), 60)
            d.etkin = np.arange(4, 24)
            d.yasat(N, 40)
            u = np.ones(24, bool)
            esikle += len(np.intersect1d(g.ele(N.a, u, esik=0.), np.arange(4)))
            zorla += len(np.intersect1d(g.ele(N.a, u, en_cok=4), np.arange(4)))
        self.assertLessEqual(esikle, 3)                                          # 32 nadir hücrede
        self.assertGreater(zorla, 8 * 4 * 4 / 24)                                # rastgele elemeden daha çok nadir hücre gider: gizlenmez
        b, sifir = N.a.kopya(), (np.zeros(4), np.zeros((4, 192)), d.M[:4])
        once = b.oku(*sifir)
        ars = b.sustur(np.arange(4))
        self.assertLess(np.abs(b.oku(*sifir)).max(), np.abs(once).max())
        b.geri_tak(ars)
        self.assertLess(np.abs(b.oku(*sifir) - once).max(), 1e-10)

    def test_yanlis_budama_yoklamayla_doner(self):
        N, d = dolu(13, 12, 60)
        Y = D.Yasayan(N.a.kopya(), "KANIT", {1: 2}, 1, yokla=True)
        d.yasat(Y, 60)
        self.assertIn("dondu", [x["tur"] for x in Y.olay])
        self.assertEqual(len(Y.a.kid), 12)

    def test_es_kapasite(self):
        for kol in ("KANIT", "KUCUK", "RASTGELE"):
            N, d = dolu(14)
            Y = D.Yasayan(N.a.kopya(), kol, {2: 16, 4: 8}, 1)
            d.yasat(Y, 6)
            self.assertEqual((len(Y.a.kid), [x["bag"] for x in Y.olay]), (8, [8, 8]))


class Degisim(unittest.TestCase):
    def akis(self, D_, n=40, degis=None, guc=1., s=50):
        N, d = dolu(s, 8, 60)
        a, d.guc = N.a, guc
        for i in range(n):
            if i == degis:
                d.hedef = d.hedef * np.where(np.arange(8) % 2, 1, -1)             # bağlamların yarısı ters
            m, z, x, k = d.devre()
            v = a.oku(m, z, x)
            e = np.where(v.reshape(16, 3) > 0, 1., -1.)
            D_.gor(v, e, d.sonuc(k, e))
        return D_

    def test_yakalar_ve_yanlis_alarma_dayanir(self):
        """Temizde hiç çalmaz, değişimi her durumda yakalar. 0,60 gürültüde alarm SIFIR DEĞİLDİR (c_min sınırı), ama değişimdekinin üçte birinden azdır."""
        kos = lambda **k: [len(self.akis(g.Guven(), s=3000 + i, **k).alarm) for i in range(16)]
        sab, gur, deg, dg = kos(), kos(guc=1 / 3), kos(degis=10), kos(degis=10, guc=1 / 3)
        self.assertLessEqual(sum(sab), 1)
        self.assertGreaterEqual(sum(x > 0 for x in deg), 15)
        self.assertGreaterEqual(sum(x > 0 for x in dg), 15)
        self.assertLess(np.mean(gur), np.mean(dg) / 3)

    def test_alarm_sonraki_devrede_etkili_ve_onceki_tahmin(self):
        G = g.Guven()
        v = np.full(48, 2.)
        i = 0
        while not G.alarm:
            self.assertFalse(G.acik())
            G.gor(v, np.ones((16, 3)), -np.ones(16))
            i += 1
        self.assertTrue(G.acik())
        self.assertEqual(G.alarm, [i - 1])
        self.assertEqual(list(inspect.signature(g.Guven.gor).parameters)[1:], ["v", "e", "y"])
        kod = inspect.getsource(D.yasa_c)
        self.assertLess(kod.index("v = a.oku(m, z, x)"), kod.index("a.ogren(m, z, x, e, y)"))
        self.assertLess(kod.index("a.ogren(m, z, x, e, y)"), kod.index("D.gor(v, e, y)"))

    def test_hic_acilmayan_ve_guvenli_donus(self):
        self.assertEqual(self.akis(g.Guven("ODUL"), 20).alarm, [])
        N, d = dolu(60, 8, 60)
        G, a = g.Guven(), N.a.kopya()
        G.sol, i = 1, 0
        G.sakla(N.a.kopya())
        a.w = -a.w                                                               # öğrenme zararlı oldu
        for _ in range(6):
            m, z, x, k = d.devre()
            v = N.a.oku(m, z, x)
            e = np.where(v.reshape(16, 3) > 0, 1., -1.)
            G.karsilastir(m, z, x, a.oku(m, z, x), e, d.sonuc(k, e))
        self.assertIsNone(G.kapanis())                                           # hâlâ açık
        G.sol = 0
        np.testing.assert_array_equal(G.kapanis().w, N.a.w)

    def test_esit_adim(self):
        r = np.random.default_rng(0)
        for k in (0, 1, 8, 13, 31, D.C_N):
            p = D.esit_plan(k, r)
            self.assertEqual((len(p), len(set(p))), (k, k))
            self.assertTrue(not p or 0 <= min(p) and max(p) < D.C_N)


class Uyku(unittest.TestCase):
    def kos(self, kip, s=80, boz=None, n=48, plan=None, **kw):
        d = Kume(s, 12)
        N = g.Uyuyan(kip, tohum=1, plan=plan, hucre=0, **kw)
        N.k.ekle(d.M)
        N.c = N.k.kopya()
        asil = d.hedef.copy()
        for i in range(n):
            d.hedef = -asil if boz and i in boz else asil
            d.yasat(N, 1)
        d.hedef = asil
        return N, d

    def test_tam_uyku_dogrudan_ogrenmeyle_ayni(self):
        A, B = self.kos("TAM")[0], self.kos("TEKRARSIZ")[0]
        d = Kume(81, 12)
        R = np.random.default_rng(1)
        a, b = o.Ag(merkez=d.M), o.Ag(merkez=d.M)
        B_ = []
        for _ in range(16):
            m, z, x, k = d.devre()
            e = R.choice([-1., 1.], (16, 3))
            B_.append((m, z, x, e, d.sonuc(k, e)))
            a.ogren(*B_[-1])
        b.geri_oynat(B_[:8]), b.geri_oynat(B_[8:])
        self.assertLess(np.abs(a.w - b.w).max(), 1e-10)
        self.assertEqual((A.n, B.n), (48, 48))

    def test_bozuk_devre_secilir_gercek_degisim_kabul_edilir(self):
        boz = set(range(35, 40))
        S, d = self.kos("SECILMIS", boz=boz)
        T, _ = self.kos("TEKRARSIZ", boz=boz)
        x = d.M
        yon = lambda N: float((N.kalici(np.zeros(12), np.zeros((12, 192)), x) * d.hedef).mean())
        self.assertGreater(yon(S), yon(T))
        self.assertGreaterEqual(48 - sum(S.say), 3)
        K, d = self.kos("SECILMIS", boz=set(range(24, 96)), n=96)                 # kalıcı değişim: bir süre kuşkulu, sonra yazılır
        self.assertGreaterEqual(sum(K.say), 84)

    def test_kendi_kendini_dogrulamaz(self):
        """Tek devrelik bankada devrenin kendisi dışarıda kalır; ağ boşsa puan sıfırdır."""
        d = Kume(82, 12)
        m, z, x, k = d.devre()
        e = np.ones((16, 3))
        self.assertAlmostEqual(g.tutarlilik(o.Ag(merkez=d.M), [(m, z, x, e, d.sonuc(k, e))])[0], 0., 10)

    def test_uykuda_cevre_yok_banka_sinirli(self):
        self.assertEqual(list(inspect.signature(g.Uyuyan.uyu).parameters), ["self"])
        N, _ = self.kos("SECILMIS", boz=set(range(20, 60)), n=60)
        self.assertLessEqual(len(N.kus), N.banka)
        P = self.kos("RASTGELE", plan=[3] * 9)[0]
        self.assertEqual(P.say, [3] * 6)
        k = self.kos("KAPALI")[0]
        self.assertEqual(float(np.abs(k.k.w).max()), 0.)

    def test_uyanikken_kalici_degismez(self):
        N, d = self.kos("SECILMIS")
        w = N.k.w.copy()
        d.yasat(N, 7)
        np.testing.assert_array_equal(w, N.k.w)
        self.assertGreater(np.abs(N.c.w - w).max(), 1e-3)
        d.yasat(N, 1)
        self.assertGreater(np.abs(N.k.w - w).max(), 1e-3)


class Akis(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.ok = V.Okur(sahte_ag(), 431)

    def test_sizinti(self):
        """Gizli kural, gürültü ve tersleme öğrencinin gördüğü hiçbir diziyi değiştirmez; öğrenen dosyada bu bilgiler geçmez."""
        temel = D.bolum_c(self.ok, 431, 5, "sabit_80", 8)
        for dn in D.DUNYA:
            b = D.bolum_c(self.ok, 431, 5, dn, 8)
            for k in ("D", "m", "h", "z", "x", "iz", "kesif", "U"):
                np.testing.assert_array_equal(temel[k], b[k])
            bas = min(8, 8 + D.DUNYA[dn][2])
            for k in ("u", "v"):
                np.testing.assert_array_equal(temel[k][:bas], b[k][:bas])
            self.assertEqual(any((temel[k] != b[k]).any() for k in ("u", "v")), dn != "sabit_80")
        for s in (g.Gelisen, g.Uyuyan, D.Yasayan):
            self.assertEqual(list(inspect.signature(s.ogren).parameters)[1:], ["m", "z", "x", "e", "y"])
            self.assertEqual(list(inspect.signature(s.karar).parameters)[1:], ["m", "z", "x", "stok"])
        kod = Path(g.__file__).read_text()
        for yasak in ("hedef6", "._dogru", "bolum(", "olcu(", "V.", "KOKEN", "degisim_"):
            self.assertFalse(yasak in kod, yasak)

    def test_teslim_duzeyi(self):
        for dn, p in (("sabit_60", .6), ("sabit_55", .55)):
            a, b = D.bolum_c(self.ok, 431, 5, "sabit_80", 8), D.bolum_c(self.ok, 431, 5, dn, 8)
            u = a["u"][8:].ravel()
            np.testing.assert_array_equal((b["u"][8:] < .8).ravel(), u < .2 + (.8 - .2) * 1 if p == .8 else b["u"][8:].ravel() < .8)
            self.assertAlmostEqual(float((b["u"][8:] < .8).mean()), p, delta=.05)
            self.assertAlmostEqual(float((b["u"][8:] < .2).mean()), 1 - p, delta=.05)

    def test_gelecek_degismez(self):
        def kos(ters):
            b = V.bolum(self.ok, 431, 6, 60, "O", 480, ters=ters)
            N, cv, c = g.Gelisen(tohum=1, ara=4), q.q6.Cevre6(16), []
            for r in range(30):
                a = V.sec(b, r, N.karar(b["m"][r], b["z"][r], b["x"][r], cv.stok))
                c.append(a)
                y, _ = V.yasat(cv, b, r, "A", a)
                N.ogren(b["m"][r], b["z"][r], b["x"][r], 2. * a - 1, y)
            return np.array(c)
        x, y = kos(()), kos((26, 27, 28))
        np.testing.assert_array_equal(x[:27], y[:27])

    def test_ortak_onek_tam_kosuyla_ayni(self):
        """Kapalı önek paylaşımı hiçbir sayıyı değiştirmez."""
        a, cv0 = o.Ag(), q.q6.Cevre6(16)
        a.w = np.random.default_rng(0).normal(size=192) * .5
        b = D.bolum_c(self.ok, 431, 5, "degisim_80", 8)
        G = g.Guven()
        tam = D.yasa_c(a.kopya(), copy.deepcopy(cv0), b, "A", "GUVEN", 0., D=G)
        iz = []
        kap = D.yasa_c(a.kopya(), copy.deepcopy(cv0), b, "A", "DONUK", 0., iz=iz)
        H = g.Guven()
        bas = D.C_N
        for r in range(D.C_N):
            H.gor(iz[r][2], iz[r][3], iz[r][4])
            if H.acik():
                bas = r + 1
                break
        self.assertLess(bas, D.C_N)
        c, cv = a.kopya(), copy.deepcopy(cv0)
        cv.stok[:], cv.dogum[:] = iz[bas][0], iz[bas][1]
        H.sakla(c.kopya()), D.d11.ac(c)
        x = D.yasa_c(c, cv, b, "A", "GUVEN", iz[bas][5], bas, D=H)
        self.assertEqual(tam[1], kap[1][:bas] + x[1])
        self.assertEqual(G.alarm, H.alarm)
        np.testing.assert_array_equal(tam[4].w, x[4].w)

    def test_onekler_ve_tohumlar_ayri(self):
        T = V.olcu(self.ok, 431, "A", D.TOHUM)
        E, S = set(q.bolme()["egitim"].tolist()), set(q.bolme()["sinama"].tolist())
        self.assertFalse(E & S)
        self.assertEqual({k: len(v[0]) for k, v in T.items()}, {"N": 64 * len(S), "U": 64 * len(S), "O": 32 * len(S)})
        s = [D.tohum(m, a, t, p) for m in "ABCD" for a in V.KOPYALAR for t in (0, 1, 2) for p in (0, 1, 2)]
        self.assertEqual(len(set(s)), len(s) // 2)
        self.assertTrue(all(821971 <= v < 840000 for v in s))

    def test_stok_olum_ortak_ilk_karar(self):
        S, ilk = [V.bolum(self.ok, 431, 8, 60, "O", 320)], set()
        for N in (g.Gelisen(tohum=1), g.Uyuyan("SECILMIS"), g.Gelisen(None, koruma=None, esik=None)):
            D.oyna(N, S, "A", ilk=ilk)
        self.assertEqual(len(ilk), 1)
        x, y = [D.oyna(g.Gelisen(tohum=1), S, "A") for _ in range(2)]
        self.assertEqual(x, y)
        cv, b, n = q.q6.Cevre6(16), S[0], 0
        for r in range(20):
            y, k = V.yasat(cv, b, r, "A", 1 - (q.q6.hedef6(b["v"][r], "A") == 1).astype(int).reshape(16, 3))
            n += k
        self.assertGreater(n, 0)
        self.assertEqual(int(cv.dogum.sum()), n)

    def test_temiz_surec(self):
        T = V.olcu(self.ok, 431, "A", D.TOHUM)
        a = o.Ag(merkez=T["N"][2][::500][:9].copy())
        a.w = np.random.default_rng(3).normal(size=201)
        self.assertEqual(D.temiz_surec(self.ok, a, T["N"], T["N"][4]), V.puan(a.oku, T, "N"))

    def test_nan_durur(self):
        with self.assertRaises(ValueError):
            V.puan(o.Ag().oku, {"N": (np.array([np.nan, 1.]), np.zeros((2, 192)), np.zeros((2, 24)), np.array([True, False]))}, "N")


class Hukum(unittest.TestCase):
    def test_kurallar(self):
        import rapor as R
        f = lambda v: {(a, t): v[i // 2] for i, a in enumerate(V.KOPYALAR) for t in (0, 1, 2)}
        h = lambda v, s, y: R.yon(R.ol("x", f(v), s, y))
        self.assertEqual(R.hukum([h((3, 3, 3), 2, 1)], [], []), "desteklendi")
        self.assertEqual(R.hukum([h((1, 0, 1), 2, 1)], [], []), "olumsuz")
        self.assertEqual(R.hukum([h((0, 2, 3), 2, 1)], [], []), "belirsiz")
        self.assertEqual(R.hukum([h((3, 3, 3), 2, 1)], [], [h((-3, -3, -3), -2, 1)]), "belirsiz")
        self.assertEqual(R.hukum([h((3, 3, 3), 2, 1)], [], [], False), "geçersiz")
        self.assertEqual(R.hukum([h((3, None, 3), 2, 1)], [], []), "belirsiz")
        self.assertEqual(R.hukum([h((12, -1, -1), 2, 1)], [], []), "belirsiz")
        self.assertEqual(R.mutlak("x", f((100, 60, 60)), 70, 1)["olumlu"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=1)

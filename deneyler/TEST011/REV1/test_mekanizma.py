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
import deney10 as t10
import oruntu as o
import veri as V

BICIM = {'E': (8, 16), 'Wz': (16, 48), 'Uz': (48, 48), 'bz': (48,), 'Wr': (16, 48), 'Ur': (48, 48), 'br': (48,), 'Wh': (16, 48), 'Uh': (48, 48), 'bh': (48,), 'Va': (48, 2), 'ba': (2,), 'K': (48, 2), 'c': (2,), 'Yd': (2, 48)}


def sahte_ag(s=0):
    r = np.random.default_rng(s)
    return {k: r.normal(size=b) * .5 for k, b in BICIM.items()}


class Kume:
    """Yapay olaylar: 24 olay kümesi; doğru yön kümeye bağlı rastgele işarettir, z doğrusal olarak ayırmaz. sahte=True: sonuç hiçbir şeye bağlı değildir."""

    def __init__(self, s, kume=24, sahte=False, etkin=None):
        self.r = np.random.default_rng(s)
        self.M = np.c_[V.birim(self.r.normal(size=(kume, 16))), V.birim(self.r.normal(size=(kume, 8)))]
        self.hedef, self.sahte, self.etkin = self.r.choice([-1., 1.], kume), sahte, etkin

    def devre(self):
        k = self.r.choice(len(self.M) if self.etkin is None else self.etkin, 48)
        x = self.M[k] + .05 * self.r.normal(size=(48, 24))
        x = np.c_[V.birim(x[:, :16]), V.birim(x[:, 16:])]
        return np.zeros(48), V.birim(self.r.normal(size=(48, 192))) * .3, x, k

    def sonuc(self, k, e):
        p = .3 * (e * self.hedef[k].reshape(16, 3)).sum(1) if not self.sahte else np.zeros(16)
        return np.where(self.r.random(16) < .5 + .5 * p, 1., -1.)

    def yasat(self, N, n):
        stok = np.full((16, 2), 5)
        for _ in range(n):
            m, z, x, k = self.devre()
            v = N.karar(m, z, x, stok)
            e = np.where(self.r.random((16, 3)) < .1, self.r.choice([-1., 1.], (16, 3)), np.where(v.reshape(16, 3) > 0, 1., -1.))
            N.ogren(m, z, x, e, self.sonuc(k, e))
        return N

    def dogru(self, oku):
        x = self.M
        return float(np.mean((oku(np.zeros(len(x)), np.zeros((len(x), 192)), x) > 0) == (self.hedef > 0)))


def dolu_ag(s=0, k=20, n=30):
    d = Kume(s)
    N = d.yasat(o.Buyur("YOK", merkez=d.M[:k]), n)
    return N.a, d


class Ag(unittest.TestCase):
    def test_geri_oynatma_ozdesligi(self):
        d, a = Kume(1), o.Ag(merkez=Kume(1).M[:10])
        b, c, B = a.kopya(), a.kopya(), []
        for _ in range(12):
            m, z, x, k = d.devre()
            e = d.r.choice([-1., 1.], (16, 3))
            B.append((m, z, x, e, d.sonuc(k, e)))
            a.ogren(*B[-1])
        b.geri_oynat(B), c.kur(B)
        for y in (b, c):
            self.assertLess(np.abs(a.w - y.w).max(), 1e-9)
            self.assertLess(np.abs(a.P - y.P).max(), 1e-9)

    def test_yeni_bag_karari_degistirmez_sonra_ogrenir(self):
        a, d = dolu_ag(2)
        m, z, x, k = d.devre()
        once = a.oku(m, z, x)
        a.ekle(d.M[20:24])
        np.testing.assert_array_equal(once, a.oku(m, z, x))
        for _ in range(10):
            m, z, x, k = d.devre()
            e = d.r.choice([-1., 1.], (16, 3))
            a.ogren(m, z, x, e, d.sonuc(k, e))
        self.assertGreater(np.abs(a.w[-4:]).min(), 1e-6)                          # ağırlık değişti
        b = a.kopya()
        b.w[-4:] = 0
        self.assertGreater(np.abs(a.oku(m, z, x) - b.oku(m, z, x)).max(), 1e-3)   # bağ ileri hesapta kullanılıyor

    def test_nan_durur(self):
        T = {"N": (np.array([np.nan, 1.]), np.zeros((2, 192)), np.zeros((2, 24)), np.array([True, False]))}
        with self.assertRaises(ValueError):
            V.puan(o.Ag().oku, T, "N")


class Budama(unittest.TestCase):
    def test_sinir_sayilari(self):
        a, _ = dolu_ag(3)
        for k in (0, 1, 20):                                                      # sıfır, bir, üst sınır
            b = a.kopya()
            ars = b.sustur(o.budama_sec(b, k, "KANIT", np.random.default_rng(0)))
            self.assertEqual((len(b.kid), len(ars["kid"]), len(b.w), b.P.shape), (20 - k, k, 212 - k, (212 - k,) * 2))
            b.geri_tak(ars)
            np.testing.assert_array_equal(b.kid, a.kid)
            np.testing.assert_array_equal(b.C, a.C)
            self.assertLess(max(np.abs(b.w - a.w).max(), np.abs(b.P - a.P).max()), 1e-10)
        self.assertEqual(len(o.budama_sec(a, 99, "KUCUK", None)), 20)             # istenen sayı mevcut bağı aşamaz

    def test_tekrar_ve_gecersiz(self):
        a, d = dolu_ag(4)
        ars = a.sustur(a.kid[:3].copy())
        with self.assertRaises(ValueError):
            a.sustur(ars["kid"])                                                  # zaten susturulmuş
        with self.assertRaises(ValueError):
            a.sustur(np.array([a.kid[0], a.kid[0]]))
        a.geri_tak(ars)
        with self.assertRaises(ValueError):
            a.geri_tak(ars)                                                       # ikinci kez ekleme
        with self.assertRaises(ValueError):
            a.ekle(d.M[:1], kid=a.kid[:1])
        y = a.ekle(d.M[:1])
        self.assertNotIn(int(y[0]), a.kid[:-1].tolist())

    def test_kosullama_tam_bayes(self):
        """Susturma, o bağlar baştan hiç olmasaydı öğrenilecek ağın aynısını verir."""
        d, a, B = Kume(5), o.Ag(merkez=Kume(5).M[:12]), []
        b = o.Ag(merkez=d.M[:8])
        for _ in range(15):
            m, z, x, k = d.devre()
            e = d.r.choice([-1., 1.], (16, 3))
            y = d.sonuc(k, e)
            a.ogren(m, z, x, e, y), b.ogren(m, z, x, e, y)
        a.sustur(np.arange(8, 12))
        self.assertLess(np.abs(a.w - b.w).max(), 1e-9)
        self.assertLess(np.abs(a.P - b.P).max(), 1e-9)

    def test_sonradan_canlandirma_zamani_geri_sarmaz(self):
        a, d = dolu_ag(6)
        eski = a.kopya()
        ars = a.sustur(a.kid[:6].copy())
        w0 = a.w.copy()
        d.yasat(type("N", (), {"karar": lambda s, m, z, x, k: a.oku(m, z, x), "ogren": lambda s, *v: a.ogren(*v)})(), 6)
        fark = a.w - w0
        a.geri_tak(ars)
        R = np.setdiff1d(np.arange(len(a.w)), a.yer(ars["kid"]))
        np.testing.assert_allclose(a.w[R] - eski.w[R], fark, atol=1e-10)          # aradaki öğrenme korunur
        self.assertGreater(np.abs(fark).max(), 1e-4)

    def test_kritik_nadir_bag(self):
        """Nadir küme uzun süre görülmez. Kanıt ölçütü onun bağlarını tutar; son kullanım ölçütü siler. Yanlış silinen arşivden döner."""
        d = Kume(7, 24)
        N = o.Buyur("YOK", merkez=d.M)
        d.yasat(N, 60)
        nadir = np.arange(4)
        d.etkin = np.arange(4, 24)
        d.yasat(N, 40)
        F = np.array([1e-9 if i < 4 else 1. for i in range(24)])
        kan, kul = o.budama_sec(N.a, 4, "KANIT", None), o.budama_sec(N.a, 4, "KULLANIM", None, F)
        np.testing.assert_array_equal(kul, nadir)
        self.assertLess(len(np.intersect1d(kan, nadir)), 3)
        m = np.zeros(4)
        dogru = lambda a: float(np.mean((a.oku(m, np.zeros((4, 192)), d.M[:4]) > 0) == (d.hedef[:4] > 0)))
        b = N.a.kopya()
        once = dogru(b)
        ars = b.sustur(kul)
        self.assertLess(np.abs(b.oku(m, np.zeros((4, 192)), d.M[:4])).max(), .5 * np.abs(N.a.oku(m, np.zeros((4, 192)), d.M[:4])).max())
        b.geri_tak(ars)
        self.assertEqual(dogru(b), once)

    def test_yanlis_susturma_kendi_kanitiyla_doner(self):
        """Bütün kümeler görülürken yararlı bağlar arşive atılırsa bakım yeni deneyimle geri takar."""
        d = Kume(8, 12)
        N = d.yasat(o.Buyur("YOK", merkez=d.M, son_buyume=0, bakim="ONERI"), 0)
        N.en_az = 99
        d.yasat(N, 60)
        N.arsiv.append(N.a.sustur(N.a.kid[:8].copy()))
        d.yasat(N, 40)
        self.assertIn("dondu", [x["tur"] for x in N.olay])
        self.assertEqual(len(N.a.kid), 12)

    def test_plan_esitligi(self):
        d = Kume(9, 24)
        A = o.Buyur("YOK", merkez=d.M, son_buyume=5, bakim="ONERI")
        A.en_az, A.grup = 4, 5
        d.yasat(A, 60)
        plan = {x["devre"]: x["bag"] for x in A.olay if x["tur"] == "sustu"}
        self.assertTrue(plan)
        for k in ("RASTGELE", "KUCUK", "KULLANIM"):
            B = Kume(9, 24).yasat(o.Buyur("YOK", merkez=d.M, son_buyume=5, bakim=k, plan=plan), 60)
            self.assertEqual(sum(len(a["kid"]) for a in B.arsiv), sum(plan.values()))
            self.assertEqual([x["devre"] for x in B.olay], list(plan))


class Buyume(unittest.TestCase):
    P = dict(demet=16, en_cok=2, A=2.5, geri=3., ara=2)

    def test_gercek_yapi_kabul_sahte_ret(self):
        kab, sahte, kazanc = 0, 0, []
        for s in range(8):
            d = Kume(20 + s)
            N, Y = d.yasat(o.Buyur("ONAY", **self.P), 70), Kume(20 + s)
            Y.yasat(Y0 := o.Buyur("YOK"), 70)
            kab += len(N.a.kid) > 0
            kazanc.append(d.dogru(N.oku) - Y.dogru(Y0.oku))
            F = Kume(20 + s, sahte=True).yasat(o.Buyur("ONAY", **self.P), 70)      # sonuç rastgele: her örüntü sahte korelasyondur
            sahte += len(F.a.kid) > 0
        self.assertGreaterEqual(kab, 7)
        self.assertLessEqual(sahte, 1)
        self.assertGreater(np.mean(kazanc), .15)

    def test_pencereler_ayri(self):
        """Doğrulama puanı yalnız aday kurulduktan sonraki devrelerden gelir; aday merkezleri önceki kayıttandır."""
        d, N = Kume(30), o.Buyur("ONAY", **self.P)
        d.yasat(N, 16)
        self.assertIsNotNone(N.d)
        self.assertEqual((N.d["L"], N.d["D"], len(N.B)), (0., [], 16))
        gecmis = np.concatenate([b[2] for b in N.B])
        yeni = N.d["a"].C[len(N.a.C):]
        self.assertTrue(all((gecmis == c).all(1).any() for c in yeni))
        a, b = N.a.kopya(), N.d["a"].kopya()
        m, z, x, k = d.devre()
        stok = np.random.default_rng(0).integers(1, 10, (16, 2))
        N.karar(m, z, x, stok)
        g = N.d["grup"]
        self.assertEqual(int(g.sum()), 8)
        e = d.r.choice([-1., 1.], (16, 3))
        y = d.sonuc(k, e)
        N.ogren(m, z, x, e, y)
        self.assertAlmostEqual(N.d["L"], b.ongoru(m, z, x, e, y) - a.ongoru(m, z, x, e, y), 12)   # önce tahmin, sonra öğrenme

    def test_grup_atamasi_eslenik(self):
        d, N = Kume(31), o.Buyur("ONAY", **self.P)
        d.yasat(N, 16)
        stok = np.random.default_rng(1).integers(1, 10, (16, 2))
        top, sec = [], np.zeros(16)
        for _ in range(400):
            m, z, x, _k = d.devre()
            v = N.karar(m, z, x, stok)
            g = N.d["grup"]
            sec += g
            top.append(stok[g].min(1).mean() - stok[~g].min(1).mean())
            h = np.repeat(g, 3)
            np.testing.assert_array_equal(v[~h], N.a.oku(m, z, x)[~h])
            np.testing.assert_array_equal(v[h], N.d["a"].oku(m, z, x)[h])
        self.assertLess(abs(np.mean(top)), .06)
        self.assertLess(np.abs(sec / 400 - .5).max(), .1)

    def test_rastgele_butce_ve_ret_silinir(self):
        d = Kume(32)
        N = d.yasat(o.Buyur("ONAY", **self.P), 70)
        z = [x["devre"] for x in N.olay if x["tur"] == "kabul"]
        R = Kume(32).yasat(o.Buyur("RAST", demet=16, zaman=z), 70)
        self.assertEqual((len(R.a.kid), [x["devre"] for x in R.olay]), (len(N.a.kid), z))
        F = Kume(33, sahte=True).yasat(o.Buyur("ONAY", **self.P), 70)
        self.assertGreater(F.dogan, 0)
        self.assertEqual(F.a.C.shape[0] + 192, len(F.a.w))
        self.assertEqual(sum(x["bag"] for x in F.olay if x["tur"] == "ret") + len(F.a.kid) + (16 if F.d else 0), F.dogan)

    def test_hic_tetiklenmeyen(self):
        N = Kume(34).yasat(o.Buyur("ONAY", bas=10 ** 6, **self.P), 30)
        Y = Kume(34).yasat(o.Buyur("YOK"), 30)
        self.assertEqual((N.dogan, N.olay), (0, []))
        np.testing.assert_array_equal(N.a.w, Y.a.w)


class Aktarim(unittest.TestCase):
    def kos(self, kip, plan=None, n=25, okunur=True):
        return Kume(40).yasat(o.Aktaran(kip, okunur, plan), n)

    def test_toplam_korunur_iz_silinir(self):
        N = self.kos("ONERI")
        self.assertLess(N.ozdes, 1e-14)
        self.assertGreater(sum(N.devir), 0)
        d = Kume(41)
        m, z, x, k = d.devre()
        np.testing.assert_allclose(N.a.oku(m, z, x), N.kalici(m, z, x) + z @ N.a.f, atol=1e-12)
        w = N.a.w.copy()
        kal = N.kalici(m, z, x)
        N.a.f[:] = 0
        np.testing.assert_array_equal(N.a.oku(m, z, x), kal)
        np.testing.assert_array_equal(N.a.w, w)

    def test_kapali_ve_dogrudan(self):
        K, G = self.kos("KAPALI"), self.kos("DOGRUDAN")
        self.assertEqual(float(np.abs(K.a.w).max()), 0.)
        self.assertLess(np.abs(K.a.f - G.a.w).max(), 1e-10)                       # canlı toplam aynı, yalnız yer farklı
        self.assertEqual(float(np.abs(G.a.f).max()), 0.)

    def test_secimsiz_ayni_buyukluk(self):
        N = self.kos("ONERI")
        S = self.kos("SECIMSIZ", N.devir)
        self.assertAlmostEqual(sum(S.devir) + S.borc, sum(N.devir), 9)

    def test_ayni_olay_kanit_sayilmaz(self):
        """İlk devrede iz boştur: aynı devrenin sonucu kendi önerisini doğrulayamaz."""
        N = self.kos("ONERI", n=1)
        self.assertEqual((N.kanit, N.devir), ([0.], [0.]))
        self.assertGreater(np.abs(N.a.f).max(), 0)

    def test_ters_kanit_azaltir(self):
        d, N = Kume(42), o.Aktaran("ONERI")
        r = np.random.default_rng(0)
        z, m, x = V.birim(r.normal(size=(48, 192))), np.zeros(48), np.zeros((48, 24))
        e = np.ones((16, 3))
        N.ogren(m, z, x, e, np.ones(16))
        f, E = np.linalg.norm(N.a.f), N.E
        g = N.a.f.copy()
        X = N.a.gozlem(z, x, e)
        N.ogren(m, z, x, e, -np.ones(16))
        self.assertLess(N.E, E)
        self.assertEqual(N.devir[-1], 0.)
        self.assertGreater(float((X @ g).mean()), float((X @ (N.a.w + N.a.f)).mean()))


class Kapi(unittest.TestCase):
    def akis(self, D_, n, degis=None, gur=False, s=50):
        d = Kume(s, 8)
        N = d.yasat(o.Buyur("YOK", merkez=d.M), 60)
        a, ort = N.a, 0.
        for i in range(n):
            if i == degis:
                d.hedef = -d.hedef
            m, z, x, k = d.devre()
            e = np.where(a.oku(m, z, x).reshape(16, 3) > 0, 1., -1.)
            y = d.sonuc(k, e) if not gur else d.r.choice([-1., 1.], 16)
            D_.gor(a, m, z, z, x, np.ones((16, 3)), e, y, ort)
        return D_

    def test_degisim_yakalanir_sabit_sessiz(self):
        v = [self.akis(o.Dedektor("YON", 12, 3., .05), 40, s=50 + i).alarm for i in range(6)]
        w = [self.akis(o.Dedektor("YON", 12, 3., .05), 40, 10, s=50 + i).alarm for i in range(6)]
        self.assertLessEqual(sum(bool(a) for a in v), 1)
        self.assertGreaterEqual(sum(any(b >= 10 for b in a) for a in w), 5)

    def test_basarisizlik_guven_tuzagi(self):
        """Bilerek kurulan hata: güven ölçeği kapatılınca dedektör, yalnız gürültü artışını değişim sanır."""
        n = [sum(bool(self.akis(o.Dedektor("YON", 12, 3., .05, olcek=k), 40, gur=True, s=70 + i).alarm) for i in range(8)) for k in (True, False)]
        self.assertGreaterEqual(n[1], n[0] + 3)

    def test_sure_dedektorden_ayri(self):
        a, b = [self.akis(o.Dedektor("PLAN", s, plan=(5,)), 0) for s in (12, 48)]
        for D_, s in ((a, 12), (b, 48)):
            ag, acik = o.Ag(), []
            for i in range(80):
                acik.append(D_.acik())
                D_.gor(ag, *[np.zeros((48, 192))] * 3, np.zeros((48, 24)), np.ones((16, 3)), np.ones((16, 3)), np.ones(16), 0.)
            self.assertEqual((sum(acik), acik.index(True)), (s, 6))

    def test_hic_acilmayan(self):
        self.assertFalse(self.akis(o.Dedektor("YOK", 48), 20, 5).acik())
        self.assertEqual(o.Dedektor("YOK", 48).alarm, [])

    def test_test010_kapisi_ayni(self):
        d, r = Kume(55), np.random.default_rng(1)
        for tur in ("SABIT", "UYAR"):
            g, D_, a = t10.Gate(tur == "UYAR"), o.Dedektor(tur, 48), o.Ag()
            for i in range(30):
                m, z, x, k = d.devre()
                e, y, h = r.choice([-1., 1.], (16, 3)), r.choice([-1., 1.], 16), z[:, :48]
                g.see((y - .1)[:, None] * e, h, m + .1)
                D_.gor(a, m + .1, h, z, x, np.ones((16, 3)), e, y, .1)
            self.assertEqual([s[0] for s in g.stats], D_.kayit)


class Akis(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.ok = V.Okur(sahte_ag(), 431)

    def test_etiket_sizintisi(self):
        """Gizli kural, gürültü ve geçici tersleme öğrencinin gördüğü hiçbir diziyi değiştirmez; öğrenme arayüzünde bu alanlar yoktur."""
        g = dict(okur=self.ok, t=431, tohum=5, sira=61, ortam="N", tur=64)
        a = V.bolum(**g)
        for kw in (dict(kural="UYUM"), dict(gurultu=(.55, .45)), dict(ters=(1, 2)), dict(kural="UYUM", gurultu=(.6, .4), an=2)):
            b = V.bolum(**g, **kw)
            for k in ("D", "m", "h", "z", "x", "iz", "kesif", "U"):
                np.testing.assert_array_equal(a[k], b[k])
            self.assertTrue(any((a[k] != b[k]).any() for k in ("u", "v")))
        b = V.bolum(**g, kural="UYUM", gurultu=(.6, .4), an=2)
        for k in ("u", "v"):
            np.testing.assert_array_equal(a[k][:2], b[k][:2])
        for s in (o.Buyur, o.Aktaran, o.Ag):
            self.assertEqual(list(inspect.signature(s.ogren).parameters)[1:], ["m", "z", "x", "e", "y"])
        self.assertEqual(list(inspect.signature(o.Dedektor.gor).parameters)[1:], ["a", "m", "h", "z", "x", "iz", "e", "y", "ort"])
        kod = (Path(o.__file__)).read_text()
        for yasak in ("hedef6", "._dogru", "tekil_teslim", "denetci", "bolum(", "olcu("):
            self.assertFalse(yasak in kod, yasak)

    def test_gelecek_degismez(self):
        """Gelecek devrelerin sonucu değişince önceki kararlar değişmez."""
        def kos(ters):
            b = V.bolum(self.ok, 431, 6, 60, "O", 320, ters=ters)
            N, cv, c = o.Buyur("ONAY", **Buyume.P), t10.q.q6.Cevre6(16), []
            for r in range(20):
                a = V.sec(b, r, N.karar(b["m"][r], b["z"][r], b["x"][r], cv.stok))
                c.append(a)
                y, _ = V.yasat(cv, b, r, "A", a)
                N.ogren(b["m"][r], b["z"][r], b["x"][r], 2. * a - 1, y)
            return np.array(c)
        x, y = kos(()), kos((17, 18, 19))
        np.testing.assert_array_equal(x[:18], y[:18])

    def test_onekler_ayri(self):
        T = V.olcu(self.ok, 431, "A", V.TOHUM)
        E, S = set(t10.q.bolme()["egitim"].tolist()), set(t10.q.bolme()["sinama"].tolist())
        self.assertFalse(E & S)
        for i, e in enumerate("ON"):
            b = V.bolum(self.ok, 431, 7, 60 + i, e, 256)
            self.assertTrue(set(np.unique(b["kaynak_id"]).tolist()) <= E)
        self.assertEqual({k: len(v[0]) for k, v in T.items()}, {"N": 64 * len(S), "U": 64 * len(S), "O": 32 * len(S)})
        # aynı işaretlerin iki kuralı gerçekten farklı
        self.assertGreater(float(np.mean(T["N"][3] != T["U"][3])), .3)

    def test_ortak_rastgelelik_ve_ilk_karar(self):
        S = [V.bolum(self.ok, 431, 8, 60, "O", 64)]
        ilk, e = set(), []
        for N in (o.Buyur("YOK"), o.Buyur("ONAY", **Buyume.P), o.Aktaran("ONERI"), D.T10Kol("ACIK")):
            e.append(D.oyna(N, S, "A", ilk=ilk))
        self.assertEqual(len(ilk), 1)
        x, y = [D.oyna(o.Buyur("ONAY", **Buyume.P), S, "A") for _ in range(2)]
        self.assertEqual(x, y)

    def test_stok_ve_olum(self):
        cv, b = t10.q.q6.Cevre6(16), V.bolum(self.ok, 431, 9, 60, "O", 256)
        n = 0
        for r in range(16):
            y, k = V.yasat(cv, b, r, "A", 1 - (t10.q.q6.hedef6(b["v"][r], "A") == 1).astype(int).reshape(16, 3))   # hep yanlış: ölüm ve doğum görülmeli
            n += k
            self.assertTrue(((cv.stok >= 1) & (cv.stok <= 10)).all())
        self.assertGreater(n, 0)
        self.assertEqual(int(cv.dogum.sum()), n)

    def test_tohumlar(self):
        s = [D.tohum(m, a, t, p) for m in (1, 2, 3, 4) for a in V.KOPYALAR for t in (0, 1, 2) for p in (0, 1, 2)]
        self.assertEqual(len(set(s)), len(s) // 2)                                # A ve B aynı olayları paylaşır
        self.assertTrue(all(v < 220000 and not 110971 <= v < 111000 for v in s))

    def test_temiz_surec_ve_kayit(self):
        T = V.olcu(self.ok, 431, "A", V.TOHUM)
        w = np.random.default_rng(3).normal(size=192)
        self.assertEqual(D.temiz_surec(self.ok, 431, "A", w, T), V.puan(lambda m, z, x: m + z @ w, T, "N"))
        a, d = dolu_ag(60)
        ars = a.sustur(a.kid[2:7].copy())
        z = {}
        D.sakla(z, "K", a, True, [ars])
        z = t10.q.npz_oku(t10.q.npz_bayt({k: np.asarray(v) for k, v in z.items()}))
        b, r = D.kur_durum(z, "K")
        np.testing.assert_array_equal(a.w, b.w)
        self.assertLess(np.abs(a.P - b.P).max(), 1e-14)
        a.geri_tak(ars), b.geri_tak(r[0])
        m, zz, x, _ = d.devre()
        np.testing.assert_allclose(a.oku(m, zz, x), b.oku(m, zz, x), atol=1e-12)


class Hukum(unittest.TestCase):
    def test_kurallar(self):
        import rapor as R
        g = lambda v, s, y: dict(R.ol("x", {(a, t): v[i // 2] for i, a in enumerate(V.KOPYALAR) for t in (0, 1, 2)}, s, y), farkmi=True)
        self.assertEqual(R.hukum([g((3, 3, 3), 2, 1)], [], []), "desteklendi")
        self.assertEqual(R.hukum([g((1, 0, 1), 2, 1)], [], []), "olumsuz")
        self.assertEqual(R.hukum([g((0, 2, 3), 2, 1)], [], []), "belirsiz")
        self.assertEqual(R.hukum([g((3, 3, 3), 2, 1)], [], [g((-3, -3, -3), -2, 1)]), "belirsiz")
        self.assertEqual(R.hukum([g((3, 3, 3), 2, 1)], [], [], False), "geçersiz")
        self.assertEqual(R.hukum([g((3, None, 3), 2, 1)], [], []), "belirsiz")
        self.assertEqual(R.hukum([g((12, -1, -1), 2, 1)], [], []), "belirsiz")    # yön yalnız bir kökende olumlu


if __name__ == "__main__":
    unittest.main(verbosity=1)

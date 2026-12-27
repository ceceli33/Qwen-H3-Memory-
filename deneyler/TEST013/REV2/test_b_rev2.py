"""TEST013 REV2. Doğum zamanı, kapasite ve bağımsız doğrulama. Drive gerekmez."""
import unittest
from unittest.mock import patch
from test_mekanizma import OG, bolum, hat, np


class DogumRev2(unittest.TestCase):
    def test_az_aday_tam_kapasite(self):
        h = hat(24, kapi=False, uyku="DOGRUDAN")
        asli = OG.secim

        def az(a, H, k, r, kural, tipler):
            return asli(a, H, 3, r, "RASTGELE", tipler)

        with patch.object(OG, "secim", az):
            h.yasa(bolum(2, 8))
        self.assertEqual(h.N.say["dogan"], 3)
        self.assertEqual(len(h.N.k.kid), 24)
        self.assertEqual(len(set(h.N.k.kid) & set(h.N.deneme["a"].kid)), 21)
        self.assertEqual(h.N.H[3].shape[1], len(h.N.k.w))

    def test_yalniz_yeni_kanit(self):
        h = hat(24, kapi=False, uyku="DOGRUDAN", yapi="RASTGELE")
        b = bolum(6, 16)
        with patch.object(h.N, "ayir", lambda: (h.N.Q[:-1], h.N.Q[-1:])):
            h.yasa(b, 0, 8)
        self.assertEqual(h.N.Q[0]["no"], 7)
        d = h.N.deneme
        self.assertEqual(d["t"], 0)
        h.yasa(b, 8, 9)
        self.assertEqual(d["t"], 1)
        q = h.N.Q[-1]
        fark = h.N.k.ongoru(*h.N.satir(h.N.k, q)) - d["a"].ongoru(*h.N.satir(d["a"], q))
        self.assertAlmostEqual(fark, d["L"], places=11)
        # Gecikmiş bir geçmiş kaydını işlemek, doğum sonrası deneme sayısını artırmaz.
        h.yasa(b, 9, 16)
        self.assertEqual(h.N.say["yazilan"], 16)
        self.assertEqual(d["t"], 8)

    def test_es_tur_ve_ayni_silme(self):
        k = hat(24, kapi=False, uyku="DOGRUDAN")
        t = hat(24, kapi=False, uyku="DOGRUDAN", yapi="TUR_ESIT")
        k.N.GRUP = t.N.GRUP = 8
        b = bolum(7, 8)
        k.yasa(b)
        adet = k.N.say["dogan"]
        self.assertGreater(adet, 0)
        t.N.ayar.update(plan_yapi={"8": adet}, tipler=k.N.k.G[-adet:].tolist())
        t.yasa(b)
        np.testing.assert_array_equal(t.N.k.G, k.N.k.G)
        np.testing.assert_array_equal(t.N.k.kid, k.N.k.kid)
        self.assertFalse(np.array_equal(t.N.k.C[-adet:], k.N.k.C[-adet:]))


if __name__ == "__main__":
    unittest.main()

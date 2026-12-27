"""REV2 için ek teslim kontrolleri. Drive gerekmez."""
import json
from pathlib import Path
import unittest

from test_mekanizma import D, RP, V, np, hat, bolum, OKUR
import denetle


class Teslim(unittest.TestCase):
    def test_sozlesme_dosya_ve_kod(self):
        self.assertEqual(json.loads(Path(__file__).with_name('SOZLESME.json').read_text()), RP.K)

    def test_kotu_koken_olum(self):
        d = {(a,z): float(i) for i,n in enumerate(V.KOKENLER) for a in (f"{n}_A", f"{n}_B") for z in (0,1)}
        self.assertEqual(RP.ol("ölüm",d,.5,-1)["en_kotu"],2.)

    def test_ayri_surec_paketinde_hazir_isaret_yok(self):
        k = type("K", (), {"a": "431_A", "d": "A", "t": 431, "ok":OKUR})()
        data = D.olay_paketi(k,bolum(11,5),2,None)
        self.assertEqual(set(x[5:] for x in data if x.startswith("olay/")), {"D","U","v","u","kesif"})
        self.assertEqual(len(data["olay/D"]), 3)

    def test_ham_okuma_kesmede_ayni(self):
        b=bolum(111,8)
        ok=D.DevreOkuru(OKUR)
        m,_,z,x=ok.oku(b["D"][3:], b["U"][3:].ravel())
        for ad, val in zip("mzx", (m,z,x)):
            np.testing.assert_array_equal(val.reshape(b[ad][3:].shape), b[ad][3:])

    def test_devam_bozulmasi_reddedilir(self):
        d=dict(tam_durum_esit=True,tam_durum_ozeti="0"*64,ayrik_fark=0,okuyucu_fark=0.,surekli_fark=0.,son_panel_fark=0.,izsiz_panel_fark=0.)
        denetle.durum(d)
        for ad in d:
            with self.assertRaises(ValueError):
                denetle.durum({**d,ad:False if ad=="tam_durum_esit" else "x" if ad=="tam_durum_ozeti" else 0.001})


if __name__ == "__main__":
    unittest.main()

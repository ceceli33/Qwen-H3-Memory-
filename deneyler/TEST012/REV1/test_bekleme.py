"""Temiz dalın beklemesi gürültülü üç daldan hesaplanan farkı etkilememeli."""
import json
import unittest
from pathlib import Path
from dogrula import bekleme


class Bekleme(unittest.TestCase):
    def test_temiz_dal_haric(self):
        veri = json.loads(Path(__file__).with_name("sonuc.json").read_text(encoding="utf-8"))
        c = veri["C_akis"]
        for kol in ("GUVEN", "ODUL"):
            once = bekleme(c, kol)
            c[kol]["degisim_80"]["bekleme_toplami"] = [1e8, 1e8, 1e8]
            self.assertEqual(once, bekleme(c, kol))

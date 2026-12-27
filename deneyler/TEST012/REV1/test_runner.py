"""Yürütücü sınamaları. Bütün dosyalar geçici dizine yazılır; deney yerine küçük bir taklit kullanılır."""
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

TAKLIT = '''
import io, numpy as np, os, time
JOBS = ['M1_A', 'M1_B', 'M2_A', 'Z_sure']
def hazirla(proje):
    b = (proje / 'kaynak.bin').read_bytes()
    if b[:3] != b'abc':
        raise ValueError('kaynak bozuk')
    return {'deneme': b}
def kos(ad, veri):
    if ad == os.getenv('KES'):
        raise KeyboardInterrupt
    if ad == os.getenv('BEKLE'):
        print('BASLADI', flush=True); time.sleep(60)
    if ad == os.getenv('DEGIS'):
        open(os.environ['KAYNAK'], 'wb').write(b'abc degisti')
    os.write(1, ('IS=' + ad + ' ' + str(__import__('multiprocessing').parent_process() is None) + chr(10)).encode())      # iki işçinin satırları karışmasın
    s = io.BytesIO()
    np.savez(s, a=np.array([np.nan if ad == os.getenv('NAN') else 1.]))
    return {'ad': ad}, s.getvalue()
def rapor(sonuc, sure, korundu):
    return {'TEST012.json': repr(sorted(sonuc)).encode(), 'rapor.md': b'Bitti.', 'acik/ozet.json': b'{}'}
'''


class Kosu(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.kok = Path(tmp.name)
        self.src = self.kok / "src"
        self.src.mkdir()
        self.komut = self.src / "calistir.py"
        shutil.copy(Path(__file__).parent / "src" / "calistir.py", self.komut)
        (self.src / "deney.py").write_text(TAKLIT)
        (self.kok / "kaynak.bin").write_bytes(b"abc")
        self.taban = self.kok / "TEST012/gercek/REV1"

    def kom(self, alt=None):
        return [sys.executable, "-u", str(self.komut), str(self.kok), str(alt or self.taban)]

    def calis(self, code=0, alt=None, **e):
        r = subprocess.run(self.kom(alt), text=True, capture_output=True, env={**os.environ, **e})
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        self.cikti = r.stdout
        L = [a[3:].split() for a in r.stdout.splitlines() if a.startswith("IS=")]
        self.ana = {a: b == "True" for a, b in L}                    # aşama ana süreçte mi koştu
        self.assertTrue(not L or [a for a, _ in L if a == "Z_sure"] in ([], [L[-1][0]]))       # süre ölçümü en son
        return sorted(a for a, _ in L)

    @property
    def c(self):
        return sorted(self.taban.iterdir(), key=lambda p: p.stat().st_mtime)[-1]

    def test_tam_ve_tekrar(self):
        self.assertEqual(self.calis(), ["M1_A", "M1_B", "M2_A", "Z_sure"])
        self.assertTrue(self.ana["Z_sure"])                                  # süre ölçümü başka işçi çalışmazken yapılır
        self.assertEqual(self.calis(), [])
        t = json.loads((self.c / "TAMAM.json").read_text())
        self.assertEqual((t["asama"], t["kaynaklar_korundu"], set(t["ozetler"])), (4, True, {"TEST012.json", "rapor.md", "acik/ozet.json"}))
        (self.c / "rapor.md").unlink()
        self.assertEqual(self.calis(), [])
        self.assertEqual((self.c / "rapor.md").read_text(), "Bitti.")
        self.assertFalse(list(self.c.rglob("*.tmp")))

    def test_bozuk_ve_kesik_kayit(self):
        self.calis()
        (self.c / "ozel/M1_A.npz").write_bytes(b"eksik")
        b = (self.c / "birimler/M2_A.json").read_bytes()
        (self.c / "birimler/M2_A.json").write_bytes(b[:len(b) // 2])
        self.assertEqual(self.calis(), ["M1_A", "M2_A"])

    def kalanlar(self):
        return sorted({"M1_A", "M1_B", "M2_A", "Z_sure"} - {p.stem for p in (self.c / "birimler").glob("*.json")})

    def test_kesinti(self):
        self.calis(130, KES="M1_B")
        self.assertFalse((self.c / "kilit").exists() or (self.c / "TAMAM.json").exists())
        k = self.kalanlar()
        self.assertIn("M1_B", k)
        self.assertEqual(self.calis(), k)

    def test_yarisan_oturum_ve_olduren_kopma(self):
        p = subprocess.Popen(self.kom(), text=True, stdout=subprocess.PIPE, env={**os.environ, "BEKLE": "M1_B"}, start_new_session=True)
        for s in p.stdout:
            if s.startswith("BASLADI"):
                break
        self.calis(1)                                                # ikinci oturum yazamaz
        self.assertIn("Başka bir TEST012 oturumu", self.cikti)
        t = time.time()
        p.send_signal(signal.SIGKILL)                                # Colab bağlantısı kilit bırakmadan ölür
        p.stdout.read(), p.stdout.close(), p.wait()                  # işçi de kısa sürede kendiliğinden kapanır
        self.assertLess(time.time() - t, 10)
        k = self.c / "kilit"
        self.assertTrue(k.exists())
        self.calis(1)
        os.utime(k, (time.time() - 500,) * 2)                        # eski kilit kurtarılır
        n = self.kalanlar()
        self.assertEqual(self.calis(), n)
        self.assertFalse(k.exists())

    def test_durdurunca_isci_kalmaz(self):
        """Durdurma isteği farklı anlarda gelir; hiçbirinde yutulmaz. İkinci istek temizliği bölmez."""
        dis = tempfile.TemporaryDirectory()
        self.addCleanup(dis.cleanup)
        for i in range(8):
            alt = Path(dis.name) / str(i)
            p = subprocess.Popen(self.kom(alt), text=True, stdout=subprocess.PIPE, env={**os.environ, "BEKLE": "M1_B"}, start_new_session=True)
            for s in p.stdout:
                if s.startswith("BASLADI"):
                    break
            time.sleep(.004 * i)
            t = time.time()
            p.send_signal(signal.SIGINT)
            p.send_signal(signal.SIGINT)
            p.stdout.read(), p.stdout.close()
            self.assertEqual(p.wait(), 130)
            self.assertLess(time.time() - t, 10)
            self.assertFalse(list(alt.glob("*/kilit")))
            with self.assertRaises(ProcessLookupError):
                os.killpg(p.pid, 0)

    def test_yol(self):
        for h in ("TEST011/gercek/REV1", "TEST012/teslim_REV1", "TEST012"):
            self.calis(1, self.kok / h)
            self.assertFalse((self.kok / h / "kimlik.json").exists())
        d = self.kok / "bag"
        d.symlink_to(self.kok / "TEST011")
        self.calis(1, d)

    def test_surum_kaynak_degisimi_ayrik(self):
        self.calis()
        a = self.c
        eski = {p: p.read_bytes() for p in a.rglob("*") if p.is_file()}
        (self.src / "deney.py").write_text(TAKLIT + "\n")
        self.assertEqual(len(self.calis()), 4)
        (self.kok / "kaynak.bin").write_bytes(b"abc2")
        self.assertEqual(len(self.calis()), 4)
        self.assertEqual(len(list(self.taban.iterdir())), 3)
        self.assertEqual(eski, {p: p.read_bytes() for p in a.rglob("*") if p.is_file()})

    def test_bozuk_kaynak(self):
        (self.kok / "kaynak.bin").write_bytes(b"xyz")
        self.calis(1)
        self.assertFalse(self.taban.exists())

    def test_kosu_sirasinda_kaynak_degisirse(self):
        self.calis(1, DEGIS="M1_B", KAYNAK=str(self.kok / "kaynak.bin"))
        self.assertFalse((self.c / "TAMAM.json").exists())
        self.assertIn("kaynak değişti", self.cikti)

    def test_nan(self):
        self.calis(1, NAN="M1_B")
        self.assertFalse((self.c / "birimler/M1_B.json").exists())
        k = self.kalanlar()
        self.assertIn("M1_B", k)
        self.assertEqual(self.calis(), k)


if __name__ == "__main__":
    unittest.main()

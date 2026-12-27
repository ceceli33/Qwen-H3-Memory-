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
JOBS = ['M1_A', 'M1_B', 'Y_1', 'Y_2', 'Y_3', 'Z_sure']
BAGLI = {'Y_2': 'Y_1', 'Y_3': 'Y_2'}
def hazirla(proje):
    b = (proje / 'kaynak.bin').read_bytes()
    if b[:3] != b'abc':
        raise ValueError('kaynak bozuk')
    return {'deneme': b}
def ac(b):
    with np.load(io.BytesIO(b), allow_pickle=False) as z:
        return int(z['a'][0])
def kos(ad, veri, onceki=None):
    if ad == os.getenv('KES'):
        raise KeyboardInterrupt
    if ad == os.getenv('BEKLE'):
        print('BASLADI', flush=True); time.sleep(60)
    if ad == os.getenv('DEGIS'):
        open(os.environ['KAYNAK'], 'wb').write(b'abc degisti')
    assert (onceki is not None) == (ad in BAGLI)
    os.write(1, ('IS=' + ad + ' ' + str(__import__('multiprocessing').parent_process() is None) + chr(10)).encode())      # iki işçinin satırları karışmasın
    n = 1 + ac(onceki) if onceki else 1                              # yaşayan öğrenci: her parça öncekinin üstüne yaşar
    s = io.BytesIO()
    np.savez(s, a=np.array([np.nan if ad == os.getenv('NAN') else float(n)]), dolgu=np.zeros(int(os.getenv('DOLGU', '1'))))
    return {'ad': ad, 'n': n}, s.getvalue()
def son_denetim(S, ozel, veri):
    if os.getenv('DENETIM') == 'BOZ':
        raise ValueError('son kayıt sürdürülemedi')
    assert ac(ozel('Y_3')) == S['Y_3']['n'] == 3
    return {'son': 3}
def rapor(sonuc, sure, korundu, denetim):
    return {'TEST013.json': repr(sorted(sonuc)).encode(), 'rapor.md': b'Bitti.', 'devam_denetimi.json': repr(denetim).encode(), 'acik/ozet.json': b'{}'}
'''

HEP = ["M1_A", "M1_B", "Y_1", "Y_2", "Y_3", "Z_sure"]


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
        self.taban = self.kok / "TEST013/gercek/REV2"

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
        self.assertEqual(self.calis(), ["M1_A", "M1_B", "Y_1", "Y_2", "Y_3", "Z_sure"])
        self.assertTrue(self.ana["Z_sure"])                                  # süre ölçümü başka işçi çalışmazken yapılır
        self.assertEqual(self.calis(), [])
        t = json.loads((self.c / "TAMAM.json").read_text())
        self.assertEqual((t["asama"], t["kaynaklar_korundu"], set(t["ozetler"])), (6, True, {"TEST013.json", "rapor.md", "devam_denetimi.json", "acik/ozet.json"}))
        (self.c / "rapor.md").unlink()
        self.assertEqual(self.calis(), [])
        self.assertEqual((self.c / "rapor.md").read_text(), "Bitti.")
        self.assertFalse(list(self.c.rglob("*.tmp")))

    def test_bozuk_ve_kesik_kayit(self):
        self.calis()
        (self.c / "ozel/M1_A.npz").write_bytes(b"eksik")
        b = (self.c / "birimler/Y_2.json").read_bytes()
        (self.c / "birimler/Y_2.json").write_bytes(b[:len(b) // 2])
        self.assertEqual(self.calis(), ["M1_A", "Y_2"])

    def kalanlar(self):
        return sorted(set(HEP) - {p.stem for p in (self.c / "birimler").glob("*.json")})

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
        self.assertIn("Başka bir TEST013 oturumu", self.cikti)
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
        for h in ("TEST012/gercek/REV1", "TEST013/gercek/REV1", "TEST013/teslim_REV1", "TEST013/teslim_REV2", "TEST013"):
            self.calis(1, self.kok / h)
            self.assertFalse((self.kok / h / "kimlik.json").exists())
        d = self.kok / "bag"
        d.symlink_to(self.kok / "TEST012")
        self.calis(1, d)

    def test_surum_kaynak_degisimi_ayrik(self):
        self.calis()
        a = self.c
        eski = {p: p.read_bytes() for p in a.rglob("*") if p.is_file()}
        (self.src / "deney.py").write_text(TAKLIT + "\n")
        self.assertEqual(len(self.calis()), 6)
        (self.kok / "kaynak.bin").write_bytes(b"abc2")
        self.assertEqual(len(self.calis()), 6)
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

    def test_yasayan_ogrenci_son_saglam_parcadan_surer(self):
        """Parçalar sırayla koşar; sonuncusu bozulursa bir önceki kuşaktan yalnız o parça yeniden yaşanır, öğrenci ikinci kez öğrenmez."""
        self.calis(130, KES="Y_3")
        self.assertIn("Y_3", self.kalanlar())
        self.calis()
        (self.c / "ozel/Y_3.npz").write_bytes(b"yarim")
        self.assertEqual(self.calis(), ["Y_3"])
        self.assertEqual(json.loads((self.c / "birimler/Y_3.json").read_text())["icerik"]["olcum"]["n"], 3)
        for a in ("Y_2", "Y_3"):
            (self.c / "ozel" / (a + ".npz")).unlink()
        self.assertEqual(self.calis(), ["Y_2", "Y_3"])

    def test_son_kayit_sinanmadan_tamam_yok(self):
        self.calis(1, DENETIM="BOZ")
        self.assertFalse((self.c / "TAMAM.json").exists() or (self.c / "rapor.md").exists())
        self.assertEqual(self.calis(), [])                           # aşamalar korunur, yalnız denetim ve rapor yinelenir
        self.assertTrue((self.c / "TAMAM.json").exists())

    def test_basarisiz_yazma(self):
        """Disk yazımı yarıda kalırsa eksik dosya sağlam sayılmaz, geçici dosya kalmaz ve koşu aynı yerden sürer."""
        import resource
        r = subprocess.run(self.kom(), text=True, capture_output=True, env={**os.environ, "DOLGU": "40000"}, preexec_fn=lambda: (signal.signal(signal.SIGXFSZ, signal.SIG_IGN), resource.setrlimit(resource.RLIMIT_FSIZE, (100000, 100000))))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertFalse(list(self.c.rglob("*.tmp")) or list(self.c.glob("ozel/*")) or (self.c / "TAMAM.json").exists())
        self.assertEqual(self.calis(), HEP)

    def test_nan(self):
        self.calis(1, NAN="M1_B")
        self.assertFalse((self.c / "birimler/M1_B.json").exists())
        k = self.kalanlar()
        self.assertIn("M1_B", k)
        self.assertEqual(self.calis(), k)


if __name__ == "__main__":
    unittest.main()

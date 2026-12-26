"""Yerel yürütücü sınamaları. Tüm dosyalar geçici dizine yazılır."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

STUB = '''
import io, numpy as np, os
JOBS = ['1_A', '1_B', '2_A']
def hazirla(proje):
    return {'deneme': b'abc'}
def kos(ad, veri):
    if ad == os.getenv('KES'):
        raise KeyboardInterrupt
    print('IS='+ad,flush=True)
    s = io.BytesIO()
    np.savez(s, a=np.arange(5))
    return {'ad': ad}, s.getvalue()
def rapor(sonuc):
    return sonuc, 'Bitti.'
'''


class TestKos(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.kok = Path(tmp.name)
        self.komut = self.kok / 'calistir.py'
        shutil.copy(Path(__file__).parent / 'src' / 'calistir.py', self.komut)
        (self.kok / 'deney.py').write_text(STUB)
        self.c = self.kok / 'TEST010/gercek/REV1'

    def calis(self, code=0, alt=None, kes=''):
        r = subprocess.run([sys.executable, str(self.komut), str(self.kok), str(alt or self.c)],
                           text=True, capture_output=True, env={**os.environ,'KES':kes})
        self.assertEqual(r.returncode, code, r.stdout+r.stderr)
        return [a[3:] for a in r.stdout.splitlines() if a.startswith('IS=')]

    def test_tam(self):
        self.assertEqual(self.calis(), ['1_A','1_B','2_A'])
        self.assertEqual(self.calis(), [])
        self.assertEqual(json.loads((self.c/'TAMAM.json').read_text())['asama'],3)
        (self.c/'rapor.md').unlink()
        self.assertEqual(self.calis(), [])
        self.assertEqual((self.c/'rapor.md').read_text(), 'Bitti.')

    def test_bozuk(self):
        self.calis()
        (self.c/'ozel/1_A.npz').write_bytes(b'eksik')
        (self.c/'birimler/2_A.json').write_text('{}')
        self.assertEqual(self.calis(), ['1_A','2_A'])

    def test_kesinti(self):
        self.calis(130,kes='1_B')
        self.assertFalse((self.c/'kilit').exists())
        self.assertFalse((self.c/'TAMAM.json').exists())
        self.assertEqual(self.calis(), ['1_B','2_A'])

    def test_kilit(self):
        self.c.mkdir(parents=True)
        k = self.c/'kilit'
        k.write_text('aktif')
        self.calis(1)
        self.assertEqual(k.read_text(), 'aktif')
        os.utime(k,(time.time()-500,)*2)
        self.calis()
        self.assertFalse(k.exists())

    def test_yol(self):
        for hedef in [self.kok/'TEST009/REV2',self.kok/'TEST010/teslim_REV1']:
            self.calis(1,hedef)
            self.assertFalse(hedef.exists())

    def test_kod(self):
        self.calis()
        old = (self.c/'TAMAM.json').read_bytes()
        (self.kok/'deney.py').write_text(STUB+'\n')
        self.calis(1)
        self.assertEqual((self.c/'TAMAM.json').read_bytes(),old)


if __name__ == '__main__':
    unittest.main()

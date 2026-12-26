"""Yapay girdiyle yapılan kontroller, Drive veya deney ağı gerektirmez."""
from pathlib import Path
import unittest,sys
sys.path.insert(0,str(Path(__file__).parent/'src'))
import deney as d
import numpy as np
class TestMekanizma(unittest.TestCase):
    def setUp(self):
        r=np.random.default_rng(17)
        self.z=d.unit(r.normal(size=(48,192)))
        self.h=r.normal(size=(48,48))
        self.e=r.integers(0,2,(16,3))
        self.m=r.normal(size=48)
        self.y=r.choice([-1.,1.],16)
    def adim(self,net,r=0,match=False):
        net.update(self.z,self.h,self.m,self.e,np.ones((16,3)),self.y,r,match)
    def test_kapali(self):
        for k in ('SABIT','UYAR','DONUK'):
            a=d.Net(k,192)
            for i in range(4):self.adim(a,i)
            self.assertEqual(a.count,0)
            self.assertFalse(a.w.any())
    def test_iz(self):
        a=d.Net('IZ',192);b=d.Net('ACIK',192)
        self.adim(a);self.adim(b)
        self.assertTrue(np.array_equal(a.w,b.w))
        self.assertFalse(np.array_equal(a.read(self.m,self.z),a.read(self.m,self.z,True)))
        clean=a.read(self.m,self.z,True)
        a.f[:]=0
        np.testing.assert_array_equal(a.read(self.m,self.z),clean)
    def test_fren(self):
        a=d.Net('KORU',192);b=d.Net('KARISIK',192)
        for n in (a,b):
            n.imp=np.arange(192,dtype=float)
            self.adim(n)
        self.assertAlmostEqual(np.linalg.norm(a.w),np.linalg.norm(b.w),places=9)
        self.assertFalse(np.allclose(a.w,b.w))
    def test_esleme(self):
        a=d.Net('BUYU',192);b=d.Net('RAST',192)
        self.assertEqual(len(set(map(tuple,a.pool))),96)
        for i in range(32):
            self.adim(a,i); self.adim(b,i,i in a.when)
        self.assertLessEqual(len(a.ids),d.LIMIT)
        self.assertEqual(a.when,b.when)
        self.assertEqual(len(a.w),len(b.w))
    def test_ekleme(self):
        a=d.Net('BUYU',192)
        self.assertEqual(len(a.ids),0)
        x,y=a.pool[0]
        z=np.zeros_like(self.z);z[0,x]=z[0,y]=1
        m=a.read(self.m,z)
        for i in range(2):a.recruit(z,np.ones(48),i,False)
        self.assertEqual(a.ids,[0])
        np.testing.assert_array_equal(a.read(self.m,z),m)
    def test_kural(self):
        b=d.world(431,'UYUM',1,96)
        orij=d.q.q6.bolum_kur(431,d.NSEED+10,61,'N',96)
        for k in ('D','U','S','u','iz','kesif'):np.testing.assert_array_equal(b[k],orij[k])
        self.assertGreater((b['v']!=orij['v']).sum(),0)
    def test_gruplar(self):
        self.assertEqual(len(set(d.JOBS)),18)
        self.assertEqual(len(d.ARMS),11)
        self.assertEqual(len({d.schedule(a,'ILK') for a in d.COPIES}),3)
        self.assertEqual(set(d.q.bolme()['egitim']) & set(d.q.bolme()['sinama']),set())
    def test_sonuc_bekler(self):
        cv=d.q.q6.Cevre6(16)
        b=d.world(719,'ILK',0,16)
        cv.tur_ac(b['D'][0],b['U'][0],b['v'][0],'A',b['u'][0])
        with self.assertRaises(d.q.Durdur):cv.sonuc()
    def test_eksik(self):
        with self.assertRaises(ValueError):d.rapor({})
if __name__=='__main__':unittest.main()

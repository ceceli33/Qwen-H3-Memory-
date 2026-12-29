"""Tam dolu DKA1 halkası için yerel, tek yazıcılı işlem sınaması."""
import sys
import json
import zlib
from pathlib import Path
from struct import Struct
from dataclasses import dataclass, astuple
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'paket'))
from bellek import RelativeRing, extract
from denetle import tam_yukle, uyaran

N = 126
GERI_BILDIRIM, UYKU, GERI_AL = 1,2,3
BAS = Struct('<4sQ')
SATIR = Struct('<HIHbbII')
ISTEK = Struct('<BHIHIB')
CRC = Struct('<I')


def art(x, bit):
    if x >= (1<<bit)-1:
        raise OverflowError('Yeni ve bağımsız dönem gerekiyor')
    return x+1


@dataclass
class Durum:
    sahip: int
    nesil: int
    surum: int = 0
    deger: int = 1
    onceki: int = 0
    verilen: int = 0
    kullanilan: int = 0

    def kaydet(self):
        return SATIR.pack(*astuple(self))


class Depo:
    def __init__(self):
        self.avb = RelativeRing(4,N,(.65,.65))
        self.d = [None]*N
        self.sira = 0

    def ekle(self, sahip, x):
        if not 0 <= sahip <= 65535:
            raise ValueError('sahip')
        i = self.avb.total % N
        yeni = Durum(sahip,art(self.avb.total,32))
        sonraki = art(self.sira,64)
        # Üç devirde de saat bilerek aynı. Bu deneyde saat adres kimliği olamaz.
        self.avb.put(x,i)
        self.d[i] = yeni
        self.sira = sonraki
        return i

    def iste(self,i,tur):
        if tur not in (GERI_BILDIRIM,UYKU,GERI_AL) or not 0<=i<N:
            raise ValueError('istek')
        d = self.d[i]
        no = art(d.verilen,32)
        sonraki = art(self.sira,64)
        b = ISTEK.pack(i,d.sahip,d.nesil,d.surum,no,tur)
        d.verilen = no
        self.sira = sonraki
        return b

    def uygula(self,b,cevap=0,*,kontrol=False):
        # kontrol=True sadece nesil denetimi çıkarılmış deney kolu.
        if len(b)!=ISTEK.size:
            return 'bicim'
        i,sahip,nesil,surum,no,tur = ISTEK.unpack(b)
        if i>=N or tur not in (GERI_BILDIRIM,UYKU,GERI_AL):
            return 'bicim'
        d = self.d[i]
        if sahip!=d.sahip:
            return 'sahip'
        if not kontrol and nesil!=d.nesil:
            return 'nesil'
        if not d.kullanilan<no<=d.verilen:
            return 'sira'
        if surum!=d.surum:
            return 'surum'
        if tur==GERI_AL:
            if cevap!=0 or d.onceki==0:
                return 'yedek_yok'
            yeni, yedek = d.onceki, 0
        else:
            if cevap not in (-1,1):
                return 'isaret'
            yeni = cevap
            yedek = d.deger if yeni!=d.deger else d.onceki
        sv = art(d.surum,16)
        sonraki = art(self.sira,64)
        d.deger,d.onceki,d.surum,d.kullanilan = yeni,yedek,sv,no
        self.sira = sonraki
        return 'kabul'

    def kaydet(self):
        ham = BAS.pack(b'YS01',self.sira)+self.avb.dump()+b''.join(d.kaydet() for d in self.d)
        return ham+CRC.pack(zlib.crc32(ham))

    @classmethod
    def ac(cls,raw,beklenen):
        if len(raw)!=BAS.size+4096+N*SATIR.size+CRC.size:
            raise ValueError('boy')
        if CRC.unpack(raw[-4:])[0]!=zlib.crc32(raw[:-4]):
            raise ValueError('crc')
        sihir,sira = BAS.unpack_from(raw)
        if sihir!=b'YS01' or sira!=beklenen:
            raise ValueError('anlik durum sirasi')
        obj = cls()
        obj.sira = sira
        obj.avb = tam_yukle(raw[BAS.size:BAS.size+4096])
        n = obj.avb.total
        if obj.avb.cap!=N or n<N or sira<n:
            raise ValueError('tam dolu halka bekleniyor')
        obj.d = [Durum(*satir) for satir in SATIR.iter_unpack(raw[BAS.size+4096:-4])]
        for i,d in enumerate(obj.d):
            if d.nesil!=n-((n-1-i)%N) or d.deger not in (-1,1) or d.onceki not in (0,-d.deger):
                raise ValueError('yuva')
            if not d.surum<=d.kullanilan<=d.verilen or (d.surum==0)!=(d.kullanilan==0):
                raise ValueError('surum')
        return obj


def fark_yok(depo,b,cevap,neden):
    once = depo.kaydet()
    assert depo.uygula(b,cevap)==neden and depo.kaydet()==once


def bekle(hata,fonksiyon):
    try:
        fonksiyon()
    except hata:
        return 1
    raise AssertionError('Gerekli ret gerçekleşmedi')


def dene():
    if not __debug__:
        raise RuntimeError('Denetimsiz Python kipi desteklenmiyor')
    # Tam depoya önce A, sonra B, sonra tekrar aynı A yerleşir.
    x = [extract(*uyaran(115700+i)[:2]) for i in range(N)]
    depo = Depo()
    say = Counter()
    eski = []
    son = []
    turler = ('yanit','uyku','geri_al')
    for devir in range(3):
        for i in range(N):
            # i dışındaki hiçbir yuva el değiştirmemeli.
            diger = [(j,d.kaydet()) for j,d in enumerate(depo.d) if j!=i and d]
            assert depo.ekle(i+N if devir==1 else i,-x[i] if devir==1 else x[i])==i
            assert all(depo.d[j].kaydet()==v for j,v in diger)
            # Her sahibin sayacı yeniden başlar. A ve B aynı değere, yedeğe ve sürüme ulaşır.
            assert depo.uygula(depo.iste(i,GERI_BILDIRIM),-1)=='kabul'
            assert depo.uygula(depo.iste(i,UYKU),1)=='kabul'
            say['hazirlik_uyku_kabul']+=1
            bekleyen = [depo.iste(i,k) for k in (GERI_BILDIRIM,UYKU,GERI_AL)]
            if devir==0:
                eski.append(bekleyen)
                continue
            if devir==2:
                son.append(bekleyen[0])
            for ad,b,cevap in zip(turler,eski[i],(-1,-1,0)):
                neden = 'sahip' if devir==1 else 'nesil'
                fark_yok(depo,b,cevap,neden)
                say[neden+'_ret_'+ad]+=1
                if devir==2:
                    # Aday devreye tek farkla, bağımsız kopyadan başla.
                    kontrol = Depo.ac(depo.kaydet(),depo.sira)
                    assert kontrol.uygula(b,cevap,kontrol=True)=='kabul'
                    assert kontrol.d[i].deger==-1
                    say['nesilsiz_hatali_'+ad]+=1
        if devir==0:
            ilk = depo.kaydet()
            ilk_iz = bytes(depo.avb.data)
        # Tam dolu durumu yeniden aç. Bekleyen istekler çağıranda kalır.
        raw = depo.kaydet()
        depo = Depo.ac(raw,depo.sira)
        assert depo.kaydet()==raw
        say['yeniden_acma']+=1
    assert bytes(depo.avb.data)==ilk_iz
    assert depo.avb.total==3*N
    # Yeniden açıldıktan sonra da eski yanıt reddedilmeli.
    # Aynı yuvanın son neslinden gelen yasal isteği aynı koşullarda kabul et.
    for i,bekleyen in enumerate(eski):
        b = bekleyen[0]
        fark_yok(depo,b,-1,'nesil')
        say['yeniden_acma_sonrasi_gecikmis_ret']+=1
        simdi = Depo.ac(raw,depo.sira)
        guncel = son[i]
        assert simdi.uygula(guncel,-1)=='kabul' and simdi.d[i].deger==-1
        say['yeniden_acma_sonrasi_guncel_kabul']+=1
    # Geri alınan uyku kararı yalnız hedef adresi değiştirir.
    for i in range(N):
        diger = [d.kaydet() for d in depo.d]
        goruntu = depo.avb.dump()
        gecikmis = depo.iste(i,UYKU)
        assert depo.uygula(gecikmis,-1)=='kabul'
        say['yerel_uyku_kabul']+=1
        fark_yok(depo,gecikmis,-1,'sira')
        say['yinelenen_uyku_ret']+=1
        b = depo.iste(i,GERI_AL)
        eski_uyku = depo.iste(i,UYKU)
        assert depo.uygula(b)=='kabul' and depo.d[i].deger==1
        fark_yok(depo,eski_uyku,-1,'surum')
        fark_yok(depo,b,0,'sira')
        fark_yok(depo,depo.iste(i,GERI_AL),0,'yedek_yok')
        say['yerel_geri_al']+=1
        say['geri_al_sonrasi_eski_uyku_ret']+=1
        say['tekrar_geri_al_ret']+=1
        say['yedeksiz_geri_al_ret']+=1
        ayni = depo.iste(i,GERI_BILDIRIM)
        gec = depo.iste(i,GERI_BILDIRIM)
        assert depo.uygula(ayni,1)=='kabul'
        fark_yok(depo,ayni,1,'sira')
        fark_yok(depo,gec,-1,'surum')
        say['yinelenen_yanit_ret']+=1
        say['ayni_deger_eski_surum_ret']+=1
        assert all(j==i or d.kaydet()==diger[j] for j,d in enumerate(depo.d))
        assert depo.avb.dump()==goruntu
        say['diger_satir_esligi']+=N-1
    # İki güncel istekten yenisi önce geldiyse eski olan kaybedilir.
    for i in range(N):
        once = depo.iste(i,GERI_BILDIRIM)
        sonra = depo.iste(i,GERI_BILDIRIM)
        assert depo.uygula(sonra,1)=='kabul'
        fark_yok(depo,once,-1,'sira')
        say['sira_disi_ilk_yanit_ret']+=1
    raw = depo.kaydet()
    assert Depo.ac(raw,depo.sira).kaydet()==raw
    say['yeniden_acma']+=1
    say['eski_durum_ret']+=bekle(ValueError,lambda: Depo.ac(ilk,depo.sira))
    for poz in (4,30,BAS.size+4096,len(raw)-1):
        k = bytearray(raw)
        k[poz]^=1
        say['bozuk_durum_ret']+=bekle(ValueError,lambda: Depo.ac(k,depo.sira))
    # Sınıra doğrudan getir ve kısmi yazma olmadığını denetle.
    for sinir in ('surum','nesil','verilen','sira'):
        c = Depo.ac(raw,depo.sira)
        b = c.iste(0,UYKU)
        if sinir=='surum':
            c.d[0].surum=c.d[0].verilen=c.d[0].kullanilan=65535
            b=c.iste(0,UYKU)
            yap = lambda: c.uygula(b,-1)
        if sinir=='nesil':
            c.avb.total=2**32-1
            yap = lambda: c.ekle(1,x[0])
        if sinir=='verilen':
            c.d[0].verilen=2**32-1
            yap = lambda: c.iste(0,UYKU)
        if sinir=='sira':
            c.sira=2**64-1
            yap = lambda: c.uygula(b,-1)
        once = c.kaydet()
        say['sayac_tasma_ret']+=bekle(OverflowError,yap)
        assert c.kaydet()==once
    return dict(yuva=N, yazim=depo.avb.total, tohumlar=[115700,115825],
                bayt=dict(dka1=len(depo.avb.dump()),durum_satiri=SATIR.size,baslik_crc=BAS.size+CRC.size,
                          tum_durum=len(raw),tek_istek=ISTEK.size,ilk_bekleyen=3*N*ISTEK.size,
                          dis_sira=8),sayim=dict(say))


if __name__=='__main__':
    print(json.dumps(dene(),indent=2,sort_keys=True))

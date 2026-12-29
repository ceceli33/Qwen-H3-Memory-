"""T170 gözlem akışını ve aynı sorgu bütçesini kullan. Kalıcı okuma eylemi etkilemez."""
import os, sys, json, random, hashlib
from pathlib import Path
import numpy as np
K=Path(__file__).resolve().parent
OUT=K.parent/'dev'
OUT.mkdir(exist_ok=True)
if not __debug__: raise RuntimeError('python -O kullanılmaz')
kaynak=Path(os.environ.get('QHM_T170',K.parent.parent/'av05')).resolve()
sys.path.insert(0,str(kaynak))
import t170 as r
from duyu17 import dunya,taban
ORT=tuple(r.ORT)+('ikiz','tek_acik')
assert ORT[:6]==('olagan','sekiz','onalti','bir_kopya','seyrek','tam')
def ortam(n,ad):
    gt=taban(n)[0]
    if ad!='tek_acik':return dunya(n,ad,gt)
    # Tam kopya ile aynı girişler. Rastgele seçilen bir geri bildirim kaynağı
    # ilk işaretin kopyası yerine kendi %4 hatalı gözlemini döndürüyor.
    l=random.Random(n*919+44).randrange(3)
    d=[]
    for *row,yollar in dunya(n,'tam',gt):
        ys=list(yollar)
        ys[l]=(*ys[l][:3],False)
        d.append((*row,ys))
    return d

def uret(seeds,dosya):
    p=r.alver(seeds,ORT,r.q,uret=ortam)
    (x,v,pr,gm),z,puan,tanim,istat=p
    det,(ac,gd,an,gates,f,m,son)=r.dene(p,'canli')
    # Duyusal akışın gizli alanlarını ayır. Öğrencinin girdisi sözleşmeyle sınırlı.
    raw=np.zeros(z.shape[:2],np.int8)
    for idx,(n,ad) in enumerate(tanim):
        for t,k,vi,j,xx,g,*_ in r.ak(n,ad,r.q,dis=ortam(n,ad))[1]:
            raw[t-1,idx*10+k]=g
    assert np.array_equal(gm[:-1,:,0],raw[:-1]*(z[:-1,:,12]<=z[1:,:,6]))
    assert np.all(z[:,:,9]<=z[:,:,6]//4) and np.all(z[:,:,10]<=z[:,:,6]//4)
    k=z[:,:,1]; cc=v.argmax(2)
    b=np.arange(k.shape[1])
    sign=pr[np.arange(64)[:,None],b,k]
    # Yalnız ilk adres ile adayın ayrı tahmin verdiği yanıtlar ayırıcıdır.
    fark=(pr[np.arange(64)[:,None],b,cc]!=sign)
    assert (x[:,:,3]==fark).all()
    arr=dict(k=k,c=cc,uz=x[:,:,2],fark=fark,ilk=z[:,:,11]*(-sign)*fark,
        yol=z[:,:,8],no=z[:,:,6],varis=z[:,:,12],ek=raw*(-sign)*fark,
        y=z[:,:,4],deg=z[:,:,5],temel=an,eylem=(ac==gd),
        soru=z[:,:,3],kanal=z[:,:,7],isaret=z[:,:,11],gelen=raw!=0, alternatif=(pr!=sign[:,:,None]), sonuc=raw*(-sign))
    # İkiz ve tam kopyanın görünür girdilerinin tamamı aynı.
    for isim,w in arr.items():
        if isim in ('y','deg','eylem'): continue
        t=w.reshape(64,len(seeds),8,10,-1)
        assert np.array_equal(t[:,:,5],t[:,:,6]),isim
    assert np.array_equal(arr['deg'].reshape(64,-1,8,10)[:,:,5]+arr['deg'].reshape(64,-1,8,10)[:,:,6],np.ones((64,len(seeds),10)))
    np.savez(OUT/(dosya+'.npz'),**arr)
    print(dosya,len(seeds),'x',len(ORT),'dünya, iki kota ve ikiz girdiler doğrulandı.',flush=True)

if __name__=='__main__':
    if sys.argv[1]=='gelistir':
        uret(range(111000,111012),'egitim')
        uret(range(111100,111108),'sec')
    elif sys.argv[1]=='sinama':
        assert (K.parent/'KILIT.json').exists()
        uret(range(111200,111224),'A')
        uret(range(111300,111324),'B')
    elif sys.argv[1]=='taban':
        paket=r.alver(range(17000,17024),r.ORT,r.q)
        a=r.ozet(r.dene(paket,'canli')[0])['toplam']
        assert [a[k] for k in ['eylem','hasar','iki_yon']]==[63385,119,523]
        print('T170 yeniden üretildi',a['eylem'],a['hasar'],a['iki_yon'])


"""QHM 116. DKA1 dosyasından ortak bir öğreniciye. Çıktı tek JSON."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
import sys, json, tempfile, hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from bellek import RelativeRing, extract

def ac(path,r):
    path.write_bytes(r.dump())
    del r
    b=path.read_bytes()
    a=RelativeRing.load(b)
    if len(b)!=4096 or a.dump()!=b:
        raise ValueError('halka')
    t,f,x=a.rows()
    assert np.isin(f,[1,3]).all() and len(set(t))==len(t)
    x[f==1,24:]=0  # Dört bitte tam sıfır yok. Eksik duyu bayrağını uygula.
    return t,x

def dunya(seed,path,zor):
    g=np.random.default_rng(seed)
    y=np.repeat(g.choice([-1,1],16),2)*np.tile([1,-1],16)
    x=[];bozuk=[]
    for s in y:
        v=s if g.random()<.73 else -s
        a=s if g.random()<.73 else -s
        blok=g.integers(35,221,(4,4,3),dtype=np.int16)
        blok[:,:2]+=19*v
        blok[:,2:]-=19*v
        im=blok.transpose(2,0,1).astype('u1').repeat(80,1).repeat(100,2).transpose(1,2,0)
        u=g.standard_normal((4,2000))
        spec=np.fft.rfft(u)
        zarf=g.normal(0,.96,(4,8))
        zarf[:,:4]+=.30*a
        zarf[:,4:] -=.30*a
        spec[:,1:]*=np.exp(zarf.repeat(125,1))
        au=np.fft.irfft(spec).ravel()
        au=np.rint(au*(23000/np.max(np.abs(au)))).astype('<i2')
        x.append(extract(im,au))
        if zor:
            # Gürültü ayrı bir üreteçten. İki oturumun temiz girdisi aynı kalır.
            h=np.random.default_rng([seed,len(x),8])
            I=np.roll(im,35,axis=1).astype('i2')+h.integers(-42,43,im.shape,dtype='i2')
            A=np.roll(au,320).astype('i4')+h.integers(-1500,1501,au.shape)
            bozuk.append(extract(np.ascontiguousarray(np.clip(I,0,255).transpose(2,0,1),dtype='u1').transpose(1,2,0),
                                 np.clip(A,-32768,32767).astype('<i2')))
    x=np.array(x)
    # Ayrı temiz sınama imzaları öğrenim güncellemesine katılmaz.
    r=RelativeRing(4,126,(.65,.65))
    for i,xi in enumerate(x):r.put(xi,i)
    _,sorgu=ac(path,r)
    return y,x,np.array(bozuk),sorgu

def baslat():
    g=np.random.default_rng(116450)
    return [g.normal(0,.14,(56,16)).astype('f'),np.zeros(16,'f'),
            g.normal(0,.22,16).astype('f'),np.zeros(1,'f')]

def cikar(w,x):
    a,b,c,d=w
    h=np.tanh(x@a+b)
    return h,h@c+d

def eylem(w,x):
    return np.where(cikar(w,x)[1]>=0,1,-1)

def gozet(w,x,ortam):
    e=eylem(w,x)
    sonuc=np.where(ortam==e,1,-1)
    return (sonuc*e).astype('f')

def ogren(w,x,gozlem,adim=32,kat=None):
    a,b,c,d=(u.copy() for u in w)
    if kat is None:kat=np.ones(len(x),'f')
    kat=kat/kat.sum()
    for _ in range(adim):
        h,l=cikar((a,b,c,d),x)
        # İkili lojistik kaybın iki katmandaki ortak gradyanı.
        dl=(-gozlem/(1+np.exp(gozlem*l)))*kat
        dh=(dl[:,None]*c)*(1-h*h)
        a-=.42*(x.T@dh)
        b-=.42*dh.sum(0)
        c-=.42*(h.T@dl)
        d-=.42*dl.sum()
    return [a,b,c,d]

def yakin(x,z,q):
    d=((q[:,None,:]-x[None,:,:])**2).sum(2)
    return z[d.argmin(1)]

def say(y,once,son,ilk):
    a=once[:16]==y[:16]
    b=son[:16]==y[:16]
    hatali=ilk!=y[:16]
    yeni=son[16:]==y[16:]
    return dict(eski=16,saglam=a.sum(),korunan=(a&b).sum(),bozulan=(a&~b).sum(),
        yanlis=(~a).sum(),duzelen=(~a&b).sum(),eski_son=b.sum(),
        ilk_dogru_kayit=(~hatali).sum(),ilk_dogru_son_yanlis=(~hatali&~b).sum(),
        ilk_yanlis_kayit=hatali.sum(),ilk_yanlis_son_dogru=(hatali&b).sum(),
        yeni=16,yeni_once=(once[16:]==y[16:]).sum(),yeni_son=yeni.sum())

def hazir(w,d,path,seed):
    y,x,_,q=d
    r=RelativeRing(4,126,(.65,.65))
    for j,row in enumerate(x[:16]):r.put(row,j)
    _,ilk=ac(path,r)
    g=y[:16].copy()
    g[np.random.default_rng([seed,917]).choice(16,4,replace=False)]*=-1
    iz=gozet(w,ilk,g)
    agir=ogren(w,ilk,iz)
    return agir,iz,eylem(agir,q),yakin(ilk,iz,q)

def tur(d,once,dolgu,ad,fazla,path,ayarlar):
    y,x,bozuk,q=d
    w,iz,p,k=once
    gelen=x.copy()
    deg=np.where(np.arange(32)%4<2)[0]
    if ad in ('ses','cift'):gelen[deg,24:]=x[deg^1,24:]
    if ad in ('goruntu','cift'):gelen[deg,:24]=x[deg^1,:24]
    if ad=='gurultu':gelen=bozuk
    r=RelativeRing(4,126,(.65,.65))
    for i,xi in enumerate(x[:16]):r.put(xi,i)
    for i,xi in enumerate(dolgu[:78+fazla]):r.put(xi,16+i)
    for i,xi in enumerate(gelen):
        f=1 if ad=='eksik' and i%4<2 else 3
        r.put(xi,94+fazla+i,f)
    t,v=ac(path,r)
    assert list(t)==list(range(fazla,126+fazla))
    yeni=v[-32:]
    eski=v[t<16]
    assert len(eski)==16-fazla
    su=gozet(w,yeni,y)
    # Gözlemler DKA1 dışında, fiziksel yuvayla hizalı birer işaretli bayt.
    etki=np.zeros(126,dtype='i1')
    etki[t[t<16]]=iz[t[t<16]]
    etki[t[-32:]%126]=su
    ek=path.with_suffix('.obs')
    ek.write_bytes(etki.tobytes())
    kayit=np.frombuffer(ek.read_bytes(),dtype='i1')[t%126].astype('f')
    assert len(kayit)==126 and np.array_equal(kayit[-32:],su)
    vx=np.r_[yeni,eski]
    vy=np.r_[kayit[-32:],kayit[t<16]]
    sonuc={}
    for m in ayarlar:
        if m=='yakin':
            res=yakin(vx,vy,q)
            sonuc[m]=say(y,k,res,iz)
            continue
        if m=='denk':
            # Aynı imzaların bu turdaki raporunu ekleyerek aynı sayıda örnek işle.
            ii=t[t<16]
            katsayi=np.ones(len(vx),'f')
            katsayi[32:]=ayarlar[0]
            a=ogren(w,np.r_[yeni,yeni[ii]],np.r_[su,su[ii]],kat=katsayi)
        elif not m:
            a=ogren(w,yeni,su)
        else:
            katsayi=np.ones(len(vx),'f')
            katsayi[32:]=m
            a=ogren(w,vx,vy,kat=katsayi)
        assert any(not np.array_equal(u,v) for u,v in zip(a,w))
        sonuc[m]=say(y,p,eylem(a,q),iz)
    return sonuc

def egit(path,egitim,gelistirme):
    w=baslat()
    e=[dunya(j,path,False) for j in egitim]
    x=np.concatenate([d[3] for d in e])
    y=np.concatenate([d[0] for d in e])
    w=ogren(w,x,gozet(w,x,y),adim=60)
    dolgu=x[:94].copy()
    puan={.25:0,.75:0}
    for j in gelistirme:
        d=dunya(j,path,False)
        ilk=hazir(w,d,path,j)
        for m,s in tur(d,ilk,dolgu,'temiz',0,path,puan).items():
            puan[m]+=int(s['eski_son']+s['yeni_son'])
    return w,dolgu,max(puan,key=puan.get),puan

def olc(no,path,egitim,gelistirme,test):
    w,dolgu,m,puan=egit(path,egitim,gelistirme)
    kosullar=[('temiz',0),('ses',0),('goruntu',0)]
    if no==8:kosullar+=[('cift',0),('eksik',0),('gurultu',0),('temiz',1),('temiz',16)]
    rapor={}
    for j in test:
        d=dunya(j,path,no==8)
        ilk=hazir(w,d,path,j)
        for ad,ek in kosullar:
            kol=rapor.setdefault(ad+'_'+str(126+ek),{})
            for met,s in tur(d,ilk,dolgu,ad,ek,path,[m,0,'yakin','denk']).items():
                isim={m:'ortak',0:'guncel','yakin':'yakin','denk':'denk'}[met]
                kol.setdefault(isim,Counter()).update({k:int(v) for k,v in s.items()})
    param=sum(a.size for a in w)
    return dict(oturum=no,grup='pilot' if no==4 else 'kor',ilk=test[0],son=test[-1],
        dunya=len(test),egitim=len(egitim),gelistirme=len(gelistirme),gelistirme_dogru=puan,
        agirlik=m,ag_sha256=hashlib.sha256(b''.join(a.tobytes() for a in w)).hexdigest(),
        parametre=param,bayt=dict(dka1=4096,gozlem=126,ag=param*4,ortak_toplam=4222+4*param),
        sonuc=rapor)

if __name__=='__main__':
    assert len(sys.argv)==2 and sys.argv[1] in ('4','8') and __debug__
    no=int(sys.argv[1])
    with tempfile.TemporaryDirectory() as td:
        print(json.dumps(olc(no,Path(td)/'test.avb',range(116450,116480),range(116480,116490),
                             range(116490,116510) if no==4 else range(116510,116570)),
                         sort_keys=True,ensure_ascii=False))

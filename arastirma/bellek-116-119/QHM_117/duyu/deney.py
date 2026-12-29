"""QHM 117. DKA1 dosyasından ortak bir öğreniciye. Çıktı tek JSON."""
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


def bolum(seed,path,n,yeni=False):
    g=np.random.default_rng([seed,int(yeni)])
    y=np.repeat(g.choice([-1,1],n//2),2)*np.tile([1,-1],n//2)
    r=RelativeRing(4,126,(.65,.65))
    for i,s in enumerate(y):
        if yeni:s=-s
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

        r.put(extract(im,au),i)
    _,x=ac(path,r)
    path.unlink()
    return x,y

def bas(g,n):
    return [g.normal(0,.15,(56,n)).astype('f'),np.zeros(n,'f'),
            g.normal(0,.25,n).astype('f'),np.zeros(1,'f')]

def art(w,g):
    a,b,c,d=w
    u,v,r,_=bas(g,4)
    return [np.c_[a,u],np.r_[b,v],np.r_[c,r],d]

def oku(w,x):
    a,b,c,d=w
    h=np.tanh(x@a+b)
    return h,h@c+d

def karar(z):
    return np.where(z>=0,1,-1)

def ortam(a,y):
    # Öğrenici yalnız kendi eylemini ve görünür sonucu alır.
    odul=np.where(a==y,1,-1)
    return (a*odul).astype('f')

def egit(w,x,v,g,esnek=False,adim=24):
    maliyet=0
    for i in range(adim):
        h,z=oku(w,x)
        if esnek and i and i%6==0 and (v==karar(z)).sum()<15 and h.shape[1]<16:
            w=art(w,g)
            h,z=oku(w,x)
        a,b,c,d=w
        maliyet+=len(c)
        dl=(-v/(1+np.exp(v*z)))/len(x)
        dh=(dl[:,None]*c)*(1-h*h)
        a-=.55*(x.T@dh)
        b-=.55*dh.sum(0)
        c-=.55*(h.T@dl)
        d-=.55*dl.sum()
    return w,maliyet

def ilk(path,aralik):
    x,y=map(np.concatenate,zip(*(bolum(i,path,16) for i in aralik)))
    g=np.random.default_rng(117450)
    w=bas(g,32)
    return egit(w,x,ortam(karar(oku(w,x)[1]),y),g,adim=48)[0]

def duzelt(h,p,fark):
    # İzin verilen yönlerde yeni çıkışlara en küçük karelerle yaklaş.
    z=h@p
    return z.T@np.linalg.solve(z@z.T+.015*np.eye(len(z)),fark)

def ana_kur(w,x,y):
    h,z=oku(w,x)
    v=ortam(karar(z),y)
    h=h.astype('d')
    c=w[2]+duzelt(h,np.eye(32),v-z)
    q=np.linalg.qr(h.T,mode='reduced')[0]
    return [w[0],w[1],c.astype('f'),w[3]],(np.eye(32)-q@q.T).astype('f')

def paket(w):
    return b''.join(a.astype('<f4').tobytes() for a in w)
def ac_ag(b):
    k=np.frombuffer(b,'<f4')
    assert k.size==1857
    return [k[:1792].reshape(56,32),k[1792:1824],k[1824:1856],k[-1:]]

def aktar(w,p,x,rapor,tanik,seed,genislik,esnek,ek):
    # Sadece yeni izler ve ortamın raporları. Eski ipuçları burada yok.
    h,z=oku(w,x)
    g=np.random.default_rng([seed,71])
    yan,maliyet=egit(bas(g,genislik),x,rapor,g,esnek)
    his=oku(yan,x)[1]
    sonuc={}
    def yaz(ad,izin,hedef,matris):
        fark=np.where(izin,hedef-z,0.)
        c=w[2]+duzelt(h.astype('d'),matris.astype('d'),fark)
        kayit=paket([w[0],w[1],c.astype('f'),w[3]])
        sonuc[ad]=(kayit,izin.copy(),karar(hedef))
    maske=(karar(his)==tanik)&(karar(z)!=tanik)
    yaz('esnek' if esnek else 'sabit'+str(genislik),maske,np.tanh(his),p)
    if ek:
        yaz('korumasiz',maske,np.tanh(his),np.eye(32))
        yaz('ayni_maske',maske,tanik,p)
        sira=np.argsort(abs(z),kind='stable')
        sec=sira[karar(z)[sira]!=tanik[sira]][:maske.sum()]
        denk=np.zeros(len(x),bool)
        denk[sec]=True
        assert denk.sum()==maske.sum()
        yaz('denk',denk,tanik,p)
        yaz('tum_tanik',karar(z)!=tanik,tanik,p)
        yaz('taniksiz',np.zeros(len(x),bool),np.tanh(his),p)
        yanilt=karar(his)
        izin=(yanilt==rapor)&(karar(z)!=rapor)
        yaz('yaniltici',izin,np.tanh(his),p)
    return sonuc,len(yan[2]),maliyet,karar(his)

def uyku(w,p,x,y,seed):
    g=np.random.default_rng([seed,845])
    hedef=y.copy()
    hedef[g.choice(len(x),4,replace=False)]*=-1
    a=karar(oku(w,x)[1])
    rapor=ortam(a,hedef)
    tanik=ortam(-a,y)
    tum,n,m,yan=aktar(w,p,x,rapor,tanik,seed,4,True,True)
    for sabit in (4,16):
        r,_,_,_=aktar(w,p,x,rapor,tanik,seed,sabit,False,False)
        tum.update(r)
    return tum,n,m,int((yan==y).sum()),int((yan==rapor).sum())

def say(k,y,ilk,son,izin,isaret):
    sag=ilk[:k]==y[:k]
    bit=son[:k]==y[:k]
    return dict(eski=k,saglam=sag.sum(),bozulan=(sag&~bit).sum(),duzelen=(~sag&bit).sum(),
        eski_son=bit.sum(),yeni=len(izin),yeni_once=(ilk[k:]==y[k:]).sum(),
        yeni_son=(son[k:]==y[k:]).sum(),yazim=izin.sum(),
        yanlis_yazim=(izin&(isaret!=y[k:])).sum())

def grup(w,path,seeds):
    rapor={}
    for seed in seeds:
        eski,hedef=bolum(seed,path,24)
        yeni,y=bolum(seed,path,16,True)
        for k in [16,24]:
            # Değerlendirici eski sınama verisini öğrenme kapsamı dışında tutar.
            ana,p=ana_kur(w,eski[:k],hedef[:k])
            once=paket(ana)
            kollar,n,m,yan_dogru,yan_uyum=uyku(ana,p,yeni,y,seed)
            del ana,p
            xq=np.r_[eski[:k],yeni]
            yq=np.r_[hedef[:k],y]
            ilk=karar(oku(ac_ag(once),xq)[1])
            r=rapor.setdefault('eski'+str(k),dict(kollar={},genislik=Counter(),birim_adim=0,yan_dogru=0,yan_rapor_uyumu=0))
            r['genislik'][n]+=1
            r['birim_adim']+=m
            r['yan_dogru']+=yan_dogru
            r['yan_rapor_uyumu']+=yan_uyum
            for ad,(b,izin,isaret) in kollar.items():
                # Uçtan uca son okuma yalnız serileştirilmiş ana ağdan.
                son=karar(oku(ac_ag(b),xq)[1])
                if ad=='taniksiz':assert b==once
                s=say(k,yq,ilk,son,izin,isaret)
                s['agirlik_degisen_dunya']=int(b!=once)
                r['kollar'].setdefault(ad,Counter()).update({a:int(v) for a,v in s.items()})
    for r in rapor.values():
        a=r['kollar']['esnek']
        b=r['kollar']['denk']
        r['ek_yarar']=bool(a['bozulan']==0 and a['yeni_son']>max(b['yeni_son'],a['yeni_once']))
    return dict(ilk=seeds[0],son=seeds[-1],dunya=len(seeds),**rapor)

def calistir(no,path,egitim,aralik):
    w=ilk(path,egitim)
    gruplar={ad:grup(w,path,s) for ad,s in aralik.items()}
    gecti=all(g['eski16']['ek_yarar'] and g['eski24']['ek_yarar'] for g in gruplar.values())
    return dict(oturum=no,gruplar=gruplar,karar='ek_yarar' if gecti else 'ek_yarar_gecmedi',
        ag_sha256=hashlib.sha256(paket(w)).hexdigest(),
        bayt=dict(ana=len(paket(w)),gecici_ag_min=4*(4*58+1),gecici_ag_max=4*(16*58+1),
                  koruma=32*32*4,dka1=4096))

if __name__=='__main__':
    assert __debug__ and len(sys.argv)==2 and sys.argv[1] in ('4','8')
    no=int(sys.argv[1])
    aralik={'pilot':range(117490,117510)} if no==4 else {'A':range(117510,117540),'B':range(117540,117570)}
    with tempfile.TemporaryDirectory() as td:
        print(json.dumps(calistir(no,Path(td)/'duyu.avb',range(117450,117480),aralik),sort_keys=True))

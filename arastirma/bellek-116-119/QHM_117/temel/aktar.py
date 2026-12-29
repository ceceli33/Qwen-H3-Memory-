"""QHM 115. Gecikmiş sonuçlarla küçük bir sinir ağında kalıcı yazım seçimi."""
import os
for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[name] = "1"
from pathlib import Path
import hashlib
import json
import sys
import numpy as np

KILIT = "172d57c39936e53ebba6dc2264848534c5aa8bca5b0cafc53a82df5079abfadc"
KOK = Path(__file__).parent
N, D, H, T, K = 24, 20, 64, 56, 6
ETA, ESIK = .68, .04
ORTAM = ("bagimsiz", "ortak", "aldatici", "tam_kopya")
KOLLAR = ("ag", "rastgele", "es_zaman", "basit", "gec_ag", "ag_geri", "basit_geri", "yazma_yok")

def isaret(q):
    return np.where(q >= 0., 1., -1.)

def kodla(x, V):
    h = np.tanh(x @ V)
    return h / np.linalg.norm(h, axis=-1, keepdims=True)

def oku(h, w):
    return np.einsum("bnh,bh->bn", h, w)

def dunya(seed, ortam):
    r = np.random.default_rng(seed)
    x = r.normal(size=(N+12, D))
    V = r.normal(size=(D, H)) / np.sqrt(D)
    ilk = r.choice([-1., 1.], N+12)
    # Kalibrasyonda görülen ilk sonuçlar ve daha sonra verilen yeni görev.
    donen = r.permutation(N) < N//2
    degisim = ((np.arange(T)//8) % 4 == 1) | ((np.arange(T)//8) % 4 == 2)
    # 8..23 ve 40..55 yeni kural. İkizlerde aynı gözlem, iki ayrı gerçek.
    maskeler = np.stack([donen, ~donen]) if ortam == "tam_kopya" else donen[None]
    gercek = ilk[:N] * np.where(degisim[None,:,None] & maskeler[:,None,:], -1., 1.)
    paylasilan = np.repeat(r.random((T//8,N)) < .25, 8, axis=0)
    bireysel = r.random((3,T,N)) < np.array([.13,.13,.10])[:,None,None]
    sahte = r.random((T,N)) < .85
    ikiz = r.permutation(N) < N//2
    eylem = r.choice([-1., 1.], size=(T,N))
    if ortam == "tam_kopya":
        rapor = ilk[:N] * np.where(degisim[:,None] & ikiz, -1., 1.)
        sinyal = np.repeat((rapor * np.where(bireysel[0],-1.,1.))[None], 3, axis=0)
    else:
        sinyal = gercek[0][None] * np.where(bireysel,-1.,1.)
        if ortam != "bagimsiz":
            sinyal[:2] = np.where(paylasilan,-gercek[0],sinyal[:2])
        if ortam == "aldatici":
            sinyal[2] = np.where(paylasilan & sahte,-gercek[0],sinyal[2])
    sonuc = eylem[None] * sinyal
    # Ortamın gizli değişkenleri eylem ve yanıtlarla aynı nesneye konmaz.
    return ((x, V, ilk, eylem, sonuc, r.random((T,N)), r.binomial(K,.5,T)),
            (maskeler, gercek))

def grup(seeds,ortam):
    g, m = zip(*(dunya(s,ortam) for s in seeds))
    return tuple(np.stack(u) for u in zip(*g)), tuple(np.stack(u) for u in zip(*m))

def aday(a,b,z,s,erken):
    # Yalnız o ana kadar gelmiş kesitler girer. z iki adım geriden gelir.
    def once(z,k):
        return z[:,-k] if z.shape[1] >= k else np.zeros_like(s)
    p,q,u,v = a[:,-1], b[:,-1], a[:,-2], b[:,-2]
    tanik = once(z,1)
    hedef = isaret(p+q+u+v+tanik+0.1*p)
    d = ETA*(hedef-s)
    if z.shape[1]:
        j = min(8, z.shape[1])
        r1 = (a[:,-2-j:-2]*z[:,-j:]).mean(1)
        r2 = (b[:,-2-j:-2]*z[:,-j:]).mean(1)
    else:
        r1 = r2 = np.zeros_like(s)
    ipucu = [s*hedef, np.abs(s), p*hedef, q*hedef, u*hedef, v*hedef,
             tanik*hedef, once(z,2)*hedef, once(z,3)*hedef, once(z,4)*hedef,
             r1, r2, (a[:,-8:]*b[:,-8:]).mean(1), np.full_like(s,float(erken))]
    return d, np.stack(ipucu,-1), np.where(tanik==0,0.,fayda(s,d,tanik))

def fayda(s,d,z):
    return ((z-s)**2 - (z-s-d)**2)/4.

def puanla(f, net):
    A,b,u,c = net
    return (np.tanh(f @ A+b) @ u+c)[...,0]

def kos(veri,kol,net=None,zaman=None,egitim=False):
    x,V,ilk,e,sonuc,rast,sayi = veri
    B = len(x)
    h = kodla(x[:,:N],V)
    katsayi = np.linalg.solve(h @ h.transpose(0,2,1)+1e-4*np.eye(N),ilk[:,:N,None])
    w = (h.transpose(0,2,1) @ katsayi)[...,0]
    assert np.all(isaret(oku(h,w)) == ilk[:,:N])
    durum,kararlar,ornek = [],[],[]
    geri_say = np.zeros(B,int)
    gecmis = None
    for t in range(1,T+2,2):
        erken = (t % 4 == 1)
        # t'de elde edilen son gecikmeli sonuç t-2'ye aittir.
        z = e[:,:t-1] * sonuc[:,2,:t-1]
        if gecmis is not None:
            eski_t,s0,d0,sec0 = gecmis
            assert t == eski_t+2 and z.shape[1] == eski_t+1
            # Önceki iki gözleme ait yeni sonuçlar, kişisel adayın öngörü hatası.
            neden = fayda(s0,d0,z[:,-1])+fayda(s0,d0,z[:,-2])
            geri = sec0 & (neden < 0.)
            geri_say += geri.sum(1)
            w -= np.einsum("bn,bnh->bh",d0*geri,h)
            gecmis = None
        if t >= T:
            break
        if erken:
            kullanildi = np.zeros((B,N),bool)
        s = oku(h,w)
        a = e[:,:t+1]*sonuc[:,0,:t+1]
        b = e[:,:t+1]*sonuc[:,1,:t+1]
        d,f,basit = aday(a,b,z,s,erken)
        if egitim:
            ornek.append((t,f,s,d))
        if kol in ("ag","ag_geri","gec_ag"):
            deger = puanla(f,net)
        elif kol in ("basit","basit_geri"):
            deger = basit
        else:
            deger = rast[:,t]
        if erken:
            hak = np.minimum((deger > ESIK).sum(1), K)
            if kol=="rastgele":
                hak = sayi[:,t]
            if kol=="es_zaman":
                hak = zaman[:,t//4]
            if kol in ("gec_ag","yazma_yok"):
                hak = np.zeros(B,int)
            kararlar.append(hak)
        else:
            hak = K-kullanildi.sum(1)
        sira = np.argsort(np.argsort(-np.where(kullanildi,-np.inf,deger),axis=1,kind="stable"),axis=1)
        sec = (sira<hak[:,None]) & (kol!="yazma_yok")
        assert not np.any(kullanildi & sec)
        kullanildi |= sec
        if not erken:
            assert np.all(kullanildi.sum(1)==(0 if kol=="yazma_yok" else K))
        w += np.einsum("bn,bnh->bh",d*sec,h)
        if kol.endswith("_geri"):
            gecmis = (t,s,d,sec)
        durum.append(isaret(oku(h,w)))
    if egitim:
        # Eğitimin hedefi yalnız geçmiş, tamamlanmış dünyalardan çıkar.
        return np.concatenate([np.c_[f.reshape(-1,f.shape[-1]),
                                      fayda(s,d,e[:,i]*sonuc[:,2,i]).ravel()]
                               for i,f,s,d in ornek])
    # Bu sınırı yalnız kodlayıcı ve çıkış ağırlıkları geçer.
    agirliklar = np.concatenate([V.reshape(B,-1),w],axis=1).astype("<f8").tobytes()
    return agirliklar,oku(h,w),np.stack(durum,1),np.stack(kararlar,1),geri_say

def yalniz_ag(ham,x,ek):
    # Önceki olaylar, geçici iz, kapı, adres tablosu ve geri alma kaydı yok.
    matris = np.frombuffer(ham,dtype="<f8").reshape(len(x),D*H+H)
    V = matris[:,:D*H].copy().reshape(-1,D,H)
    w = matris[:,D*H:].copy()
    h = kodla(x[:,:N],V)
    ilk = oku(h,w)
    h2 = kodla(x[:,N:],V)
    for j in list(range(12))*2:
        fark = ek[:,j]-np.sum(w*h2[:,j],axis=1)
        w += .20*fark[:,None]*h2[:,j]
    return ilk,oku(h,w),isaret(oku(h2,w))

def egit():
    eg = []
    for o in ORTAM[:2]:
        veri,_ = grup(range(115900,115932),o)
        for kol in ("rastgele","basit"):
            eg.append(kos(veri,kol,egitim=True))
    veri = np.concatenate(eg)
    rng = np.random.default_rng(115932)
    net = [rng.normal(size=(14,16))*.20, np.zeros(16),
           rng.normal(size=(16,1))*.10, np.zeros(1)]
    m = [np.zeros_like(a) for a in net]
    v = [np.zeros_like(a) for a in net]
    adim = 0
    for _ in range(14):
        for partide in np.array_split(rng.permutation(len(veri)),len(veri)//1024):
            adim += 1
            x,y = veri[partide,:-1],veri[partide,-1:]
            A,b,u,c = net
            h = np.tanh(x@A+b)
            hata = (h@u+c-y)/len(y)
            delta = (hata@u.T)*(1.-h*h)
            for i,g in enumerate((x.T@delta,delta.sum(0),h.T@hata,hata.sum(0))):
                m[i] = .9*m[i]+.1*g
                v[i] = .999*v[i]+.001*g*g
                net[i] -= .004*(m[i]/(1-.9**adim))/(np.sqrt(v[i]/(1-.999**adim))+1e-8)
    return net,{"ornek":len(veri),"adim":adim,"parametre":sum(x.size for x in net)}

def puan(sonuc,veri,olcen):
    ham,canli,iz,erken,geri = sonuc
    x,_,ilk,*_ = veri
    # Kalıcı okuyucuya yeni test girdileri verilir. Eski kalibrasyon etiketi verilmez.
    once,sonra,ek = yalniz_ag(ham,x,ilk[:,N:])
    assert np.array_equal(once,canli)
    donen,y = olcen
    son = isaret(once)[:,None,:] == y[:,:,-1]
    gec = isaret(sonra)[:,None,:] == y[:,:,-1]
    dogru = iz[:,None,:,:] == y[:,:,1::2,:]
    hata = (~dogru).any(2) | ~son
    cift = dogru[:,:,11,:] & dogru[:,:,19,:] & son
    def oran(m,sec):
        return 100*((m & sec).sum((1,2))/sec.sum((1,2)))
    def basari(m):
        return 100*m.mean((1,2))
    tum = np.ones_like(donen)
    return dict(salt=basari(son),gec=basari(gec),sabit_herhangi_hasar=oran(hata,~donen),
                sabit_son=oran(son,~donen),sabit_gec=oran(gec,~donen),
                erken_uyum=oran(dogru[:,:,5],donen),ilk_degisim=oran(dogru[:,:,11],donen),
                eskiye_donus=oran(dogru[:,:,19],donen),son_degisim=oran(son,donen),
                ucunde=oran(cift,donen),gec_yeni_hasar=oran(son & ~gec,tum),
                gec_yeni_duzeltme=oran(~son & gec,tum),ek_gorev=100*(ek==ilk[:,N:]).mean(1),
                erken_yazim=erken.sum(1).astype(float),geri_sayisi=geri.astype(float))

def esli(a,b):
    fark = a-b
    ort = fark.mean()
    pay = 2.093*fark.std(ddof=1)/np.sqrt(len(fark))
    return [round(float(v),4) for v in (ort,ort-pay,ort+pay)]

def olc(seeds,ortam,net):
    veri,olcen = grup(seeds,ortam)
    tam = {}
    zaman = None
    for kol in KOLLAR:
        son = kos(veri,kol,net,zaman)
        if kol=="ag":
            zaman = son[3]
        if kol=="es_zaman":
            assert np.array_equal(zaman,son[3])
        tam[kol] = puan(son,veri,olcen)
        if ortam=="tam_kopya":
            for k in ("salt","gec"):
                assert np.all(tam[kol][k]==50.)
    ozet = {k:{m:round(float(a.mean()),4) for m,a in ol.items()} for k,ol in tam.items()}
    fark = {}
    for a,b in [("ag","es_zaman"),("ag","basit"),("ag","rastgele"),("ag","gec_ag"),
                ("ag_geri","ag"),("ag_geri","basit_geri"),("basit_geri","basit")]:
        fark[a+"-"+b] = {k:esli(tam[a][k],tam[b][k]) for k in ("salt","gec","sabit_herhangi_hasar","ucunde")}
    return {"ortalamalar":ozet,"esli_fark":fark}

def denetle(net):
    v,_ = grup([115999],"ortak")
    x,V,ilk,e,s,r,h = v
    yeni = s.copy()
    yeni[:,:2,24:] *= -1
    yeni[:,2,22:] *= -1
    for kol in ("ag","ag_geri","basit","basit_geri"):
        a = kos(v,kol,net)
        b = kos((x,V,ilk,e,yeni,r,h),kol,net)
        assert np.array_equal(a[2][:,:12],b[2][:,:12])
        assert np.array_equal(a[3][:,:6],b[3][:,:6])
        assert np.array_equal(a[1],yalniz_ag(a[0],x,ilk[:,N:])[0])
        assert len(a[0]) == 8*(D*H+H)
    return {"kesit":24,"kosul":"ortak","kol_sayisi":4,"esit_on_okumalar":True,
            "esit_erken_sayilari":True,"agirlik_bayt":8*(D*H+H),
            "salt_okuma_esit":True,"kopya_ikiz_yuzde":50}

def main():
    if not __debug__:
        raise SystemExit("Denetimler açık olmalı. Python -O kullanmayın.")
    assert hashlib.sha256((KOK/"PLAN.md").read_bytes()).hexdigest()==KILIT
    net,eg = egit()
    c = {"plan_sha256":KILIT,"kod_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         "egitim":eg,"denetim":denetle(net),"yazma_butcesi":T//4*K,"gruplar":{}}
    for kod,ilk in [("A",115940),("B",115960)]:
        c["gruplar"][kod] = {o:olc(range(ilk,ilk+20),o,net) for o in ORTAM}
    c["iki_grup_gecis"] = all(o[ort]["esli_fark"][k][m][0]>0 for o in c["gruplar"].values()
                                for ort in ORTAM[:2] for k in ("ag-es_zaman","ag-basit") for m in ("salt","gec"))
    belge = json.dumps(c,sort_keys=True,indent=2,allow_nan=False,ensure_ascii=False)+"\n"
    if sys.argv[1:]==["--denetle"]:
        if belge != (KOK/"SONUC.json").read_text(encoding="utf8"):
            raise SystemExit("Toplu sonuç farklı")
        print("Dosya birebir eşleşti.")
    elif not sys.argv[1:]:
        print(belge,end="")
    else:
        raise SystemExit("Desteklenen ek seçenek --denetle")

if __name__=="__main__":
    main()

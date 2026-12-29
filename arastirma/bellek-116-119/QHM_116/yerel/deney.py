"""QHM 116, oturum 3 ve 7. Yalnız standart çıktıya toplu JSON."""
import os
for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[k] = "1"
import json
import sys
import numpy as np

NOKTA = np.indices((4,4,4)).reshape(3,-1).T
YAKIN = np.indices((2,2,2)).reshape(3,-1).T
UZAK = np.vstack([YAKIN[:6],[[2,2,2],[2,2,3]]])
KOLLAR = ("tam","tam_ikili","rastgele","yerel","atla","secici","rastgele_k","yerel_k","atla_k","secici_k")

def konum(seed,n):
    r = np.random.default_rng(seed)
    merkez = r.permutation(NOKTA if n==24 else NOKTA[NOKTA[:,2]<2])[:n]
    def diz(of):
        return ((merkez[:,None]+of)%4) @ np.array([16,4,1])
    x = r.normal(size=(n,16))
    v = r.normal(size=(16,64))/4.
    return r,x,v,diz(YAKIN),diz(UZAK)

def ozellik(x,v,ind):
    # Seyrek kolda yalnız seçilen kodlayıcı sütunları etkin.
    y = np.tanh(np.einsum("id,dij->ij",x,v[:,ind]))
    return y/np.linalg.norm(y,axis=1,keepdims=True)

def yay(ind,h):
    a = np.zeros((len(ind),64))
    np.put_along_axis(a,ind,h,axis=1)
    return a

def yon_oz(x,v,j):
    h = ozellik(x,v,j)
    a = yay(j,h)
    enerji = np.sum(h[:,6:]**2,axis=1)
    return a,enerji

def hazir(x,v,l,u):
    p,e = yon_oz(x,v,l)
    q,f = yon_oz(x,v,u)
    a = yay(l[:,:6],ozellik(x,v,l[:,:6]))
    yuk = (a*a).sum(0)
    def etki(j):
        return yuk[j[:,6:]].mean(1)
    b,c = etki(l),etki(u)
    return np.stack([np.ones(len(x)),e,f,b,c,e*b,f*c,(e-f)*np.sum(a*a*yuk,1)],1),p,q,a

def egit():
    data,hedef = [],[]
    for s in range(116300,116340):
        _,x,v,l,u = konum(s,24)
        g,p,q,a = hazir(x,v,l,u)
        def zarar(mat):
            drift = mat@a.T
            np.fill_diagonal(drift,0.)
            return (drift**2).sum(1)
        data.append(g)
        hedef.append(zarar(p)-zarar(q))
    X = np.vstack(data)
    return np.linalg.solve(X.T@X+.01*np.eye(X.shape[1]), X.T@np.concatenate(hedef))

def dunya(s,n,k):
    r,x,v,l,u = konum(s,n)
    rast = np.stack([r.permutation(64)[:8] for _ in range(n)])
    ilk = r.choice([-1.,1.],n)
    deg = r.permutation(n)<n//2
    gercek = ilk*np.where((((np.arange(16)//4)%2)==1)[:,None]&deg,-1.,1.)
    hata = r.random((16,n,3)) < np.array([.10,.10,.05])
    ortak = np.repeat(r.random((8,n))<.20,2,axis=0)
    if k!="bagimsiz":
        hata[:,:,:2] |= ortak[:,:,None]
    if k=="aldatici":
        hata[:,:,2] |= ortak & (r.random((16,n))<.85)
    oy = gercek*np.where(hata.sum(2)>=2,-1.,1.)
    # Her koşulda aynı işlem sırasını kullan.
    z = np.random.default_rng([s,1])
    sira = np.stack([z.permutation(n).reshape(4,-1) for _ in range(16)])
    return (x,v,l,u,rast,ilk,oy,sira),(gercek,deg)

def calis(veri,model,kol):
    x,v,l,u,rast,ilk,oy,sira = veri
    n = len(x)
    sec = np.zeros(n,bool)
    if kol.startswith("tam"):
        ind = np.broadcast_to(np.arange(64),(n,64))
    elif kol.startswith("rastgele"):
        ind = rast
    elif kol.startswith("yerel"):
        ind = l
    else:
        sec = (hazir(x,v,l,u)[0]@model>0) if kol.startswith("secici") else np.ones(n,bool)
        ind = np.where(sec[:,None],u,l)
    H = ozellik(x,v,ind)
    A = yay(ind,H)
    G = A@A.T
    w = A.T@np.linalg.solve(G+1e-6*np.eye(n),ilk)
    if kol=="tam_ikili":
        yon = np.linalg.solve(G,A)
    elif kol.endswith("_k"):
        # Adres başına yalnız 8 boyutlu çözüm. Diğer adreslerin aynı bağlantılardaki etkisi.
        C = A.T@A
        yer = C[ind[:,:,None],ind[:,None,:]]
        yer = yer-H[:,:,None]*H[:,None,:]
        yon = np.linalg.solve(np.eye(8)+4*yer,H[:,:,None])[...,0]
        yon /= (H*yon).sum(1,keepdims=True)
    else:
        yon = H
    assert np.allclose((yon*H).sum(1),1.)
    def oku(j):
        return np.sum(H[j]*w[ind[j]],axis=1)
    def karar():
        return np.where(oku(slice(None))>=0,1.,-1.)
    assert np.array_equal(karar(),ilk)
    iz = []
    for t,gruplar in enumerate(sira):
        for j in gruplar:
            d = .70*(oy[t,j]-oku(j))
            np.add.at(w,ind[j],d[:,None]*yon[j])
        iz.append(karar())
    return np.stack(iz),int(sec.sum()),int(ind.shape[1])

def olc(son,hedef):
    iz,atla,m = son
    y,d = hedef
    dogru = iz==y
    return np.array([(~dogru[:,~d]).any(0).sum(),dogru[[7,11,15]][:,d].all(0).sum(),
                     dogru[15].sum(),dogru[4,d].sum(),dogru[15,~d].sum(),atla,m],dtype=int)

def panel(seeds,n,ortam,model):
    say = {k:[] for k in KOLLAR}
    for s in seeds:
        g,h = dunya(s,n,ortam)
        for k in KOLLAR:
            say[k].append(olc(calis(g,model,k),h))
    toplam = len(seeds)*n
    r = {}
    for k,t in say.items():
        a,b,c,d,e,f,_ = map(int,np.sum(t,0))
        m = int(t[0][-1])
        r[k] = dict(hasar=a,uc_basari=b,son_dogru=c,erken=d,sabit_son=e,atlayan=f,
                    aktif=m,okuma=16*toplam*m,yazma=16*toplam*m,
                    hasar_yuzde=round(a*200/toplam,3),uc_yuzde=round(b*200/toplam,3),
                    son_yuzde=round(c*100/toplam,3))
    gec = all(r["secici_k"]["hasar"]<r[k]["hasar"] and
              r["secici_k"]["uc_basari"]>r[k]["uc_basari"] for k in ("yerel_k","rastgele_k"))
    return dict(dunya=len(seeds),sabit=toplam//2,donen=toplam//2,toplam=toplam,
                kollar=r,iki_olcut=gec)

def main(oturum):
    assert oturum in (3,7)
    model = egit()
    gruplar = [("pilot",116340,20)] if oturum==3 else [("A",116360,30),("B",116390,30)]
    ortamlar = ["bagimsiz"] if oturum==3 else ["bagimsiz","ortak","aldatici"]
    t = {ad:{o:panel(range(s,s+w),24 if oturum==3 else 32,o,model) for o in ortamlar}
         for ad,s,w in gruplar}
    return dict(oturum=oturum,egitim_dunyasi=40,egitim_adresi=960,gruplar=t,
                tum_olcutler=all(v["iki_olcut"] for g in t.values() for v in g.values()))

if __name__=="__main__":
    if len(sys.argv)!=2 or sys.argv[1] not in ("3","7") or not __debug__:
        raise SystemExit("python3 -B deney.py 3 veya 7")
    print(json.dumps(main(int(sys.argv[1])),ensure_ascii=False,sort_keys=True,allow_nan=False))

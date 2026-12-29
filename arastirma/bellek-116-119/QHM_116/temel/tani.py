"""İlk bozulmanın ayrıştırılması. Birincil kararı değiştirmeyen sonradan eklenmiş tanı."""
import hashlib
import json
import sys
from aktar import (np, KOK, N, T, K, ESIK, oku, kodla, aday, puanla, isaret, kos, grup,
                   egit, yalniz_ag, ORTAM)

KILITLAR = {"aktar.py":"75326799a61823490bc0ca27f809fb5a56c706398bbb572903db0dc54b430f9f",
           "SONUC.json":"d174ea04cea7d40971734b50456c46310fff01798c92a10ab5f63b810eed0f52",
           "TANI_PLANI.md":"05132475945a3b3ae9223b1f167455006baa5708a96a1b0d8641ac5478d942f0"}

def yeniden(g,net,kol,ayir,sabit=None):
    x,V,ilk,e,sonuc,_,_ = g
    B = len(x)
    h = kodla(x[:,:N],V)
    ht = h.transpose(0,2,1)
    gram = h @ ht
    w = (ht @ np.linalg.solve(gram+1e-4*np.eye(N),ilk[:,:N,None]))[...,0]
    yon = np.linalg.solve(gram,h) if ayir else h
    if ayir:
        assert np.max(np.abs(yon @ ht - np.eye(N))) < 1e-9
    tum,yalniz,secim = [],[],[]
    for j,t in enumerate(range(1,T,2)):
        erken = t % 4 == 1
        if erken:
            dolu = np.zeros((B,N),bool)
        s = oku(h,w)
        a,b,z = [e[:,:k]*sonuc[:,i,:k] for i,k in enumerate((t+1,t+1,t-1))]
        d,f,basit = aday(a,b,z,s,erken)
        deger = puanla(f,net) if kol=="ag" else basit
        hak = np.minimum((deger>ESIK).sum(1),K) if erken else K-dolu.sum(1)
        sira = np.argsort(np.argsort(-np.where(dolu,-np.inf,deger),axis=1,kind="stable"),axis=1)
        sec = sira<hak[:,None] if sabit is None else sabit[:,j]
        assert not (dolu&sec).any()
        dolu |= sec
        if not erken:
            assert (dolu.sum(1)==K).all()
        w += np.einsum("bn,bnh->bh",d*sec,yon)
        tum.append(isaret(oku(h,w)))
        yalniz.append(isaret(s+d*sec))
        secim.append(sec)
    ham = np.concatenate([V.reshape(B,-1),w],axis=1).astype("<f8").tobytes()
    once,sonra,_ = yalniz_ag(ham,x,ilk[:,N:])
    assert np.array_equal(once,oku(h,w))
    if not ayir:
        orj = kos(g,kol,net)
        assert np.array_equal(orj[2],np.stack(tum,1)) and orj[0]==ham
    return np.stack(tum,1),np.stack(yalniz,1),np.stack(secim,1),isaret(sonra)

def tani(p,olcen):
    tum,yalniz,sec,sonra = p
    donen,y = olcen
    sabit = ~donen[:,0]
    hedef = y[:,0,1::2,:]
    hata = (tum != hedef) & sabit[:,None,:]
    ilk = hata & (np.cumsum(hata,axis=1)==1)
    komsu = ilk & (yalniz == hedef)
    return dict(sabit=int(sabit.sum()),ilk_hata=int(ilk.sum()),
                diger_yazilar_gerekli=int(komsu.sum()),
                kendisine_yazilmamis=int((komsu & ~sec).sum()),
                kendi_basina_yeterli=int((ilk & ~komsu).sum()),
                salt=round(float(100*(tum[:,-1]==hedef[:,-1]).mean()),4),
                gec=round(float(100*(sonra==hedef[:,-1]).mean()),4))

def main():
    if not __debug__:
        raise SystemExit("Denetimler açık olmalı.")
    for ad,ozet in KILITLAR.items():
        assert hashlib.sha256((KOK/ad).read_bytes()).hexdigest()==ozet
    net,_ = egit()
    r = {"kilit":KILITLAR}
    for o in ORTAM[:3]:
        g,m = grup(range(115980,115999),o)
        r[o] = {}
        for kol in ("ag","basit"):
            p = yeniden(g,net,kol,False)
            r[o][kol] = {"ozgun":tani(p,m), "ayri_ayni_secim":tani(yeniden(g,net,kol,True,p[2]),m),
                         "ayri_yeniden_sec":tani(yeniden(g,net,kol,True),m)}
            for ad in ("ayri_ayni_secim","ayri_yeniden_sec"):
                assert r[o][kol][ad]["diger_yazilar_gerekli"]==0
    s = json.dumps(r,sort_keys=True,indent=2)+"\n"
    if sys.argv[1:]==["--denetle"]:
        if s!=(KOK/"TANI.json").read_text(encoding="utf8"):
            raise SystemExit("Farklı sonuç")
        print("Tanı birebir eşleşti.")
    else:
        print(s,end="")

if __name__=="__main__":
    main()

"""Yerel düzeltici. Öğrenici yalnız güncel ağı, yön özetini ve son dört ipucunu alır."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'temel'))
from kopru import np, y, duyu, kafes, bellek, paket, girdi, sor, oku_dka, ac
F=5;R=27
masks=(np.arange(16)[:,None] & (1<<np.arange(4)))>0

def open_net(blob):
    inner,c=ac(blob)
    v,n,e=kafes._ac(inner)
    m=np.zeros((27,9),bool);w=np.zeros((27,9),'<f4')
    rr=np.repeat(np.arange(27),n)
    jj=(e['id'][:,None]==y.SRC[rr]).argmax(1)
    m[rr,jj]=True;w[rr,jj]=e['w']
    assert paket(kafes._kaydet(v,m,w),c)==blob
    return v,c,m,w

def guard(h,w):
    # Beş mevcut yanıtı koruyacak dört değişim yönü. Önceki cevap ve örnek depolanmaz.
    D=np.linalg.solve(h[:,:,:5],-h[:,:,5:]).astype('<f4')
    G=h[:,:,:5]@D+h[:,:,5:]
    residual=np.max(abs(G),axis=(1,2))
    margin=np.min(abs((h@w[...,None])[:,:,0]),axis=1)
    out=np.concatenate([D.reshape(R,20),residual[:,None],margin[:,None]],1).astype('<f4')
    assert np.isfinite(out).all()
    return out

def decode_recent(v,c,code):
    assert code.shape==(27,4,28) and code.dtype==np.uint8
    x=bellek.decode(code.tobytes(),4).reshape(108,56).astype('f')
    u,regions=girdi(x,c)
    if not np.array_equal(regions,np.repeat(np.arange(R),4)):raise ValueError('Yanlış bölgede kod')
    return np.tanh(np.einsum('rid,rjd->rij',u.reshape(R,4,56).astype(float),v[y.SRC].astype(float)))

def ask(first,second,third,mode,seed):
    # İlk ikisi ayrışmadıkça üçüncü bildirimin içeriği sonucu değiştiremez.
    need=first!=second
    if mode=='tum':use=np.ones_like(need)
    elif mode=='rastgele':
        use=np.random.default_rng([seed,134]).permutation(need.ravel()).reshape(need.shape)
    elif mode=='sec':use=need
    else:raise ValueError(mode)
    z=first.copy();z[use]=np.sign(first[use]+second[use]+third[use])
    return z,int(use.sum())

def local(w,m,G,h,target,mode='yerel'):
    # Tüm kollar güncel çıktıyı dikkate alır. Salt hız kontrolü durağan bölgeleri de hesaplar.
    w=w.astype(float)
    cur=y.sign((h@w[:,:,None])[:,:,0])
    active=(cur!=target).any(1)
    sel=np.flatnonzero(active) if mode!='tarama' else np.arange(len(w))
    out=w.astype('<f4');keep=m.copy()
    log=dict(bolge=int(active.sum()),cozum=0,ret=0,kapat=0,ac=0,aday=0)
    if not len(sel):return out,keep,log
    a=h[sel];g=G[sel].astype(float);base=w[sel];ms=m[sel,5:]
    T=target[sel]
    D=g[:,:20].reshape(-1,5,4)
    # Ek sütun için ana beş ağırlıkta eşlenik bir değişim yapılır.
    b=base[:,:5]-(D@base[:,5:,None])[:,:,0]
    H=a[:,:,:5]@D+a[:,:,5:]
    gap=T-(a[:,:,:5]@b[:,:,None])[:,:,0]
    if mode=='kapat':
        # Yalnız bir etkin bağlantıyı söndürme. Kalan ek katsayılar aynı kalır.
        candidates=ms[:,None,:]&(~np.eye(4,dtype=bool)[None])
        z=candidates*base[:,None,5:]
    else:
        if mode=='acik':candidates=np.ones((len(sel),1,4),bool)
        elif mode=='tek':
            candidates=np.concatenate([ms[:,None,:],np.logical_xor(ms[:,None,:],np.eye(4,dtype=bool)[None])],1)
        else:candidates=np.broadcast_to(masks,(len(sel),16,4))
        X=H[:,None]*candidates[:,:,None,:]
        Xt=X.swapaxes(2,3)
        z=np.linalg.solve(Xt@X+1.e-6*np.eye(4),Xt@gap[:,None,:,None])[...,0]
        log['cozum']=len(sel)*candidates.shape[1]
    log['aday']=len(sel)*candidates.shape[1]
    W=np.concatenate([b[:,None]+z@D.swapaxes(1,2),z],2).astype('<f4')
    err=np.abs(W.astype(float)-np.concatenate([b[:,None]+z@D.swapaxes(1,2),z],2)).sum(2)
    bound=err+g[:,20,None]*abs(z-base[:,None,5:]).sum(2)
    allow=bound<.95*g[:,21,None]
    pred=y.sign(W.astype(float)@a.swapaxes(1,2))
    # Gözlenen hata sayısı, sonra bağlantı sayısı, eşitlikte küçük değişiklik.
    loss=(pred!=T[:,None]).sum(2)*100+candidates.sum(2)*10+(candidates!=ms[:,None]).sum(2)
    loss=np.where(allow,loss,100000)
    i=np.arange(len(sel));j=loss.argmin(1)
    now=(cur[sel]!=T).sum(1)*100+ms.sum(1)*10
    change=(loss[i,j]<now)&active[sel]
    log['ret']=int((~allow).sum())
    out[sel[change]]=W[i,j][change];keep[sel[change],5:]=candidates[i,j][change]
    log.update(kapat=int((m&~keep).sum()),ac=int((~m&keep).sum()))
    return out,keep,log

def apply_local(blob,G,code,target,mode='yerel'):
    v,c,m,w=open_net(blob)
    h=decode_recent(v,c,code)
    result,mask,log=local(w,m,G,h,target,mode)
    updated=paket(kafes._kaydet(v,mask,result),c)
    return updated,log

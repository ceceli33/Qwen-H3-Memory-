"""QHM 115. Hızlı eylemin doğru sonuç getirme olasılığını öğrenip kalıcı yazımı seç."""
import sys, json, tempfile, hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'temel'))
from calistir import compile_stream,lock,tape,predict,counts,total,np,W,C
if not __debug__: raise RuntimeError('Denetimsiz çalıştırmayın')

def features(u,fast,y):
    # Yalnız görünür 12 sütun. y[t] nin etkisi en erken t+1 çerçevesinde.
    assert u.shape[-1]==12
    active=u[...,11]>0
    x=np.empty(fast.shape+(16,),dtype='f')
    V=np.zeros((len(u),64,6),'f')
    for t in range(u.shape[1]):
        h=u[:,t];f=fast[:,t];s=h[:,:,7];o=s*h[:,:,0];cue=h[:,:,10]
        x[:,t]=np.stack((f*s,f*o,f*cue,h[:,:,2],h[:,:,3],h[:,:,4]*f*s,h[:,:,5]*s*f,
                         h[:,:,6],h[:,:,9],V[...,0]*f,V[...,1]*f,V[...,2]*f,
                         V[...,3]*f,V[...,4]*f,V[...,5]*f,h[:,:,1]),-1)
        for k,obs,rate in ((0,f,.22),(1,f,.06),(2,cue,.18),(3,o,.14),
                            (4,y[:,t],.36),(5,y[:,t],.12)):
            a=active[:,t] if k<4 else y[:,t]!=0
            V[...,k]+=a*(rate*(obs-V[...,k]))
    return x
def inputs(w,z):
    log=predict(w,z)[0]
    fast=np.where(log>=0,1,-1).astype('b')
    y=z[...,12]
    return features(z[...,:12],fast,y),fast,y,z[...,11]>0
def train(exe,w):
    rng=np.random.default_rng(115025)
    X=[];Y=[]
    for first,n,c in [(115000,24,0),(115040,16,5)]:
        x,f,y,a=inputs(w,tape(exe,first,n,c))
        obs=y!=0
        X.append(x[obs]);Y.append((1+f[obs]*y[obs])*.5)
    x=np.concatenate(X);y=np.concatenate(Y)
    A=rng.normal(0,.24,(16,12)).astype('f')
    b=np.zeros(12,'f');v=rng.normal(0,.24,12).astype('f');e=np.zeros(1,'f')
    params=[A,b,v,e];initial=[k.copy() for k in params]
    m=[0.]*4;r=[0.]*4;it=0;loss=[]
    for epoch in range(5):
        idx=rng.permutation(len(y));cum=0
        for pos in range(0,len(idx),1024):
            sel=idx[pos:pos+1024];xi=x[sel];yi=y[sel]
            h=np.tanh(xi@A+b)
            l=h@v+e
            prob=1/(1+np.exp(-l))
            cum+=float((np.logaddexp(0,l)-l*yi).sum())
            d=(prob-yi)/len(sel)
            dh=d[:,None]*v*(1-h*h)
            it+=1
            for j,g in enumerate([xi.T@dh,dh.sum(0),h.T@d,d.sum(keepdims=True)]):
                m[j]=.9*m[j]+.1*g;r[j]=.999*r[j]+.001*g*g
                params[j]-=.005*(m[j]/(1-.9**it))/(np.sqrt(r[j]/(1-.999**it))+1.e-8)
        loss.append(round(cum/len(y),7))
    return params,dict(observations=len(y),loss=loss,movement=[float(np.linalg.norm(j-i)) for i,j in zip(initial,params)])

def trust(net,data,mode='celiski'):
    # Toplu hesaplanan h[t] aynı çerçeveden sonra gelen sonucu içermez.
    x,f,y,active=data
    A,b,v,e=net
    h=np.tanh(x@A+b)
    h=np.concatenate([h,np.ones(h.shape[:-1]+(1,),'f')],axis=3)
    original=np.r_[v,e];head=np.tile(original,(len(x),1))
    rng=np.random.default_rng(115080)
    score=np.zeros_like(y);seen=extra=0
    for i in range(0,y.shape[1],12):
        sl=slice(i,i+12)
        hh=h[:,sl].reshape(len(y),-1,13)
        s=y[:,sl].reshape(len(y),-1)
        target=(s*f[:,sl].reshape(s.shape)+1)*.5
        def read():
            return 1/(1+np.exp(-(hh@head[...,None])[...,0]))
        r=read()
        score[:,sl]=r.reshape(score[:,sl].shape)
        mask=s!=0
        seen+=int(mask.sum())
        if mode=='donuk':continue
        def update(prob,take):
            grad=((prob-target)*take)[:,None,:]@hh
            head[:]-=.035*grad[:,0]/np.maximum(1,take.sum(1,keepdims=True))
        update(r,mask)
        if mode in ('celiski','rastgele'):
            # Her blokta en fazla 32 tekil örnek ikinci kez işlenir, yeni sonuç üretilmez.
            key=rng.random(mask.shape)
            if mode=='celiski':
                key+=(x[:,sl,: ,0].reshape(s.shape)<0)|(x[:,sl,:,1].reshape(s.shape)<0)
            key[~mask]=-2
            ix=np.argpartition(key,-32,axis=1)[:,-32:]
            take=np.zeros_like(mask)
            np.put_along_axis(take,ix,True,axis=1)
            take&=mask
            extra+=int(take.sum())
            update(read(),take)
    return score,dict(seen=seen,replayed=extra,changed=int((np.linalg.norm(head-original,axis=1)>0).sum()),
                      movement=round(float(np.linalg.norm(head-original,axis=1).mean()),7))

def archive(f,ok):
    # 0 boş. Her kabulde o adresin en son kabul edilmiş işareti okunur.
    idx=np.arange(1,f.shape[1]+1,dtype=np.int16)[None,:,None]
    last=np.maximum.accumulate(np.where(ok,idx,0),axis=1)
    return np.where(last>0,np.take_along_axis(f,np.maximum(last-1,0),axis=1),0).astype('b')
def choose(exe,w,net):
    grid=[.5,.57,.64,.7,.75,.78,.8,.82,.84,.86,.88,.9]
    rows={str(t):[0,0] for t in grid}
    for start,c in [(115030,0),(115060,5)]:
        data=inputs(w,tape(exe,start,8,c))
        x,f,y,a=data
        prob,_=trust(net,data)
        for t in grid:
            mem=archive(f,a&(prob>=t))
            rows[str(t)][0]+=int(((mem!=y)&(y!=0)).sum())
            rows[str(t)][1]+=int(((mem[:,:-1]!=0)&(mem[:,1:]!=mem[:,:-1])).sum())
    return min(grid,key=lambda t:rows[str(t)][0]+2*rows[str(t)][1]),rows

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(file,document):
    obj=p/file
    if not obj.exists() and '--ilk' in sys.argv:
        with obj.open('x') as writer:json.dump(document,writer,ensure_ascii=False,indent=1,allow_nan=False)
    assert json.loads(obj.read_text())==document,file
def fit(exe):
    w,orig=lock(exe)
    net,log=train(exe,w)
    th,dev=choose(exe,w,net)
    cfg=dict(fit=log,dev=dev,threshold=th,source={j:digest(p/j) for j in
        ['PLAN.md','ogren.py','../temel/KILIT.json','../baglarca/paket/bellek.py']})
    save('EGITIM.json',cfg)
    print('Eşik',th,log,flush=True)
    return w,net,th
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t:fit(compile_stream(t))

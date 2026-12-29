"""QHM 117 · Bölgesel bağlantı seçimi. Yalnız NumPy ve toplu ölçüm."""
import os
for name in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[name]="1"
import sys,json
import numpy as np

R,F,C=27,5,9
POS=np.indices((3,3,3)).reshape(3,-1).T
OFFSET=np.array([[0,0,0],[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],
                 [0,0,1],[0,0,-1],[1,0,1],[-1,0,-1]])
SRC=((POS[:,None]+OFFSET)%3)@np.array([9,3,1])
assert np.all(np.diff(np.sort(SRC,axis=1),axis=1)>0)

def sign(x):
    return np.where(x>=0,1.,-1.)

def world(seed,scene):
    r=np.random.default_rng(seed)
    n=5 if scene in ("yogun","aldatici") else 2
    # Bütün koşullarda önceki ağ aynı kalır.
    v=r.normal(size=(R,12))/np.sqrt(12)
    x=r.normal(size=(R,9,12))
    y=sign(r.normal(size=(R,9)))
    count=np.ones((R,4))
    count[np.arange(R),r.integers(4,size=R)]=4.
    x=x[:,:4+n].copy()
    y=y[:,:4+n].copy()
    if scene=="durgun":
        x[:,4:]=x[:,:2]
        y[:,4:]=y[:,:2]
    a=np.tanh(np.einsum("rid,rkd->rik",x,v[SRC]))
    obs2=r.random((R,n,3))<np.array([.12,.12,.06])
    joint=r.random((R,n))<.30
    spoof=r.random((R,n))<.85
    if scene=="aldatici":
        obs2[:,:,:2]|=joint[:,:,None]
        obs2[:,:,2]|=joint&spoof
    if scene=="durgun":
        obs2[:]=False
    actions=sign(r.normal(size=(R,n,3)))
    rewards=actions*y[:,4:,None]*np.where(obs2,-1.,1.)
    obs=actions*rewards
    target=np.column_stack([y[:,:4],obs@np.array([.2,.2,.6])])
    future=y[:,4:]*np.where(r.random((R,n))<.06,-1.,1.)
    lottery=r.random((R,4))
    return (a,target,count,lottery),future,y

def batch(seeds,scene):
    g,z,y=zip(*(world(s,scene) for s in seeds))
    a,t,c,lot=tuple(np.vstack(v) for v in zip(*g))
    # Eski çıkış ilk beş bağlantıda kalibre edilir. Birlikte doğruysa güncelleme atlanır.
    w0=np.zeros((len(a),C))
    w0[:,:F]=(np.linalg.pinv(a[:,:4,:F])@t[:,:4,None])[...,0]
    p=sign(np.einsum("bij,bj->bi",a,w0))
    assert np.array_equal(p[:,:4],t[:,:4])
    sleep=(p==sign(t)).all(1)
    return (a,t,c,lot,w0,sleep),np.vstack(z),np.vstack(y)

def fit(g,mask,flat=False):
    a,t,c,_,w0,sleep=g
    freq=np.full_like(c,1.75) if flat else c
    wgt=np.column_stack([freq,2.*np.ones_like(t[:,4:])])
    h=a*mask[:,None,:]
    tr=h.transpose(0,2,1)*wgt[:,None,:]
    w=np.linalg.solve(tr@h+.012*np.eye(C),tr@t[:,:,None])[...,0]
    w[sleep]=w0[sleep]
    assert not np.any(w[~mask])
    return np.einsum("bij,bj->bi",h,w),w

def trial(g,mask):
    now,_=fit(g,mask)
    rows=[]
    for j in range(F,C):
        test=mask.copy()
        test[:,j]=True
        rows.append(fit(g,test)[0])
    return now,np.stack(rows,1)

def signal(g,now,pred):
    _,t,c,*_=g
    d=((now[:,None,:]-t[:,None,:])**2-(pred-t[:,None,:])**2)/4
    valid=np.abs(t[:,4:])>.95
    old=(d[:,:,:4]*c[:,None,:]).sum(2)
    new=d[:,:,4:]
    high=(new*valid[:,None,:]).sum(2)
    low=new.sum(2)-high
    margin=(pred[:,:,4:]-now[:,None,4:])*sign(t[:,None,4:])
    norm=7+2*new.shape[2]
    return np.stack([old,2*high,2*low,(margin*valid[:,None]).sum(2),
                     (margin*(~valid[:,None])).sum(2)],2)/norm

def start(n):
    return np.broadcast_to(np.arange(C)<F,(n,C)).copy()

def teach(seeds):
    inputs=[];goals=[]
    for scene in ("olagan","yogun"):
        g,z,_=batch(seeds,scene)
        now,pred=trial(g,start(len(z)))
        inputs.append(signal(g,now,pred).reshape(-1,5))
        u=np.column_stack([g[1][:,:4],z])
        cost=np.column_stack([g[2],2*np.ones_like(z)])
        gain=((now[:,None]-u[:,None])**2-(pred-u[:,None])**2)/4.
        goals.append(((gain*cost[:,None]).sum(2)/cost.sum(1)[:,None]).ravel())
    x,y=np.vstack(inputs),np.concatenate(goals)
    return np.linalg.solve(x.T@x+.01*np.eye(5),x.T@y)

def extend(g,model,match=None):
    m=start(len(g[0]))
    for j in range(4):
        now,pred=trial(g,m)
        f=signal(g,now,pred)
        score=f@model if match is None else f[:,:,:3].sum(2)
        score=np.where(m[:,F:],-np.inf,score)
        col=score.argmax(1)
        if match is None:
            need=(sign(g[1])!=sign(now)).any(1)
            keep=(score.max(1)>.025)&need
        else:
            keep=match>j
        m[np.arange(len(m))[keep],F+col[keep]]=True
    return m

def evaluate(seeds,scene,model):
    g,_,y=batch(seeds,scene)
    a,t,c,lot,w0,sleep=g
    n=len(a)
    grown=extend(g,model)
    adds=grown[:,F:].sum(1)
    rnd=start(n)
    rnd[:,F:]=np.argsort(np.argsort(lot,axis=1),axis=1)<adds[:,None]
    simple=extend(g,model,adds)
    for z in (rnd,simple):
        assert np.array_equal(z[:,F:].sum(1),adds)
    results={}
    for key,mask in (("sabit",start(n)),("tam",np.ones_like(grown)),("ag",grown),
                     ("rastgele",rnd),("esit_onem",grown),("basit",simple)):
        logit,w=fit(g,mask,key=="esit_onem")
        # Fiziksel olarak yalnız etkin bağlantılarla okuma aynı işareti vermeli.
        ii,jj=np.where(mask)
        ref=np.zeros_like(logit)
        np.add.at(ref,ii,a[ii,:,jj]*w[ii,jj,None])
        assert np.array_equal(sign(ref),sign(logit))
        old=sign(ref[:,:4])!=y[:,:4]
        new=sign(ref[:,4:])==y[:,4:]
        results[key]=dict(degisen_agirlik=int((np.abs(w-w0)>1e-10).sum()),hasar=int(old.sum()),onemli_hasar=int((old&(c==4)).sum()),
            maliyet=int((old*c).sum()),yeni_dogru=int(new.sum()),
            maliyet_yuzde=round(float(100*(old*c).sum()/(n*7)),4),
            yeni_yuzde=round(float(100*new.mean()),4),
            dolu=int(mask.sum()),ek=int(mask.sum()-n*F),
            buyuyen=int((mask.sum(1)>F).sum()),aktif=round(float(mask.sum()/n),5))
    v=results["ag"]
    passed=all(v["maliyet"]<=results[k]["maliyet"] and v["yeni_dogru"]>results[k]["yeni_dogru"]
               for k in ("rastgele","sabit")) and v["dolu"]<n*C
    return dict(dunya=len(seeds),bolge=n,uyuyan=int(sleep.sum()),eski=4*n,onemli=n,maliyet_tavan=7*n,
        yeni=int(y[:,4:].size),kapasite=n*C,kollar=results,gecis=passed if scene!="durgun" else v["ek"]==0)

def main(no):
    model=teach(range(117300,117340))
    sets={"pilot":range(117340,117360)} if no==3 else {"A":range(117360,117390),"B":range(117390,117420)}
    scenes=["durgun","olagan","yogun"]+([] if no==3 else ["aldatici"])
    data={l:{s:evaluate(seeds,s,model) for s in scenes} for l,seeds in sets.items()}
    result={s:all(d[s]["gecis"] for d in data.values()) for s in scenes}
    result["ana"]=all(result[s] for s in ("durgun","olagan","yogun"))
    return dict(oturum=no,gruplar=data,karar=result,egitim_dunya=40,secici_katsayi=5)

if __name__=="__main__":
    if len(sys.argv)!=2 or sys.argv[1] not in ("3","7") or not __debug__:
        raise SystemExit("python3 -B deney.py 3 veya 7")
    print(json.dumps(main(int(sys.argv[1])),sort_keys=True,allow_nan=False,ensure_ascii=False))

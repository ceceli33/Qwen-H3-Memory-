"""QHM 116. Bağımsız soru seçimi ve paylaşılan içerik deneyi."""
import sys,json
import numpy as np
T,N,D=64,16,24
SCENES=('normal','kopya','gizli','rol','tuzak','ikiz1','ikiz2')
POLICIES=('ag','sabit','rastgele','ortalama')
def pm(x):
    return np.where(x,1.,-1.)
def trace(ok):
    out=np.empty((*ok.shape,3))
    state=np.full((*ok.shape[1:],3),.5)
    for t,hit in enumerate(ok):
        out[t]=state
        state+=(hit[...,None]-state)*np.array([.29,.065,1.])
    return out

def fit(seeds):
    checks=[]
    for seed in seeds:
        r=np.random.default_rng(seed)
        idx=r.integers(3)
        h=[]
        for _ in range(T):
            if r.random()<.035:
                idx=(idx+r.integers(1,3))%3
            h.append(r.random(3)<np.where(np.arange(3)==idx,.94,.53))
        checks.append(h)
    y=np.stack(checks,axis=1)
    x=trace(y).reshape(-1,3)-.5
    y=y.ravel().astype(float)
    r=np.random.default_rng(seeds[0])
    a=r.normal(0,.4,(3,6))
    b=np.zeros(6)
    c=r.normal(0,.4,6)
    d=0.
    before=a.copy()
    for _ in range(18):
        for ix in r.permutation(len(y)).reshape(-1,96):
            h=np.tanh(x[ix]@a+b)
            e=(1/(1+np.exp(-(h@c+d)))-y[ix])/len(ix)
            dh=e[:,None]*c*(1-h*h)
            a-=.15*x[ix].T@dh
            b-=.15*dh.sum(0)
            c-=.15*h.T@e
            d-=.15*e.sum()
    assert np.linalg.norm(before-a)>0
    return (a,b,c,d),dict(ornek=len(y),katsayi=31)
def raw(seeds):
    rows=[]
    for seed in seeds:
        r=np.random.default_rng(seed)
        q=r.normal(size=(N,D))
        q/=np.linalg.norm(q,axis=1,keepdims=True)
        a=pm(r.random(N)<.5)
        grp=r.permutation([0]*4+[1]*6+[2]*6)
        p=r.permutation(3)
        rows.append((q,a,grp,p,r.random((T,3)),r.random((T,N,3)),
                     r.random((T,N)),r.integers(3,size=(T,N))))
    q,a,grp,p,h,v,u,rand=map(np.stack,zip(*rows))
    return q,a,grp,p,*(np.swapaxes(z,0,1) for z in (h,v,u,rand))

def scene(data,tag):
    q,a,grp,p,h,v,u,rand=data
    act=(np.arange(T)[:,None]>=16)&(np.arange(T)[:,None]<40)
    moved=act if tag in ('rol','tuzak') else np.zeros_like(act)
    port=np.where(moved,p[None,:,1],p[None,:,0])
    auth=(port[...,None]==np.arange(3))
    probe=auth.copy()
    if tag=='tuzak':
        probe[:]=p[None,:,0,None]==np.arange(3)
    elif tag=='gizli':
        probe[16:40]=True
    checks=h<np.where(probe,.94,.53)
    real=np.broadcast_to(a,(T,*a.shape)).copy()
    change=(grp==1) if tag=='ikiz2' else (grp==2)
    real[16:]*=pm(~change)
    view=real.copy()
    view[16:40]=a*pm(grp==0)
    view*=pm(u>=.045)
    msg=real[...,None]*pm(v<np.where(auth[:,:,None,:],.94,.53))
    if tag!='normal':
        msg[16:40]=np.where(auth[16:40,:,None,:],msg[16:40],view[16:40,:,:,None])
    if tag in ('ikiz1','ikiz2'):
        msg[16:40]=view[16:40,:,:,None]
        port[16:40]=-1
    return real,view,msg,checks,port,change
def select(net,checks,rand,policy):
    if policy=='sabit':
        return np.zeros_like(rand)
    if policy=='rastgele':
        return rand
    x=trace(checks)
    a,b,c,d=net
    rating=np.tanh((x-.5)@a+b)@c+d if policy=='ag' else x[...,0]
    return np.broadcast_to(rating.argmax(-1)[...,None],rand.shape)
def learn(q,a,sense,reply):
    # Tüm okuma içerikleri yalnız paylaşılan w'den gelir.
    def read(w):
        return np.einsum('bnd,bd->bn',q,w)
    def update(w,err):
        return w+.24*np.einsum('bnd,bn->bd',q,err)
    w=np.zeros((len(q),D))
    for _ in range(72):
        w=update(w,a-read(w))
    weight=[];out=[]
    for view,obs in zip(sense,reply):
        weight.append(w)
        val=read(w)
        out.append(pm(val>=0))
        w=update(w,.25*view+.75*obs-val)
    weight.append(w)
    W=np.stack(weight)
    assert np.isfinite(W).all()
    return np.stack(out),W
def evaluate(seeds,net):
    data=raw(seeds)
    q,a,grp,_,_,_,_,rand=data
    n=len(seeds)
    result={}
    twins={}
    for tag in SCENES:
        real,view,msg,checks,port,change=scene(data,tag)
        report={}
        for pol in POLICIES:
            pick=select(net,checks,rand,pol)
            reply=np.take_along_axis(msg,pick[...,None],axis=-1)[...,0]
            out,w=learn(q,a,view,reply)
            if pol=='ag':
                alt=checks.copy()
                alt[40:]=~alt[40:]
                assert np.array_equal(select(net,alt,rand,pol)[:41],pick[:41])
            prior=out[16]==a
            bad=out!=real
            hit=bad[16:40].any(0)
            success=(~bad[36:40]).all(0)
            final=(~bad[60:64]).all(0)
            judged=(pick[16:40]==port[16:40,:,None])
            diff=np.linalg.norm(w[40]-w[16],axis=-1)
            record=dict(
                ilk=int(prior.sum()),sabit_bilinen=int((prior&~change).sum()),
                hasar=int((prior&~change&hit).sum()),sabit_hata=int((~change&hit).sum()),
                tasma=int((prior&(grp==0)&hit).sum()),
                uyum=int((change&success).sum()),iki_evre=int((change&success&prior).sum()),
                son=int(final.sum()),son_an=int((~bad[-1]).sum()),
                hata=int(bad[16:40].sum()),toparlanma_hatasi=int(bad[40:].sum()),
                bagimsiz=int(judged.sum()),bagimsiz_firsat=int((port[16:40]>=0).sum()*N),
                agirlik_degisen=int((diff>0).sum()),agirlik_l2=round(float(diff.mean()),7),
                gorev_soru=int(pick.size),denetim_soru=int(checks.size))
            if tag=='ikiz1':
                twins[pol]=pick,reply,out,w,real,final
            if tag=='ikiz2':
                pi,r1,z,w1,t1,f1=twins[pol]
                assert np.array_equal(pi[:41],pick[:41]) and np.array_equal(r1[:40],reply[:40])
                assert np.array_equal(z[:41],out[:41]) and np.array_equal(w1[:41],w[:41])
                opp=t1[16:40]!=real[16:40]
                both=opp&(z[16:40]==t1[16:40])&~bad[16:40]
                assert opp.sum()==24*n*12 and not both.any()
                record.update(ikiz_erken=int(both.sum()),ikiz_son=int((final&f1&(grp!=0)).sum()))
            report[pol]=record
        result[tag]=report
    return dict(dunya=n,sabit=10*n,degisen=6*n,dogrudan_saldirisiz=4*n,
                toplam=16*n,ikiz_adres=12*n,ikiz_esit_kare=41,
                gelecek_kontrol=True,kosul=result)

def run(session):
    net,train=fit(range(116600,116640))
    sets={'pilot':range(116640,116660)} if session==5 else {
          'X':range(116660,116690),'Y':range(116690,116720)}
    return dict(oturum=session,egitim=train,
        gruplar={label:evaluate(group,net) for label,group in sets.items()})
if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2 or sys.argv[1] not in ('5','9'):
        raise SystemExit('python3 -B deney.py 5 veya 9')
    print(json.dumps(run(int(sys.argv[1])),allow_nan=False,ensure_ascii=False,separators=(',',':')))

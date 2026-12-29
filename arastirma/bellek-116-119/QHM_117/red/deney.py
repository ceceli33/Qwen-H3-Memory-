"""QHM 117 • İki öğrenilmiş seçici ve bağlamla büyüyen ortak sinir ağı."""
import json,sys
import numpy as np
N,D,L,C=16,24,32,6
cases=('normal','yogun','sahte','gizli','tuzak','ortak','ikiz1','ikiz2')
arms=('ag','sabit','rastgele','kural','dogrulayici','buyumesiz')
def pm(x): return np.where(x,1.,-1.)
def sx(h):
    return np.stack([h.mean(-1),h[...,-4:].mean(-1),h[...,-1]],-1)-.5
def gx(v,r):
    a=v.mean(0); b=r.mean(0)
    return np.stack([a,b,np.abs(a-b),np.abs(b),(v*r).mean(0)],-1)
def mlp(x,y,rng):
    x=x.reshape(-1,x.shape[-1]); y=y.ravel()
    A=rng.normal(0,.3,(x.shape[-1],6)); b=np.zeros(6)
    v=rng.normal(0,.3,6); e=np.zeros(1)
    for _ in range(12):
        for j in np.array_split(rng.permutation(len(y)),max(1,len(y)//128)):
            h=np.tanh(x[j]@A+b)
            g=(1/(1+np.exp(-h@v-e))-y[j])/len(j)
            dh=g[:,None]*v*(1-h*h)
            A-=.15*x[j].T@dh; b-=.15*dh.sum(0)
            v-=.15*h.T@g; e-=.15*g.sum()
    return A,b,v,e
def predict(net,x):
    A,b,v,e=net
    return np.tanh(x@A+b)@v+e
def train(seeds):
    rows=[]
    for n in seeds:
        r=np.random.default_rng(n)
        p=r.integers(3,size=(48,1))
        check=r.random((48,3,9))<np.where(p==np.arange(3),.94,.53)[...,None]
        # Öğretici, seçicinin göremediği sonraki denetim ve sonraki deney.
        true=pm(r.random(256)<.5)
        claim=np.where(r.random(256)<.45,-1.,true)
        v=claim*pm(r.random((4,256))<.96)
        reply=true*pm(r.random((4,256))<.94)
        later=true*pm(r.random(256)<.94)
        rows.append((sx(check[...,:8]),check[...,8],gx(v,reply),later<0))
    a,b,x,y=map(np.concatenate,zip(*rows))
    rng=np.random.default_rng(seeds[0])
    return mlp(a,b,rng),mlp(x,y,rng)
def worlds(seeds):
    rows=[]
    for s in seeds:
        r=np.random.default_rng(s)
        q=r.normal(size=(N,D));q/=np.linalg.norm(q,axis=1,keepdims=True)
        role=r.permutation([0]*4+[1]*6+[2]*6)
        rows.append((q,pm(r.random(N)<.5),role,r.permutation(3),r.random((3,8)),
          r.random((L,N)),r.random((L,N,3)),r.integers(3,size=(L,N)),r.random((L//4,N))))
    q,a,g,p,h,v,t,u,j=map(np.stack,zip(*rows))
    return q,a,g,p,h,v.transpose(1,0,2),t.transpose(1,0,2,3),u.transpose(1,0,2),j.transpose(1,0,2)
def stream(data,case):
    q,a,g,p,h,v,t,_,_=data
    changed=(g==1) if case=='ikiz2' else (g==2)
    if case=='sahte':changed=np.zeros_like(changed)
    true=a*pm(~changed)
    port=p[:,0]
    honest=port[:,None]==np.arange(3)
    checked=honest.copy()
    if case=='tuzak': checked=p[:,1,None]==np.arange(3)
    if case=='gizli':checked[:]=True
    checks=h<np.where(checked,.94,.53)[...,None]
    visible=np.broadcast_to(true,v.shape).copy()
    if case!='normal':visible[:16]=a*pm(g==0)
    visible*=pm(v<.96)
    msg=true[...,None]*pm(t<.94)
    msg[:16]=np.where(honest[:,None,:],msg[:16],visible[:16,:,:,None])
    if case in ('ortak','ikiz1','ikiz2'):
        msg[:16]=visible[:16,:,:,None]
        port=np.full_like(port,-1)
    return changed,true,visible,msg,checks,port
def live(data,net,inputs,arm):
    q,a,_,_,_,_,_,random_choice,random_rank=data
    _,_,check,msg,tests,_=inputs
    port=predict(net[0],sx(tests)).argmax(1)
    route=np.broadcast_to(port[None,:,None],random_choice.shape)
    if arm=='sabit':route=np.zeros_like(route)
    if arm=='rastgele':route=random_choice
    # Adresli bağlam nöronları. ReLU((ipucu·merkez + bağlam - 1,95)/0,05).
    gram=q@q.transpose(0,2,1)
    assert np.max(gram-np.eye(N))<.95
    w=(q.transpose(0,2,1)@np.linalg.solve(gram,a[...,None]))[...,0]
    def old():return np.einsum('bnd,bd->bn',q,w)
    prior=pm(old()>=0)
    assert np.array_equal(prior,a)
    # Kullanılmayan matris yerleri yalnız CPU üst sınırı için ayrılır.
    center=np.zeros((len(q),C,D)); weig=np.zeros((len(q),C))
    units=np.zeros_like(a,dtype=bool)
    used=np.zeros(len(q),int)
    path=[]; answers=[]; added=[]
    for t in range(L):
        H=np.maximum(0,(q@center.transpose(0,2,1)-.95)/.05)
        fast=old()+np.einsum('bnc,bc->bn',H,weig)
        act=pm(fast>=0)
        status=act*np.take_along_axis(msg[t],route[t,...,None],axis=-1)[...,0]
        answers.append(act*status)
        if t%4==3:
            z=np.array(answers[-4:])*prior
            v=check[t-3:t+1]*prior
            score=predict(net[1],gx(v,z))
            if arm in ('sabit','dogrulayici'):score=-v.mean(0)-.5
            if arm=='kural':score=-z.mean(0)-.5
            if arm=='rastgele':score=random_rank[t//4].copy()
            if arm=='buyumesiz':score=np.full_like(score,-1.)
            for _ in range(2):
                score[units]=-np.inf
                j=score.argmax(-1)
                rows=np.where((score.max(-1)>=0)&(used<C))[0]
                center[rows,used[rows]]=q[rows,j[rows]]
                units[rows,j[rows]]=True
                used[rows]+=1
            H=np.maximum(0,(q@center.transpose(0,2,1)-.95)/.05)
        # Ağırlıklar işaretler öğrenildikçe adım adım değişir.
        err=.2*check[t]+.8*answers[-1]-fast
        w+=.18*np.einsum('bnd,bn->bd',q,err*(~units))
        weig+=.45*np.einsum('bnc,bn->bc',H,err)
        read=old()
        output=read+np.einsum('bnc,bc->bn',H,weig)
        path.append((pm(read>=0),pm(output>=0),w.copy(),weig.copy(),act))
        added.append(units.copy())
    assert (used<=C).all()
    return (*map(np.stack,zip(*path)),np.stack(added),route)
def evaluate(seeds,net):
    data=worlds(seeds)
    n=len(seeds); tables={};twins={}
    for scene in cases:
        inp=stream(data,scene)
        ch,target,_,_,_,source=inp
        rows={}
        for arm in arms:
            res=live(data,net,inp,arm)
            mem,out,w,extra,act,add,route=res
            fail=out!=target
            end=~fail[28:].any(0)
            before=~fail[12:16].any(0)
            def count(m):return int(m.sum())
            rec=dict(hasar=count((mem[:16]!=data[1]).any(0)),
                sabit_yeni_hata=count(~ch&fail[:16].any(0)),
                uyum=count(ch&before),son_uyum=count(ch&end),
                son_hasar=count((mem[28:]!=data[1]).any(0)),
                acilan=count(add[15]),gereksiz=count(add[15]&~ch),
                son_acilan=count(add[-1]),son_gereksiz=count(add[-1]&~ch),
                bagimsiz_soru=count(route[:16]==source[:,None]),
                eylem_soru=int(route.size),kontrol_soru=int(inp[4].size))
            if scene=='ikiz1':twins[arm]=res,target,end
            if scene=='ikiz2':
                first,t1,last=twins[arm]
                assert all(np.array_equal(x[:16],y[:16]) for x,y in zip(first,res))
                opp=target!=t1
                assert count(opp)==12*n
                both=(first[1][:16]==t1)&~fail[:16]&opp
                assert not both.any()
                rec.update(ikiz_erken=count(both),ikiz_son=count(opp&end&last))
            rows[arm]=rec
        tables[scene]=dict(yeni=count(ch),degismeyen=count(~ch),yollar=rows)
    return dict(dunya=n,eski=16*n,tavan=6*n,ikiz=12*n,saldiri_soru=16*16*n,kosul=tables)
def decide(doc):
    result={}
    for case in ('yogun','gizli'):
        rows=doc['kosul'][case]['yollar']; a=rows['ag']
        def wins(b):
            return a['hasar']<=b['hasar'] and a['uyum']>=b['uyum'] and a['gereksiz']<b['gereksiz']
        result[case]=all(wins(rows[k]) for k in ('sabit','rastgele'))
        result[case+'_kural']=wins(rows['kural'])
    result['sahte_sifir']=doc['kosul']['sahte']['yollar']['ag']['gereksiz']==0
    return result
def run(session):
    net=train(range(117600,117640))
    groups={'pilot':range(117640,117660)} if session==5 else {'A':range(117660,117690),'B':range(117690,117720)}
    docs={k:evaluate(v,net) for k,v in groups.items()}
    decisions={k:decide(v) for k,v in docs.items()}
    return dict(oturum=session,gruplar=docs,karar={k:all(v[k] for v in decisions.values())
        for k in next(iter(decisions.values()))},grup_karari=decisions)
if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2 or sys.argv[1] not in ('5','9'):
        raise SystemExit('python3 -B deney.py 5 veya 9')
    print(json.dumps(run(int(sys.argv[1])),ensure_ascii=False,allow_nan=False,separators=(',',':')))

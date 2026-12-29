"""QHM 119. Sınırlı DKA1 izi ve gecikmiş bağımsız gözlemle pekiştirme."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'temel'))
from kopru import bellek
import numpy as np

OLD,N,LATE,B=16,32,12,8
BRANCH=('bagimsiz','bilinen_kopya','gizli_kopya','ortak_hata')
ARMS=('yok','rastgele','oy','erken','uyanik','uyku')
TRAIN=range(719200,719232)
TRACE=np.dtype([('code','u1',(28,)),('vote','i1'),('priority','<f4')],align=False)
assert TRACE.itemsize==33

def _reports(g,t):
    def witness(prob):
        return t*np.where(g.random(len(t))<prob,-1,1)
    f=witness(.25);a,b,c,d=[witness(.1) for _ in range(4)]
    return f,dict(bagimsiz=((0,1,2,3,4),(f,a,b,c,d)),
                  bilinen_kopya=((0,0,0,1,2),(f,f,f,a,b)),
                  gizli_kopya=((0,1,2,3,4),(f,f,f,a,b)),
                  ortak_hata=((0,1,2,3,4),(f,a,a,a,a)))

def _votes(ids,obs):
    # Kaynak kimliği çevreden gelir. Aynı kimlik yalnız bir kez sayılır.
    unique={k:v for k,v in zip(ids,obs)}
    cols=list(unique.values())
    assert len(cols) in (3,5)
    s=np.sum(cols,axis=0)
    # ±1, ±2 ... kodlarının büyüklüğü kanıt hücresini belirtir.
    return np.sign(s)*((abs(s)+1)//2 + (2 if len(cols)==5 else 0))

def _fit():
    # Beş mutabakat düzeyinin güvenilirliği. Sınama doğrusu bu yola girmez.
    total=np.zeros(5,int);ok=np.zeros(5,int)
    for seed in TRAIN:
        g=np.random.default_rng([seed,381])
        t=g.choice([-1,1],N)
        _,e=_reports(g,t)
        later=t*np.where(g.random(N)<.05,-1,1)
        for k in ('bagimsiz','bilinen_kopya'):
            v=_votes(*e[k]);q=abs(v)-1
            total+=np.bincount(q,minlength=5)
            ok+=np.bincount(q[np.sign(v)==later],minlength=5)
    return (2*(ok+1)/(total+2)-1).astype('f'),total

def _unit(x):
    row=bellek.decode(x,4).astype('f')
    return row/np.linalg.norm(row)

def _step(w,x,t):
    before=w@x
    w+=np.float32(.75*(t-before))*x
    return before

def _stream(codes,old_f,first,late_f,src,random):
    for raw,f in zip(codes[:OLD],old_f):yield raw,f,None,0.
    for j,f in enumerate(first):
        evidence=None if src is None else (src[0],tuple(v[j] for v in src[1]))
        yield codes[j+OLD],f,evidence,random[j]
    for raw,f in zip(codes[OLD+N:],late_f):yield raw,f,None,0.

def _learner(events,weight,mode):
    # Eğitim işlevi sorgu hedefi, ilk model kopyası veya kaçırılmış iz almaz.
    w=np.zeros(56,'f')
    for _ in range(OLD):
        raw,label,_,_=next(events);_step(w,_unit(raw),label)
    keep=np.zeros(B,dtype=TRACE)
    keep['priority']=-np.inf
    for j in range(N):
        raw,label,obs,rand=next(events);u=_unit(raw)
        _step(w,u,label)
        if mode=='yok':continue
        v=_votes(*obs)
        priority=float(1. if mode=='oy' else weight[abs(v)-1])-np.sign(v)*(w@u)
        if mode=='rastgele':priority=rand
        k=keep['priority'].argmin()
        if priority>keep['priority'][k]:
            keep[k]=(np.frombuffer(raw,'u1'),v,priority)
    def reinforce():
        for r in keep:
            x=_unit(r['code'].tobytes());v=int(r['vote'])
            target=np.sign(v)*(1. if mode=='oy' else weight[abs(v)-1])
            _step(w,x,target)
    if mode=='erken':reinforce()
    for _ in range(LATE):
        raw,label,_,_=next(events);_step(w,_unit(raw),label)
    if mode in ('rastgele','oy','uyanik','uyku'):reinforce()
    return w,keep[:0] if mode=='yok' else keep

def _world(seed,weight):
    # Puanlama verisi öğrenicinin dışındadır. Akış, yalnız ileri giden yineleyicidir.
    g=np.random.default_rng([seed,511])
    codes=[bellek.encode(x,4) for x in g.uniform(-1,1,(OLD+N+LATE,56)).astype('f')]
    assert all(len(x)==28 for x in codes) and len(set(codes))==len(codes)
    old_f=g.choice([-1,1],OLD);truth=g.choice([-1,1],N)
    first,ev=_reports(g,truth)
    late_f=g.choice([-1,1],LATE);random=g.random(N)
    old=np.stack([_unit(t) for t in codes[:OLD]])
    cur=np.stack([_unit(t) for t in codes[OLD:OLD+N]])
    noisy=np.stack([_unit(bellek.encode(np.clip(bellek.decode(t,4)+g.normal(0,.10,56),-1,1),4)) for t in codes[OLD:OLD+N]])
    init,_=_learner(_stream(codes,old_f,first,late_f,None,random),weight,'yok')
    init_m=(cur@init)*truth
    init_old=(old@init)*old_f>0
    init_new=init_m>0
    init_noisy=(noisy@init)*truth>0
    lookup={key:i for i,key in enumerate(codes[OLD:OLD+N])}
    result={}
    def count(x):return int(np.count_nonzero(x))
    for condition,src in ev.items():
        row={}
        for mode in ARMS:
            w,keep=_learner(_stream(codes,old_f,first,late_f,src,random),weight,mode)
            margin=(cur@w)*truth
            original=(old@w)*old_f>0
            pred=margin>0
            ids=np.array([lookup[v['code'].tobytes()] for v in keep],int)
            right=np.sign(keep['vote'])==truth[ids]
            d=margin[ids]-init_m[ids]
            row[mode]=dict(n=N,eski_n=OLD,ilk_dogru=count(init_new),son_dogru=count(pred),
                ilk_eski=count(init_old),son_eski=count(original),
                duzelen=count(pred&~init_new),bozulan=count(~pred&init_new),
                eski_kayip=count(init_old&~original),eski_kazanc=count(original&~init_old),
                gurultulu_ilk=count(init_noisy),gurultulu_son=count((noisy@w)*truth>0),
                secim_dogru=count(right),secim_yanlis=count(~right),
                pekisen_dogru=count(right&(d>0)),pekisen_yanlis=count(~right&(d<0)),
                iz_sayisi=len(ids),guncelleme=OLD+N+LATE+len(ids))
            assert row[mode]['son_dogru']==row[mode]['ilk_dogru']+row[mode]['duzelen']-row[mode]['bozulan']
            if mode=='uyanik':control=w
            if mode=='uyku':assert np.array_equal(w,control)
        result[condition]=row
    return result

def evaluate(seed,n_worlds):
    seed=int(seed);n_worlds=int(n_worlds)
    if n_worlds<1 or seed<0 or set(range(seed,seed+n_worlds)).intersection(TRAIN):raise ValueError('Test tohumları')
    weight,total=_fit()
    summed={};delta={k:{m:[] for m in ARMS if m!='uyku'} for k in BRANCH}
    for s in range(seed,seed+n_worlds):
        scores=_world(s,weight)
        for k,rows in scores.items():
            group=summed.setdefault(k,{})
            for m,r in rows.items():
                dest=group.setdefault(m,{})
                for key,num in r.items():dest[key]=dest.get(key,0)+num
                if m!='uyku':delta[k][m].append(rows['uyku']['son_dogru']-r['son_dogru'])
    g=np.random.default_rng([seed,103])
    ix=g.integers(n_worlds,size=(5000,n_worlds))
    ci={}
    for k,arms in delta.items():
        ci[k]={}
        for m,a in arms.items():
            z=np.array(a)*100/N
            ci[k][m]=np.round([z.mean(),*np.quantile(z[ix].mean(1),[.025,.975])],5).tolist()
        assert summed[k]['uyku']==summed[k]['uyanik']
    return dict(tohum=seed,dunya=n_worlds,egitim=[TRAIN.start,TRAIN.stop-1],guven=weight.tolist(),
                hucre_n=total.tolist(),sinir=B,agirlik_bayt=56*4,iz_bayt=B*TRACE.itemsize,
                guven_bayt=weight.nbytes,kosullar=summed,esli=ci,esit_sira=True)

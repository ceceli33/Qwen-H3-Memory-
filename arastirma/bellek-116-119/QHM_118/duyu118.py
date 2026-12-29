"""QHM 118. DKA1 v2 4 bit, tek duyuyla başka bir duyunun özetini arama."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'temel'))
import kopru
bellek=kopru.bellek
np=kopru.np

_SENSE={'image':slice(0,24),'audio':slice(24,56)}
_OTHER={'image':slice(24,56),'audio':slice(0,24)}
_CAL=tuple(range(118801,118805))
_NOISE={'0':0.,'0.03':.03,'0.1':.1}
_GROUP=('eski','yeni','dis','benzer')
_METHOD=('kati','oran','esnek')


def _nearest(mem, queries, sense):
    """Tamsayı uzaklığı ve boyutla düzeltilmiş uzaklık. Zaman aramaya girmez."""
    m=bellek.quant(mem[:,_SENSE[sense]],4).astype(np.int32)
    q=bellek.quant(queries,4).astype(np.int32)
    d=(q*q).sum(1,dtype=np.int32)[:,None]+(m*m).sum(1,dtype=np.int32)[None,:]-2*(q@m.T)
    j=d.argmin(1)
    d1,d2=np.partition(d,1,axis=1)[:,:2].T
    exact=(d1==0)&(d2>0)
    ratio=d1.astype(np.float32)/np.maximum(d2,1).astype(np.float32)
    relative=(d1<d2)&(ratio<np.float32(.65))
    # 96, 24 ve 32'nin ortak katı. Karmaşık sayısal eşik hesabına gerek yok.
    return j,exact,relative,d1*(96//q.shape[1])


def match(bank,query,sense,cal):
    """Banka RelativeRing nesnesi. Tekil ve yeterince yakınsa (zaman, karşı özet)."""
    if sense not in _SENSE or bank.version!=2 or bank.b!=4:
        raise ValueError('DKA1 v2, 4 bit, image veya audio gerekiyor')
    if query is None: return None
    q=np.asarray(query,dtype='f')
    if q.shape!=((24 if sense=='image' else 32),):raise ValueError('Sorgu boyutu')
    if not np.isfinite(q).all():return None
    ticks,flags,v=bank.rows()
    ids=np.flatnonzero(flags==3)
    if len(ids)<2:return None
    j,_,ok,d=_nearest(v[ids],q[None,:],sense)
    if not ok[0] or d[0]>cal['limit96']:return None
    k=ids[j[0]]
    return int(ticks[k]),v[k,_OTHER[sense]].copy()


def _bank(x):
    bank=bellek.RelativeRing(4,126,(.65,.65))
    for t,row in enumerate(x):bank.put(row,t,3)
    raw=bank.dump()
    assert len(raw)==4096 and bank.step==32 and raw[:5]==b'DKA1\x02'
    return bellek.RelativeRing.load(raw)


def _cases(seed):
    rng=np.random.default_rng([int(seed),11805])
    # 117 ile aynı RGB8/PCM16 üreticisi. Her bölgede dokuz ayrı olay.
    x=kopru.duyu.ham(seed).transpose(1,0,2).reshape(243,56)
    # Son iki turda aynı bölgede gözlenen iki kaydın arasında, hiç yazılmamış bir örnek.
    near=(.65*x[-27:]+.35*x[-54:-27]).astype('f')
    for end in (108,243):
        bank=_bank(x[:end])
        ticks,flags,v=bank.rows()
        assert (flags==3).all() and np.array_equal(ticks,np.arange(max(0,end-126),end))
        if end==108:
            raw=x[:108]
            groups={'eski':slice(0,108)}
        else:
            raw=np.vstack((x,near))
            groups={'yeni':slice(117,243),'dis':slice(0,117),'benzer':slice(243,270)}
        target=np.arange(len(raw))
        # Dışarıdaki olayların gerçek sıra numarası hiçbir etkin yuvada yoktur.
        for level,sigma in _NOISE.items():
            noisy=raw if not sigma else np.clip(raw+rng.normal(0,sigma,raw.shape),-1,1).astype('f')
            for sense,sl in _SENSE.items():
                j,exact,ratio,d=_nearest(v,noisy[:,sl],sense)
                correct=ticks[j]==target
                for group,sel in groups.items():
                    yield sense,level,group,correct[sel],exact[sel],ratio[sel],d[sel]


def calibrate():
    """İki duyu için ortak tek üst sınır. Test tohumları kullanılmaz."""
    wrong=[]; mild=[]
    for seed in _CAL:
        for _,level,group,correct,exact,ratio,d in _cases(seed):
            wrong.extend(d[ratio & ~correct].tolist())
            if level=='0.03' and group in ('eski','yeni'):
                mild.extend(d[ratio & correct].tolist())
    # Hafif sapmada doğru uzaklıkların %99'unu hedefle. İlk yanlışın bir birim altına sınırla.
    goal=int(np.quantile(mild,.99,method='higher'))
    first=min(wrong,default=96*225+1)
    return dict(tohumlar=list(_CAL),oran=.65,hedef96=goal,ilk_yanlis96=first,
                limit96=max(0,min(goal,first-1)),cakisik_yanlis=wrong.count(0))


def evaluate(cal,seed,n_worlds):
    seed,n_worlds=int(seed),int(n_worlds)
    seeds=range(seed,seed+n_worlds)
    if n_worlds<1 or seed<0 or set(seeds).intersection((*_CAL,*cal['tohumlar'])):
        raise ValueError('Kalibrasyondan bağımsız test tohumları gerekli')
    counts={s:{level:{group:{name:dict(dogru=0,yanlis=0,ret=0) for name in _METHOD}
                           for group in _GROUP} for level in _NOISE} for s in _SENSE}
    for k in seeds:
        for s,level,group,ok,exact,ratio,d in _cases(k):
            for method,accept in zip(_METHOD,(exact,ratio,ratio & (d<=cal['limit96']))):
                a=counts[s][level][group][method]
                a['dogru']+=int((accept & ok).sum())
                a['yanlis']+=int((accept & ~ok).sum())
                a['ret']+=int((~accept).sum())
    return dict(tohum=seed,dunya=n_worlds,limit96=int(cal['limit96']),sonuclar=counts)

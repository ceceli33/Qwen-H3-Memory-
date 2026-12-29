"""Kilitli sınama, değişmeyen çiftli karşılaştırmalar ve kontrol müdahaleleri."""
from ogren import *
def numbers(z,mem):
    d=counts(z,mem)
    real=z[...,13];active=z[...,11]>0
    prev=np.roll(mem,1,1);prev[:,0]=0
    change=(mem!=prev)&active
    assert not np.any(change&(mem==0))
    for k,x in dict(blank=(mem==0)&active,first=change&(prev==0),overwrite=change&(prev!=0),
                    harmed=change&(prev==real),fixed=change&(prev!=0)&(mem==real)).items():
        d[k]=x.sum((1,2))
    assert (d['harmed']+d['fixed']==d['overwrite']).all()
    return d
def learned(net,th,data,mode='celiski'):
    x,f,y,a=data
    score,stats=trust(net,data,mode)
    return archive(f,a&(score>=th)),stats
def evaluate(exe,w,net,th,start,md,bag=None):
    z=tape(exe,start,24,md)
    data=inputs(w,z)
    x,f,y,a=data
    s=z[...,7];fast=np.where(a,f,0)
    # İlk etkin adım yalnızca maske geçmişinden.
    first=a&~np.concatenate([np.zeros_like(a[:,:1]),a[:,:-1]],axis=1)
    manual=archive(f,first|(a&(s==f)))
    raw={}
    for tag,mem in [('S',s),('Q113',z[...,14]),('Q114',fast),('uzlasi',manual)]:
        # Kaydırmada son etkinlik sonrası sıfır yalnızca etkin olmayan hücre.
        raw[tag]=numbers(z,mem)
    adaptation={}
    modes=['celiski','rastgele','provasiz','donuk'] if md in (0,5) else ['celiski']
    for mode in modes:
        mem,stats=learned(net,th,data,mode)
        raw[mode]=numbers(z,mem)
        adaptation[mode]=stats
        if mode=='celiski' and md==0:
            from depo import probe
            archive_test=probe(bag,mem,z[...,13],start)
    if 'rastgele' in adaptation:
        assert adaptation['celiski']['replayed']==adaptation['rastgele']['replayed']>0
    rng=np.random.default_rng(start)
    boot=rng.integers(24,size=(10000,24))
    groups={}
    for i,label in enumerate(list(W)+['hepsi']):
        idx=np.arange(i,len(z),5) if i<5 else np.arange(len(z))
        by={tag:total(d,idx) for tag,d in raw.items()}
        if i==5:
            for tag,d in by.items():
                d['passed']=sum(int(groups[k]['arms'][tag]['pass']) for k in W)
                del d['pass']
        diff={}
        for tag,d in raw.items():
            if tag=='celiski':continue
            delta=(raw['celiski']['full'][idx]-d['full'][idx]).reshape(24,-1).sum(1)
            diff[tag]=[int(delta.sum()),*np.quantile(delta[boot].sum(1),[.025,.975],method='nearest').tolist()]
        groups[label]=dict(arms=by,delta=diff)
    result=dict(groups=groups,online=adaptation)
    if md==0:result['archive']=archive_test
    print(start,md,[(k,v['full'],v['passed']) for k,v in by.items()],flush=True)
    return result

def controls(exe,w,net,th):
    z=tape(exe,115300,4)
    data=inputs(w,z)
    x,f,y,a=data
    m=learned(net,th,data)[0]
    altered=z.copy()
    altered[...,13:]*=-1
    alt=inputs(w,altered)
    assert all(np.array_equal(i,j) for i,j in zip(data,alt))
    assert np.array_equal(m,learned(net,th,alt)[0])
    altered=z.copy()
    altered[...,8]=5-altered[...,8]
    assert np.array_equal(x,features(altered[...,:12],f,y))
    alt=inputs(w,altered)
    other=learned(net,th,alt)[0]
    fut=tape(exe,115300,4,6)
    ordinary=(np.arange(len(z))%5)!=3
    later=learned(net,th,inputs(w,fut))[0]
    assert np.array_equal(m[ordinary,:96],later[ordinary,:96])
    absent=tape(exe,115300,4,1)
    base=learned(net,th,inputs(w,absent))[0]
    assert np.array_equal(base[~ordinary],later[~ordinary])
    assert np.array_equal(absent[~ordinary,:,:,:13],fut[~ordinary,:,:,:13])
    # ±1 zıt hedeflerde her iki dünyanın aynı anda kazanması mümkün değil.
    opp=absent[~ordinary,:,:,13]!=fut[~ordinary,:,:,13]
    assert opp.sum()==4*64*32
    return dict(forbidden_fields_equal=True,before_reversal_equal=True,twins_equal=True,
        twin_opposite=int(opp.sum()),cost_direct=0,
        cost_indirect=int((m!=other).sum()),cost_actions=int((f!=alt[1]).sum()),cost_N=int(a.sum()))

def verdict(doc):
    checks={}
    for g in 'AB':
        table=doc[g]['standart']['groups']
        checks[g]=dict(standard=table['hepsi']['arms']['celiski']['passed']==5,
            shifted=doc[g]['kaydirilmis']['groups']['hepsi']['arms']['celiski']['passed']==5,
            normal=table['normal']['delta']['Q113'][0]>=0,
            hard=all(table[world]['delta'][tag][1]>0 for world in ('kopya','aldatici') for tag in ('Q113','uzlasi')))
    return dict(checks=checks,promote=all(all(test.values()) for test in checks.values()))
if __name__=='__main__':
    from depo import build
    save('KILIT.json',{s:digest(p/s) for s in ('EGITIM.json','sina.py','depo.py','../baglarca/paket/bellek.py')})
    with tempfile.TemporaryDirectory() as root:
        exe=compile_stream(root)
        w,net,th=fit(exe)
        bank=build(Path(root))
        doc=dict(lock=digest(p/'KILIT.json'),controls=controls(exe,w,net,th))
        for g,start in zip('AB',(115100,115200)):
            doc[g]={}
            for md in (0,5,1,3,4):
                doc[g][C[md]]=evaluate(exe,w,net,th,start,md,bank)
        doc['decision']=verdict(doc)
        print(doc['decision'],flush=True)
        save('SONUC.json',doc)

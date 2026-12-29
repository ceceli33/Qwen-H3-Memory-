"""QHM 119. Tam tarama ve yerel düzeltmenin eşliği ve işlemci süresi."""
from pathlib import Path
from itertools import permutations
from time import process_time_ns, perf_counter_ns
import gc
import yerel as y
np=y.np

MODES=('tarama','yerel','tek')
COUNTS=(0,1,4,13,27)
ORDER=tuple(permutations(MODES))
BATCH=7

def _measure(func,batch):
    t=perf_counter_ns()
    p=process_time_ns()
    for _ in range(batch):
        func()
    d=process_time_ns()-p
    w=perf_counter_ns()-t
    return d/(1000*batch),w/(1000*batch)

def _bench(call,batch):
    # Aynı girişe her defasında sıfır değişiklikle başla. Her sıra iki kez.
    rows={k:[] for k in MODES}
    for k in MODES:
        for _ in range(3):
            call[k]()
    for order in ORDER+ORDER[::-1]:
        for k in order:
            rows[k].append(_measure(call[k],batch))
    result={}
    for k,points in rows.items():
        a=np.array(points)
        q25,cpu,q75=np.quantile(a[:,0],[.25,.5,.75])
        result[k]=dict(cpu_us=round(float(cpu),3),q25_us=round(float(q25),3),
                       q75_us=round(float(q75),3),duvar_us=round(float(np.median(a[:,1])),3))
    result['hiz']=round(result['tarama']['cpu_us']/result['yerel']['cpu_us'],5)
    return result

def _test(blob,G,code,target,active,batch):
    v,c,m,w=y.open_net(blob)
    h=y.decode_recent(v,c,code)
    assert target.shape==(27,4) and np.isin(target,[-1,1]).all()
    calls={'cekirdek':{},'uctan_uca':{}}
    models={};outputs={};row={}
    for k in MODES:
        calls['cekirdek'][k]=lambda k=k:y.local(w,m,G,h,target,mode=k)
        calls['uctan_uca'][k]=lambda k=k:y.apply_local(blob,G,code,target,mode=k)
        ww,mm,log=calls['cekirdek'][k]()
        model,detail=calls['uctan_uca'][k]()
        assert detail==log and log['bolge']==active
        assert log['cozum']==dict(tarama=432,yerel=16*active,tek=5*active)[k]
        v2,c2,m2,w2=y.open_net(model)
        assert np.array_equal(v,v2) and np.array_equal(c,c2)
        assert np.array_equal(w2,ww) and np.array_equal(mm,m2)
        decoded=y.bellek.decode(code.tobytes(),4).reshape(108,56).astype('f')
        ans=y.sor(model,decoded).reshape(27,4)
        assert np.array_equal(ans,y.y.sign((h@ww[:,:,None])[:,:,0]))
        models[k]=model;outputs[k]=ans
        row[k]=dict(cozum=log['cozum'],hedef_uyumu=int((ans==target).sum()),
                    bag=int(mm.sum()),bayt=len(model),yanit_farki=int((ans!=outputs['tarama']).sum()))
    row['esit']=models['tarama']==models['yerel']
    assert row['esit'] and row['yerel']['yanit_farki']==0
    if not active:assert models['yerel']==blob
    metrics={key:_bench(fns,batch) for key,fns in calls.items()}
    return row,metrics

def evaluate(folder,batch=BATCH):
    """Sayımlar, ardından sürelere ait bağımsız sözlük döndürür."""
    folder=Path(folder);blob=(folder/'ilk.b3d').read_bytes()
    G,code,report=[np.load(folder/(key+'.npy'),allow_pickle=False) for key in ('yon','kod','hedef')]
    assert G.shape==(27,22) and report.shape==(27,4) and np.isin(report,[-1,1]).all()
    assert isinstance(batch,int) and batch>0
    v,c,m,w=y.open_net(blob)
    h=y.decode_recent(v,c,code)
    current=y.y.sign((h@w[:,:,None])[:,:,0])
    rng=np.random.default_rng(929119)
    order=rng.permutation(27)
    other=report.astype(float).copy()
    same=np.flatnonzero((current==other).all(1))
    other[same,rng.integers(4,size=len(same))]*=-1
    cnt=dict(bolge=27,sorgu=108,tohum=929119,esitlik_kontrolu=5,
             yapay_ayrisma=int(len(same)),kosullar={})
    times=dict(birim='mikrosaniye',blok=2*len(ORDER),isinma=3,cagri_blok=batch,
               cpu='process_time_ns',duvar='perf_counter_ns',joule=None,kosullar={})
    collect=gc.isenabled()
    try:
        gc.disable()
        for n in COUNTS:
            t=current.copy();t[order[:n]]=other[order[:n]]
            row,speed=_test(blob,G,code,t,n,batch)
            cnt['kosullar'][str(n)]=row
            times['kosullar'][str(n)]=speed
    finally:
        if collect:gc.enable()
    return cnt,times

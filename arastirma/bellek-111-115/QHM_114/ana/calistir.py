"""Geliştirmede ortak görünür kaybı kilitle, sonra iki bağımsız grubu çalıştır."""
import csv,sys,json,tempfile,hashlib
from ag import *
if not __debug__:raise ValueError('Python -O kullanılamaz')
W=('normal','seyrek','rol','kopya','aldatici')
C={0:'standart',1:'yok',3:'ters',4:'ortak',5:'kaydirilmis'}
def sha(f):return hashlib.sha256((P/f).read_bytes()).hexdigest()
def store(name,obj):
    f=P/(name+'.json')
    if f.exists():assert json.loads(f.read_text())==obj,name
    else:
        assert '--check' not in sys.argv
        with f.open('x') as p:json.dump(obj,p,ensure_ascii=False,allow_nan=False,indent=1)
def counts(z,pred):
    # Hedef yalnızca puanlayıcı ve ortamda kullanılır.
    tick=z[:,:,:,16];mask=tick>0;truth=z[:,:,:,13]
    ok=(pred==truth)&mask
    def at(n):return (ok&(tick==n)).any(1)
    a,b,end=at(64),at(128),at(192)
    ha=a&((tick>=65)&(tick<=80)&~ok).any(1)
    hb=b&((tick>=129)&(tick<=144)&~ok).any(1)
    both=b&end
    rows=dict(a=a,ha=ha,b=b,hb=hb,both=both,full=a&~ha&both&~hb,end=end,hits=ok,
              costly=(z[:,:,:,8]==4)&ok,cheap=(z[:,:,:,8]==1)&ok)
    return {k:v.reshape(len(z),-1).sum(1) for k,v in rows.items()}
def total(part,idx):
    d={k:int(x[idx].sum()) for k,x in part.items()}
    n=len(idx)*64
    d['N']=n
    d['pass']=bool(min(d['a'],d['b'])*10>=n*9 and d['ha']*20<=d['a'] and d['hb']*20<=d['b'] and d['both']*10>=n*7)
    assert d['full']<=min(d['a']-d['ha'],d['b']-d['hb'],d['both'])<=n
    assert d['hits']==d['costly']+d['cheap']
    return d
def references(exe):
    doc=json.loads((P/'referans.json').read_text());n=0
    for g,start in zip('AB',(113100,113200)):
        z=tape(exe,start,24)
        for m,j in [('net',14),('simple',7),('old',15)]:
            raw=counts(z,z[:,:,:,j])
            for i,w in enumerate(W):
                row=total(raw,np.arange(i,len(z),5))
                for k,y in doc[g][w][m].items():
                    assert row[k]==y,(g,w,m,k,row[k],y)
                    n+=1
    assert n==240
    return n
def lock(exe):
    assert sha('ag112.cpp')=='155e38feec4687a19c5d978c7d57b9341d6923d4fa8ae8cdeea7eda77d39297b'
    assert sha('q113.cpp')=='a0a3de2f9d7edb929f393c28e84d3010e9c167710eb23baa170b0ccd61b7c26f'
    assert sha('referans.json')=='0a18ddf307fcc63b28a6b504684f8862e8f05b15cfea2000500d9b19ad33b454'
    count=references(exe)
    z=tape(exe,114000,24);valid=tape(exe,114030,8)
    test=check_gradient(z)
    options=[]
    for ep,w in training(z):
        loss=predict(w,valid)[1]
        options.append((ep,loss,w))
        print('Geliştirme',ep,loss,flush=True)
    ep,_,w=min(options,key=lambda r:r[1])
    change=np.linalg.norm(w-init(1140110),axis=2)[0]
    assert np.min(change)>1.e-5
    info=dict(reference=count,finite_diff=test,fit_change=change.tolist(),epoch=ep,
              development=[[i,r] for i,r,v in options],starts=[114100,114200],count=24,
              sha={f:sha(f) for f in ('PLAN.md','ag112.cpp','q113.cpp','referans.json','akis.cpp','ag.py','calistir.py')})
    first=json.loads((P/'ILK_KILIT.json').read_text())
    for key in info:
        if key!='sha':assert first[key]==info[key],key
    for fn,v in first['sha'].items():
        if fn not in ('akis.cpp','calistir.py'):assert info['sha'][fn]==v
    info['sha']['ILK_KILIT.json']=sha('ILK_KILIT.json')
    store('KILIT',info)
    return w,info
def readback(vals):
    h=np.zeros(vals.shape[:1]+(64,));out=[]
    for a in vals.swapaxes(0,1):
        h=h+a[:,:,4]*(a[:,:,1]-h)
        out.append(np.where(h>=0,1,-1))
    return np.stack(out,1)
def details(z,ex,idx,drift):
    r=ex[idx];local=z[idx]
    costs=local[:,:,:,8]
    def part(condition):
        return [round(float(k[condition].mean()),7) for k in (r[:,:,:,0],r[:,:,:,2],r[:,:,:,3],r[:,:,:,4])]
    return dict(high=part(costs==4),low=part(costs==1),mean_l2=drift[idx].mean(0).tolist(),
        moved=(drift[idx]>1.e-10).sum(0).tolist(),observed=int((local[:,:,:,12]!=0).sum()),
        high_count=int((costs==4).sum()),low_count=int((costs==1).sum()))
def check_extra(w,exe,start):
    sample=tape(exe,start,2)
    p=predict(w,sample)
    fut=predict(w,tape(exe,start,2,6))
    mask=np.arange(10)%5!=3
    assert np.array_equal(p[0][mask,:96],fut[0][mask,:96])
    none=tape(exe,start,2,1)
    missing=predict(w,none)
    for k in [0,4,5]:assert np.array_equal(missing[k][~mask],fut[k][~mask])
    # Gözlemler sabit, ölçüm alanları değişse bile çıktılar ve ağırlıklar sabit.
    modified=sample.copy()
    modified[:,:,:,13:]*=-1
    r=predict(w,modified)
    for k in [0,4,5]:assert np.array_equal(p[k],r[k])
    u=sample[:,:12,:,:12].copy()
    u[:,:,:,8]=5-u[:,:,:,8]
    _,_,a=call(w,sample[:,0,:,:12],np.zeros((10,64)))
    _,_,b=call(w,u[:,0],np.zeros((10,64)))
    for k in (3,4,5):assert np.array_equal(a[k],b[k])
    assert not np.array_equal(a[7],b[7])
def evaluate(w,exe,start,count):
    check_extra(w,exe,start)
    draws=np.random.default_rng(start).integers(count,size=(10000,count))
    out={}
    for cond,tag in C.items():
        z=tape(exe,start,count,cond)
        log,loss,moves,v,_,_=predict(w,z,detail=True)
        y=np.where(log>=0,1,-1)
        assert np.isfinite(log).all()
        rows={m:counts(z,z[:,:,:,j]) for m,j in [('O',15),('S',7),('Q113',14)]}
        rows['joint']=counts(z,y)
        rows['trace']=counts(z,readback(v))
        rows['fallback']=counts(z,np.where(z[:,:,:,9]==1,y,z[:,:,:,15]))
        if cond==0:
            for k,m in enumerate(('uniform','directS','halfC','halfP')):
                lt=predict(w,z,off=k)[0]
                rows[m]=counts(z,np.where(lt>=0,1,-1))
            lf,_,_,frozen,_,_=predict(w,z,frozen=True,detail=True)
            rows['frozen']=counts(z,np.where(lf>=0,1,-1))
            swap=z.copy();swap[:,:,:,8]=5-swap[:,:,:,8]
            alt=predict(w,swap,frozen=True,detail=True)[3]
            cost_delta=np.abs(alt-frozen)
            del swap,alt,frozen
        output={}
        for l,name in enumerate(W):
            idx=np.arange(l,len(z),5)
            tables={m:total(raw,idx) for m,raw in rows.items()}
            delta={}
            for m,r in rows.items():
                if m=='joint':continue
                stats={}
                for k in ('full','hits','both'):
                    dif=rows['joint'][k][idx]-r[k][idx]
                    stats[k]=[int(dif.sum()),*np.quantile(dif[draws].sum(1),[.025,.975],method='nearest').tolist()]
                delta[m]=stats
            u=details(z,v,idx,moves)
            if cond==0:
                u['flip_cost_abs']=cost_delta[idx].mean((0,1,2)).tolist()
                assert min(u['moved'])==count
            if cond==1:
                assert tables['O']==tables['fallback'] and max(u['moved'])==0
            output[name]=dict(arms=tables,delta=delta,details=u)
        out[tag]=output
        print('Sınama',start,tag,[a['arms']['joint']['full'] for a in output.values()],flush=True)
        del z,v
    return out
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t:
        exe=compile_stream(t)
        w,info=lock(exe)
        if '--sec' not in sys.argv:
            r={'lock':sha('KILIT.json')}
            for g,start in zip('AB',info['starts']):
                r[g]=evaluate(w,exe,start,info['count'])
            store('SONUC',r)
            print('Tüm denetimler eşleşti.',flush=True)

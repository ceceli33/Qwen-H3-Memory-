"""Dört devrenin görünür kayıpla eğitilmesi ve kilitli ikiz sınaması."""
from kaynak import *
from devre import Devre,gozlem,ortak,temel,BOY,AD
import json
from scipy.optimize import minimize
XTRA=['acik','tek','devir']
KOL=['ag','son_itiraz','say','esit']+['kes_'+i for i in AD]
def write(f,d):
    p=BASE/f
    s=json.dumps(d,ensure_ascii=False,sort_keys=True,indent=1,allow_nan=False)+'\n'
    if p.exists():assert json.loads(p.read_bytes())==json.loads(s),f
    else:p.write_text(s)
def meta():
    return dict(kod={n:sha(BASE/n) for n in ['PLAN.md','devre.py','deney.py','kaynak.py']},
          taban={n:sha(SRC/n) for n in ('t170.py','duyu17.py','av04/deney04.py','av04/hat150/seri150.py')},grup=GRUP)
def hazirla(name):
    x,p,r=lot(name)
    return Devre(ortak([gozlem(x,p,r[n]) for n in XTRA]))
def ilk(a):
    return np.random.default_rng(114999).normal(0,a,sum(BOY))
def kontrol(o):
    w=ilk(.15)
    loss,g=o.hedef(w)
    eps=1.e-5
    g2=np.array([(o.hedef(w+b)[0]-o.hedef(w-b)[0])/(2*eps) for b in eps*np.eye(len(w))])
    err=float(np.max(np.abs(g-g2)))
    assert err<1.e-5 and np.all(np.isfinite(g))
    parts=[float(np.linalg.norm(gg)) for gg in np.split(g,np.cumsum(BOY)[:-1])]
    assert min(parts)>0
    return dict(boy=len(w),en_buyuk_fark=err,ilk_turev_norm=parts)
def fit(o,a,l):
    w=ilk(a)
    r=minimize(o.hedef,w,args=(l,),jac=True,method='L-BFGS-B',options={'maxiter':2400,'ftol':1e-11})
    if not r.success:raise ValueError(r.message)
    assert np.isfinite(r.fun)
    return r.x,dict(adim=int(r.nit),ogrenme_kaybi=float(o.hedef(r.x)[0]/len(o.v.x)),olcek=a,l2=l)
def sec():
    n=hazirla('ogren');q=hazirla('ayar')
    z=kontrol(n)
    rows=[]
    for a in (.15,.6):
        for l in (.25,2.):
            w,r=fit(n,a,l)
            rows.append(dict(**r,ayar_kaybi=float(q.hedef(w)[0]/len(q.v.x))))
            print('Ayar',rows[-1],flush=True)
    i=min(range(4),key=lambda i:rows[i]['ayar_kaybi'])
    return dict(meta=meta(),turev=z,sec=i,aday=rows,ogren=len(n.v.x),ayar=len(q.v.x))
def puan(pred,y,m):
    good=pred==y
    return np.stack(((~good[:,16:]).any(1)&~m,good[:,47]&good[:,63]&m,
                     good[:,47],good[:,63]&m),axis=2).sum(1)
def net(v):return (v[:,1]-v[:,0]).reshape(-1,2).sum(1)
def ayrinti(a):
    return dict(zip(('hasar','cift','tur48','donus'),map(int,a.sum(0))))
def oku(X,P,sonuc,w,kes=True):
    v=gozlem(X,P,sonuc)
    dev=Devre(v)
    h,z,loss=dev.hedef(w,oku=True)
    bas=temel(v)
    out={'ag':h,**{n:bas[:,:,:,j] for j,n in enumerate(KOL[1:4])}}
    losses={'ag':loss}
    if kes:
        for j,ad in enumerate(AD):
            h0,m0,l0=dev.hedef(w,kes=j,oku=True)
            out['kes_'+ad]=h0;losses['kes_'+ad]=l0
    return out,z,losses,v
def test(name,w):
    (X,P,R),(Y,M,prev)=lot(name)
    rng=np.random.default_rng(114998)
    ids=rng.integers(0,24,(10000,24))
    stats={}
    for ad in ORT:
        pred,val,loss,v=oku(X,P,R[ad],w)
        # Gelecek olanları ters çevir. Önceki bellek değerleri bile aynı kalmalı.
        flip=R[ad].copy();flip[X[:,:,4]>400]*=-1
        other,z,_,_=oku(X,P,flip,w,kes=False)
        assert np.array_equal(val[:,:40],z[:,:40])
        for k in other:assert np.array_equal(other[k][:,:40],pred[k][:,:40])
        if ad=='tam':
            assert np.array_equal(val[::2],val[1::2])
            assert all(np.array_equal(h[::2],h[1::2]) for h in pred.values())
        stats[ad]=rec=dict(gelen=v.gelen,ayiran=len(v.x),gorunen_kayip=loss,kollar={})
        z={n:puan(h,Y,M) for n,h in pred.items()}
        for n,r in z.items():
            d=ayrinti(r)
            if ad=='tam':assert d['tur48']<=240 and d['cift']<=d['hasar']
            f=net(z['ag'])-net(r)
            lo,hi=np.quantile(f[ids].sum(1),[.025,.975],method='nearest')
            d.update(ag_eksi_kol=[int(f.sum()),int(lo),int(hi)])
            rec['kollar'][n]=d
        print(name,ad,[(n,t['hasar'],t['cift'],t['ag_eksi_kol']) for n,t in rec['kollar'].items()][:2],flush=True)
    assert len({stats[k]['gelen'] for k in ORT if k!='seyrek'})==1
    return stats
def final():
    p=BASE/'KILIT.json';h=json.loads(p.read_bytes())
    assert h['meta']==json.loads(json.dumps(meta()))
    r=h['aday'][h['sec']]
    w,s=fit(hazirla('ogren'),r['olcek'],r['l2'])
    assert all(s[k]==r[k] for k in s)
    out={k:test(k,w) for k in ('A','B')}
    ok=all(d[a]['kollar']['son_itiraz']['ag_eksi_kol'][1]>0 for d in out.values() for a in ('devir','sahte'))
    return dict(kilit=sha(p),ustun=ok,**out)
if __name__=='__main__':
    if sys.argv[1]=='sec':write('KILIT.json',sec())
    elif sys.argv[1]=='sinama':write('SONUC.json',final())
    else:raise SystemExit('sec veya sinama')

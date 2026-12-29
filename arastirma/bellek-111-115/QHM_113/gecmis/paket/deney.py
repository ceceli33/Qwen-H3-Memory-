"""Çiftteki iki dünyanın verisi model tarafından birleştirilmez."""
from kaynak import *
import json
from scipy.special import expit
from scipy.optimize import minimize
METHODS=('esit','son_itiraz','say','dogrusal','ag')
TUNING=(.25,.60,1.,1.5,2.,2.5,3.,4.)
def write(f,d):
    p=BASE/f
    raw=json.dumps(d,ensure_ascii=False,sort_keys=True,indent=1,allow_nan=False)+'\n'
    if p.exists():assert json.loads(p.read_text())==json.loads(raw)
    else:p.write_text(raw)
def features(X,res):
    # Hatırlamaya yalnızca daha önce teslim edilmiş yanıtlar girer.
    # Hedef, ilk gözlemle çelişen bir işaretin gelme ihtimalidir.
    N,L=X.shape[:2];ii=np.arange(N)
    cnt=np.zeros((N,3));err=cnt.copy();fresh=cnt.copy();total=cnt.copy()
    ages=np.full_like(cnt,999.); last=np.full(N,-1)
    ready=[]; rows=[]; target=[]; votes=[]; gen=[]
    for i in range(L):
        current=X[:,i]
        fresh*=.966; total*=.966; ages+=1
        for old in range(max(0,i-6),i):
            arrive=(X[:,old,4]==i+1)&(res[:,old]!=0)
            h=ii[arrive]
            if len(h)==0: continue
            r=X[h,old,3]
            assert np.all(r>=0)
            z=res[h,old]!=X[h,old,5]
            cnt[h,r]+=1;err[h,r]+=z
            total[h,r]+=1;fresh[h,r]+=z
            ages[h[z],r[z]]=0;last[h[z]]=r[z]
            ready.append((i,old,h))
        own=(err+.5)/(cnt+2.)
        rec=(fresh+.25)/(total+1.)
        last_here=(last[:,None]==np.arange(3))
        fields=[own,rec,np.exp(-ages/35),last_here.astype(float),np.tanh(cnt/12),np.tanh(fresh)]
        z=np.stack(fields+[a.sum(1)[:,None]-a for a in fields[:3]],axis=2)
        rows.append(z)
        votes.append(np.stack([np.ones_like(cnt),np.where(last_here,3.,np.where(last[:,None]<0,1.,0.)),own],axis=-1))
        # Gecikmiş hedefler üstteki özellikleri değiştirmez.
        r=current[:,3]
        ok=(r>=0)&(res[:,i]!=0)
        target.append((ii[ok],r[ok],(res[ok,i]!=current[ok,5]).astype(float)))
    return np.array(rows),np.array(votes),target,ready
def fit(d):
    X,p,R=d[:3];xs=[];ys=[]
    for ad in ('acik','tek','devir'):
        x,_,target,_=features(X,R[ad])
        for t,(a,b,y) in enumerate(target):
            xs.append(x[t,a,b]);ys.append(y)
    x=np.vstack(xs);y=np.concatenate(ys)
    x=np.column_stack([x,np.ones(len(y))])
    def loss(w):
        z=x@w
        return np.logaddexp(0,z).sum()-z@y+.5*w@w,x.T@(expit(z)-y)+w
    reg=minimize(loss,np.zeros(x.shape[1]),jac=True,method='L-BFGS-B',options={'maxiter':600})
    assert reg.success
    # Tek ara katman. Dokuz girdi, sekiz tanh hücresi ve bir sigmoid çıkışı.
    def obj(w):
        H=np.tanh(x@w[:80].reshape(10,8));W=w[80:88]
        z=H@W+w[-1]
        g=expit(z)-y
        grad=np.r_[(x.T@((1-H**2)*(g[:,None]*W))).ravel(),H.T@g,g.sum()]
        return np.logaddexp(0,z).sum()-z@y+.5*w@w,grad+w
    net=minimize(obj,np.random.default_rng(113999).normal(0,.15,89),jac=True,
                 method='L-BFGS-B',options={'maxiter':4000,'ftol':1e-8})
    assert net.success,net.message
    return reg.x,net.x,dict(ornek=len(y),itiraz=int(y.sum()),adim=int(net.nit))
def infer(X,P,res,model):
    x,base,target,ready=features(X,res)
    reg,w,_=model
    values=x.reshape(-1,x.shape[-1])
    x1=np.column_stack([values,np.ones(len(values))])
    h=np.tanh(x1@w[:80].reshape(10,8))
    b=expit(x1@reg);a=expit(h@w[80:88]+w[-1])
    comp=np.concatenate((base,b.reshape(x.shape[:3]+(1,)),a.reshape(x.shape[:3]+(1,))),axis=3)
    ratios=3*comp/np.maximum(1e-12,comp.sum(2,keepdims=True))
    N,L=X.shape[:2];ii=np.arange(N)
    support=np.zeros((N,10,10,len(METHODS)))
    conf=np.zeros((N,10,10));lookup=iter(ready)
    upcoming=next(lookup,None)
    rec=np.zeros((N,64,10,len(METHODS)))
    orig=np.zeros((N,64,10),int);hits=orig.copy()
    for i in range(L):
        while upcoming is not None and upcoming[0]==i:
            _,j,r=upcoming
            addr,proposal,question,l=X[r,j,:4].T
            # Yalnız ilk adresle önerinin farklı cevap vereceği soru ayırıcıdır.
            valid=(P[r,addr,question]!=P[r,proposal,question])
            bonus=P[r,proposal,question]*res[r,j]*valid
            support[r,addr,proposal]+=ratios[j,r,l]*bonus[:,None]
            upcoming=next(lookup,None)
        k,c=X[:,i,:2].T
        support[ii,k]*=.93;conf[ii,k]*=.74;conf[ii,k,c]+=1
        guess=conf[ii,k].argmax(1)
        orig[ii,i//10,k]=k;hits[ii,i//10,k]=guess
        rec[ii,i//10,k]=support[ii,k,guess]
    return rec,orig,hits
def score(pred,d):
    y,m=d[3:5]
    ok=pred==y
    h=((~ok[:,16:]).any(1)&~m).sum(1)
    c=(ok[:,47]&ok[:,63]&m).sum(1)
    return np.stack((h,c,ok[:,47].sum(1),ok[:,16:].sum((1,2)),(ok[:,63]&m).sum(1)),axis=-1)
def result(v):
    def to_dict(x):
        return dict(zip(('hasar','cift','tur48','dogru','donus'),map(int,x.sum(0))))
    return dict(tam=to_dict(v[::2]),ikiz=to_dict(v[1::2]),cift_toplam=to_dict(v))
def votes(data,j,c):
    rec,orig,hits=data
    return np.where(rec[:,:,:,j]>=c,hits,orig)
def tune(model):
    d=lot('ayar');tab={}
    vs=[infer(*d[:2],d[2][ad],model) for ad in ('acik','tek','devir')]
    for j,name in enumerate(METHODS):
        def value(c):
            a=np.array([score(votes(u,j,c),d).sum(0) for u in vs])
            return (int((a[:,1]-a[:,0]).sum()),int(-a[:,0].sum()),int(a[:,3].sum()))
        c=max(TUNING,key=value)
        tab[name]=dict(esik=c,sira=value(c))
    return tab
def meta():
    return dict(kod={n:sha(BASE/n) for n in ('kaynak.py','deney.py','PLAN.md')},
                taban={n:sha(SRC/n) for n in ('t170.py','duyu17.py','av04/deney04.py','av04/hat150/seri150.py')},
                aralik=GRUP)
def run(name,tab,model):
    d=lot(name);X,p,r,y,m,mem,s=d
    report=dict(t170=result(score(mem,d)),ortam={})
    n=len(X)//2
    assert np.array_equal(X[0::2],X[1::2])
    assert np.all(y[::2,47]!=y[1::2,47])
    assert score(mem,d)[:,2].sum()<=10*n
    report['olay']=dict(zip(('farkli_sinif','farkli_eylem','farkli_eylem_ilk_gelen','farkli_eylem_kopya_gelen','ilk_gelen','kopya_gelen','tam_eylem_isabet'),map(int,s)))
    for ad in ORT:
        data=infer(X,p,r[ad],model)
        r2=r[ad].copy()
        r2[X[:,:,4]>400]*=-1
        check=infer(X,p,r2,model)
        assert all(np.array_equal(u[:,:40],v[:,:40]) for u,v in zip(data,check))
        items={};z={}
        for j,nm in enumerate(METHODS):
            pred=votes(data,j,tab[nm]['esik'])
            z[nm]=score(pred,d)
            if ad=='tam':
                assert np.array_equal(pred[::2],pred[1::2])
                assert z[nm][:,2].sum()<=n*10
                assert z[nm][:,1].sum()<=z[nm][:,0].sum()
            items[nm]=result(z[nm])
        rng=np.random.default_rng(113997)
        ids=rng.integers(0,n,(10000,n))
        for nm in METHODS[:-1]:
            dif=(z['ag']-z[nm]).reshape(n,2,-1).sum(1)
            u=dif[:,1]-dif[:,0]
            lo,hi=np.quantile(u[ids].sum(1),[.025,.975],method='nearest')
            items['ag']['fark_'+nm]=[int(u.sum()),int(lo),int(hi)]
        complete=(r[ad][::2]!=r[ad][1::2])
        got=complete&(X[::2,:,4]<=480)
        items['bilgi']=dict(farkli_yanit=int(complete.sum()),tur48_sonuna_kadar=int(got.sum()),
                            ulasan_toplam=int(np.count_nonzero(r[ad][::2])))
        report['ortam'][ad]=items
        print(name,ad,[(nm,items[nm]['cift_toplam']['hasar'],items[nm]['cift_toplam']['cift']) for nm in METHODS],flush=True)
    return report
if __name__=='__main__':
    model=fit(lot('ogren'))
    if sys.argv[1]=='sec':
        tab=tune(model)
        print(tab,model[2])
        write('KILIT.json',dict(meta=meta(),ayar=tab,egitim=model[2]))
    elif sys.argv[1]=='sinama':
        f=BASE/'KILIT.json';lock=json.loads(f.read_bytes())
        assert lock['meta']==json.loads(json.dumps(meta())) and lock['egitim']==model[2]
        write('SONUC.json',dict(kilit=sha(f),**{k:run(k,lock['ayar'],model) for k in ('A','B')}))
    else:raise SystemExit('sec veya sinama')

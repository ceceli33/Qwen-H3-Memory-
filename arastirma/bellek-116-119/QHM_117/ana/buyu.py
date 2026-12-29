"""QHM 117 • Gözlemlerle genişleme, eski anahtarları koruyan ortak okuma."""
import sys,json,hashlib,itertools,functools
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'temel'))
import ortak as o
q,np=o.q,o.np
sign=q.isaret
D,H,L=20,64,96

def kod(x,V):
    h=q.kodla(x,V[:,:H])
    if V.shape[1]==H:return h
    return np.column_stack((h,np.tanh(x@V[:,H:])/5))

def ekle(seed,V,w):
    # Bütün kollar ilk k eklemede tam aynı yeni rastgele özellikleri açar.
    rng=np.random.default_rng([seed,4700,len(w)])
    return np.column_stack((V,rng.normal(size=(D,8))/np.sqrt(D))),np.r_[w,np.zeros(8)]

def dene(V,w,eski,x,y):
    h=kod(eski,V)
    u=kod(x,V)
    # Ayrı, sürekli çekilmiş adresler. Satır sayısı genişliği aşınca yön kalmaz.
    if len(eski)>=len(w):
        z=np.empty((len(y),0));d=np.zeros_like(w)
    else:
        n=np.linalg.qr(h.T,mode='complete')[0][:,len(h):]
        z=u@n
        d=n@(z.T@np.linalg.solve(z@z.T+.0002*np.eye(len(z)),y-u@w))
    before=u@w
    run=u@(w+d)
    f=np.array([np.mean(sign(before)!=y),np.mean(sign(run)!=y),
        np.minimum(abs(run-y),2).mean(),min(1.,z.shape[1]/len(y)),
        np.linalg.norm(z)/np.sqrt(len(y)),np.log1p(np.linalg.norm(d))/6.,
        np.log1p(np.mean(abs(before)))/4.])
    assert np.max(abs(h@d))<1.e-7
    return w+d,f,run

def pred(p,X):
    A,b,v,c=p
    return 1/(1+np.exp(-(np.tanh(X@A+b)@v+c)))

def ogret():
    X=[];Y=[]
    for seed in range(117000,117040):
        r=np.random.default_rng([seed,100])
        for i in range(48):
            k=int(r.choice([64,72,80,88]))
            m=k-int(r.choice([0,1,2,4,6,8,10,12,14,16,20,28,40]))
            j=int(r.choice([8,12,12,16]))
            V=r.normal(size=(D,k))/np.sqrt(D)
            w=r.normal(size=k)*r.choice([1,3,6,12])
            old=r.normal(size=(m,D));x=r.normal(size=(j,D))
            y=sign(kod(x,V)@w) if i%6==0 else r.choice([-1.,1.],j)
            # Yalnız eğitimde, ilk gözlemden sonra alınan ikinci deney.
            second=y*np.where(r.random(j)<.06,-1.,1.)
            _,f,a=dene(V,w,old,x,y)
            _,_,b=dene(*ekle(seed*100+i,V,w),old,x,y)
            X.append(f)
            Y.append(float((sign(a)!=second).sum()>(sign(b)!=second).sum()))
    X=np.array(X);Y=np.array(Y)
    r=np.random.default_rng(117040)
    p=[r.normal(size=(7,10))*.35,np.zeros(10),r.normal(size=10)*.35,np.zeros(1)]
    m=[0]*4;s=[0]*4;t=0
    for epoch in range(50):
        for ii in np.array_split(r.permutation(len(Y)),12):
            A,b,v,c=p;t+=1
            x=X[ii];u=np.tanh(x@A+b)
            d=(pred(p,x)-Y[ii])/len(ii)
            du=d[:,None]*v*(1-u*u)
            for k,g in enumerate((x.T@du,du.sum(0),u.T@d,d.sum(keepdims=True))):
                m[k]=.9*m[k]+.1*g;s[k]=.999*s[k]+.001*g*g
                p[k]-=.012*m[k]/(1-.9**t)/(np.sqrt(s[k]/(1-.999**t))+1.e-8)
    return p,dict(ornek=len(X),olumlu=int(sum(Y)),katsayi=sum(a.size for a in p),
        egitim_uyumu=round(float(((pred(p,X)>.5)==Y).mean()),6),
        sha=hashlib.sha256(b''.join(a.astype('<f8').tobytes() for a in p)).hexdigest())

@functools.lru_cache(None)
def takvimler(n,b):
    a={}
    for t in itertools.combinations_with_replacement(range(n),b):a.setdefault(sum(t),[]).append(t)
    return a

def akis(seed,old,V,w,blocks,p,mode,adet=0,ref=()):
    # Hedef anahtarı yok. Ana ağ her blokta iki görünür rapor alır.
    ilk=kod(old,V)@w
    widths=[];probes=0;secim=0;oldn=len(old)
    if mode=='tam':adet=(L-H)//8
    if mode in ('tam','denk'):
        for _ in range(adet):V,w=ekle(seed,V,w)
    if mode=='karisik':
        tak=np.random.default_rng([seed,375]).integers(len(blocks),size=adet)
    if mode=='es_zaman':
        tarih=tuple(j for j,k in enumerate(np.diff([H]+ref)) for _ in range(k//8))
        liste=takvimler(len(blocks),adet)[sum(tarih)]
        diger=[a for a in liste if a!=tarih] or [tarih]
        tak=np.array(diger[np.random.default_rng([seed,732]).integers(len(diger))])
    before=[];loss=0.
    for j,(x,y,second) in enumerate(blocks):
        if mode in ('karisik','es_zaman'):
            for _ in range(int((tak==j).sum())):V,w=ekle(seed,V,w)
        while True:
            u,f,_=dene(V,w,old,x,y)
            probes+=1
            if mode=='uyku' and f[0]==0 and np.array_equal(y,second):
                u=w.copy()
                break
            if len(w)>=L or mode not in ('ag','basit','uyku'):break
            buyu=(pred(p,f)[0]>.5) if mode!='basit' else (f[1]>0)
            secim+=1
            if not buyu:break
            V,w=ekle(seed,V,w)
        if not np.array_equal(y,second):
            # Uyuşmazlıkta mevcut çıkışa yakın kal, gözlemler eşitse aynı çözüm.
            y2=np.where(y==second,y,kod(x,V)@w)
            u,_,_=dene(V,w,old,x,y2);probes+=1
        w=u;old=np.vstack((old,x))
        widths.append(len(w))
        before.append(kod(x,V)@w)
        loss=max(loss,float(np.max(abs(kod(old[:oldn],V)@w-ilk))))
    assert loss<1e-7
    # Sadece serileştirilmiş katsayılar, sorgu anahtarları değerlendirmede yeniden sunulur.
    buf=np.r_[V.ravel(),w].astype('<f8').tobytes()
    z=np.frombuffer(buf,'<f8');k=len(z)//(D+1)
    out=kod(old,z[:-k].reshape(D,k))@z[-k:]
    assert np.max(abs(out[oldn:]-np.concatenate(before)))<1e-7
    return sign(out),dict(en=widths,cozum=probes,soru=secim,bayt=len(buf),sapma=loss,
        cikis_normu=float(np.linalg.norm(w)),ek=(k-H)//8)

def panel(seed,n,ortam,tip,p,net):
    g,sc=o.environment(seed,n,ortam,tip!='ana')
    x,V,y=g[:3]
    blob,path,*_=o.live(g,'ag',net,None,True)
    W=np.frombuffer(blob,'<f8').reshape(n,-1)[:,-H:].copy()
    _,_,orig=o.after(blob,x,y[:,24:],True)
    sizes={'ana':[12]*5,'degisken':[12,8,16,8,16],'ortak_hata':[12]*5,'ayri_tanik':[12]*5,'tavan':[12]*8,'durgun':[12]*5}[tip]
    modes=('ag','sabit','tam','denk','karisik','basit','es_zaman','uyku')
    rows={a:[] for a in modes}
    old=sc[1][:,0,-1]
    for i in range(n):
        r=np.random.default_rng([seed+i,751])
        target=[];blocks=[]
        for j,m in enumerate(sizes):
            xx=x[i,24:] if j==0 else r.normal(size=(m,D))
            label=y[i,24:] if j==0 else r.choice([-1.,1.],m)
            if tip=='durgun':label=sign(kod(xx,V[i])@W[i])
            if tip in ('ortak_hata','ayri_tanik'):
                bad=r.random(m)<.25
                signal=np.where(bad,-label,label)
            else:signal=label.copy()
            target.append(label)
            second=label*np.where(np.random.default_rng([seed+i,8760,j]).random(m)<.10,-1.,1.) if tip=='ayri_tanik' else signal.copy()
            blocks.append((xx,signal,second))
        target=np.concatenate(target)
        adet=0;ref=[]
        for mode in modes:
            out,h=akis(seed+i,x[i,:24],V[i],W[i],blocks,p,mode,adet,ref)
            if mode=='ag':adet=h['ek'];ref=h['en']
            if mode=='es_zaman':
                assert h['ek']==adet and sum(h['en'])==sum(ref)
            h['farkli']=int(h['en']!=ref)
            if mode in ('denk','karisik'):assert h['ek']==adet
            right=out[24:]==target
            assert np.array_equal(out[:24],path[i,-1])
            h.update(eski=int((out[:24]==old[i]).sum()),hasar=int(((out[:24]!=old[i])&(path[i,-1]==old[i])).sum()),
                yeni=int(right.sum()),ilk=int(right[:12].sum()),son=int(right[-sizes[-1]:].sum()),
                blok=[int(a.sum()) for a in np.split(right,np.cumsum(sizes)[:-1])])
            rows[mode].append(h)
    tab={};raw={}
    for a,r in rows.items():
        d={k:np.array([b[k] for b in r]) for k in r[0]}
        raw[a]=d
        val={k:int(d[k].sum()) for k in ('eski','hasar','yeni','ilk','son','ek','cozum','soru','farkli')}
        val.update(ortalama=float(d['en'].mean()),genislik=d['en'].mean(0).round(5).tolist(),
            buyuyen=(d['en']>H).sum(0).tolist(),tavanda=int((d['en'][:,-1]==L).sum()),
            blok=d['blok'].sum(0).tolist(),bayt=float(d['bayt'].mean()),
            sapma=float(d['sapma'].max()),norm=float(np.median(d['cikis_normu'])))
        tab[a]=val
    draws=np.random.default_rng([seed,990]).integers(n,size=(5000,n))
    ci={}
    for a in modes[1:]:
        ci[a]={}
        for k,m in [('yeni',sum(sizes)),('son',sizes[-1])]:
            diff=100*(raw['ag'][k]-raw[a][k])/m
            ci[a][k]=np.round([diff.mean(),*np.quantile(diff[draws].mean(1),(.025,.975))],5).tolist()
    v=tab['ag']
    karar=dict(koruma=v['hasar']==0 and v['eski']>=.95*n*24,
        ogrenme=v['yeni']>=.85*n*sum(sizes) and v['son']>=.85*n*sizes[-1],
        buyume=v['ek']>0 and ci['sabit']['son'][1]>0 and ci['sabit']['yeni'][1]>0 and v['ortalama']<L,
        secici=all(ci[a]['yeni'][1]>0 and v['ortalama']<=tab[a]['ortalama'] for a in ('basit','denk','karisik','es_zaman')))
    return dict(dunya=n,adet=sizes,ilk116=int((orig==y[:,24:]).sum()) if tip!='durgun' else None,
        kollar=tab,esli=ci,karar=karar,anahtar_bayt=8*D*(sum(sizes)+24))
def run(z):
    if z==1:
        base=o.run(6)
        assert base==json.loads((R/'temel/SONUC_116.json').read_text())
        st=o.stress()
        assert st['64']['hareket']==0
        return dict(oturum=1,karar='eslesti',eslesme=True,kapasite=st,kayit=o.sha(R/'temel/SONUC_116.json'))
    p,train=ogret()
    net,_=o.train()
    data={}
    for tag,start,n in {2:[('pilot',117080,12)],6:[('A',117100,48),('B',117150,48)],10:[('C',117210,32),('D',117250,32)]}[z]:
        if z==10:
            data[tag]={k:panel(start,n,'ortak',k,p,net) for k in ('degisken','ortak_hata','ayri_tanik','tavan','durgun')}
        else:
            data[tag]={k:panel(start,n,k,'ana',p,net) for k in ('bagimsiz','ortak')}
    if z==10:
        verdict={a:all(g[a]['karar']['ogrenme'] for g in data.values()) for a in ('degisken','ortak_hata','ayri_tanik','tavan')}
        verdict['uyku_durgun']=all(g['durgun']['kollar']['uyku']['ek']==0 for g in data.values())
        verdict['durgun']=all(g['durgun']['kollar']['ag']['ek']==0 for g in data.values())
    else:verdict={k:all(d['karar'][k] for g in data.values() for d in g.values()) for k in ('koruma','ogrenme','buyume','secici')}
    return dict(oturum=z,egitim=train,gruplar=data,karar=verdict)
if __name__=='__main__':print(json.dumps(run(int(sys.argv[1])),allow_nan=False))

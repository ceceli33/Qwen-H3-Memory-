"""Ortak çıkış katmanına müdahale. Puanlayıcı ve ortam ayrı."""
import sys,json,hashlib,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'temel'))
import aktar as q
np=q.np
if not __debug__:raise ValueError("Denetimler gerekli")
N,H,T,K=q.N,q.H,q.T,q.K
def at(x):return x.swapaxes(-1,-2)
def row(x,w):return q.oku(x,w)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()

def environment(start,b,kind,shift):
    g,score=q.grup(range(start,start+b),kind)
    if shift and kind!='tam_kopya':
        x,V,initial,act,obs,r,u=g
        rng=np.random.default_rng(1169999+start)
        a,d,c=[rng.integers(lo,hi,(b,1,N))*2 for lo,hi in ((3,7),(11,15),(19,23))]
        t=np.arange(T)[None,:,None]
        phase=((t>=a)&(t<d))|(t>=c)
        change,old=score
        new=initial[:,None,:N]*np.where(phase&change,-1,1)
        # Simülatör eski çekilişin gürültüsünü koruyup gerçek değişimi kaydırır.
        newobs=obs*(new*old[:,0])[:,None,:,:]
        return (x,V,initial,act,newobs,r,u),(change,new[:,None])
    return g,score

def feat(a,b,z):
    # Canlı girdiler iki hızlı ve en az iki adım gecikmiş bir tanık.
    assert z.shape[1]==a.shape[1]-2 and b.shape==a.shape
    pi=a[:,-1]
    def lag(seq,k):
        return seq[:,-k]*pi if seq.shape[1]>=k else np.zeros_like(pi)
    return np.stack([lag(a,k) for k in range(2,7)]+[lag(b,k) for k in range(1,7)]
        +[lag(z,k) for k in range(1,9)]+[np.mean(a[:,-8:]*b[:,-8:],1)],axis=-1),pi

def train(lag=True):
    X=[];Y=[]
    for kind in q.ORTAM[:2]:
        g,_=environment(116000,40,kind,False)
        a,b,z=(g[3][:,None]*g[4]).transpose(1,0,2,3)
        for t in range(3,T-2,4):
            f,pi=feat(a[:,:t+1],b[:,:t+1],z[:,:t-1])
            if not lag:f[...,11:19]=0
            X.append(f.reshape(-1,20))
            Y.append((pi*z[:,t]).ravel()*.5+.5)
    x=np.concatenate(X);y=np.concatenate(Y)
    rng=np.random.default_rng(116042)
    A=rng.normal(size=(20,16))*.15;v=rng.normal(size=16)*.15
    b=np.zeros(16);c=np.zeros(1)
    net=A,b,v,c
    m=[0]*4;s=[0]*4;n=0;loss=[]
    for j in range(18):
        val=0.
        for ii in np.array_split(rng.permutation(len(y)),48):
            h=np.tanh(x[ii]@A+b)
            l=h@v+c
            val+=np.sum(np.logaddexp(0,l)-y[ii]*l)
            err=(1/(1+np.exp(-l))-y[ii])/len(ii)
            dh=err[:,None]*v*(1-h*h);n+=1
            for k,d in enumerate((x[ii].T@dh,dh.sum(0),h.T@err,err.sum(keepdims=True))):
                m[k]=.9*m[k]+.1*d
                s[k]=.999*s[k]+.001*d*d
                net[k][:]-=.006*m[k]/(1-.9**n)/(np.sqrt(s[k]/(1-.999**n))+1.e-8)
        loss.append(round(float(val/len(y)),7))
    return net,dict(ornek=len(y),katsayi=sum(x.size for x in net),kayip=loss)
def neural(a,b,z,net):
    x,p=feat(a,b,z);A,h,V,c=net
    return np.tanh(.5*(np.tanh(x@A+h)@V+c))*p

def geometry(x,V,initial):
    h=q.kodla(x[:,:N],V)
    gram=h@at(h)
    w=(at(h)@np.linalg.solve(gram+1.e-4*np.eye(N),initial[:,:N,None]))[...,0]
    dual=np.linalg.solve(gram,h)
    assert np.max(np.abs(dual@at(h)-np.eye(N)))<1e-9
    return h,w,dual
def live(g,kind,net,prior,sep,schedule=None):
    x,V,initial,e,obs=g[:5]
    h,w,dual=geometry(x,V,initial)
    dirs=dual if sep else h
    path=[];picks=[];selfonly=[];G=0;changed=0;norm=[]
    for j,t in enumerate(range(1,T,2)):
        early=(t%4==1)
        if early:used=np.zeros((len(x),N),bool)
        s=row(h,w)
        a,b,z=[e[:,:k]*obs[:,i,:k] for i,k in enumerate((t+1,t+1,t-1))]
        if kind=='onceki':
            d,f,_=q.aday(a,b,z,s,early)
            rank=q.puanla(f,prior)
            count=np.minimum((rank>q.ESIK).sum(1),K) if early else K-used.sum(1)
        elif kind in ('ag','oy','taniksiz'):
            if early:
                count=np.zeros(len(x),int);d=rank=np.zeros_like(s)
            else:
                pred=neural(a,b,z,net) if kind=='ag' else (neural(a,b,np.zeros_like(z),net) if kind=='taniksiz' else z[:,-4:].mean(1))
                rank=-q.isaret(s)*pred
                proposed=np.where(rank>=.5,q.isaret(pred),q.isaret(s))
                d=q.ETA*(proposed-s)
                count=np.full(len(x),K,int)
        else:
            count=np.zeros(len(x),int);d=rank=np.zeros_like(s)
        place=np.argsort(np.argsort(-np.where(used,-np.inf,rank),axis=1,kind="stable"),axis=1)
        pick=place<count[:,None] if schedule is None else schedule[:,j]
        assert not np.any(pick&used)
        used|=pick
        if not early: assert np.all(used.sum(1)==(0 if kind=='yok' else K))
        picks.append(pick)
        step=np.einsum("bn,bnh->bh",pick*d,dirs)
        changed+=int(np.count_nonzero(pick & (np.abs(d)>1.e-10)))
        norm.append(np.linalg.norm(step,axis=1))
        w+=step
        cur=row(h,w)
        G=max(G,float(np.max(np.abs(cur-(s+pick*d)))))
        selfonly.append(q.isaret(s+pick*d));path.append(q.isaret(cur))
    if sep:assert G<1.e-8
    weights=np.concatenate([V.reshape(len(x),-1),w],axis=1).astype('<f8').tobytes()
    if kind=='onceki' and not sep:
        orig=q.kos(g,"ag",prior)
        assert weights==orig[0] and np.array_equal(np.stack(path,1),orig[2])
    stats=dict(max_yan_etki=round(G,12),yazi=int(np.sum(picks)),sayisal_degisim=changed,
               adim_normu=round(float(np.mean(norm)),6),agirlik_bayt=len(weights)//len(x))
    return weights,np.stack(path,1),np.stack(selfonly,1),np.stack(picks,1),stats

def after(blob,x,newtargets,protect):
    # Sınırı yalnızca ikili ağırlıklar geçer. Eski anahtarlar yeniden sunulur, eski etiketler verilmez.
    raw=np.frombuffer(blob,'<f8').reshape(len(x),-1)
    V=raw[:,:-H].reshape(len(x),q.D,H)
    w=raw[:,-H:].copy()
    h=q.kodla(x[:,:N],V)
    qx=q.kodla(x[:,N:],V)
    first=row(h,w)
    dr=qx
    if protect:
        dual=np.linalg.solve(h@at(h),h)
        perp=qx-(qx@at(h))@dual
        denom=(qx*perp).sum(-1,keepdims=True)
        assert np.min(denom)>1e-7
        dr=perp/denom
        assert np.max(np.abs(dr@at(h)))<1.e-8
    for j in list(range(12))*2:
        err=newtargets[:,j]-np.sum(w*qx[:,j],axis=1)
        w+=.2*err[:,None]*dr[:,j]
    last=row(h,w)
    if protect:assert np.max(np.abs(first-last))<1.e-8
    return first,last,q.isaret(row(qx,w))
def metrics(g,sc,out,protect):
    x,_,initial=g[:3]
    blob,path,solo,sel,extra=out
    first,last,new=after(blob,x,initial[:,N:],protect)
    assert np.array_equal(q.isaret(first),path[:,-1])
    if not protect:
        d=q.yalniz_ag(blob,x,initial[:,N:])
        assert all(np.array_equal(l,r) for l,r in zip((first,last,new),d))
    changing,truth=sc
    target=truth[:,:,1::2,:]
    ok=path[:,None]==target
    bad=~ok&~changing[:,:,None,:]
    firstbad=bad&(np.cumsum(bad,axis=2)==1)
    outside=(firstbad & (solo[:,None]==target)).any(2)
    untouched=(firstbad&~sel[:,None]).any(2)
    old=q.isaret(first)[:,None]==target[:,:,-1]
    late=q.isaret(last)[:,None]==target[:,:,-1]
    # Her değişen adreste yeni duruma geçiş, geri dönüş ve yeniden değişim evrelerinin sonu.
    edges=target[:,:,:-1,:]!=target[:,:,1:,:]
    mask=changing[:,:,None,:]
    assert np.all(edges.sum(2)==3*changing)
    # İlk geçişten önceki A'yı hariç tut, sonraki iki evre sonu ile son okumayı al.
    phases=np.cumsum(edges,axis=2)
    good=(ok[:,:,:-1]|~edges|(phases==1)).all(2)&old
    def percent(c,which):return 100*(c&which).sum((1,2))/which.sum((1,2))
    def avg(c):return 100*c.mean((1,2))
    return dict(hasar=percent(bad.any(2),~changing),komsu=percent(outside,~changing),
        dokunulmayan=percent(untouched,~changing),uc=percent(good,changing),salt=avg(old),gec=avg(late),
        kayip=avg(old&~late),yeni=100*(new==initial[:,N:]).mean(1),genel=100*ok.mean((1,2,3)))
def comparison(start,n,k,shift,net,old):
    g,sc=environment(start,n,k,shift)
    rows={};m={};schedule=None
    for name,mode,sep,project in [('eski','onceki',0,0),('ayni','onceki',1,0),('ayri','onceki',1,1),
            ('basit','oy',1,1),('ag_ortak','ag',0,0),('ag','ag',1,1),('taniksiz','taniksiz',1,1),('donuk','yok',0,0)]:
        fix=schedule if name in ('ayni','ayri') else None
        o=live(g,mode,net[int(mode=="taniksiz")],old,sep,fix)
        if name=='eski':schedule=o[3]
        if fix is not None:assert np.array_equal(fix,o[3])
        m[name]=metrics(g,sc,o,project)
        rows[name]={key:round(float(val.mean()),6) for key,val in m[name].items()}
        rows[name].update(o[-1])
        if k=='tam_kopya':
            assert np.all(m[name]['salt']==50.) and np.all(m[name]['gec']==50.)
        if sep:assert not m[name]['komsu'].any()
    draws=np.random.default_rng(start+8801000).integers(n,size=(5000,n))
    ci={}
    for left,right in [('ayni','eski'),('ayri','ayni'),('ag','ag_ortak'),('ag','basit'),('ag','eski'),('ag','taniksiz')]:
        ci[left+'-'+right]={}
        for label in ['hasar','uc','gec','yeni']:
            delta=m[left][label]-m[right][label]
            ci[left+'-'+right][label]=np.round([delta.mean(),*np.quantile(delta[draws].mean(1),(.025,.975))],5).tolist()
    v=rows['ag'];h=ci['ayni-eski'];b=ci['ag-basit']
    gate=dict(koruma=h['hasar'][2]<0 and h['uc'][0]>=-5,
        uygulama=v['hasar']<=5 and v['uc']>=90 and v['gec']>=95 and v['yeni']>=85 and
        v['sayisal_degisim']>0 and v['uc']>rows['donuk']['uc'] and not v['kayip'],
        basitten_ustun=b['gec'][1]>0 and b['uc'][1]>0)
    return dict(dunya=n,olcum=rows,esli=ci,karar=gate)
def stress():
    # Kalibrasyonda görülen vektörler uzayı doldurursa dik yön kalmaz.
    rng=np.random.default_rng(116285)
    r={}
    for n in (24,48,60,64,80):
        x=rng.normal(size=(32,n+1,q.D))
        V=rng.normal(size=(32,q.D,H))/np.sqrt(q.D)
        a=q.kodla(x,V);h=a[:,:n];probe=a[:,n:]
        p=np.linalg.pinv(h)@h
        residue=probe-probe@p
        sq=(residue*residue).sum(2).ravel()
        possible=sq>1.e-7
        r[str(n)]=dict(hareket=int(possible.sum()),toplam=32,
            ortanca_norm=round(float(np.median(1/np.sqrt(sq[possible]))),6) if possible.any() else None)
    return r
def run(stage):
    if stage==1:
        for f in ['aktar.py','tani.py']:
            subprocess.run([sys.executable,'-B',f,'--denetle'],cwd=R/'temel',check=True,capture_output=True)
        return {'eslesme':2,'ozgun':json.loads((R/'temel/TANI.json').read_text())['bagimsiz']['ag']}
    net,train_log=train();reference,_=q.egit()
    g,_=environment(116055,3,'ortak',False)
    alt=list(g);alt[4]=alt[4].copy();alt[4][:,:2,24:]*=-1;alt[4][:,2,22:]*=-1
    for mode in ['onceki','ag','oy']:
        orig=live(g,mode,net,reference,True)
        changed=live(alt,mode,net,reference,True)
        assert all(np.array_equal(orig[k][:,:12],changed[k][:,:12]) for k in [1,3])
    batches={2:[('pilot',116080,12)],6:[('A',116100,48),('B',116150,48)],10:[('C',116210,32),('D',116250,32)]}[stage]
    net0,_=train(False)
    data={tag:{o:comparison(start,n,o,stage==10,(net,net0),reference) for o in q.ORTAM} for tag,start,n in batches}
    verdict={k:all(group[o]['karar'][k] for group in data.values() for o in q.ORTAM[:2]) for k in ['koruma','uygulama','basitten_ustun']}
    return dict(egitim=train_log,sizinti_kontrolu=True,gruplar=data,karar=verdict,kapasite=stress() if stage==10 else {})
if __name__=='__main__':
    print(json.dumps(run(int(sys.argv[1])),ensure_ascii=False,allow_nan=False))

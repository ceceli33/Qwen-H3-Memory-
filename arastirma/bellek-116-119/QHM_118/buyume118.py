"""QHM 118 • DKA1 ana kolu. Tek puanlayıcı, iki anda gerçek genişlik seçimi."""
from pathlib import Path
import json,hashlib,sys,os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ.setdefault(k,'1')
import numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'temel'))
from kopru import bellek

SCENES=('durgun','yeni','duzeltme','kopya','karisik','seyrek')
MODES=('sabit','kural','ag','ag_uykusuz','tam')
N=32
def reference():
    b=(P/'ana117/10.json').read_bytes()
    assert hashlib.sha256(b).hexdigest()=='f05fa00229718dccfbfd71105bf79aeb416535f95cf2a1e3abc845f692904d33'
    j=json.loads(b)
    g=[v['durgun'] for v in j['gruplar'].values()]
    counts=[sum(w['kollar'][m]['buyuyen'][-1] for w in g) for m in ('ag','uyku')]
    assert counts==[63,0] and sum(w['dunya'] for w in g)==64
    return dict(kaynak='QHM 117 arşiv sayımı',dunya=64,ag=counts[0],kural=counts[1])

def world(seed):
    r=np.random.default_rng([seed,118])
    # Aynı 4 bitlik 24+32 duyusal giriş, her dünyada 96 ayrı kod.
    x=r.uniform(-1.,1.,(64+N,56)).astype('f')
    raw=bellek.encode(x.ravel(),4)
    assert len(raw)==28*(64+N)
    x=bellek.decode(raw,4).reshape(-1,56).astype(float)
    h=np.tanh(x@r.normal(size=(56,96))/np.sqrt(56))/8
    w=r.normal(size=64)
    out=h[:,:64]@w
    # Eski 64 anahtarı koruyan sıfır uzayında, her genişlik için ayrı çözüm.
    solver=[]
    for width in range(72,97,8):
        sub=h[:,:width]
        q=np.linalg.qr(sub[:64].T,mode='complete')[0][:,64:]
        z=sub[64:]@q
        delta=q@np.linalg.solve(z.T@z+.0002*np.eye(z.shape[1]),z.T)
        solver.append((sub,delta))
    base=np.where(out[64:]>=0,1,-1)
    changed=r.choice([-1,1],N)
    sparse=base*np.where(r.random(N)<.12,-1,1)
    noisy=changed*np.where(r.random((3,N))<np.array([.25,.10,.10])[:,None],-1,1)
    return (w,out,solver),{
        'durgun':(base,base,base,base),
        'yeni':(changed,changed,changed,changed),
        'duzeltme':(changed,base,base,base),
        'kopya':(changed,changed,changed,base),
        'karisik':(*noisy,changed),
        'seyrek':(sparse,sparse,sparse,sparse)}

def trial(model,first):
    w,out,solver=model
    answers=[out[64:]]
    maxerr=0.
    for h,delta in solver:
        ww=np.pad(w,(0,h.shape[1]-64))+delta@(first-out[64:])
        pred=h@ww
        maxerr=max(maxerr,float(abs(pred[:64]-out[:64]).max()))
        assert maxerr<1e-7 and np.array_equal(pred[:64]>=0,out[:64]>=0)
        answers.append(pred[64:])
    return np.where(np.array(answers)>=0,1,-1),maxerr

def observ(a,f,u=None,v=None):
    # Yalnız görülen bildirimler. Gerçek yanıt ve durum kodu bu arayüze girmez.
    replay=u is not None
    cols=[(a!=a[0]).mean(1),(a!=f).mean(1),
          np.full(5,(a[0]!=f).mean()),np.full(5,int(replay))]
    if replay:
        cols.extend([((a!=u).mean(1)+(a!=v).mean(1))/2,
                     np.full(5,((a[0]!=u).mean()+(a[0]!=v).mean())/2),
                     np.full(5,(u!=v).mean())])
    else:cols.extend([np.zeros(5)]*3)
    return np.column_stack(cols)

def score(p,x):
    A,b,C,d=p
    return (np.tanh(x@A+b)@C+d).ravel()

def train():
    ref=reference()
    r=np.random.default_rng(218991)
    xx=[]; yy=[]
    for seed in range(218000,218384):
        model,scene=world(seed)
        mode=r.choice(['durgun','yeni','duzeltme','karisik','seyrek'],p=[.15,.3,.1,.3,.15])
        f,u,v,truth=scene[mode]
        a,_=trial(model,f)
        gain=(a==truth).mean(1)-(a[0]==truth).mean()
        xx += [observ(a,f),observ(a,f,u,v)]
        yy += [gain,gain]
    X=np.vstack(xx); Y=np.concatenate(yy)
    # Aynı 73 katsayı hem açarken hem kapatırken adayın beklenen faydasını kestirir.
    p=[r.normal(0,.3,(7,8)),np.zeros(8),r.normal(0,.3,(8,1)),np.zeros(1)]
    m=[0]*4; s=[0]*4; t=0
    for _ in range(45):
        for idx in np.array_split(r.permutation(len(Y)),20):
            A,b,C,d=p; x=X[idx]; z=np.tanh(x@A+b); t+=1
            e=(z@C+d-Y[idx,None])/len(idx)
            dz=(e@C.T)*(1.-z*z)
            for i,g in enumerate((x.T@dz,dz.sum(0),z.T@e,e.sum(0))):
                m[i]=.9*m[i]+.1*g; s[i]=.999*s[i]+.001*g*g
                p[i]-=.01*m[i]/(1-.9**t)/(np.sqrt(s[i]/(1-.999**t))+1e-8)
    return dict(arsiv=ref,egitim_dunya=384,ornek=len(X),katsayi=sum(x.size for x in p),
                ag=[x.tolist() for x in p],egitim_mae=float(abs(score(p,X)-Y).mean()))

def choose(a,f,u,v,p):
    # 8 yeni birimin maliyeti çeyrek doğru. Sınır dışına yeni aday açılmaz.
    cost=np.arange(5)*.25
    def best(s,limit=4):return int(np.argmax((s-cost)[:limit+1]))
    trial_k=best((a==f).sum(1))
    vote=np.sign(f+u+v)
    final_k=best((a==vote).sum(1),trial_k)
    trial_a=best(N*score(p,observ(a,f)))
    final_a=best(N*score(p,observ(a,f,u,v)),trial_a)
    return dict(sabit=(0,0),kural=(trial_k,final_k),ag=(trial_a,final_a),
                ag_uykusuz=(trial_a,trial_a),tam=(4,4))

def evaluate(cal,seed,n_worlds):
    assert seed>=318000 and n_worlds>0
    p=[np.array(v) for v in cal['ag']]
    rows={k:{m:[] for m in MODES} for k in SCENES}
    peak=0.
    for i in range(n_worlds):
        model,scenes=world(seed+i)
        cache={}; choices={}
        for k,(f,u,v,truth) in scenes.items():
            if f.tobytes() not in cache:cache[f.tobytes()]=trial(model,f)
            a,err=cache[f.tobytes()]; peak=max(peak,err)
            choices[k]=choose(a,f,u,v,p)
            # Değerlendirici hedefleri yalnız seçimden sonra okur.
            correct=(a==truth).sum(1)
            for m,(b,j) in choices[k].items():
                assert 0<=j<=b<=4
                rows[k][m].append([int(b>0),int(j>0),int(b>j),b,j,b-j,
                    int(correct[j]>correct[b]),int(correct[j]<correct[b]),int(correct[j]==correct[b] and b>j),
                    int(correct[b]),int(correct[j]),int(j>0 and correct[j]<=correct[0]),
                    int(j>0 and correct[j]>correct[0]),int(j==0 and correct.max()>correct[0])])
        assert choices['yeni']==choices['kopya']
        assert all(choices['yeni'][m][0]==choices['duzeltme'][m][0] for m in MODES)
    labels='gecici_dunya kalici_dunya cekilen_dunya gecici_sekizli kalici_sekizli cekilen_sekizli yararli_cekim zararli_cekim esit_cekim gecici_dogru dogru gereksiz_kalici yararli_kalici kacirilan'.split()
    groups={}; pairs={}
    draws=np.random.default_rng([seed,321]).integers(n_worlds,size=(5000,n_worlds))
    for key,r in rows.items():
        groups[key]={}
        for m,raw in r.items():
            arr=np.array(raw)
            stats=dict(zip(labels,arr.sum(0).tolist()))
            stats.update(ort_birim=64+8*stats['kalici_sekizli']/n_worlds,
                         isabet=stats['dogru']/(n_worlds*N),eski_kayip=0)
            groups[key][m]=stats
        pairs[key]={}
        for m in ['kural','ag_uykusuz','sabit']:
            diff=(np.array(r['ag'])[:,10]-np.array(r[m])[:,10])*(100./N)
            pairs[key][m]=np.round([diff.mean(),*np.quantile(diff[draws].mean(1),(.025,.975))],5).tolist()
    return dict(tohum=seed,dunya=n_worlds,yeni=n_worlds*N,eski=n_worlds*64,
                sapma=peak,gruplar=groups,ikiz_kontrol=True,esli=pairs)

"""T170 aktarımı, 10 sınıf. Gizli değişim ve açık işaretleri üreticide ayır."""
from pathlib import Path
import os, sys, hashlib, random
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
if not __debug__: raise RuntimeError('Python -O kullanılmaz')
BASE=Path(__file__).resolve().parent
SRC=Path(os.environ['QHM_T170']).resolve()
sys.path.insert(0,str(SRC))
import t170 as av
ORT=('tam','acik','tek','devir','sahte','seyrek')
GRUP={'ogren':(114900,114920),'ayar':(114920,114932),'A':(114932,114956),'B':(114956,114980)}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def gelir(n):
    gt,_,p=av.taban(n)
    gt=np.array(gt,dtype=int)
    p=np.array(p,dtype=int)
    assert gt.shape==p.shape==(10,8)
    a=av.dunya(n,'tam',gt.tolist()); b=av.dunya(n,'ikiz',gt.tolist())
    # Aynı duyular, bütün sekiz sorunun yanıtları ve üç ayrı yolun özellikleri.
    assert len(a)==len(b)==640
    for x,y in zip(a,b):
        assert x[:3]==y[:3] and x[5:]==y[5:] and x[3]+y[3]==1
        assert all(u[-1] for u in x[7])
    r=av.ak(n,'tam',av.q,dis=a)[1]
    rb=av.ak(n,'ikiz',av.q,dis=b)[1]
    assert all(x[:6]==y[:6] and x[8:]==y[8:] for x,y in zip(r,rb))
    # Özgün sinir ağı, aynı iki gözlem dizisi.
    x,v,pr,g=av.dizi([(p,r),(p,rb)])
    nums=np.empty((64,20),dtype=int); due=nums.copy()
    for i,seq in enumerate((r,rb)):
        for z in seq:
            t,k=z[:2];nums[t-1,10*i+k]=z[8];due[t-1,10*i+k]=z[14]
    g[:-1,:,0]*=due[:-1]<=nums[1:];g[-1]=0
    (fast,_,slow,_),_=av.sinir((x,v,pr,g),av.T,av.beta)
    assert np.array_equal(fast[:,:10],fast[:,10:]) and np.array_equal(slow[:,:10],slow[:,10:])
    mem=slow[:,:10].argmax(2)
    # Üretici sınırı. Hedeflerin yeni deneyciye geçtiği tek kanal gürültülü bir bittir.
    yy=np.empty((2,64,10),int);move=np.empty((2,10),bool)
    extra={ad:np.zeros((2,640),np.int8) for ad in ORT}
    visible=[]; scores=np.zeros(7,int)
    rand=random.Random(n*6031+23)
    sparse=random.Random(n*1789+7)
    first,other=rand.sample(range(3),2);turn=rand.randrange(28,45)
    for i,row in enumerate(r):
        t,k,c,j,xx,old,_,_,no,_,l,spent,cam,primary,deadline=row
        assert no==i+1 and max(spent,cam)<=no//4
        dy=[u[i][4] for u in (a,b)]
        for h in range(2):
            yy[h,t-1,k]=dy[h];move[h,k]=(a,b)[h][i][3]
        assert (dy[0]!=dy[1])==(33<=t<=48)
        signs=2*gt[dy,j]-1
        act=1 if fast[t-1,k]@p[:,j]>=0 else -1
        # Harekette ödül varsa, ödül ve eylemden gözlenen işaret geri elde edilebilir.
        reward=int(act==primary) if primary else -1
        restored=act*(2*reward-1) if reward!=-1 else 0
        assert restored==primary
        if dy[0]!=dy[1]:
            sep=(signs[0]!=signs[1])
            scores+=np.array([1,sep,sep and bool(primary),sep and bool(old),bool(primary),bool(old),act==signs[0]],int)
        visible.append((k,c,j,l,deadline,restored))
        if old:
            assert old==primary and l>=0 and deadline<=640
            delay,ok,err,copied=a[i][-1][l]
            assert ok and copied and deadline==no+delay and 1<=delay<=6
            physical=signs*(1-2*err)
            extra['tam'][:,i]=old
            extra['acik'][:,i]=physical
            if sparse.random()<.35:extra['seyrek'][:,i]=physical
            extra['tek'][:,i]=physical if l==first else old
            extra['devir'][:,i]=physical if l==(first if t<turn else other) else old
            extra['sahte'][:,i]=physical if l==(first if t<turn else other) else (-physical if t>=turn and l==first else old)
    assert np.array_equal(extra['tam'][0],extra['tam'][1])
    assert np.all(move.sum(1)==5)
    assert all(np.array_equal(v!=0,extra['tam']!=0) for k,v in extra.items() if k!='seyrek')
    assert np.all((extra['seyrek']==0)|(extra['seyrek']==extra['acik']))
    return np.array(visible),p,extra,yy,move,mem,scores
def lot(name):
    values=[gelir(n) for n in range(*GRUP[name])]
    x,p,r,y,m,mem,scores=zip(*values)
    # Eşlenmiş her çift aynı duyusal bantta yürür. Her öğrenici tek dünyada çalışır.
    visible=(np.repeat(x,2,axis=0),np.repeat(p,2,axis=0),
             {a:np.vstack([u[a] for u in r]) for a in ORT})
    if name in ('ogren','ayar'):return visible
    return visible,(np.vstack(y),np.vstack(m),np.repeat(mem,2,axis=0))

"""Zaman sırası korunmuş ek işaretler. Bu modül gizli sınıf veya hareket alanı almaz."""
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize
from dataclasses import dataclass
BOY=(5,6,9,6)
AD=('onem','dogruluk','guven','plastisite')
@dataclass
class Veri:
    x: np.ndarray
    once: np.ndarray
    sira: np.ndarray
    unut: np.ndarray
    bir: np.ndarray
    hedef: np.ndarray
    oku: tuple
    temel: np.ndarray
    gelen: int

def gozlem(X,P,res):
    N,L=X.shape[:2];ii=np.arange(N)
    assert L==640 and P.shape==(N,10,8)
    cnt=np.zeros((N,3));err=cnt.copy();fresh=cnt.copy();total=cnt.copy()
    ages=np.full_like(cnt,999.);last=np.full(N,-1)
    shape=(N,10,10)
    sup=np.zeros(shape+(3,));conf=np.zeros(shape)
    prev=np.zeros(shape,int);seq=np.zeros(shape,int)
    fade=np.ones(shape)
    distinct=np.zeros(shape);times=np.zeros(shape);track=np.zeros(shape)
    slot=(N,64,10)
    old=np.zeros(slot,int);candidate=old.copy();ids=old.copy()
    mult=np.zeros(slot);oldscore=np.zeros(slot+(3,))
    pending={};records=[];number=1
    for i in range(L):
        fresh*=.966;total*=.966;ages+=1
        for req in range(max(0,i-6),i):
            hit=np.flatnonzero((X[:,req,4]==i+1)&(res[:,req]!=0))
            if not len(hit):continue
            k,c,j,src,_,prim=X[hit,req].T
            assert np.all(src>=0) and np.all(prim!=0)
            diff=(prim!=res[hit,req])
            cnt[hit,src]+=1;err[hit,src]+=diff
            total[hit,src]+=1;fresh[hit,src]+=diff
            ages[hit[diff],src[diff]]=0;last[hit[diff]]=src[diff]
            # Yerel eskisi ile yeni öneri aynı işareti bekliyorsa bu cevap ayrım sağlamaz.
            valid=P[hit,k,j]!=P[hit,c,j]
            h=hit[valid]
            if not len(h):continue
            index=(h,k[valid],c[valid])
            y=(res[h,req]*P[h,c[valid],j[valid]]).astype(float)
            prior,w,base=pending[req]
            sup[index]+=base[h]*y[:,None]
            # Öğrenme satırı, istekte kaydedilmiş gözlem ve artık ulaşan hedeften oluşur.
            records.append((w[h],prev[index],seq[index],fade[index],prior[h],y))
            prev[index]=np.arange(number,number+len(h));number+=len(h)
            seq[index]+=1;fade[index]=1.
            times[index]+=1;track[index]+=y
            distinct[index]+=diff[valid]
        pending.pop(i-6,None)
        addr,c,j,r,_,prim=X[:,i].T
        u=ii,addr
        sup[u]*=.93;conf[u]*=.74;fade[u]*=.93
        conf[ii,addr,c]+=1
        guess=conf[u].argmax(1)
        ind=ii,addr,guess
        target=ii,i//10,addr
        old[target]=addr;candidate[target]=guess;ids[target]=prev[ind]
        mult[target]=fade[ind];oldscore[target]=sup[ind]
        # Anlık birincil gözlem, sonradan gelecek onay bilgisine erişemez.
        route=np.maximum(0,r)
        t=ii,route
        freq=(err+.5)/(cnt+2)
        rec=(fresh+.25)/(total+1)
        recent=(last==route)*1.
        latest=np.where(last<0,1.,recent*3)
        base=np.column_stack([latest,3*freq[t]/freq.sum(1),np.ones(N)])
        pr=prim*P[ii,c,j]
        ix=ii,addr,c
        strength=conf[ix]/4.;restore=conf[ii,addr,addr]/4.
        n=np.tanh(times[ix]/3.)
        xbar=track[ix]/(times[ix]+1.)
        hist=np.tanh(distinct[ix]/2.)
        one=np.ones(N)
        w=np.column_stack((
            one,strength,restore,n,hist,
            one,pr,strength,restore,xbar,hist,
            one,freq[t],rec[t],np.exp(-ages[t]/35),recent,np.tanh(cnt[t]/12),
            np.tanh(fresh[t]),freq.sum(1)-freq[t],rec.sum(1)-rec[t],
            one,n,np.abs(xbar),hist,strength,restore))
        assert w.shape[1]==sum(BOY)
        pending[i]=pr,w,base
    f,b,j,q,a,y=[np.concatenate(z) for z in zip(*records)]
    assert np.all(b<=np.arange(len(b))) and np.all(np.abs(y)==1)
    assert np.all(np.abs(a)==1)
    return Veri(f,b,j,q,a,y,(old,candidate,ids,mult),oldscore,int(cnt.sum()))

def ortak(veriler):
    names=('x','once','sira','unut','bir','hedef')
    fields=[]
    for key in names:
        ys=[];offset=0
        for v in veriler:
            u=getattr(v,key)
            ys.append(np.where(u,u+offset,0) if key=='once' else u)
            offset+=len(v.x)
        fields.append(np.concatenate(ys))
    return Veri(*fields,None,None,sum(v.gelen for v in veriler))

class Devre:
    def __init__(self,v):
        self.v=v
        self.level=[np.flatnonzero(v.sira==j) for j in range(v.sira.max()+1)]
        self.x=[np.ascontiguousarray(x) for x in np.split(v.x,np.cumsum(BOY)[:-1],axis=1)]
    def hedef(self,w,reg=0.,kes=None,oku=False):
        v=self.v;y=v.hedef;h=v.bir
        z=[x@t for x,t in zip(self.x,np.split(w,np.cumsum(BOY)[:-1]))]
        I,D,R,P=expit(z[0]),np.tanh(z[1]),expit(z[2]),expit(z[3])
        if kes is not None:(I,D,R,P)[kes].fill((.5,0.,.5,.5)[kes])
        # Her zincirde eski bilgi, yalnız önceki tamamlanmış sonucu içerir.
        m=np.zeros(len(y)+1);s=np.zeros(len(y))
        gain=P*R
        target=I*y+(1-I)*D
        for row in self.level:
            s[row]=m[v.once[row]]*v.unut[row]
            m[row+1]=s[row]+gain[row]*(target[row]-s[row])
        latent=I*s+(1-I)*D
        p=.985*((1-R)*h+R*latent)
        loss=np.log(2.)-np.log1p(y*p)
        if oku:
            orig,c,ids,f=v.oku
            val=m[ids]*f
            return np.where(val>.5,c,orig),val,float(loss.mean())
        e=-.985*y/(1+y*p)
        # Her eski satırın aynı adreste en fazla bir doğrudan ardılı vardır.
        back=np.zeros(len(y)+1)
        for row in self.level[::-1]:
            active=row[v.once[row]!=0]
            back[v.once[active]]=v.unut[active]*(e[active]*R[active]*I[active]+back[active+1]*(1-gain[active]))
        future=back[1:]
        gI=(e*R*(s-D)+future*gain*(y-D))*I*(1-I)
        gD=(e*R+future*gain)*(1-I)*(1-D**2)
        gR=(e*(latent-h)+future*P*(target-s))*R*(1-R)
        gP=future*R*(target-s)*P*(1-P)
        dw=np.concatenate([x.T@g for x,g in zip(self.x,(gI,gD,gR,gP))])
        return loss.sum()+.5*reg*(w@w),dw+reg*w

def temel(v):
    a,b,_,_=v.oku
    return np.where(v.temel>=np.array([.25,1.,2.]),b[:,:,:,None],a[:,:,:,None])

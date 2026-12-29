"""Dört ayrı 8→6→1 devre. Tek sonuç kaybının 12 ziyaretlik türevi."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='1'
import numpy as np
from pathlib import Path
import subprocess as sp
P=Path(__file__).resolve().parent
def compile_stream(t):
    t=Path(t)
    for f,h in [('ag112.cpp','cekirdek.h'),('q113.cpp','eski.h')]:
        (t/h).write_bytes((P/f).read_bytes().split(b'int main(int argc,')[0])
    sp.run(['g++','-O3','-std=c++17','-Wall','-Wextra','-pedantic','-I',str(t),str(P/'akis.cpp'),'-o',str(t/'sim')],check=True)
    return str(t/'sim')
def tape(exe,start,count,cond=0):
    buf=sp.check_output([exe,str(start),str(count),str(cond)])
    return np.frombuffer(buf,'<f4').reshape(count*5,-1,64,17)
def init(seed):
    rng=np.random.default_rng(seed)
    w=rng.normal(size=(1,4,61))*.21
    w[:,:,48:54]=0
    w[:,:,60]=[0,.45,0,0]
    return w
def unpack(w):
    return w[:,:,:48].reshape(-1,4,8,6),w[:,:,48:54],w[:,:,54:60],w[:,:,60]
def sig(z):return 1/(1+np.exp(-z))
def call(w,u,h,off=-1,cache=True):
    # u dışında hiçbir puan ya da geri bildirim girdisi yoktur.
    A,b,V,e=unpack(w)
    s=u[:,:,7];mask=u[:,:,11]
    x=np.empty((len(u),4,u.shape[1],8),dtype=w.dtype)
    x[:,:,:,:7]=u[:,None,:,:7]
    x[:,0,:,7]=(u[:,:,8]-2.5)/1.5
    x[:,1,:,7]=u[:,:,9]
    x[:,2:, :,7]=(h*s)[:,None,:]
    hidden=np.tanh(x@A+b[:,:,None,:])
    y=(hidden@V[:,:,:,None])[...,0]+e[:,:,None]
    q,content,confidence,write=y.transpose(1,0,2)
    # Yalnız etkin adresler sınırlı yazma payını bölüşür.
    mass=np.exp(q)*mask
    active=np.maximum(mask.sum(1,keepdims=True),1)
    imp=active*mass/np.maximum(mass.sum(1,keepdims=True),1.e-20)
    d=np.tanh(content)*s
    c=sig(confidence)
    p=sig(write)
    if off==0:imp=mask
    if off==1:d=s
    if off==2:c=np.full_like(c,.5)
    if off==3:p=np.full_like(p,.5)
    change=-np.expm1(-imp*p)
    logit=3*(h+c*(d-h))
    nxt=h+change*(d-h)
    return logit,nxt,(x,hidden,h,d,c,p,change,imp,active,s) if cache else None
def pull(w,stored,den,off=-1):
    A,b,V,e=unpack(w)
    grad=np.zeros((len(stored[0][0]),4,61),dtype=w.dtype)
    a,bb,v,ee=unpack(grad)
    dh=0
    for dz,data in reversed(stored):
        x,hidden,h,d,c,p,r,imp,N,s=data
        dz=3*dz/den
        dd=c*dz+dh*r
        dc=(d-h)*dz
        dm=dz*(1-c)+dh*(1-r)
        dr=(d-h)*dh
        ds=dr*(1-r)*imp
        di=ds*p
        g=np.stack([di-(imp/N)*di.sum(1,keepdims=True),dd*s*(1-d*d),dc*c*(1-c),ds*p*(1-p)],1)
        if off>=0:g[:,off]=0
        ee+=g.sum(2)
        v+=(g[:,:,None,:]@hidden)[:,:,0]
        inter=g[:,:,:,None]*V[:,:,None,:]*(1-hidden*hidden)
        bb+=inter.sum(2)
        a+=x.swapaxes(2,3)@inter
        mem=(inter[:,2:]@A[:,2:,7,:,None])[...,0].sum(1)
        dh=dm+s*mem
    return grad
def block(w,chunk,h,off=-1,train=True,detail=False):
    logs=[];stored=[];extra=[];den=0;loss=0
    for f in chunk.swapaxes(0,1):
        x=f[:,:,:12]
        logits,h,rec=call(w,x,h,off,train or detail)
        logs.append(logits)
        # Bütün kararlar oluştu. Bu olayın sonucuna ancak bundan sonra bakılır.
        y=f[:,:,12];weight=(y!=0)*x[:,:,8]
        den=den+weight.sum(1,keepdims=True)
        loss=loss+(weight*np.logaddexp(0,-logits*y)).sum(1)
        if train:stored.append(((sig(logits)-(y+1)/2)*weight,rec))
        if detail:extra.append(np.stack([rec[7],rec[3],rec[4],rec[5],rec[6]],2))
    grad=pull(w,stored,np.maximum(den,1),off) if train else None
    return np.stack(logs,1),h,loss,den[:,0],grad,(np.stack(extra,1) if detail else None)
def check_gradient(z):
    rng=np.random.default_rng(734)
    w=init(594)
    x=z[:1,8:20]
    def objective(w,grad=False):
        _,_,l,d,g,_=block(w,x,np.zeros((1,64)),train=grad)
        return float(l[0]/d[0]),g
    loss,g=objective(w,True)
    checks=[]
    for i in range(4):
        err=[]
        for j in range(61):
            dw=np.zeros_like(w);dw[0,i,j]=.00001
            fd=(objective(w+dw)[0]-objective(w-dw)[0])/.00002
            err.append(abs(fd-g[0,i,j]))
        assert max(err)<2.e-7 and np.linalg.norm(g[0,i])>1.e-7,(i,max(err))
        checks.append([float(np.linalg.norm(g[0,i])),float(max(err))])
    return checks
def training(z,seed=1140110):
    w=init(seed)
    rng=np.random.default_rng(seed)
    ma=np.zeros_like(w);va=np.zeros_like(w)
    step=0
    for rep in range(1,5):
        for ix in np.array_split(rng.permutation(len(z)),10):
            h=np.zeros((len(ix),64))
            for t in range(0,192,12):
                x=z[ix,t:t+12]
                _,h,_,_,g,_=block(w,x,h)
                grad=g.mean(0,keepdims=True)
                step+=1
                ma=.9*ma+.1*grad
                va=.999*va+.001*(grad**2)
                w-=.009*(ma/(1-.9**step))/(np.sqrt(va/(1-.999**step))+1.e-8)
        if rep in (1,2,4):yield rep,w.copy()
def predict(w,z,off=-1,frozen=False,detail=False):
    original=w.copy()
    w=np.repeat(w,len(z),axis=0)
    h=np.zeros((len(z),64),dtype=w.dtype)
    logs=[];measure=[];tot=den=0
    for t in range(0,z.shape[1],12):
        l,h,loss,d,g,vals=block(w,z[:,t:t+12],h,off,not frozen,detail)
        logs.append(l)
        tot+=loss
        den+=d
        if not frozen:w-=.065*g
        if detail:measure.append(vals)
    return np.concatenate(logs,1),float(tot.sum()/max(1,den.sum())),np.linalg.norm(w-original,axis=2),np.concatenate(measure,1) if detail else None,h,w

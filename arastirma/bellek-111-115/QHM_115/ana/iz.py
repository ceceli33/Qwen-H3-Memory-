"""Ana deneyin ardından, gözlenebilir sonuçların uzun vadeli türeviyle öğrenilen yazma payı."""
from ogren import *
def bat(data,net):
    x,f,y,a=data
    prob=trust(net,data)[0]
    xx=np.concatenate([x,(4*prob-3)[...,None]],-1)
    return xx,f.astype('f'),y,a.astype('f')
def forward(params,data,grad=False,constant=False):
    x,f,y,a=data
    A,b,v,e,g=params
    h=np.tanh(x@A+b)
    l=h@v+e
    mem=np.zeros_like(l);step=np.zeros_like(l)
    state=np.zeros_like(l[:,0])
    for i in range(x.shape[1]):
        step[:,i]=r=a[:,i]*(.2 if constant else 1/(1+np.exp(-(l[:,i]+g*state*f[:,i]))))
        state=mem[:,i]=state+r*(f[:,i]-state)
    if not grad:return np.sign(mem).astype('b')
    den=max(1,(y!=0).sum())
    error=(mem-y)*(y!=0)
    loss=.5*(error**2).sum()/den
    dl=np.zeros_like(l)
    ds=0
    dg=0.
    for i in reversed(range(x.shape[1])):
        state=mem[:,i-1] if i>0 else 0.
        r=step[:,i]
        dh=ds+error[:,i]/float(den)
        dl[:,i]=dv=dh*(f[:,i]-state)*r*(1-r)
        dg+=(dv*state*f[:,i]).sum()
        ds=(1-r)*dh+g*dv*f[:,i]
    dl=dl.ravel()
    hh=h.reshape(-1,len(v))
    dh=(1-hh*hh)*(dl[:,None]*v)
    return loss,[x.reshape(-1,17).T@dh,dh.sum(0),hh.T@dl,dl.sum(keepdims=True),np.asarray([dg])]
def check(params,data):
    data=[k[:2,:20,:5].astype('d') for k in data]
    params=[k.astype('d') for k in params]
    loss,grad=forward(params,data,True)
    err=[]
    rng=np.random.default_rng(115150)
    for a,g in zip(params,grad):
        dw=rng.normal(size=a.shape);dw/=np.linalg.norm(dw)
        a+=1.e-5*dw;plus=forward(params,data,True)[0]
        a-=2.e-5*dw;minus=forward(params,data,True)[0]
        a+=1.e-5*dw
        err.append(float(abs((plus-minus)/2.e-5-(g*dw).sum())))
    assert max(err)<1.e-6
    return err
def optimize(exe,w,net):
    rng=np.random.default_rng(115153)
    draws=[bat(inputs(w,tape(exe,first,20,c)),net) for first,c in [(115070,0),(115130,5)]]
    params=[rng.normal(0,.23,(17,8)).astype('f'),np.zeros(8,'f'),rng.normal(0,.19,8).astype('f'),
            np.array([-1.4],'f'),np.zeros(1,'f')]
    diff=check(params,draws[0])
    m=[0.]*5;r=[0.]*5;it=0;loss=[]
    for ep in range(10):
        batches=[(i,k) for i in (0,1) for k in np.array_split(rng.permutation(100),10)]
        rng.shuffle(batches)
        avg=[]
        for i,k in batches:
            l,grads=forward(params,[z[k] for z in draws[i]],True)
            avg.append(l);it+=1
            for j,grad in enumerate(grads):
                m[j]=.9*m[j]+.1*grad;r[j]=.999*r[j]+.001*grad**2
                params[j]-=.016*(m[j]/(1-.9**it))/(np.sqrt(r[j]/(1-.999**it))+1.e-8)
        loss.append(round(float(np.mean(avg)),7))
    return params,dict(error=diff,loss=loss)
def score(exe,w,net,th,params,start,c):
    z=tape(exe,start,24,c);data=bat(inputs(w,z),net)
    x,f,y,a=data
    active=a>0
    first=active&~np.concatenate([np.zeros_like(active[:,:1]),active[:,:-1]],1)
    pred={'Q113':z[...,14],'uzlasi':archive(f,first|(active&(f==z[...,7]))),
          'ana':archive(f,active&(x[...,16]>=4*th-3)),
          'sabit':forward(params,data,constant=True),'iz':forward(params,data)}
    raw={n:counts(z,m) for n,m in pred.items()}
    boot=np.random.default_rng(start).integers(24,size=(10000,24))
    out={}
    for i,t in enumerate((*W,'hepsi')):
        idx=np.arange(i,len(z),5) if i<5 else np.arange(len(z))
        values={k:total(v,idx) for k,v in raw.items()}
        if i==5:
            for k,v in values.items():
                del v['pass'];v['passed']=sum(out[t]['values'][k]['pass'] for t in W)
        dif={}
        for k in raw:
            delta=(raw['iz']['full'][idx]-raw[k]['full'][idx]).reshape(24,-1).sum(1)
            dif[k]=[int(delta.sum()),*np.quantile(delta[boot].sum(1),[.025,.975],method='nearest').tolist()]
        out[t]=dict(values=values,diff=dif)
    print(start,c,[(k,v['full'],v['passed']) for k,v in values.items()],flush=True)
    return out
if __name__=='__main__':
    save('IZ_KILIT.json',{s:digest(p/s) for s in ['IZ_PLAN.md','iz.py','KILIT.json','SONUC.json']})
    with tempfile.TemporaryDirectory() as tmp:
        exe=compile_stream(tmp)
        w,net,th=fit(exe)
        params,log=optimize(exe,w,net)
        print(log,flush=True)
        doc={'train':log}
        for g,start in zip('CD',(115330,115360)):
            doc[g]={C[c]:score(exe,w,net,th,params,start,c) for c in (0,5,4,3)}
        save('IZ.json',doc)

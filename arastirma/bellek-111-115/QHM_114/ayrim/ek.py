"""Dört devrenin anlık kararı ile ek korunmuş bir okumayı ayır."""
import json,sys,tempfile,hashlib
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'ana'))
from calistir import compile_stream,lock,tape,predict,counts,total,sha,np,W
def hashfile(name):return hashlib.sha256((here/name).read_bytes()).hexdigest()
def check(name,d):
    f=here/name
    if not f.exists() and '--ilk' in sys.argv:
        with f.open('x') as z:json.dump(d,z,allow_nan=False,indent=1)
    assert json.loads(f.read_text())==d
def hold(z,v,agree=False):
    mem=np.zeros((len(z),64));acc=mem.copy();hist=[]
    for t in range(z.shape[1]):
        active=z[:,t,:,11]>0
        first=z[:,t,:,16]==1
        a=v[:,t]
        acc=np.where(first,a,np.where(active,.8*acc+.2*a,acc))
        if agree:mem=np.where(first|(active&(a==z[:,t,:,7])),a,mem)
        else:mem=np.where(active&(np.abs(acc)>.35),np.sign(acc),mem)
        hist.append(mem)
    return np.stack(hist,1)
def evaluate(exe,w,n,mode):
    z=tape(exe,n,24,mode)
    new=np.where(predict(w,z)[0]>=0,1,-1)
    base={'S':z[:,:,:,7],'Q113':z[:,:,:,14],'Q114':new}
    arms={}
    for k,v in base.items():
        arms[k]=counts(z,v)
        arms[k+'_iz']=counts(z,hold(z,v))
        if k!='S':arms[k+'_uzlasi']=counts(z,hold(z,v,True))
    out={}
    boot=np.random.default_rng(n).integers(24,size=(10000,24))
    for j,key in enumerate(W):
        idx=np.arange(j,len(z),5)
        data={tag:total(raw,idx) for tag,raw in arms.items()}
        delta={}
        for tag in ('Q113_iz','S_iz','Q114'):
            dif=arms['Q114_iz']['full'][idx]-arms[tag]['full'][idx]
            delta[tag]=[int(dif.sum()),*np.quantile(dif[boot].sum(1),[.025,.975],method='nearest').tolist()]
        out[key]=dict(arms=data,delta=delta)
    print(n,mode,{tag:sum(m['arms'][tag]['pass'] for m in out.values()) for tag in arms},flush=True)
    return out
if __name__=='__main__':
    check('KILIT.json',dict(source=hashfile('ek.py'),plan=hashfile('PLAN.md'),model=sha('KILIT.json'),main=sha('SONUC.json')))
    with tempfile.TemporaryDirectory() as tmp:
        exe=compile_stream(tmp)
        w,_=lock(exe)
        r={'lock':hashfile('KILIT.json')}
        for tag,n in zip(('C','D'),(114300,114400)):
            r[tag]={key:evaluate(exe,w,n,md) for key,md in [('standart',0),('kaydirilmis',5)]}
        check('SONUC.json',r)
        print('Ek sınama eşleşti.')

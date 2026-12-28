"""Read-only AVUL T40 bridge. Only aggregate results leave the process."""
import os, sys, json, random, csv, hashlib, tempfile, subprocess, time
import ctypes as ct
from statistics import mean,median
from pathlib import Path
from copy import deepcopy
from concurrent.futures import ProcessPoolExecutor
HERE=Path(__file__).resolve().parent
assert __debug__, 'Do not use -O'
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
sys.dont_write_bytecode=True
tmp=tempfile.TemporaryDirectory()
lib=Path(tmp.name)/'side.so'
subprocess.run(['sha256sum','-c','lock110'],cwd=HERE,check=True)
subprocess.run(['gcc','-std=c11','-O2','-Wall','-Wextra','-Werror','-fPIC','-shared','bridge.c','-o',str(lib)],cwd=HERE,check=True)
L=ct.CDLL(str(lib))
P,I,D=ct.c_void_p,ct.c_int,ct.c_double
for f,params,result in [(L.init,[P,I],None),(L.score,[P,I,D],D),(L.learn,[P,I,I,D],None),(L.route,[P],I)]:
    f.argtypes=params;f.restype=result
def side(vote):
    s=ct.create_string_buffer(L.nbytes());L.init(s,vote);return s
def probe():
    assert L.test_neuron()==1024
    r=random.Random(110);s=side(1);out={}
    for name in ('constant','invert','return','noise'):
        hits=active=0
        for i in range(512):
            x=r.randrange(16);p=L.score(s,x,.5)
            y=r.randrange(2) if name=='noise' else (x&1)^int(name=='invert')
            L.learn(s,x,y,.5)
            if i>=128:
                hits+=int((p>.5)==y);active+=int(p!=.5)
        out[name]=[hits,active]
    assert all(out[k]==[384,384] for k in ('constant','invert','return'))
    return dict(state_bytes=L.nbytes(),truth_table=1024,hits_active_of_384=out)
if sys.argv[1:]==['--selftest']:
    print(probe());sys.exit()
if len(sys.argv)!=3:sys.exit('python3 -B run.py AVUL_5A NEW_OUTPUT')
root=Path(sys.argv[1]).resolve();dest=Path(sys.argv[2]).resolve()
assert (root/'t40.py').is_file() and root not in dest.parents
sys.path.insert(0,str(root))
import t40 as t
from t32 import Agent
import numpy as np
assert Path(t.BASE).resolve()==root
dest.mkdir(parents=True,exist_ok=False)
def record(n,data):
    (dest/f'{n}.json').write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print(n,'tamamlandı',str(data)[:135],flush=True)
def protect():
    paths=[root/f'T{n}'/f'accepted{k}.json.gz' for n in (28,32,39) for k in range(8701,8709)]
    return [hashlib.sha256(f.read_bytes()).digest() for f in paths]
def encode(c,v):return int(c[0])|((v[0]>0)<<1)|((v[1]>0)<<2)|((v[2]>0)<<3)
def play(d,tape,arm,mirror=False,invert=None,cut=False):
    # Correctness and reward use the same T28 functions as t32.rollout.
    ag=Agent.restore(deepcopy(d));ag.reset();b=ag.s28
    b.update(rows=[],pending=None,loss=[.25]*len(b['bank']),active=0)
    s=side(int(arm=='vote'));active=0;trace=[]
    def connect(agent,buf):
        original=agent.score
        def score(j,w,c):
            p,f,z=original(j,w,c)
            if not hasattr(agent,'ctx25'):return p,f,z
            x=encode(c,agent.ctx25[j])
            q=L.score(buf,x,p)
            cache[j]=(x,p,q!=p)
            return q,f,z
        agent.score=score
    cache=[None,None]
    if arm!='base':connect(ag,s)
    start=time.process_time_ns()
    for k,(C,V,Y,R) in enumerate(zip(*tape)):
        if k and k%32==0:ag.reset()
        if cut and k in (117,611):
            del ag.score  # Temporary adapter must never enter AVUL state.
            ag=Agent.restore(json.loads(t.dumps(ag.state())))
            s=ct.create_string_buffer(s.raw,len(s));connect(ag,s)
        if mirror:C,V,Y,R=C[::-1],V[::-1],Y[::-1],(R[0],1-R[1])
        cache[0]=cache[1]=None
        dec,f,e=ag.choose28(C,V,R);j=dec[0]
        if invert is not None:
            Y=list(Y);Y[1-int(invert[k])]^=1
        y=Y[j]
        z=ag.observe(dec,y,False);ag.update32(f,y)
        if arm!='base':
            x,p,_=cache[j];active+=int(cache[0][2] or cache[1][2])
            L.learn(s,x,y,p)
        trace.append((j^int(mirror),z[1],z[2],z[3],e))
    cpu=(time.process_time_ns()-start)*1e-9
    if arm!="base":del ag.score
    A=np.array(trace)
    assert (A[:,4].reshape(-1,16).sum(1)==1).all()
    assert ag.model25==d['model25']
    return A,ag.state(),s.raw,dict(water=float(A[:,2].mean()),brier=float(A[:,3].mean()),active=active/len(A),cpu=cpu)
def original(i):
    _,d,_=t.direct_modes(i)
    seed=94010001+i
    ref,A,z=t.rollout(d,i,seed,2048,'mix')
    X,state,_,stats=play(d,t.m.env(i,seed,2048,'mix')[0],'base')
    assert state==ref and np.array_equal(X,A[:,:5])
    f=root/'T40'/f'row{8701+i}.json'
    if f.exists():
        prior=json.loads(f.read_text())['accepted_direct']['phases']['main']['accepted_adaptive']['mix']
        assert prior['water']==stats['water'] and prior['brier']==stats['brier']
    return dict(root=8701+i,water=stats['water'],recorded=f.exists(),exact=True)
def audit(i):
    _,d,_=t.direct_modes(i)
    tape=t.m.env(i,11030001+i,1024,'mix')[0]
    a,u,b,z=play(d,tape,'vote')
    for kwargs in [dict(invert=a[:,0]),dict(cut=True),dict(mirror=True)]:
        x,v,c,_=play(d,tape,'vote',**kwargs)
        assert np.array_equal(a,x) and b==c,(i,kwargs.keys())
        if not kwargs.get('mirror'):assert v==u
    return dict(root=8701+i,steps=len(a),active=z['active'],unseen=True,mirror=True,restart=True)
TASKS=['mix','stable','prior','null','biased','additive','weakadditive']
ARMS=['base','vote','sum']
def run(job):
    group,kind,i=job;_,d,_=t.direct_modes(i)
    seed=(11010001 if group=='A' else 11020001)+100*TASKS.index(kind)+i
    n=2048 if kind in ('mix','additive','weakadditive') else 1024
    tape=t.m.env(i,seed,n,kind)[0];results={};actions={}
    order=(i+int(group=='B')+TASKS.index(kind))%3
    for a in ARMS[order:]+ARMS[:order]:
        x,_,_,results[a]=play(d,tape,a);actions[a]=x[:,0]
    return [dict(group=group,task=kind,root=i+8701,seed=seed,n=n,arm=a,divergence=float(np.mean(actions[a]!=actions['base'])),**results[a]) for a in ARMS]
def summarize(rows):
    res=[]
    for group in 'AB':
        for kind in TASKS:
            arms={a:[r for r in rows if r['group']==group and r['task']==kind and r['arm']==a] for a in ARMS}
            ref,v,s=[arms[a] for a in ARMS]
            assert all([r['root'] for r in u]==list(range(8701,8709)) for u in (ref,v,s))
            dif=lambda key,other:[a[key]-b[key] for a,b in zip(v,other)]
            delta=dif('water',ref);diff=dif('water',s)
            res.append(dict(group=group,task=kind,**{a:100*mean(r['water'] for r in arms[a]) for a in ARMS},
                pp=100*mean(delta),wins=sum(x>0 for x in delta),vs_sum=100*mean(diff),wins_sum=sum(x>0 for x in diff),
                brier_delta=mean(dif('brier',ref)),active_pct=100*mean(r['active'] for r in v),
                changed_pct=100*mean(r['divergence'] for r in v),cost=median(a['cpu']/b['cpu'] for a,b in zip(v,ref))))
    return res
def write(name,rows):
    with (dest/name).open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def main():
    hashes=protect();t.lockcheck()
    record(101,dict(roots=8,locks=True,python=sys.version.split()[0],numpy=np.__version__))
    record(102,probe())
    rows=[]
    import multiprocessing as mp
    with ProcessPoolExecutor(2,mp_context=mp.get_context('fork')) as pool:
        record(103,list(pool.map(original,range(8))))
        record(104,list(pool.map(audit,range(8))))
        for n,groups,tasks in [(105,'A',['mix']),(106,'B',['mix']),(107,'AB',TASKS[1:3]),(108,'AB',TASKS[3:5]),(109,'AB',TASKS[5:])]:
            jobs=[(g,k,i) for g in groups for k in tasks for i in range(8)]
            part=[row for arr in pool.map(run,jobs) for row in arr]
            rows.extend(part);record(n,part)
    assert hashes==protect()
    res=summarize(rows);write('roots.csv',rows);write('summary.csv',res)
    mix=[r for r in res if r['task']=='mix']
    cost=median(b['cpu']/a['cpu'] for a,b in zip(rows[::3],rows[1::3]) if a['task']=='mix')
    checks=dict(signal=all(r['pp']>=1 and r['wins']>=6 and r['brier_delta']<=.005 for r in mix),
        retained=all(r['pp']>=-1 for r in res if r['task'] in ('stable','prior')),
        quiet=all(r['active_pct']<=10 for r in res if r['task'] in ('null','biased')),
        budget=cost<=1.20 and L.nbytes()<=1024,
        unique_vote=all(r['vs_sum']>=.5 and r['wins_sum']>=6 for r in mix))
    record(110,dict(checks=checks,all_pass=all(checks.values()),cpu_ratio=cost,unchanged=True,steps=sum(r['n'] for r in rows)))
if __name__=='__main__':main()

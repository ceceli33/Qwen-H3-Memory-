"""QHM 113 • önceden seçilmiş iki kümede gecikmeli güven öğrenme."""
import hashlib,csv,json,sys,subprocess as sp,tempfile
from pathlib import Path
from collections import defaultdict
import numpy as np
if not __debug__:raise RuntimeError("Python -O kullanılamaz")
P=Path(__file__).resolve().parent
W=('normal','seyrek','rol','kopya','aldatici')
B=('standart','yok','rastgele','ters','ortak','kaydirilmis')
def sha(f):return hashlib.sha256((P/f).read_bytes()).hexdigest()
def save(path,v):
    e=P/(path+'.json')
    if e.exists():
        assert json.loads(e.read_text())==v,path
    else:
        assert '--check' not in sys.argv
        with e.open('x') as file:json.dump(v,file,indent=1,ensure_ascii=False,allow_nan=False)
def run(start,count,phase,h=()):
    out=sp.check_output([exe,str(start),str(count),phase,*map(str,h)],text=True)
    data=defaultdict(list)
    for u in csv.DictReader(out.splitlines()):
        k=(int(u['budget']),int(u['w']),u['arm'])
        r={a:float(v) if a=='brierSum' else int(v) for a,v in u.items() if a not in ('w','arm','budget')}
        assert r['seed']==start+len(data[k])
        data[k].append(r)
    n={'ref':2,'simple':9,'gate':16,'blind':22}[phase]
    assert len(data)==n*5 and all(len(v)==count for v in data.values())
    return data
def totals(rows):
    d={k:sum(r[k] for r in rows) for k in rows[0] if k!='seed'}
    n=len(rows)*64
    d['N']=n
    d['pass']=min(d['a'],d['b'])*10>=9*n and d['ha']*20<=d['a'] and d['hb']*20<=d['b'] and d['both']*10>=n*7
    d['brier']=round(d['brierSum']/d['conflicts'],7) if d['conflicts'] else None
    assert d['full']<=min(d['both'],d['a']-d['ha'],d['b']-d['hb'])<=n
    assert d['train']<=d['seen']<=191*n
    return d
def refer():
    lines=list(csv.DictReader((P/'referans112.csv').read_text().splitlines()))
    checks=0
    for start in (112300,112400):
        d=run(start,24,'ref')
        for row in lines:
            a=int(row['method'])
            if int(row['start'])!=start or a not in (0,4):continue
            t=totals(d[0,int(row['world']),('old' if a==0 else 's112')])
            for k in ('a','b','ha','hb','both','hits','full','end'):
                assert t[k]==int(row[{'full':'complete','end':'finalA'}.get(k,k)])
                checks+=1
            if a==4:
                assert int(row['available'])==t['seen']
                checks+=1
    assert checks==170
    print('112 eşleşmesi',checks,flush=True)
    return checks
def ranking(d,a):
    t=[totals(d[0,j,str(a)]) for j in range(5)]
    def val(k,st=0):return sum(r[k] for r in t[st:])
    return [val('pass',3),val('pass'),val('full',3),val('full'),val('hits')]
def select():
    choices=[(f,z) for f in (.55,.75,.90) for z in (.8,1.15,1.65)]
    nets=[(a,b) for a in (.08,.25,.65,1.3) for b in (-1,0,1)]
    means=[.3,.65,.85,.96]
    d=run(113000,12,'simple')
    scores=[ranking(d,j) for j in range(9)]
    s=max(range(9),key=scores.__getitem__)
    r=run(113000,12,'gate',(*choices[s],0,0,0))
    rs=[ranking(r,j) for j in range(16)]
    u=max(range(12),key=rs.__getitem__)
    v=max(range(12,16),key=rs.__getitem__)
    save('GELISTIRME',dict(simple=[[*p,f] for p,f in zip(choices,scores)],net=[[*p,f] for p,f in zip(nets,rs[:12])],scalar=[[p,f] for p,f in zip(means,rs[12:])]))
    lock=dict(settings=[*choices[s],*nets[u],means[v-12]],train=[113000,113011],starts=[113100,113200],count=24,
        files={n:sha(n) for n in ('deney.cpp','ag112.cpp','referans112.csv','PLAN.md','calistir.py','GELISTIRME.json')})
    first=json.loads((P/'ILK_KILIT.json').read_text())
    for field in ('settings','train','starts','count'):assert lock[field]==first[field]
    for f,v in first['files'].items():
        if f!='calistir.py':assert lock['files'][f]==v
    lock['files']['ILK_KILIT.json']=sha('ILK_KILIT.json')
    save('KILIT',lock)
    print('Kilit denetlendi',lock['settings'],flush=True)
    return lock
def blind(k,start):
    d=run(start,k['count'],'blind',k['settings'])
    stats={b:{w:{} for w in W} for b in B}
    for (j,l,a),r in d.items():
        stats[B[j]][W[l]][a]=totals(r)
    rng=np.random.default_rng(start)
    ix=rng.integers(24,size=(10000,24))
    diff={}
    for j,b in enumerate(B):
        for l,w in enumerate(W):
            cols=stats[b][w]
            assert len({x['seen'] for x in cols.values()})==1
            if j==0:
                assert len({x['conflicts'] for m,x in cols.items() if m not in ('s112','old')})==1
                assert cols['old']['conflicts']==cols['s112']['conflicts']
            if j not in (0,5):continue
            for a in cols:
                if a=='net':continue
                delta={}
                for what in ('full','both','hits','ha','hb'):
                    v=np.array([x[what]-y[what] for x,y in zip(d[j,l,'net'],d[j,l,a])])
                    delta[what]=[int(v.sum()),*np.quantile(v[ix].sum(1),[.025,.975],method='nearest').tolist()]
                diff.setdefault(b,{}).setdefault(w,{})[a]=delta
    return dict(cells=stats,delta=diff)
if __name__=='__main__':
    assert sha('ag112.cpp')=='155e38feec4687a19c5d978c7d57b9341d6923d4fa8ae8cdeea7eda77d39297b'
    assert sha('referans112.csv')=='e0c9e8c2d3957a970fc557f443de2c78c41d1e9f3897e143740a360c01a0a729'
    with tempfile.TemporaryDirectory() as tmp:
        exe=str(Path(tmp)/'sim')
        (Path(tmp)/'cekirdek.h').write_bytes((P/'ag112.cpp').read_bytes().split(b'int main(int argc,')[0])
        sp.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-pedantic','-I',tmp,str(P/'deney.cpp'),'-o',exe],check=True)
        n=refer()
        lock=select()
        if '--sec' not in sys.argv:
            result={'controls':dict(reference=n,twins=48,prefix_runs=240,prefix_decisions=240*96*64,legacy=240),'lock':sha('KILIT.json')}
            for g,start in zip('AB',lock['starts']):
                result[g]=blind(lock,start)
                print(g,'bitti',flush=True)
            save('SONUC',result)

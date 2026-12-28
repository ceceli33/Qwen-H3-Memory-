"""Recompute pilot thresholds from saved per-root numbers without checkpoints."""
import sys,csv,json
from pathlib import Path
from statistics import mean,median
p=Path(sys.argv[1])
read=lambda n:json.loads((p/f'{n}.json').read_text())
raw=sum((read(i) for i in range(105,110)),[])
assert len(raw)==336 and sum(r['n'] for r in raw)==491520
assert len(read(103))==8 and all(r['exact'] for r in read(103))
assert len(read(104))==8 and all(r['mirror'] and r['restart'] and r['unseen'] for r in read(104))
assert read(102)['truth_table']==1024
rows=list(csv.DictReader((p/'roots.csv').open()))
assert len(rows)==len(raw) and all(all(str(r[k])==v for k,v in row.items()) for r,row in zip(raw,rows))
table=list(csv.DictReader((p/'summary.csv').open()))
assert len({(r['group'],r['task']) for r in table})==len(table)==14
stats=dict(signal=True,retained=True,quiet=True,budget=True,unique_vote=True)
cost=[]
for r in table:
    task=r['task']
    a={(z['root'],z['arm']):z for z in raw if z['group']==r['group'] and z['task']==task}
    assert len(a)==24
    arm=lambda m,f:[a[i,m][f] for i in range(8701,8709)]
    delta=lambda m,f:[x-y for x,y in zip(arm('vote',f),arm(m,f))]
    d=delta('base','water');u=delta('sum','water')
    diff=mean(d)*100;other=mean(u)*100
    activity=100*mean(arm('vote','active'))
    brier=mean(delta('base','brier'))
    for k,v in dict(pp=diff,vs_sum=other,active_pct=activity,brier_delta=brier,**{m:mean(arm(m,'water'))*100 for m in ('base','vote','sum')}).items():
        assert abs(float(r[k])-v)<1e-9
    if task=='mix':
        stats['signal'] &= diff>=1 and sum(x>0 for x in d)>=6 and brier<=.005
        stats['unique_vote'] &= other>=.5 and sum(x>0 for x in u)>=6
        cost.extend(x/y for x,y in zip(arm('vote','cpu'),arm('base','cpu')))
    if task in ('stable','prior'):stats['retained'] &= diff>=-1
    if task in ('null','biased'):stats['quiet'] &= activity<=10
stats['budget']=median(cost)<=1.2 and read(102)['state_bytes']<=1024
assert stats==read(110)['checks'] and all(stats.values())==read(110)['all_pass']
print('Checks reproduced',stats)

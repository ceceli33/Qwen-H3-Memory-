"""QHM 113. Yerel ve çevrimdışı. Yalnız standart Python kütüphanesi."""
from pathlib import Path
import hashlib,subprocess as sp,sys,json,csv
if not __debug__:raise RuntimeError("Python -O kullanmayın")
p=Path(__file__).resolve().parent
def j(f):return json.loads((p/f).read_text(encoding="utf8"))
def sha(f):return hashlib.sha256((p/f).read_bytes()).hexdigest()
for s in (p/'SHA256SUMS').read_text().splitlines():
    h,f=s.split('  ',1)
    assert (p/f).resolve().is_relative_to(p) and sha(f)==h,f
a=j('ana/SONUC.json')
lock=j('ana/KILIT.json')
assert a['lock']==sha('ana/KILIT.json')
for key,h in lock['files'].items():assert sha('ana/'+key)==h,key
first=j('ana/ILK_KILIT.json')
for k in ('settings','train','starts','count'):assert first[k]==lock[k]
for k,h in first['files'].items():
    if k!='calistir.py':assert lock['files'][k]==h
def passed(r):
    assert r['full']<=min(r['a']-r['ha'],r['b']-r['hb'],r['both'])<=1536
    return min(r['a'],r['b'])*10>=9*1536 and r['ha']*20<=r['a'] and r['hb']*20<=r['b'] and r['both']*10>=1536*7
cnt=0
for name in 'AB':
    for b,ww in a[name]['cells'].items():
        for w,arms in ww.items():
            for m,r in arms.items():
                assert passed(r)==r['pass'] and r['N']==1536
                assert r['conflicts']==r['early']+r['late'] and r['train']<=r['seen']
                assert r['pickEarly']+r['pickLate']==r['pick']
                cnt+=1
            if b in a[name]['delta']:
                for arm,cols in a[name]['delta'][b][w].items():
                    for k,(dif,lo,hi) in cols.items():assert arms['net'][k]-arms[arm][k]==dif and lo<=hi
        if b=='standart':
            assert sum(r['old']['pass'] for r in ww.values())==3
            assert sum(r['simple']['pass'] for r in ww.values())==5
        assert sum(r['net']['pass'] for r in ww.values())==(5 if b in ('standart','kaydirilmis') else 0)
assert cnt==220 and a['controls']['reference']==170
for k,h in j('denetim/KILIT.json').items():assert sha('denetim/'+k)==h
with (p/'denetim/SONUC.csv').open() as f:rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)]
assert len(rows)==200
for s in [113300,113400]:
    for b in range(5):
        d=[r for r in rows if r['feed']==b and r['start']==s]
        assert len(d)==20 and len({r['probes']+r['outcomes'] for r in d})==1
        assert sum(passed(r) for r in d if r['mode']==1)==[5,3,1,0,0][b]
        for r in d:
            assert r['normal']+r['reverse']+r['hold']==192*24
            if b==2 and r['mode']==1:assert r['lag']==141 and r['lagN']==24
q=j('red/paket/SONUC.json')
assert q['plan']==sha('red/paket/PLAN.md')
for g in 'XY':
    assert q[g]['results']['tek']['guven']['paired']==256 and q[g]['results']['hile']['guven']['paired']==0
t=j('mimari/paket/dogrulama/ozet.json')
assert t['original_verified']
for g,v in [('A2',696),('B2',788)]:
    r=t[g]['overall'];assert r['joint']['hits']-r['single']['hits']==v and r['joint']['stable_hits']<r['single']['stable_hits']
sp.run([sys.executable,'-B',str(p/'gecmis/paket/dogrula.py')],check=True)
print("QHM 113 ana 220 hücre, ek 200 satır, aktarım, kırmızı takım ve mimari doğrulandı.")

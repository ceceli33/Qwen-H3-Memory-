"""Özet ve kilit denetimi. Standart Python 3 dışında bağımlılık gerekmez."""
import json,sys,subprocess as sp,hashlib
from pathlib import Path
if not __debug__:raise RuntimeError("Python -O kullanmayın")
p=Path(__file__).resolve().parent
def j(f):return json.loads((p/f).read_bytes())
def sha(f):return hashlib.sha256((p/f).read_bytes()).hexdigest()
for s in (p/'SHA256SUMS').read_text().splitlines():
    h,f=s.split('  ',1)
    assert (p/f).resolve().is_relative_to(p) and sha(f)==h,f
a=j('ana/SONUC.json')
lock=j('ana/KILIT.json')
assert a['lock']==sha('ana/KILIT.json')
for k,h in lock['sha'].items():assert sha('ana/'+k)==h
first=j('ana/ILK_KILIT.json')
assert all(lock[k]==first[k] for k in first if k!='sha')
assert lock['reference']==240 and max(x[1] for x in lock['finite_diff'])<4.88e-11
assert all(x>0 for x in lock['fit_change'])
ek=j('ayrim/SONUC.json')
assert ek['lock']==sha('ayrim/KILIT.json')
for k,path in [('source','ayrim/ek.py'),('plan','ayrim/PLAN.md'),('model','ana/KILIT.json'),('main','ana/SONUC.json')]:
    assert j('ayrim/KILIT.json')[k]==sha(path)
def check(m):
    assert m['N']==1536
    assert 0<=m['full']<=min(m['a']-m['ha'],m['b']-m['hb'],m['both'])<=1536
    assert m['both']<=min(m['end'],m['b'])
    assert m['hits']==m['costly']+m['cheap']<=294912
    assert m['pass']==(min(m['a'],m['b'])*10>=1536*9 and 20*m['ha']<=m['a'] and 20*m['hb']<=m['b'] and 10*m['both']>=7*1536)
def passed(ww,k):return sum(v['arms'][k]['pass'] for v in ww.values())
def total(ww,k,key):return sum(v['arms'][k][key] for v in ww.values())
n=0
for g in 'AB':
    for b,ww in a[g].items():
        assert len(ww)==5
        for w,data in ww.items():
            r=data['arms']
            for m in r.values():check(m);n+=1
            for m,fields in data['delta'].items():
                for k,(d,lo,hi) in fields.items():assert d==r['joint'][k]-r[m][k] and lo<=hi
            if b=='standart':assert data['details']['moved']==[24]*4
            if b=='yok':assert r['fallback']==r['O'] and data['details']['moved']==[0]*4
    s=a[g]['standart']
    assert [passed(s,k) for k in ('joint','trace','directS','Q113','S')]==[1,3,5,5,5]
    assert total(s,'joint','full')==(6205 if g=='A' else 6251)
    assert total(s,'halfP','full')-total(s,'joint','full')==(77 if g=='A' else 75)
for g in 'CD':
    for b,ww in ek[g].items():
        for w,data in ww.items():
            r=data['arms']
            for m in r.values():check(m);n+=1
            for k,v in data['delta'].items():assert v[0]==r['Q114_iz']['full']-r[k]['full']
        assert passed(ww,'Q114_uzlasi')==passed(ww,'S')==5
    s=ek[g]['standart']
    assert [sum(total(s,m,h) for h in ('ha','hb')) for m in ('Q114','Q114_uzlasi')]==([1396,23] if g=='C' else [1417,52])
for src,plan in [('SONUC','PLAN'),('EK','EK_PLAN')]:
    r=j('red/paket/'+src+'.json')
    assert r['plan']==sha('red/paket/'+plan+'.md')
    if src=='SONUC':
        for g,count in [('X',358),('Y',385)]:
            t=r[g]['results']
            assert t['ortak']['wrong_A_after']-t['ayri']['wrong_A_after']==count
q=j('mimari/paket/ozet.json')
for g,dif in [('test_A',696),('test_B',856)]:
    r=q[g]['overall']
    assert r['four']['hits']-r['joint']['hits']==dif
r=j('mimari/paket/ek/ozet.json')
assert len(r)==4
for k in r:
    for g in ('A2','B2'):assert r[k][g]['overall']['four']['hits']>r[k][g]['overall']['joint']['hits']
sp.run([sys.executable,'-B',str(p/'gecmis/paket/dogrula.py')],check=True)
print(n,"ana ve ek satır, geçmiş aktarımı, kırmızı takım ve mimari denetimleri geçti.")

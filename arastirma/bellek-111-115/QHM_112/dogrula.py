"""Yalnız standart Python kütüphanesiyle yerel paket kontrolü."""
from pathlib import Path
import hashlib,csv,json
if not __debug__: raise RuntimeError("Python -O kullanmayın")
p=Path(__file__).resolve().parent
def read(s):return json.loads((p/s).read_text(encoding="utf-8"))
def sha(s):return hashlib.sha256((p/s).read_bytes()).hexdigest()
for ln in (p/'SHA256SUMS').read_text().splitlines():
    h,f=ln.split('  ',1)
    assert (p/f).resolve().is_relative_to(p) and sha(f)==h,f
L=read('kaynak/KILIT.json')
for f,h in L['sha256'].items():assert sha('kaynak/'+f)==h
assert sha('kaynak/GELISTIRME.json')==L['geliştirme']
assert max(read('kaynak/GELISTIRME.json'),key=lambda x:x['puan'])['ayar']==L['ayar']==[1.15,.06]
D=read('kaynak/SONUC.json')
for g in 'AB':
    assert len(D[g]['toplam'])==5
    for w,R in D[g]['toplam'].items():
        assert len(R)==9
        for m,r in R.items():
            n=r['N']
            assert n==1536 and r['events']==n*192
            assert 0<=r['ha']<=r['a']<=n and 0<=r['hb']<=r['b']<=n
            assert 0<=r['complete']<=r['both']<=min(r['b'],r['finalA'])
            assert r['complete']<=min(r['a']-r['ha'],r['b']-r['hb'])
            assert r['effective']<=r['received']<=r['good']<=r['events']
            assert r['received']<=r['feedback']<=n*191
            assert r['geçti']==(min(r['a'],r['b'])*10>=n*9 and 20*r['ha']<=r['a'] and 20*r['hb']<=r['b'] and 10*r['both']>=7*n)
            if m!='ana':
                for k,nums in D[g]['fark'][w][m].items():assert nums[0]==R['ana'][k]-r[k] and nums[1]<=nums[2]
        assert R['ana']['geçti']==(w in ('olağan','seyrek','rol_değişimi'))
        assert R['donuk']['both']==R['donuk']['flips']==0
    assert D[g]['toplam']['seyrek']['ana']['complete']==1360
assert D['denetim']==dict(eslesen_son_durum=2160,eslesen_karar=424673280,eslesen_ikiz=432)
a=read('alan/paket/SONUC.json')
assert a['kilit']==sha('alan/paket/AYAR.json') and read('alan/paket/AYAR.json')['kod']==sha('alan/paket/aktar.py')
for g in 'AB':
    for r in a['grup'][g].values():
        assert len(r['ortam'])==8 and r['gecis']==sum(s['gecti'] for s in r['ortam'][:5])
        for s in r['ortam']:assert s['gecti']==(s['hasar']<=6 and s['cift']>=84)
    assert a['grup'][g]['kaynak']['ortam'][1]['hasar']==7
z=read('red/paket/SONUC.json')
assert z['plan_hash']==sha('red/paket/PLAN.md')
for g,bad in zip('XY',(45,73)):
    assert z[g]['identical_twins']
    r=z[g]['by_arm']['simetrik']
    assert r['degisen']['both_AB']==192 and r['yaniltici_kontrol']['both_AB']==bad
b=read('bag/paket/ozet.json')['rows']
assert len(b)==20 and sum(r['n'] for r in b)==49152000
assert all(r['renamed_decisions']==r['n']==r['identical_frames']*64 for r in b)
with (p/'tani/ozet.csv').open() as f:
    t=[{k:int(v) for k,v in x.items()} for x in csv.DictReader(f)]
assert len(t)==50
for s,counts in [(112300,[55,791,28,0,1319]),(112400,[41,743,25,0,1295])]:
    rows=[r for r in t if r['start']==s and r['world']==4]
    assert [r['complete'] for r in rows]==counts
    assert len({r['available'] for r in rows[1:]})==1
print("Paket ve kilitler doğru. 90 ana, 96 aktarım, 20 bağlantı ve 50 ek tanı satırı ile iki ikiz kümesi denetlendi.")

"""Yalnızca dağıtım, kilit ve sayım denetimi. Tam tekrar için README.md."""
from pathlib import Path
import json,hashlib
if not __debug__:raise RuntimeError("Python -O'yu kapatın")
p=Path(__file__).resolve().parent
def sha(f):
    v=p/f
    assert v.resolve().is_relative_to(p) and not v.is_symlink()
    return hashlib.sha256(v.read_bytes()).hexdigest()
def j(f):return json.loads((p/f).read_text())
def check(d,m):
    for k,v in m.items():assert sha(d+'/'+k)==v,k
def manifest(name,d):
    items=[i.split('  ',1) for i in (p/name).read_text().splitlines()]
    assert len(items)==len(set(k for v,k in items))
    check(d,{k:v for v,k in items})
    return len(items)
n=manifest('SHA256SUMS','.')
manifest('red/paket/KILIT.sha256','red/paket')
check('temel',j('temel/KILIT.json')['sha'])
assert j('temel/KILIT.json')['reference']==240
for f in ['KILIT','DUYU_KILIT','IZ_KILIT']:check('ana',j('ana/'+f+'.json'))
fit=j('ana/EGITIM.json')
check('ana',fit['source'])
assert fit['threshold']==float(min(fit['dev'],key=lambda k:fit['dev'][k][0]+2*fit['dev'][k][1]))==.8
main=j('ana/SONUC.json')
assert main['lock']==sha('ana/KILIT.json') and main['decision']['promote']==False
def verify(rows,field):
    worlds=[w for w in rows if w!='hepsi']
    assert len(worlds)==5
    for tag,stats in rows['hepsi'][field].items():
        conds=[rows[w][field][tag] for w in worlds]
        for row in conds:
            a,b,ha,hb,both,N=[row[k] for k in ('a','b','ha','hb','both','N')]
            assert N==1536 and 0<=row['full']<=min(a-ha,b-hb,both)<=N
            assert row['hits']==row['costly']+row['cheap']<=N*192
            assert row['pass']==(10*min(a,b)>=9*N and 20*ha<=a and 20*hb<=b and both*10>=N*7)
        for key,v in stats.items():assert v==sum(row['pass' if key=='passed' else key] for row in conds)
for g,k in zip('AB',(7422,7460)):
    for variant in main[g].values():verify(variant['groups'],'arms')
    y=main[g]['standart']
    d=y['archive']
    assert d['index']+d['record']==d['world_bytes']==4640 and d['replay_equal']==1474560
    assert y['groups']['hepsi']['arms']['celiski']['full']==k
    assert y['online']['celiski']['replayed']==y['online']['rastgele']['replayed']==61440
for g in 'CD':
    for v in j('ana/IZ.json')[g].values():verify(v,'values')
for d in j('ana/DUYU.json').values():
    assert d['temiz']['ses']==d['temiz']['cift']
    assert d['yanlis_ses']['cift']['wrong_destination_writes']==0
    assert d['birlikte_yanlis']['cift']['previously_correct_damaged']>0
    assert all(v['snapshots']==480 for row in d.values() for v in row.values())
u=j('baglarca/paket/olcum.json')
check('baglarca/paket',u['BAG_0001']['paket_sha256'])
assert u['python_c_ayni_karar_ve_iz']['toplam']==1014
a=j('baglarca/devrim/sonuc.json')
assert a['bayt']['tum_durum']==6380 and a['sayim']['diger_satir_esligi']==15750
a=j('gecmis/paket/TANI.json')['bagimsiz']['ag']
assert a['ozgun']['ilk_hata']==146 and a['ayri_ayni_secim']['ilk_hata']==38
print('Dosya ve sayımlar doğrulandı.',n)

"""Eğitim gerektirmeyen toplu denetim. İsteğe bağlı özgün AVUL eşlemesi."""
import hashlib,json,sys
from pathlib import Path
if not __debug__:raise RuntimeError('Python -O kullanmayın')
p=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
z=json.loads((p/'SONUC.json').read_bytes())
k=json.loads((p/'KILIT.json').read_bytes())
assert z['kilit']==sha(p/'KILIT.json')
for fn,h in k['meta']['kod'].items():assert sha(p/fn)==h
for g in ('A','B'):
    d=z[g];q=d['ortam']
    assert d['olay']['farkli_sinif']==3840
    assert set(q)=={'tam','acik','tek','devir','sahte'}
    assert len({v['bilgi']['ulasan_toplam'] for v in q.values()})==1
    assert q['tam']['bilgi']['farkli_yanit']==0
    for env,rows in q.items():
        for method in k['ayar']:
            e=rows[method]
            t=e['cift_toplam']
            for key,u in t.items():assert u==e['tam'][key]+e['ikiz'][key]
            assert 0<=t['cift']<=t['donus']<=240 and 0<=t['hasar']<=240
            if env=='tam':
                assert t['tur48']<=240 and t['cift']<=t['hasar']
            if method!='ag':
                delta=rows['ag']['cift_toplam']
                assert delta['cift']-delta['hasar']-t['cift']+t['hasar']==rows['ag']['fark_'+method][0]
    t=d['t170']['cift_toplam']
    assert t['tur48']<=240 and t['cift']<=t['hasar']
print('Kaynak kilidi, iki grup, eşit yanıt sayısı ve ikiz üst sınırı doğrulandı.')
if '--avul' in sys.argv:
    from kaynak import av,lot,np,gelir
    for seed in (113980,113981):
        b=av.alver([seed],('tam','ikiz'),av.q)
        packet=av.dene(b,'canli')[1][2]
        ref=gelir(seed)[5]
        assert np.array_equal(packet[:,:10],ref) and np.array_equal(packet[:,10:],ref)
    print('İki ek başlangıçta özgün T170 bellek kararları 2.560/2.560 aynı.')

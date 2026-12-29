"""Toplu ölçümlerin denetimi. Eğitim veya dış bağlantı gerekmez."""
import hashlib, json, sys
from pathlib import Path
p=Path(__file__).resolve().parent
def oku(a):return json.loads((p/a).read_text(encoding='utf8'))
def sha(f):return hashlib.sha256((p/f).read_bytes()).hexdigest()
if not __debug__:raise RuntimeError("Python -O kullanmayın")
for satir in (p/'SHA256SUMS').read_text().splitlines():
    h,n=satir.split('  ',1)
    assert (p/n).resolve().is_relative_to(p) and sha(n)==h,n
for a in [oku('KILIT.json')['sha256'],oku('EK_KILIT.json')['sha']]:
    for n,h in a.items():assert sha(n)==h,n
def satirlar(s):
    assert len(s)==8
    for x in s:
        assert x['gecti']==(x['hasar']<=6 and x['cift']>=84)
        assert x['cift']<=min(x['degisim'],x['donus'])<=120
        assert 0<=x['son_hasar']<=x['hasar']<=120
    assert s[6]['hasar']>=s[5]['cift'] and s[5]['hasar']>=s[6]['cift']
for g,d in oku('SONUC.json').items():
    for n,s in d['ortam'].items():
        satirlar(s)
        for k,v in d['toplam'][n].items():
            assert v==sum(r['gecti' if k=='gecen' else k] for r in s[:6])
        if n!='t170':
            assert d['denetim'][n]['ikiz']==24
            for j in (() if n=='uzay' else ('cift','hasar','dogru')):
                assert d['esli'][n]['alti'][j][0]==d['toplam']['uzay'][j]-d['toplam'][n][j]
    assert d['toplam']['uzay']['gecen']==5
    assert d['toplam']['uzay']==d['toplam']['sabit']
    print(g,'•',d['toplam']['uzay'])
for f in ('EK.json','EK_SON.json'):
    for x in oku(f).values():satirlar(x['ortam'])
assert all(t['kota'] for t in oku('GOZLEM.json').values())
u=oku('uyku/ozet.json')
assert len(u['rows'])==12 and all(r['decisions']==r['identical_decisions'] for r in u['rows'])
assert sum(r['identical_states'] for r in u['rows'])==442368
assert oku('taban/ozet.json')['QHM110']['steps']==491520
j=oku('red/ozet.json')
assert all(j[k] for k in ('net_identical','twin_identical','dedup_identical'))
print('Özetler, iki kilit, ikiz denetimleri ve üç alt çalışma doğrulandı.')


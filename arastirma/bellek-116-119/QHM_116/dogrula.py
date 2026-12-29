"""Kayıt sırasını, yöntem kilidini ve önemli iddiaları kontrol eder."""
from yonet import P,sha,verify,kontrol
import json,csv,sys,datetime
if not __debug__:raise ValueError("Denetimler kapalı")
def load(k):return json.loads((P/k).read_text())
def get(i):return load('sonuclar/%02d.json'%i)
def csvdata():
    rows=[['oturum','grup','kosul','yontem','dunya','hasar','komsu','dokunulmayan','uc','salt','gec','yeni','kayip','genel','yazi','sayisal_degisim']]
    for i in [6,10]:
        for code,g in get(i)['gruplar'].items():
            for cond,r in g.items():
                for m,d in r['olcum'].items():
                    rows.append([i,code,cond,m,r['dunya']]+[d[k] for k in rows[0][5:]])
    return rows
def check():
    kontrol(P/'sonuclar')
    a=load('denetim/TEKRAR.json')
    assert len(a)==10
    verify(P/'sonuclar',a)
    for log in (a,load('sonuclar/ZINCIR.json')):
        for j,r in enumerate(log):
            assert r['baslangic']<=r['bitis'] and (not j or log[j-1]['bitis']<=r['baslangic'])
    assert get(4)['ag_sha256']==get(8)['ag_sha256']
    assert get(4)['agirlik']==get(8)['agirlik']
    for name,m in get(8)['sonuc'].items():
        for d in m.values():
            assert d['eski']==d['saglam']+d['yanlis']==960
            assert d['saglam']==d['bozulan']+d['korunan']==720
            assert d['duzelen']+d['korunan']==d['eski_son']
        if name=='temiz_142':assert m['guncel']==m['ortak']==m['denk']
    for k,r in get(9)['gruplar'].items():
        for tag,p in r['kosul'].items():
            for method,d in p.items():
                assert d['gorev_soru']==30720 and d['denetim_soru']==5760
                assert d['hasar']<=d['sabit_bilinen']<=300 and d['uyum']<=180
                if tag=='ikiz2':assert d['ikiz_erken']==0
    for g in get(7)['gruplar'].values():
        assert g['ortak']['kollar']==g['aldatici']['kollar']
    rows=[]
    for i in (6,10):
        for code,g in get(i)['gruplar'].items():
            for t in ('bagimsiz','ortak'):
                table=g[t];d=table['olcum'];candidate=d['ag']
                assert d['ayni']['yazi']==d['eski']['yazi']==84*table['dunya']
                assert table['esli']['ayni-eski']['hasar'][2]<0 and d['ayni']['uc']>=d['eski']['uc']-5
                assert candidate['hasar']<=5 and candidate['uc']>=90 and candidate['gec']>=95
                assert candidate['yeni']<85 and not candidate['kayip']
                assert not table['karar']['uygulama'] and table['karar']['koruma']
                rows.append(table['karar']['basitten_ustun'])
    assert len(rows)==8 and sum(rows)==2
    assert get(10)['kapasite']['64']['hareket']==0
    assert list(csv.reader((P/'denetim/ANA.csv').open()))==[list(map(str,v)) for v in csvdata()]
    print('Sayım denetimleri tamamlandı. Koruma 8/8, uygulama 0/8.')
if __name__=='__main__':
    for line in (P/'SHA256SUMS').read_text().splitlines():
        value,path=line.split('  ',1)
        assert (P/path).resolve().is_relative_to(P) and sha(P/path)==value,path
    check()

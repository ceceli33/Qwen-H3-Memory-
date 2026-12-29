"""QHM 117 • Zincir, sayım, karar ve karşılaştırma denetimi."""
from yonet import P,sha,verify,kontrol
import json,csv
if not __debug__:raise ValueError('Denetimler açık olmalı')
def load(k):return json.loads((P/k).read_text())
def get(i):return load('sonuclar/%02d.json'%i)
def csvdata():
    rows=[['oturum','grup','kosul','yontem','dunya','eski_adet','yeni_adet','son_adet','eski','hasar','ilk','yeni','son','ortalama','ek','farkli','cozum','soru','tavanda','bayt','sapma','norm']]
    for i in (2,6,10):
        for name,g in get(i)['gruplar'].items():
            for k,d in g.items():
                n=d['dunya']
                for m,a in d['kollar'].items():
                    rows.append([i,name,k,m,n,n*24,n*sum(d['adet']),n*d['adet'][-1]]+[a[q] for q in rows[0][8:]])
    return rows
def check():
    kontrol(P/'sonuclar')
    a=load('denetim/TEKRAR.json')
    assert len(a)==10
    verify(P/'sonuclar',a)
    for log in (a,load('sonuclar/ZINCIR.json')):
        for j,r in enumerate(log):
            assert r['baslangic']<=r['bitis'] and (not j or log[j-1]['bitis']<=r['baslangic'])
    assert get(1)['kayit']==sha(P/'temel/SONUC_116.json')
    assert get(2)['egitim']==get(6)['egitim']==get(10)['egitim']
    assert get(4)['ag_sha256']==get(8)['ag_sha256']
    panels=[d for g in get(6)['gruplar'].values() for d in g.values()]
    assert len(panels)==4
    assert sum(t['ilk116'] for t in panels)==1488
    for t in panels:
        a=t['kollar']['ag']
        assert t['dunya']==48 and t['adet']==[12]*5
        assert not a['hasar'] and a['eski']>=.95*1152
        assert a['son']>=.85*576 and a['yeni']>=.85*2880
        assert a['buyuyen']==[0,0,0,48,48] and a['ortalama']<96
        assert a['ilk']==t['kollar']['sabit']['ilk']==576
        assert all(t['esli']['sabit'][k][1]>0 for k in ['yeni','son'])
        assert t['esli']['es_zaman']['yeni'][1]>0 and t['esli']['basit']['yeni'][2]<0
        assert t['karar']=={'buyume':True,'koruma':True,'ogrenme':True,'secici':False}
    for k,v in {'ag':11456,'sabit':9459,'basit':11520,'tam':11520,'es_zaman':11335}.items():
        assert sum(t['kollar'][k]['yeni'] for t in panels)==v
        assert sum(t['kollar'][k]['eski'] for t in panels)==4600
    for g in get(7)['gruplar'].values():
        d=g['yogun']['kollar'];a=d['ag'];e=d['esit_onem']
        assert a['onemli_hasar']<e['onemli_hasar'] and a['hasar']>e['hasar'] and a['maliyet']>e['maliyet']
        for key in ('sabit','rastgele'):
            assert a['yeni_dogru']>d[key]['yeni_dogru'] and a['maliyet']<=d[key]['maliyet']
        assert a['ek']==d['rastgele']['ek']==d['basit']['ek']
        assert g['durgun']['kollar']['ag']['ek']==0
    for g in get(8)['gruplar'].values():
        for k in ['eski16','eski24']:
            d=g[k];a=d['kollar']
            assert d['yan_rapor_uyumu']==480 and d['yan_dogru']==360
            assert a['esnek']['bozulan']==0<a['korumasiz']['bozulan']
            assert a['esnek']['yeni_once']<a['esnek']['yeni_son']<a['tum_tanik']['yeni_son']
    for g in get(9)['gruplar'].values():
        for cond,row in g['kosul'].items():
            for arm in row['yollar'].values():
                assert arm['kontrol_soru']==720 and arm['eylem_soru']==15360
                assert arm['acilan']<=arm['son_acilan']<=180
                if cond=='ikiz2':assert arm['ikiz_erken']==0
        assert g['kosul']['ikiz2']['yollar']['ag']['ikiz_son']==353
        assert g['kosul']['sahte']['yollar']['ag']['gereksiz']>0
    for g in get(10)['gruplar'].values():
        assert g['degisken']['karar']['ogrenme']
        for k in ('tavan','ortak_hata','ayri_tanik'):assert not g[k]['karar']['ogrenme']
        assert g['durgun']['kollar']['ag']['ek']>0==g['durgun']['kollar']['uyku']['ek']
    assert list(csv.reader((P/'denetim/ANA.csv').open()))==[list(map(str,v)) for v in csvdata()]
    print('Sayımlar doğru. Ana büyüme 4/4, öğrenilmiş seçicinin tüm rakiplere üstünlüğü 0/4.')
if __name__=='__main__':
    for line in (P/'SHA256SUMS').read_text().splitlines():
        value,path=line.split('  ',1)
        assert (P/path).resolve().is_relative_to(P) and sha(P/path)==value,path
    check()

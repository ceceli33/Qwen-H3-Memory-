"""İki otomatik yürütmenin bütünlüğü, modelin yeniden okunması ve sayımlar."""
import csv,json
from yonet import P,sha,verify,kontrol
from kopru import dogrula_ornek
if not __debug__:raise ValueError('Denetimler açık olmalı')
def read(i):return json.loads((P/'sonuclar'/f'{i:02d}.json').read_text())
def csvdata():
    rows=[['oturum','grup','tohum','yontem','eski_n','yeni_n','tasmis_yeni_n','yon_dogru','ret','eski_once','eski','eski_kayip','yeni','atilan_yeni','kalan','ek','buyuyen','uyuyan','degisim','sayisal_geri','bayt','toplam_model','yanlis_es']]
    for i in [4,5]:
        g=read(i)
        for w in g['dunyalar']:
            for m,r in w['kollar'].items():
                rows.append([i,g['grup'],w['tohum'],m,108,135,9,w['yon'],w['ret']]+[r.get(k,'') for k in rows[0][9:]])
    return rows
def check():
    kontrol(P/'sonuclar')
    log=json.loads((P/'denetim/TEKRAR.json').read_text())
    assert len(log)==10
    verify(P/'sonuclar',log)
    for z in [log,json.loads((P/'sonuclar/ZINCIR.json').read_text())]:
        for i,m in enumerate(z):assert m['bitis']>=m['baslangic'] and (not i or m['baslangic']>=z[i-1]['bitis'])
    assert dogrula_ornek(P/'sonuclar/ornek')==read(3)['ornek']==read(10)['ornek']
    assert read(3)['tum_sha']==read(10)['tum_sha']
    assert read(10)['model_halka_bayt']==11855 and read(10)['bozuk_ret']==7759
    seen=set()
    for i in [4,5]:
        q=read(i);z=q['ozet'];k=z['kollar']
        for w in q['dunyalar']:
            assert w['tohum'] not in seen and not w['ret']
            seen.add(w['tohum'])
            assert w['bayt']==4096 and w['yon']==243
            r=w['kollar'];a=r['birlesik']
            assert a['eski']==a['eski_once']==108 and not a['eski_kayip']
            assert a['ek']==r['denk_basit']['ek']==r['denk_rastgele']['ek']
            assert a['toplam_model']==7534+5*a['ek'] and a['toplam_model']==772+a['bayt']
        for m,d in k.items():
            for key,value in d.items():assert sum(w['kollar'][m][key] for w in q['dunyalar'])==value
        assert k['birlesik']['atilan_yeni']>=.85*216 and k['birlesik']['yeni']>=.85*3240
        for m in ['denk_basit','denk_rastgele','sabit']:assert q['fark'][m][1]>0
        assert q['fark']['uyarlanir'][1]==0 and not q['karar']['basit_kural']
    def total(m,k):return sum(read(i)['ozet']['kollar'][m][k] for i in [4,5])
    assert total('birlesik','atilan_yeni')==431 and total('birlesik','eski')==5184
    assert total('birlesik','ek')==2582 and total('uyarlanir','ek')==3422
    for m,n in [('birlesik',6467),('sabit',3608),('tam',6466),('uyarlanir',6466),('ag',4830),('denk_rastgele',5361),('denk_basit',6316)]:
        assert total(m,'yeni')==n
    for tag in 'AB':
        for d in read(6)['gruplar'][tag].values():assert not d['ret'] and d['yon']==1944
        v=read(7)['gruplar'][tag]
        assert v['ret']==0 and v['tam']['ic']==1006
        for m in ['gorsel','ses']:
            a=v[m+'_kesin']
            assert not a['dis_tamamlama'] and a['ic_dogru_ozet']==a['ic_tamamlama']==1008
        w=read(8)['gruplar'][tag]
        assert w['bozulma']['tek_bit_ret']==w['bozulma']['kesik_ret']==4096
        for m in ['gorsel_ses','ses_gorsel']:
            assert w[m]['ikiz']['ret']==27 and w[m]['kaymis_es']['yanlis']==126 and w[m]['temiz']['dogru']==126
        j=read(9)['gruplar'][tag]
        assert all(not a['ret'] for a in j.values())
        assert j['durgun']['kollar']['birlesik']['ek']==0 and j['sahte']['kollar']['birlesik']['eski_kayip']==0
        assert all(j[a]['kollar']['birlesik']['yeni']<j[b]['kollar']['birlesik']['yeni'] for a,b in [('kopya','esit'),('esit','ayri')])
    assert list(csv.reader((P/'denetim/ANA.csv').open()))==[list(map(str,row)) for row in csvdata()]
    print('10 oturum, 48 ana dünya, 480 yöntem kaydı ve iki örnek dosyası doğrulandı.')
if __name__=='__main__':
    for line in (P/'SHA256SUMS').read_text().splitlines():
        value,name=line.split('  ',1)
        assert (P/name).resolve().is_relative_to(P) and sha(P/name)==value,name
    check()

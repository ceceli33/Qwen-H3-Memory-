"""Ek başvuru. Kayıtlı sonuçların denetimi ve sonradan sorulan kaynak ayrışması sorusu."""
import json
from aktar import P, STAGES, PLAN, digest, veri, view, read, dump, spec, np


def incele(k):
    data=view(veri(k))
    # Sadece geçmişteki görünür karşılıkları say. Deney sonucu ve ortam adı burada girdi değildir.
    first=data['ilk']
    extra=data['ek']
    route=data['yol']
    log={}
    for t in (32,40,48):
        valid=(first!=0)&(extra!=0)&(data['varis']<=10*t)
        active=[]; tested=[]
        for r in range(3):
            route_mask=valid&(route==r)
            def grouped(mask):
                return mask.reshape(64,24,8,10).sum((0,3))
            active.append(grouped(route_mask&(first!=extra))>0)
            tested.append(grouped(route_mask)>0)
        n=np.stack(active).sum(0)
        alln=np.stack(tested).sum(0)
        log[str(t)]={name:dict(tam=int((n[:,j]==3).sum()),
                        ayri=int(n[:,j].sum()),cevapli=int(alln[:,j].sum()))
                    for j,name in enumerate(STAGES[:5])}
    return log


def denetle():
    kilit=read(P/'AYAR.json')
    assert all(kilit[k]==json.loads(json.dumps(v)) for k,v in spec().items())
    ad=max(('kaynak','birlesik','ters'),key=lambda n:kilit['gelistirme'][n]['sira'])
    son=read(P/'SONUC.json')
    assert ad==son['aday']==kilit['secim']
    assert son['kilit']==digest(P/'AYAR.json')
    panel={}
    for k in ('A','B'):
        z=son['grup'][k]
        assert set(z)==set(PLAN)
        tablo={}
        for n,v in z.items():
            rows=v['ortam']
            assert [x['ortam'] for x in rows]==list(STAGES)
            for row in rows:
                assert row['gecti']==(row['hasar']<=6 and row['cift']>=84)
                assert 0<=row['son_hasar']<=row['hasar']<=120
                assert 0<=row['cift']<=min(row['degisim'],row['donus'])<=120
            assert v['gecis']==sum(x['gecti'] for x in rows[:5])
            tablo[n]=dict(gecis=v['gecis'],**{m:sum(x[m] for x in rows[:5]) for m in ('hasar','cift','dogru')})
        panel[k]=dict(toplam=tablo,ayrisma=incele(k))
    return panel


if __name__=='__main__':
    out=denetle()
    if (P/'TANI.json').exists():
        assert read(P/'TANI.json')==out
    else:dump(P/'TANI.json',out)
    print('Altı kol ve iki grupta sonuç denetimi geçti.')

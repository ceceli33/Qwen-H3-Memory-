"""Deney klasörüne yazmadan sonuçları ve 240 adımı denetler. --tablo YENI ilave CSV oluşturur."""
from pathlib import Path
import sys,csv,json,hashlib
from collections import Counter
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P))
from ag import Ag
from yonet import kontrol,oku,sha
from tur import sonuc
Z=P/'sonuclar'
D=P/'denetim'
def f(i):return oku(Z/f'{i:02}.json')
def write(out,file,rows):
    if not out:return
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with (out/file).open('x',encoding='utf-8-sig',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=fields)
        w.writeheader();w.writerows(rows)

def run(out=None):
    if not __debug__:raise SystemExit("Python -O kullanmayın.")
    if out:out.mkdir()
    kontrol(Z)
    if (P/'SHA256SUMS').is_file():
        for line in (P/'SHA256SUMS').read_text().splitlines():
            s,p=line.split('  ',1);path=(P/p).resolve()
            assert path.is_relative_to(P) and sha(path)==s,p
    if (D/'TEKRAR.json').exists():
        p=oku(D/'TEKRAR.json')
        q=oku(Z/'zincir.json')
        assert len(p)==len(q)==20 and all((a['ag'],a['sha'])==(b['ag'],b['sha']) for a,b in zip(p,q))
    days=[];steps=[];controls=[];pairs=[];drop=[]
    current=0
    for i in range(1,21):
        a=f(i);h=a['hat']
        net=Ag.ac((Z/f'{i:02}.q120').read_bytes())
        assert net.t==i*12
        for s in h['adim']:
            r=s['sayim']
            current+=r['ac']-r['kapat']
            assert current==r['ek']
            steps.append(dict(oturum=i,t=s['t'],**r,sha=s['sha']))
        days.append(dict(oturum=i,son_ek=current,**h['toplam']))
        c=a['kontrol']
        if i in range(3,15) or i==16:
            for name,z in c['toplam'].items():
                pairs.append(dict(oturum=i,kosul=c['akim'],yontem=name,**z,alt=c['fark'][name][1],ust=c['fark'][name][2]))
            for row in c['dunyalar']:
                for name,g in row['kollar'].items():
                    controls.append(dict(oturum=i,kosul=c['akim'],tohum=row['tohum'],yontem=name,**g,ham_oy=row['oy'],oy_fark=row['oy_fark']))
        if i==15:
            for row in c:
                for k,g in row['kollar'].items():
                    for j in ['8','24','40']:
                        for mod,values in g[j].items():
                            for t,r in values.items():
                                drop.append(dict(tohum=row['tohum'],kip=k,kesinti=j,akim=mod,okuma=t,**r))
    assert len(steps)==240 and sonuc(Z,f(20)['hat'])==f(20)['kontrol']
    assert all(f(i)['kontrol']['oy_fark']==0 for i in (9,10,16))
    assert sum(f(i)['kontrol']['toplam']['tam']['dogru'] for i in (9,10))==151163
    write(out,'ADIM.csv',steps);write(out,'OTURUM.csv',days)
    write(out,'DUNYA.csv',controls);write(out,'YONTEM.csv',pairs);write(out,'KESINTI.csv',drop)
    print('20 oturum, 240 adım ve tüm ağ kayıtları doğrulandı.')
    print('32 dünyada 151.163 / 165.888. Hazır adresli oydan farklı tahmin sayısı sıfır.')

if __name__=='__main__':
    if len(sys.argv)==1:run()
    elif len(sys.argv)==3 and sys.argv[1]=='--tablo':run(Path(sys.argv[2]))
    else:raise SystemExit('incele.py [--tablo YENI]')

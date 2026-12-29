"""Ana sınamanın dışında, ek yanlışlama. Eğitim ve ayar değişmez."""
from pathlib import Path
import sys
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE/'deney'))
import akis111 as aa
from son111 import *
def boz(n,ad):
    gt=aa.taban(n)[0]
    g=aa.dunya(n,ad,gt)
    norm=aa.dunya(n,'olagan',gt)
    out=[]
    for row,old in zip(g,norm):
        t,k,c,m,y,ids,od,yol=row
        assert row[:5]==old[:5]
        if not m and 33<=t<=48:
            assert len(set(ids))==1
            # Hatalı adayın etrafına, aynı kaynağın doğal gürültüsünü kaydır.
            ids=[(i-k+ids[0])%10 for i in old[5]]
        out.append((t,k,c,m,y,ids,od,yol))
    return out
def yeni(n,ad):
    if ad=='olagan':return aa.dunya(n,'bir_kopya',aa.taban(n)[0])
    if ad=='sekiz':return aa.dunya(n,'seyrek',aa.taban(n)[0])
    if ad in ('onalti','bir_kopya','seyrek'):return boz(n,ad)
    if ad=='tek_acik':
        return [(*row, [(*p[:3],False) for p in yollar]) for *row,yollar in aa.dunya(n,'tam',aa.taban(n)[0])]
    return aa.dunya(n,ad,aa.taban(n)[0])
if __name__=='__main__':
    ay=yontemler()
    aa.ortam=yeni
    aa.uret(range(111400,111424),'ek')
    d=oku('ek')
    adlar=['bir_kopya_normal','seyrek_normal','gurultulu_uc_bagimsiz','gurultulu_bir_kopya','gurultulu_seyrek','tam','ikiz','tum_yollar_acik']
    o={}
    for ad in ('t170','uzay','duzlem','karisik','net_sayi'):
        if ad=='t170':an=d['temel']
        else:
            ag=Sinir(*KOLLAR[ad]);ag.egit(oku('egitim'))
            w=gor(d)
            an=hatirla(w,ag.oku(w),ay[ad])
        ikiz(an)
        m=puan(d,an)
        rows=tablo(m)
        for x,y in zip(rows,adlar):x['ortam']=y
        rng=np.random.default_rng(111411)
        ids=rng.integers(0,24,(10000,24))
        fark={}
        for i,j in ((3,0),(4,1),(7,5)):
            fark[adlar[i]]={}
            for k in ('hasar','cift'):
                v=m[k][:,i]-m[k][:,j]
                ar=np.quantile(v[ids].sum(1),[.025,.975],method='nearest')
                fark[adlar[i]][k]=[int(v.sum()),*map(int,ar)]
        o[ad]=dict(ortam=rows,fark=fark)
        print(ad,[(r['hasar'],r['cift']) for r in rows])
    save(BASE/'EK.json',o)


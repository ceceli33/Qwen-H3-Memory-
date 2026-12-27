"""TEST015 REV1. Toplu köken farklarından on üç kararı çevrimdışı hesaplar."""
import json
from pathlib import Path
from statistics import mean,median
from math import isclose

def kontrol(ok,ad):
    if not ok:
        raise ValueError("Denetim başarısız • "+ad)

def hesap(d):
    kontrol([d[t] for t in ('asama','koken','eslesme','ogrenci','cift','kesinti','devam_tur')]==[85,3,12,6,2880,24,256],'kapsam')
    puan=d['kararlar']
    sonuc={}
    def deger(k,yol):
        if k.startswith('C_'):
            m,a,t=yol.split('/')
            return d['C'][m][a][t]
        a,t=yol.split('/',1)
        return d[k.split('_')[0]][a][t]
    def karar(k,ana,koruma,olay=True):
        kosullar=puan[k]['kosullar']
        kontrol(len(kosullar)==len(ana)+len(koruma),k)
        uygun=olay
        olumsuz=False
        for i,(g,limit) in enumerate(zip(kosullar,ana+koruma)):
            temel=i<len(ana)
            kontrol(g['ana']==temel and g['sinir']==limit,k+' eşikler')
            x=g['farklar']
            kontrol(len(x)==3 and 0<=g['ustun']<=12,k+' kökenler')
            ort=mean(x)
            kontrol(isclose(ort,g['ortalama'],abs_tol=1e-8),k+' ortalama')
            yon=-1 if g['aday'].endswith('/deaths') else 1
            kontrol(yon==g['yon'],k+' yön')
            if not any(g['aday'].endswith('/'+a) for a in ('ilk_dogru','ikinci_dogru','cue0/ortak')):
                fark=yon*(deger(k,g['aday'])-deger(k,g['rakip']))
                kontrol(isclose(ort,fark,abs_tol=1e-8),k+' tablo farkı')
            uygun=uygun and ort>=limit-1e-8
            if temel:
                uygun=uygun and sum(v>0 for v in x)>=2
                ikili=[mean(x[:j]+x[j+1:]) for j in range(3)]
                olumsuz=olumsuz or max([ort]+ikili)<limit-1e-8
        sonuc[k]='desteklendi' if uygun else 'olumsuz' if olumsuz else 'belirsiz'
    for m in ('NU','GH','JK'):
        kontrol(all(t['hidden0/J']==0 for t in d[m].values()),m+' erken seçim')
        for t in ('cue0','hidden64'):
            karar(m+'_'+t,[5]*3,[-2]*6)
    karar('B',[5,5],[-2,-2])
    for m in ('T','J'):
        alarm=lambda a:d['C'][a]['full']['alarm']
        karar('C_'+m,[2,2],[],alarm(m)>=9 and alarm('N')<=2 and alarm('cue_only')<=2)
    for t in ('rare','novel'):
        karar('Y_'+t,[2,2],[-2,-.02,-.5]*2)
    karar('F',[5,5],[-2])
    for a,y in d['Y'].items():
        kontrol(abs(y['old']-y['beforeO']+y['lost']-y['gained'])<1e-7,'eski görev '+a)
    sure=puan['D']['saniye']
    kontrol(all(len(a)==3 and min(a)>0 for a in sure.values()),'D süre')
    uygun=True
    olumsuz=False
    for a,t in [('T14',1),('YALIN',4)]:
        r=[x/y for x,y in zip(sure['full'],sure[a])]
        uygun=uygun and max(r+[median(sure['full'])/median(sure[a])])<=t
        olumsuz=olumsuz or min(r)>t
    sonuc['D']='desteklendi' if uygun else 'olumsuz' if olumsuz else 'belirsiz'
    kontrol(len(sonuc)==13 and sonuc=={k:v['karar'] for k,v in puan.items()},'kararlar')
    return sonuc

if __name__=='__main__':
    d=json.loads(Path(__file__).with_name('sonuc.json').read_text(encoding='utf-8'))
    for k,v in hesap(d).items():
        print(k.ljust(15),v)
    print('13/13 karar eşleşti.')

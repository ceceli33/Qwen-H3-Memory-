"""Ana çalışmadan sonra, eşit sayıda kapama altında yarar izini sına.

İşaret değişiminden hemen önceki son gözlem eğitim için alınmadan, en az iki
ek bağı bulunan her bölgede tam birini geçici sustur. Kalan katsayıları
yeniden öğrenme. Yön özetiyle yalnız ilk beş katsayıyı telafi et.
Yarar ve mutlak ağırlıkta eşitlikleri aynı rastgele sırayla çöz.
"""
import sys,json
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ag import Ag,n,y,np
from ortam import akis,hazirla

def dene(seed):
    args=hazirla(seed)
    ag=Ag(*args[:5])
    h0,old,Y=args[5:]
    truth,fb=akis(seed,Y,'ana')
    rng=np.random.default_rng([seed,358])
    count=Counter()
    for j,f in enumerate(fb):
        if j%12==11:
            ms=ag.m[:,5:]
            can=ms.sum(1)>=2
            pred=ag.tahmin()
            count['ilave_bag']+=n(can)
            count['farkli_puan']+=n(can&(np.max(np.where(ms,ag.puan,-8),1)!=np.min(np.where(ms,ag.puan,8),1)))
            order=rng.random(ms.shape)
            kollar={'puan':ag.puan+order*.25,'rastgele':order,'kucuk':abs(ag.w[:,5:]).astype(float)+1e-15*order}
            count['ana']+=n(pred==truth[j]);count['soru']+=108
            for name,score in kollar.items():
                k=np.argmin(np.where(ms,score,np.inf),1)
                z=ag.w[:,5:].astype(float).copy()
                z[can,k[can]]=0
                w=ag.w.copy()
                w[can,5:]=z[can]
                w[can,:5]=(ag.b+(ag.D@z[:,:,None])[...,0])[can]
                pr=y.sign((ag.h@w[:,:,None])[...,0])
                assert n(y.sign((h0@w[...,None])[...,0])!=old)==0
                count[name]+=n(pr==truth[j])
        ag.adim(f)
    return dict(tohum=seed,**count)

if __name__=='__main__':
    rows=[dene(i) for i in range(127200,127216)]
    total={k:sum(r[k] for r in rows) for k in rows[0] if k!='tohum'}
    dd=np.random.default_rng(127200).integers(16,size=(5000,16))
    ci={}
    for k in ['rastgele','kucuk']:
        diff=np.array([r['puan']-r[k] for r in rows])*100/432
        ci[k]=[float(diff.mean()),*np.quantile(diff[dd].mean(1),[.025,.975]).tolist()]
    print(json.dumps(dict(dunyalar=rows,toplam=total,fark=ci),sort_keys=True,indent=1))

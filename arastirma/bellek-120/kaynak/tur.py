from olcum import *
import kesinti,maliyet,json,sys
from pathlib import Path
from yerel import sor,bellek
SEED=120240
def oku(d,i):return json.loads((d/f'{i:02}.json').read_bytes())
def hat(d,i):
    x=hazirla(SEED)
    label,signals=karma(SEED,x[-1])
    ag=Ag(*x[:5]) if i==1 else Ag.ac((d/f'{i-1:02}.q120').read_bytes())
    assert ag.t==12*(i-1)
    bas=sha(ag.kaydet())
    rows=[]
    for j in range(12):
        t=ag.t
        r=adim(ag,*x[5:7],label[t],signals[t])
        rows.append(dict(sayim=r,t=ag.t,sha=sha(ag.kaydet())))
    buf=ag.kaydet()
    assert buf==Ag.ac(buf).kaydet()
    (d/f'{i:02}.q120').write_bytes(buf)
    return dict(bas=bas,son=sha(buf),bayt=len(buf),adim=rows,toplam=ozet([r['sayim'] for r in rows]))

def bicim(seed):
    a=hazirla(seed)
    net=Ag(*a[:5]);truth,f=akis(seed,a[-1],'ana')
    for r in f:net.adim(r)
    raw=net.ag_bayt()
    decoded=bellek.decode(net.code.tobytes(),4).reshape(-1,56)
    assert np.array_equal(sor(raw,decoded).reshape(27,4),net.tahmin())
    assert bellek.encode(decoded.ravel(),4)==net.code.tobytes()
    return dict(tohum=seed,olay=28,es=108,ag_bayt=len(raw),kayit=len(net.kaydet()),eski_n=135)
def sonuc(d,h):
    a=hazirla(SEED); net=Ag(*a[:5]);Y,F=karma(SEED,a[-1])
    logs=[oku(d,i)['hat'] for i in range(1,20)]+[h]
    for k in logs:
        assert sha(net.kaydet())==k['bas']
        for line in k['adim']:
            t=net.t;r=adim(net,*a[5:7],Y[t],F[t])
            assert line['sha']==sha(net.kaydet()) and line['sayim']==r
        assert sha(net.kaydet())==k['son']
    assert net.t==240 and net.kaydet()==(d/'20.q120').read_bytes()
    z=ozet([item['toplam'] for item in logs])
    t=[oku(d,i)['kontrol'] for i in (9,10)]
    grup=[karar(u) for u in t]
    yes=all(z[x]>0 for x in ('puan','ac','kapat','son','pekis')) and z['cozum']<240*432 and not z['eski_kayip']
    return dict(adim=net.t,teknik=yes,kesintisiz=True,iz=z,grup=grup,islev=all(all(g.values()) for g in grup),
       ustun=all(u['fark']['basit'][1]>0 for u in t),enerji=None,ag=len(net.ag_bayt()),son_ek=n(net.m[:,5:]))
def tur(d,i,h):
    if i in (1,19):return dict(kod=bicim(120300+i),bozuk=maliyet.boz(120400+i))
    if i==2:return maliyet.boz(120302)
    if 3<=i<=8:
        k={3:('tam','sabit'),4:('tam','son','basit'),5:('tam','tara'),
           6:('tam','basit','sonumsuz'),7:('tam','uykusuz','son'),8:('tam','uykusuz','aninda')}
        return seri(120500+i*10,2,{6:'durgun',7:'kopya',8:'seyrek'}.get(i,'ana'),modes=k[i])
    if i in (9,10):return seri(121000+1000*(i-9),16)
    if 11<=i<=14:return seri(123000,12,['durgun','kopya','seyrek','hizli'][i-11])
    if i==15:return [kesinti.incele(124000+s) for s in range(8)]
    if i==16:return seri(125000,4,T=960,modes=('tam','basit','tara','son'))
    if i in (17,18):
        tm=maliyet.olc(126000+i-17)
        (d/f'sure{i}.json').write_text(json.dumps(tm,indent=1,sort_keys=True))
        return dict(tohum=tm['tohum'],adim=tm['adim'],esit=all(z['esit'] for z in tm['kosullar'].values()))
    if i==20:return sonuc(d,h)
    raise ValueError(i)
if __name__=='__main__':
    i=int(sys.argv[1]);d=Path(sys.argv[2]);h=hat(d,i)
    r=dict(oturum=i,hat=h,kontrol=tur(d,i,h))
    print(json.dumps(r,ensure_ascii=False,sort_keys=True,indent=1,allow_nan=False))

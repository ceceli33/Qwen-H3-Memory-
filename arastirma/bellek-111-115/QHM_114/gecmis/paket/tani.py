"""Ana sınama sonrası tanı. Kaynak rolleri yalnız etkinlikleri gruplayan gözlemcide."""
import json, runpy
from pathlib import Path
from kaynak import *
from devre import gozlem,BOY
# AVUL eski bağımlılıkları içinde deney.py adını kullanıyor.
code=runpy.run_path(str(BASE/'deney.py'),run_name='aktarim')
fit,hazirla,meta,write=(code[k] for k in ('fit','hazirla','meta','write'))
def kimlik(X,P,res):
    # Yalnız gözlemlerden, sayısal hesapla aynı teslim sırasını kur.
    events=[]
    for i in range(640):
        for j in range(max(0,i-6),i):
            use=np.flatnonzero((X[:,j,4]==i+1)&(res[:,j]!=0))
            k,v,q,l=X[use,j,:4].T
            if not len(k):continue
            valid=(P[use,k,q]!=P[use,v,q])
            for b,r in zip(use[valid],l[valid]):
                events.append((b,j//10+1,r))
    return events
def tanim(name,w):
    (X,P,R),_=lot(name)
    events=kimlik(X,P,R['sahte'])
    for ad in ('devir','sahte'):
        assert events==kimlik(X,P,R[ad])
    # Öğrenme bitti. Özgün güven çıkışını sabit katsayılarla hesapla.
    track={}
    for ad in ('devir','sahte'):
        v=gozlem(X,P,R[ad])
        a=np.cumsum(BOY)
        z=v.x[:,a[1]:a[2]]@w[a[1]:a[2]]
        track[ad]=1./(1.+np.exp(-z))
        assert len(z)==len(events)
    # Gizli rol bilgisi burada ilk kez, yalnız tamamlanmış çıkışların sınıflamasında kullanılır.
    roles=[]
    for n in range(*GRUP[name]):
        rng=random.Random(n*6031+23)
        old,new=rng.sample(range(3),2)
        roles.append((old,new,rng.randrange(28,45)))
    rows={}
    for i,(b,t,r) in enumerate(events):
        old,new,turn=roles[b//2]
        if t<turn:continue
        k='eski' if r==old else ('yeni' if r==new else 'kopya')
        rows.setdefault(k,[]).append(i)
    return {k:dict(sayi=len(v),**{a:float(u[v].mean()) for a,u in track.items()}) for k,v in rows.items()}
if __name__=='__main__':
    h=json.loads((BASE/'KILIT.json').read_text())
    assert h['meta']==json.loads(json.dumps(meta()))
    assert json.loads((BASE/'SONUC.json').read_text())['kilit']==sha(BASE/'KILIT.json')
    r=h['aday'][h['sec']]
    w,d=fit(hazirla('ogren'),r['olcek'],r['l2'])
    assert all(d[k]==r[k] for k in d)
    out={k:tanim(k,w) for k in ('A','B')}
    print(out)
    write('TANI.json',out)

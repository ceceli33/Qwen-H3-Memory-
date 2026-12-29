"""Toplu denetim. --akis ile tek tek gelen kayıtları da ayrıca karşılaştırır."""
import sys, hashlib, json
from pathlib import Path
if not __debug__:raise RuntimeError('Python -O kullanmayın')
root=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
lock=json.loads((root/'KILIT.json').read_bytes())
for n,h in lock['meta']['kod'].items():
    assert sha(root/n)==h
assert lock['sec']==min(range(4),key=lambda i:lock['aday'][i]['ayar_kaybi'])
assert lock['turev']['en_buyuk_fark']<1e-5 and min(lock['turev']['ilk_turev_norm'])>0
s=json.loads((root/'SONUC.json').read_text())
assert s['kilit']==sha(root/'KILIT.json')
ok=True
for key in ('A','B'):
    g=s[key]
    assert set(g)=={'acik','tek','devir','sahte','tam','seyrek'}
    assert len({v['gelen'] for a,v in g.items() if a!='seyrek'})==1
    assert g['seyrek']['gelen']<g['acik']['gelen']
    for ad,u in g.items():
        assert len(u['kollar'])==8 and len(u['gorunen_kayip'])==5
        assert 0<u['ayiran']<=u['gelen']
        assert all(0<z<10 for z in u['gorunen_kayip'].values())
        def net(v):return v['cift']-v['hasar']
        for r in u['kollar'].values():
            assert 0<=r['cift']<=r['donus']<=240
            assert 0<=r['hasar']<=240 and 0<=r['tur48']<=480
            if ad=='tam':assert r['cift']<=r['hasar'] and r['tur48']<=240
            assert r['ag_eksi_kol'][0]==net(u['kollar']['ag'])-net(r)
        if ad in ('devir','sahte'):ok &= u['kollar']['son_itiraz']['ag_eksi_kol'][1]>0
assert ok==s['ustun']
diag=json.loads((root/'TANI.json').read_bytes())
for group in ('A','B'):
    assert set(diag[group])=={'kopya','eski','yeni'}
    assert all(0<=r['devir']<=1 and 0<=r['sahte']<=1 and r['sayi']>0 for r in diag[group].values())
print('Kaynaklar, seçim, türev, 96 kol-koşul ölçümü, ikiz sınırı ve karar doğrulandı.')
if '--akis' in sys.argv:
    import numpy as np
    from kaynak import gelir
    from devre import gozlem,temel
    # Geri bildirimi, varış anında seri olarak uygulayan tek dünya kontrolü.
    def seri(x,p,r):
        last=-1
        hit=np.zeros(3);n=np.zeros(3)
        vals=np.zeros((10,10,3));state=np.zeros((10,10));out=np.zeros((64,10,3),int)
        waiting={}
        for i,(k,v,j,l,deadline,primary) in enumerate(x,1):
            for h,c,d,m,a,b,w in waiting.pop(i,[]):
                n[m]+=1
                if a!=b:last=m;hit[m]+=1
                if p[h,d]!=p[c,d]:vals[h,c]+=w*p[c,d]*b
            state[k]*=.74;state[k,v]+=1;vals[k]*=.93
            guess=state[k].argmax()
            out[(i-1)//10,k]=np.where(vals[k,guess]>=[.25,1.,2.],guess,k)
            if r[i-1]:
                z=(hit+.5)/(n+2)
                w=np.array([1 if last<0 else 3*int(last==l),3*z[l]/z.sum(),1])
                waiting.setdefault(deadline,[]).append((k,v,j,l,primary,r[i-1],w))
        return out
    X,P,R,*_=gelir(114980)
    for ad,labels in R.items():
        for row in labels:
            batch=gozlem(X[None],P[None],row[None])
            assert np.array_equal(temel(batch)[0],seri(X,P,row))
    print('Ayrı başlangıçta 23.040 seri ve toplu kontrol kararı aynı.')

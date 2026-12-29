"""Görünür duyusal oybirliği, zaman ve bağımsız gecikme sayımı."""
from pathlib import Path
import sys
import numpy as np
import json
K=Path(__file__).resolve().parent
sys.path.insert(0,str(K/'deney'))
from ag111 import izle, oku, gor
def kontrol(d,tag):
    n=d['no']
    def blok(x): return x.T.reshape(24,8,10,64)
    istek=blok(d['yol']>=0)
    camera=blok(d['kanal']==4)
    o=np.argsort(blok(n).reshape(24,8,-1),axis=2)
    kapsam=0
    for col in [istek,camera]:
        seq=np.take_along_axis(col.reshape(24,8,-1),o,axis=2)
        assert np.all(seq.cumsum(2)<=np.arange(1,641)[None,None,:]//4)
    for j in range(n.shape[1]):
        for t in np.nonzero(d['ek'][:,j])[0]:
            when=int(d['varis'][t,j]);dt=when-n[t,j]
            assert 1<=dt<=6
            i=np.searchsorted(n[:,j],when)
            if i<64:
                assert 1<=i-t<=2
                kapsam+=1
    assert izle(gor(d))[2]==kapsam
    deg=blok(d['deg'])[:,:,:,32:48].astype(bool)
    uz=blok(d['uz'])[:,:,:,32:48]==1
    k={}
    for a,b in ([(3,4)] if tag in ('A','B') else [(0,1),(3,4)]):
        z=uz[:,[a,b]];g=deg[:,[a,b]]
        k[str([a,b])]=dict(her_grup=int(g.sum()),sabit=int(z[~g].sum()),degisen=int(z[g].sum()))
    return dict(gecikmis=kapsam,oybirligi=k,kota=True)
if __name__=='__main__':
    o={g:kontrol(oku(g),g) for g in ('A','B','ek','yson')}
    (K/'GOZLEM.json').write_text(json.dumps(o,indent=1)+'\n')
    print(o)


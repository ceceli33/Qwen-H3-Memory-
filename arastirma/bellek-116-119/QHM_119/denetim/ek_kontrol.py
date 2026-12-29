"""Ana sonuçlardan sonra eklenen sayım. Yalnız raporların işareti, ağ doğruluğu değil."""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P))
from yerel import np,ask
def run():
    total={}
    for i in (6,7):
        z=json.loads((P/f'sonuclar/{i:02}.json').read_text())['sonuc']
        t={}
        for row in z['dunyalar']:
            seed=row['tohum']
            y=np.random.default_rng([seed,90]).choice([-1,1],243)[135:].reshape(4,27).T
            rng=np.random.default_rng([seed,1234])
            a,b,c=[y*np.where(rng.random((27,5))[:,1:]<p,-1,1) for p in (.25,.1,.1)]
            s,k=ask(a,b,c,'sec',seed)
            r,_=ask(a,b,c,'rastgele',seed)
            assert k==row['ucuncu'] and int((s==y).sum())==row['sec_oy'] and int((r==y).sum())==row['rastgele_oy']
            use=np.random.default_rng([seed,134]).permutation((a!=b).ravel()).reshape(a.shape)
            for name,pred in [('ilk',a),('ikinci',b),('rastgele_ilk',r),('rastgele_ikinci',np.where(use,s,b)),('secici',s)]:
                t[name]=t.get(name,0)+int((pred==y).sum())
        total[i]=t
    return total
if __name__=='__main__':print(json.dumps(run(),sort_keys=True,indent=1))

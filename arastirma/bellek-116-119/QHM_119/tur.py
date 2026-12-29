from pathlib import Path
import sys, json, hashlib
import akis as a
from yerel import np, open_net, sor, oku_dka, bellek, apply_local
import uyku,zayiflama,maliyet
P=Path(__file__).resolve().parent
def digest(b):return hashlib.sha256(b).hexdigest()
def get(d,i):return json.loads((d/f'{i:02}.json').read_text())['sonuc']
def check118():
    p=P/'ornek118';model=(p/'gece.b3d').read_bytes();raw=(p/'olay.avb').read_bytes()
    r=oku_dka(model,raw)
    assert digest(r.astype('i1').tobytes())==get(p,10)['karar']
    z=bellek.RelativeRing.load(raw)
    assert z.cap==126 and z.step==32 and z.dump()==raw
    for row in z.rows()[2]:
        v=bellek.encode(row,4)
        assert len(v)==28 and np.array_equal(bellek.decode(v,4),row)
    return dict(kayit=len(r),icerik=28,olay=z.step,halka=len(raw),model=len(model),cevap=digest(r.astype('i1').tobytes()))
def reopen(folder):
    p=folder/'ornek'
    blob=(p/'ilk.b3d').read_bytes()
    G,code,target=[np.load(p/(k+'.npy'),allow_pickle=False) for k in ('yon','kod','hedef')]
    net,info=apply_local(blob,G,code,target)
    assert net==(p/'yerel.b3d').read_bytes()
    raw=(p/'olay.avb').read_bytes();r=oku_dka(net,raw)
    assert len(r)==126
    x=bellek.decode(code.tobytes(),4).reshape(-1,56)
    assert np.array_equal(sor(net,x).reshape(27,4).T.ravel(),r[-108:])
    reject=0
    for b,fn in [(net,open_net),(raw,bellek.RelativeRing.load)]:
        for ix in [0,len(b)//2,len(b)-1]:
            data=bytearray(b);data[ix]^=1
            try:fn(bytes(data))
            except ValueError:reject+=1
    assert reject==6
    return dict(ag_bayt=len(net),ornek_sha=digest(net),es_yanit=len(r),son_kod=108,tekrar=True,
                ret=reject,yon_bayt=G.nbytes,kod_bayt=code.nbytes,duzeltme=info)
def run(i,d):
    if i==1:return check118()
    if i==2:return a.series(729001,1,save=d/'ornek')
    if i==3:return zayiflama.clock(729000,96)
    if i==4:return zayiflama.evaluate(729100,32)
    if i==5:return uyku.evaluate(729200,32)
    if i in (6,7):return a.series(729300+(i-6)*100,20)
    if i==8:
        cases={s:a.series(729500+j*20,8,s) for j,s in enumerate(['sahte','kopya','durgun','temiz'])}
        return dict(kosullar=cases,fayda=a.retention(729580,8))
    if i==9:
        z,tm=maliyet.evaluate(d/'ornek')
        (d/'zaman.json').write_text(json.dumps(tm,ensure_ascii=False,indent=1,sort_keys=True))
        return z
    if i==10:
        out=reopen(d);x=[get(d,k) for k in [6,7]]
        z=[r['toplam']['yerel'] for r in x]
        out['kararlar']=dict(koruma=all(not a['eski_kayip'] and not a['gec_kayip'] for a in z),
            kazanc=all(r['aralik']['ilk'][1]>0 for r in x),yakin=all(r['aralik']['tam'][1]>-2 for r in x),
            secici=all(r['aralik']['rastgele'][1]>0 for r in x),enerji=None)
        return out
    raise ValueError(i)
if __name__=='__main__':
    i=int(sys.argv[1])
    print(json.dumps(dict(tur=i,sonuc=run(i,Path(sys.argv[2]))),sort_keys=True,indent=1,allow_nan=False,ensure_ascii=False))

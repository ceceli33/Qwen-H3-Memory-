"""Ana koda dokunmadan aynı girdilerle ihtiyatlı sabit kuralı sına."""
from pathlib import Path
import argparse,json
import red115 as base

def compare():
    original=json.loads(base.PLAN.read_text(encoding='utf8'))
    w,_=base.fit()
    learned=base.gate
    methods={
        'yerel':learned,
        'iki_yon_sabit':lambda x,w:(x[...,5]>=.5)&(x[...,6]>0),
        'iki_yon_ag':lambda x,w:learned(x,w)&(x[...,6]>0)}
    doc={}
    try:
        for g,first in [('X',115616),('Y',115648)]:
            data=base.streams(range(first,first+32))
            a,role=data[:2]
            doc[g]={}
            for sc in ('temiz','tek','kopya','sahte','ortak'):
                t,ins=base.environment(data,sc)
                doc[g][sc]={}
                for tag,fn in methods.items():
                    base.gate=fn
                    res=base.run(a,ins,'yerel',w)
                    k=base.count(res,t,role,sc)
                    d={k:int(v.sum()) for k,v in k.items()}
                    if tag=='yerel':
                        assert all(v==original[g]['sayim'][sc][tag][k] for k,v in d.items())
                    doc[g][sc][tag]=d
                res=base.run(a,ins,'sabit',w)
                assert all(int(v.sum())==original[g]['sayim'][sc]['sabit'][k]
                           for k,v in base.count(res,t,role,sc).items())
    finally:
        base.gate=learned
    return doc

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Denetimler için Python -O kullanmayın.')
    p=argparse.ArgumentParser()
    p.add_argument('--check',action='store_true')
    path=Path(__file__).with_name('EK.json')
    out=compare()
    if p.parse_args().check:
        assert out==json.loads(path.read_text(encoding='utf8'))
        print('Ek sonuçlar aynı.')
    else:
        path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        for g,v in out.items():
            for s,t in v.items():
                print(g,s,[(m,z['sabit_hata'],z['degisim'],z['hata']) for m,z in t.items()])

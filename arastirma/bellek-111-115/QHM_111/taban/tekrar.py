"""Yerel ve güvenilir bir QHM kaynak ağacında eski iki CPU denetimini yinele."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from statistics import median
from tempfile import TemporaryDirectory

COMMIT='d5aaed993df992c5a7b88c553cd80cda907e4e27'
A='61-100/91-100'
B='101-110'
FILES={
    "100:study.c": "5dd94d7586fbe6268979d0c953a5c4f33aa9e38113cdfc4ef27a0ab5365e03f8",
    "100:engine.h": "c878ae3ca35f835df00f2300139e1d4a622ab5478ecc653408603c818a50d999",
    "100:extra/stream100.h": "cff1e8e002e579b943aec14841cca00232ac30f964bcb6ffbcd6b6338cc2b54a",
    "100:extra/stream.c": "659da821a9f0bb5fcaedc377f16561e97fcf2733680cc035ae7e4662939e5869",
    "100:final01/stream.csv": "4e47d921fce9a0519571ef476556473038d3ce73e5f7a306b51f11663337ed8d",
    "110:run.py": "55557d61c163d440dff9922032009968d4edce0c5c931f948c810f45f252d8df",
    "110:lock110": "27644d605b98b6051ed9c2b43c089b43a1da6260c8f578280bebcd55e6d20488",
    "110:bridge.c": "06b9d5f6f24f085328a85831ac6278258f9e1e84c0336304eadbeaafc4096e96",
    "110:PLAN110.md": "b6630d0c6f07f534e04bcb4032fb168d1a17ab0979494c307495d23be4b42cb7",
    "110:engine.h": "c878ae3ca35f835df00f2300139e1d4a622ab5478ecc653408603c818a50d999",
    "110:verify.py": "d1e0d952369ae4de39220ec98d0e114c21d1f9d8f1154b231b1545f9df38a29a",
    "110:results/103.json": "aa3cfb22f5f0961b69ed998ea3b4ef31942a1fe7dca4acb8ed7a32e746fe33bd",
    "110:results/roots.csv": "946953f54aefabf0c435f266e6ee5fffbcd69d2f6971bc896e303d127f3e67d5",
    "110:results/summary.csv": "d769b2a8ab68fbe834e3ed90047fd9e004f73d8697697da88206717e0b6dbcda"
}


def check_src(d,e):
    for name,h in FILES.items():
        series,rel=name.split(':')
        src=(d if series=='100' else e)/rel
        if hashlib.sha256(src.read_bytes()).hexdigest()!=h:
            raise ValueError(f'QHM {series} kaynak farkı {rel}')


def table(p):
    with p.open(newline='') as f:
        return list(csv.DictReader(f))


def same(a,b,ignore):
    assert len(a)==len(b)
    for i,(x,y) in enumerate(zip(a,b)):
        assert x.keys()==y.keys()
        for k in x:
            if k==ignore:
                continue
            if x[k]!=y[k]:
                assert abs(float(x[k])-float(y[k])) < 1e-12, (i,k)
    return len(a)


def stream(d,p):
    measured=table(p)
    count=same(measured,table(d/'final01/stream.csv'),'ns_group')
    assert count==378
    assert {int(z['bytes']) for z in measured}=={15132}
    speeds={}
    for rate in (16,64,256):
        ratios=[]
        for n in range(93100001,93100007):
            part=[x for x in measured if int(x['seed'])==n and int(x['rate256'])==rate]
            assert len(part)==21 and len({x['checksum'] for x in part})==1
            def time_for(arm):
                t=[float(x['ns_group']) for x in part if x['arm']==arm]
                assert len(t)==7
                return median(t)
            ratios.append(time_for('full')/time_for('event'))
        speeds[str(100*rate/256)]=dict(full_over_event=round(median(ratios),5),wins=sum(x>1 for x in ratios))
    return dict(groups=256,frames=1664,worlds=6,world_rate_pairs=18,
                matched_rows_except_time=count,stream_bytes=15132,by_change_percent=speeds)


def transfer(e,out):
    load=lambda p: json.loads(p.read_text())
    r=load(out/'103.json')
    h=load(e/'results/103.json')
    assert len(r)==len(h)==8
    assert all(b['exact'] and (b['root'],b['water'])==(q['root'],q['water']) for b,q in zip(r,h))
    assert len(load(out/'104.json'))==8
    raw=table(out/'roots.csv')
    n=same(raw, table(e/'results/roots.csv'),'cpu')
    rows=table(out/'summary.csv')
    m=same(rows, table(e/'results/summary.csv'),'cost')
    assert (n,m)==(336,14)
    R=load(out/'110.json')
    assert R['unchanged'] and R['steps']==491520
    keys=('base','vote','sum','pp','wins','vs_sum','wins_sum','active_pct','changed_pct')
    pick={a:[{k:float(r[k]) for k in keys} for r in rows if r['task']==a] for a in ('mix','biased')}
    return dict(steps=R['steps'],roots=8,root_rows_matched_except_time=n,summary_rows_matched_except_time=m,
                helper_bytes=load(out/'102.json')['state_bytes'],truth_table=load(out/'102.json')['truth_table'],
                t40_reference_water=8,t40_row_files=sum(x['recorded'] for x in r),unchanged=R['unchanged'],
                cpu_ratio=R['cpu_ratio'],checks=R['checks'],pairs_A_B=pick)


def main():
    if not __debug__:
        raise RuntimeError('Python -O kullanmayın')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('qhm', help='QHM GitHub deposunun yerel kökü')
    parser.add_argument('--avul',help='Güvenilir 5A kopyası ve yerel öğrenci durumları. Verilmezse yalnız 100 çalışır.')
    args=parser.parse_args()
    base=Path(args.qhm).resolve()/'arastirma'
    d=base/('dusuk-maliyet-'+A)
    e=base/('dusuk-maliyet-'+B)
    check_src(d,e)
    os.umask(0o077)
    summary={'commit': COMMIT}
    with TemporaryDirectory() as td:
        work=Path(td)
        def run(command,where,output):
            with output.open('wb') as f:
                subprocess.run(command,cwd=where,stdout=f,check=True)
        exe=work/'stream'
        run(['gcc','-std=c11','-O3','-Wall','-Wextra','-Werror','extra/stream.c','-o',exe], d, work/'build')
        run([exe], d, work/'stream.csv')
        summary['QHM100']=stream(d,work/'stream.csv')
        if args.avul:
            av=Path(args.avul).resolve()
            target=work/'avul'
            target.mkdir()
            for path in av.glob('*.py'):
                shutil.copyfile(path,target/path.name)
            for t in (28,32,39):
                path=target/f'T{t}'
                path.mkdir()
                for k in range(8701,8709):
                    name=f'accepted{k}.json.gz'
                    shutil.copyfile(av/path.name/name,path/name)
            out=work/'out'
            run([sys.executable,'-B','run.py',target,out],e,work/'run.log')
            run([sys.executable,'-B','verify.py',out],e,work/'verify.log')
            summary['QHM110']=transfer(e,out)
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()

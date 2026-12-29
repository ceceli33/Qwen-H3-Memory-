"""Rebuild the pinned CPU experiment with fresh worlds and four initializations."""
from pathlib import Path
import hashlib
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
import sys
import tempfile

here=Path(__file__).resolve().parent

def pinned(p,h):
    b=p.read_bytes()
    if hashlib.sha256(b).hexdigest()!=h:
        raise ValueError(p.name)
    return b.decode()

pinned(here/'PLAN.md','41765372d7c6f3c8ccc75a954d0a5728f7bf8c0cd4e27993eacbec468e8b270d')
src=pinned(here.parent/'devre.cpp','a87993509e772ca9ba9d93661e88332e357051e61b42a64290ed5b2d2ca9ec09')
for a,b in [
    ('struct Net{','int weight_seed=7100;\nstruct Net{'),
    ('mt19937 rng(7100);','mt19937 rng(weight_seed);'),
    ('int main(){','int main(int argc,char** argv){assert(argc==2);weight_seed=std::stoi(argv[1]);'),
    ('114764+64*group+i','1147700+64*group+i')]:
    if src.count(a)!=1:
        raise ValueError('Kaynak uyuşmuyor')
    src=src.replace(a,b)
# A different initialization may leave a floating-point residual below 1e-12
# in a mathematically flat priority direction. Measure and constrain it.
src=src.replace("constexpr int Q=8+K;", "double max_copy=0.;constexpr int Q=8+K;")
src=src.replace("assert(stats.changed[0]-before[0]==(e<4?1:0));", """
    if(e<4){assert(stats.changed[0]-before[0]==1);}
    else {
      auto s0=base[2].weights(),s1=team[2].weights();
      for(int k=0;k<33;k++)max_copy=max(max_copy,abs(s0[k]-s1[k]));
      assert(max_copy<1e-12);
    }""")
src=src.replace('four(stats.updates);',r'four(stats.updates);cout<<",\"max_copy_priority_shift\":"<<max_copy;')
with tempfile.TemporaryDirectory(dir=here.parent.parent) as t:
    exe=Path(t)/'ek'
    subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-pedantic','-x','c++','-','-o',str(exe)],text=True,input=src,check=True)
    out={}
    def run(seed):
        data=json.loads(subprocess.check_output([str(exe),str(seed)]))
        r=dict(selection=data['dev_selection'],training=data['train_observed_per_epoch'],development=data['dev_observed'])
        for prev,g in [('test_A','A2'),('test_B','B2')]:
            z=data[prev]
            r[g]=dict(overall={m:z['overall'][m] for m in ('single','joint','four')},
                      paired_points=z['paired_points'],monitor=z['monitor'])
            print(seed,g,z['paired_points']['four_minus_joint'],file=sys.stderr,flush=True)
        return str(seed),r
    with ThreadPoolExecutor(max_workers=2) as pool:
        out=dict(pool.map(run,[7100,7101,7102,7103]))
    json.dump(out,sys.stdout,indent=1)
    print()

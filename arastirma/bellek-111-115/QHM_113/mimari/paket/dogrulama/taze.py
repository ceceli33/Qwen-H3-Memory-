"""Rebuild the locked QHM 113 learner once, check A/B, then evaluate A2/B2."""
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
import sys

here = Path(__file__).resolve().parent


def checked(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Dosya değişmiş: {path.name}")
    return data.decode('utf-8')


checked(here / 'PLAN.md', '12a018141e3b1fb1fc3c133d3bc907f2c2cae64cbd0fbf4646ac47a3ad59449b')
cpp = checked(here.parent / 'hakem.cpp', '59ab9620669b84bac37d702c7acdaf1bffcad76f542db2ffda01d1eea71c49ee')
original = json.loads(checked(here.parent / 'ozet.json', '3cd19c86d58c1b24e35759f13c92e984f99b8db04789d5a108e672eb51542603'))

# Keep the original training, development selection, A/B and all simulation
# functions. Append a fresh summarizer and a barrier after the original output.
extra = r"""
void fresh(const Team& team,int base,bool hard){
  constexpr int nworld=32;
  Results all{};History by_env{};
  // Overall, stable, both, changed, and six per-environment action deltas.
  array<array<long,10>,nworld> delta{};
  array<array<long,10>,nworld> size{};
  for(int i=0;i<nworld;i++)for(int e=0;e<K;e++){
    World w(base+i,e,hard);
    auto scores=simulate(w,&team,nullptr);
    auto& a=scores[0];auto& b=scores[2];
    all[0].add(a);all[2].add(b);by_env[e][0].add(a);by_env[e][2].add(b);
    assert(a.n==960&&a.stable==480&&a.pair==6&&a.moving==b.moving);
    delta[i][0]+=b.hits-a.hits;size[i][0]+=a.n;
    delta[i][1]+=b.stable_ok-a.stable_ok;size[i][1]+=a.stable;
    delta[i][2]+=b.both-a.both;size[i][2]+=a.pair;
    delta[i][3]+=b.moving_ok-a.moving_ok;size[i][3]+=a.moving;
    delta[i][4+e]=b.hits-a.hits;size[i][4+e]=a.n;
  }
  auto compare=[](const Results& z){
    cout<<"{\"single\":";dump(z[0]);cout<<",\"joint\":";dump(z[2]);cout<<"}";
  };
  cout<<"{\"overall\":";compare(all);
  cout<<",\"environments\":{";
  for(int e=0;e<K;e++){if(e)cout<<",";cout<<"\""<<environments[e]<<"\":";compare(by_env[e]);}
  cout<<"},\"joint_minus_single_points\":{";
  const char* names[4]={"overall","stable","both","changed"};
  mt19937 r(314000+int(hard));
  for(int m=0;m<10;m++){
    vector<double> x(10000);long total=0,n=0;
    for(int i=0;i<nworld;i++){total+=delta[i][m];n+=size[i][m];}
    for(double& b:x){
      long u=0,v=0;
      for(int j=0;j<nworld;j++){int i=r()%nworld;u+=delta[i][m];v+=size[i][m];}
      b=100.*u/v;
    }
    sort(x.begin(),x.end());
    if(m)cout<<",";
    cout<<"\""<<(m<4?names[m]:environments[m-4])<<"\":["<<100.*total/n<<","<<x[249]<<","<<x[9749]<<"]";
  }
  cout<<"}}";
}
"""
prefix, marker, main = cpp.partition('int main(){')
if not marker or not main.rstrip().endswith('}'):
    raise ValueError('Ana yürütme işlevi bulunamadı')
source = prefix + extra + marker + main.rstrip()[:-1] + r"""
  cout<<flush;
  string response;
  if(!(cin>>response)||response!="AGREE")return 2;
  cout<<"{\"original_verified\":true,\"A2\":";
  fresh(fit.weights,1143100,false);
  cout<<",\"B2\":";
  fresh(fit.weights,1143200,true);
  cout<<"}\n";
}
"""
with tempfile.TemporaryDirectory(dir=here.parent.parent) as tmp:
    exe = Path(tmp) / 'taze'
    subprocess.run(['g++', '-std=c++17', '-O3', '-Wall', '-Wextra',
                    '-pedantic', '-x', 'c++', '-', '-o', str(exe)],
                   input=source, text=True, check=True)
    with subprocess.Popen([str(exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as job:
        try:
            if json.loads(job.stdout.readline()) != original:
                raise ValueError('A/B sonuçları eşleşmedi, yeni sınama iptal edildi.')
            job.stdin.write('AGREE\n')
            job.stdin.flush()
            result = json.loads(job.stdout.readline())
            if job.wait() != 0:
                raise ValueError('Sınama tamamlanamadı')
        except Exception:
            job.kill()
            raise
json.dump(result, sys.stdout, indent=1)
print()

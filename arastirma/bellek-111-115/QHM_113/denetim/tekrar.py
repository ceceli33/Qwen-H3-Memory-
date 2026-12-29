"""Kilitli ana model değişmeden ikinci güven denetimi."""
import subprocess as sp
import hashlib,json,sys
from pathlib import Path
from tempfile import TemporaryDirectory
p=Path(__file__).resolve().parent
a=p.parent/'ana'
h=json.loads((a/'KILIT.json').read_text())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
if h['settings']!=[.55,1.15,.08,-1,.96]:raise ValueError("Ayar")
for f in ('ag112.cpp','deney.cpp'):
    if h['files'][f]!=sha(a/f):raise ValueError(f)
lock={f:sha(p/f) for f in ('PLAN.md','tekrar.py','ek.cpp')}
k=p/'KILIT.json'
if not k.exists() and '--ilk' in sys.argv:k.write_text(json.dumps(lock,indent=1))
if json.loads(k.read_text())!=lock:raise ValueError('Kilit')
with TemporaryDirectory() as work:
    t=Path(work)
    for fn,src in [('cekirdek.h','ag112.cpp'),('model.h','deney.cpp')]:
        (t/fn).write_bytes((a/src).read_bytes().split(b'int main(int argc,')[0])
    sp.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-pedantic','-I',work,str(p/'ek.cpp'),'-o',str(t/'test')],check=True)
    data=sp.check_output([str(t/'test')])
    out=p/'SONUC.csv'
    if not out.exists() and '--ilk' in sys.argv:out.write_bytes(data)
    if data!=out.read_bytes() or len(data.splitlines())!=201:raise ValueError('Fark')
print('Ek denetim ve 200 toplu sayım doğrulandı.')

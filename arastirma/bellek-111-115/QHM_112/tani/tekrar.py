"""Özgün çekirdeği değiştirmeden tanı testini derle ve doğrula."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run,check_output
from hashlib import sha256
import json
p=Path(__file__).resolve().parent
a=p.parent/'kaynak'
src=(a/'ag112.cpp').read_bytes()
lock=json.loads((a/'KILIT.json').read_text())
if sha256(src).hexdigest()!=lock['sha256']['ag112.cpp'] or lock['ayar']!=[1.15,.06]:
    raise ValueError('Çekirdek veya ayar uyuşmuyor')
with TemporaryDirectory() as work:
    d=Path(work)
    (d/'cekirdek.h').write_bytes(src.split(b'int main(int argc,')[0])
    run(['g++','-std=c++17','-Wall','-Wextra','-pedantic','-O3','-I',work,str(p/'ek.cpp'),'-o',str(d/'test')],check=True)
    r=check_output([str(d/'test')])
    if r!=(p/'ozet.csv').read_bytes():raise ValueError('Sayımlar uyuşmuyor')
print('50 tanı satırı ve temel kol karşılaştırmaları doğru.')

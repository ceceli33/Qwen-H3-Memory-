"""AVUL 0.4 ile QHM 111 ek sınamasının yalnız yerel, isteğe bağlı akış üretimi."""
import os,sys,concurrent.futures as cf
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SRC=Path(os.environ.get("QHM_111",ROOT.parent/'q111'/'teslim')).resolve()
os.environ.setdefault("QHM_T170",str(ROOT.parent/'av05'))
sys.path.insert(0,str(SRC))
from ek import aa,yeni
aa.OUT=ROOT/'gecici'
aa.OUT.mkdir(exist_ok=True,mode=0o700)
aa.ortam=yeni
def run(t):
    a,n,name=t
    aa.uret(range(a,a+n),name)
if __name__=='__main__':
    os.umask(0o077)
    jobs=[(112500,12,'egitim'),(112600,8,'sec'),(111500,12,'yeg'),(112700,24,'A'),(112800,24,'B')]
    with cf.ProcessPoolExecutor(max_workers=2) as ex:list(ex.map(run,jobs))


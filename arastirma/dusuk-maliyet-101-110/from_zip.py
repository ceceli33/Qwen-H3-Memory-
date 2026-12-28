"""Import only whitelisted sources and required checkpoints, in a disposable directory."""
import sys,json,zipfile,hashlib,tempfile,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
def unpack(path,out):
    hashes=json.loads((HERE/'avul_sources.json').read_text())
    wanted=list(hashes)+[f'T{n}/accepted{i}.json.gz' for n in (28,32,39) for i in range(8701,8709)]
    with zipfile.ZipFile(path) as z:
        for name in wanted+[f'T40/row{i}.json' for i in range(8701,8709)]:
            if name not in wanted and name not in z.namelist():continue
            if z.getinfo(name).file_size>4*1024**2:raise ValueError(name)
            data=z.read(name)
            if name in hashes and hashlib.sha256(data).hexdigest()!=hashes[name]:raise ValueError('Unverified AVUL source '+name)
            dst=out/name;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data)
if __name__=='__main__':
    if len(sys.argv)!=3:sys.exit('python3 -B from_zip.py AVUL5A_T40.zip NEW_OUTPUT')
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        unpack(sys.argv[1],root)
        subprocess.run([sys.executable,'-B',str(HERE/'run.py'),td,sys.argv[2]],check=True)

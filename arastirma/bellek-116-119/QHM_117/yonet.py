"""QHM 117. Tek komutla kilitli 10 ardışık oturum. Kalıcı çıktı yalnız toplu sayımlar."""
import subprocess as sp,sys,hashlib,json,time,os,platform
from pathlib import Path
from datetime import datetime,timezone,timedelta
P=Path(__file__).resolve().parent
if not __debug__:raise ValueError("Denetimler gerekli")
scripts=['ana/buyu.py','ana/buyu.py','yerel/deney.py','duyu/deney.py','red/deney.py',
         'ana/buyu.py','yerel/deney.py','duyu/deney.py','red/deney.py','ana/buyu.py']
def digest(data):return hashlib.sha256(data).hexdigest()
def sha(f):return digest(f.read_bytes())
def doc(a):return (json.dumps(a,sort_keys=True,ensure_ascii=False,allow_nan=False,indent=1)+'\n').encode('utf8')
def now():return datetime.now(timezone(timedelta(hours=3))).isoformat(timespec='milliseconds')
def lock():
    paths=[P/'PLAN.md',P/'yonet.py']
    for d in ['ana','temel','yerel','duyu','red']:
        paths.extend(sorted(k for k in (P/d).iterdir() if k.is_file()))
    return doc({f.relative_to(P).as_posix():sha(f) for f in paths})
def check(i,z):
    assert isinstance(z,dict) and z['oturum']==i and 'karar' in z
    if i==1:
        assert z['eslesme'] and z['kapasite']['64']['hareket']==0
        return
    assert set(z['gruplar'])==set(['pilot'] if i<6 else (['C','D'] if i==10 else ['A','B']))
    for g in z['gruplar'].values():
        if i in (2,6,10):
            assert len(g)==(5 if i==10 else 2)
            for h in g.values():
                k=h['kollar'];n=h['dunya']
                assert len(k)==8 and k['sabit']['ortalama']==64 and k['tam']['ortalama']==96
                assert k['ag']['ortalama']==k['es_zaman']['ortalama']
                for a,r in k.items():
                    assert sum(r['blok'])==r['yeni'] and r['blok'][-1]==r['son']
                    assert 0<=r['ek']<=4*n and r['bayt']<=16128 and r['sapma']<1e-7
        if i in (3,7):assert 'durgun' in g and 'ag' in g['yogun']['kollar']
        if i in (4,8):
            for key in ('eski16','eski24'):
                m=g[key]['kollar'];assert m['esnek']['yazim']==m['denk']['yazim']==m['ayni_maske']['yazim']
        if i in (5,9):assert 'ikiz2' in g['kosul'] and 'sahte' in g['kosul']
def verify(folder,log):
    prev=digest(lock())
    for i,r in enumerate(log,1):
        assert r['sira']==i and r['onceki']==prev and r['kaynak']==scripts[i-1]
        file=folder/f'{i:02}.json'
        assert sha(file)==r['sonuc']
        check(i,json.loads(file.read_bytes()))
        prev=digest(doc(r))
    return prev
def run(folder):
    folder.mkdir(exist_ok=False,parents=True)
    env=dict(os.environ,OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1',PYTHONHASHSEED='0')
    key=(P/'KILIT.json').read_bytes()
    assert key==lock()
    log=[]
    for i,script in enumerate(scripts,1):
        assert key==lock()
        prev=verify(folder,log)
        start=now();t=time.monotonic()
        cmd=[sys.executable,'-B',str(P/script),str(i)]
        print(f'{i:02} başladı {start} {script}',flush=True)
        proc=sp.run(cmd,env=env,stdout=sp.PIPE,cwd=P)
        proc.check_returncode()
        obj=json.loads(proc.stdout)
        check(i,obj)
        dest=folder/f'{i:02}.json'
        with dest.open('xb') as z:z.write(doc(obj))
        entry=dict(sira=i,kaynak=script,baslangic=start,bitis=now(),saniye=round(time.monotonic()-t,3),onceki=prev,sonuc=sha(dest))
        log.append(entry)
        verify(folder,log)
        (folder/'ZINCIR.json').write_bytes(doc(log))
        print(f'{i:02} doğrulandı {entry["saniye"]:.2f} sn {entry["sonuc"][:12]}',flush=True)
    assert len(log)==10 and key==lock()
    print('Zincir tamamlandı',verify(folder,log))
def kontrol(folder):
    assert (P/'KILIT.json').read_bytes()==lock()
    log=json.loads((folder/'ZINCIR.json').read_bytes())
    assert len(log)==10
    print('10/10 kayıt doğrulandı',verify(folder,log))
if __name__=='__main__':
    if sys.argv[1:]==['--kilitle']:
        with (P/'KILIT.json').open('xb') as s:s.write(lock())
    elif len(sys.argv)==3 and sys.argv[1]=='--kos':
        run(Path(sys.argv[2]).resolve())
    elif sys.argv[1:]==['--kontrol']:kontrol(P/'sonuclar')
    elif len(sys.argv)==3 and sys.argv[1]=='--karsilastir':
        for f in [P/'sonuclar',Path(sys.argv[2])]:kontrol(f)
        for i in range(1,11):
            name=f'{i:02}.json'
            assert (P/'sonuclar'/name).read_bytes()==(Path(sys.argv[2])/name).read_bytes(),name
        print('On oturumun bütün ölçümleri aynı.')
    else:raise SystemExit('Kullanım: --kontrol | --kos YENİ_DİZİN | --karsilastir DİZİN')

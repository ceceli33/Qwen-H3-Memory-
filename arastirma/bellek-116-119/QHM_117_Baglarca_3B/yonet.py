"""QHM 117 • Bağlarca birleşimi. Tek komutla kilitli 10 ardışık oturum. Kalıcı çıktı yalnız toplu sayımlar."""
import subprocess as sp,sys,hashlib,json,time,os,platform
from pathlib import Path
from datetime import datetime,timezone,timedelta
P=Path(__file__).resolve().parent
if not __debug__:raise ValueError("Denetimler gerekli")
scripts=['deney.py']*10
def digest(data):return hashlib.sha256(data).hexdigest()
def sha(f):return digest(f.read_bytes())
def doc(a):return (json.dumps(a,sort_keys=True,ensure_ascii=False,allow_nan=False,indent=1)+'\n').encode('utf8')
def now():return datetime.now(timezone(timedelta(hours=3))).isoformat(timespec='milliseconds')
def lock():
    paths=[P/'PLAN.md',P/'yonet.py',P/'deney.py',P/'kopru.py']
    for d in ['src','temel']:
        paths.extend(sorted(k for k in (P/d).iterdir() if k.is_file()))
    return doc({f.relative_to(P).as_posix():sha(f) for f in paths})
def check(i,z):
    assert isinstance(z,dict) and z['oturum']==i
    if i==1:assert z['tekrar'] and z['ilk_bag']==135
    if i==2:assert z['bayt']==4096 and z['ilk_son']==[117,242] and z['yazilan']==243
    if i==3:assert z['ornek']['cevap']==126 and z['puan']['toplam_model']==z['ornek']['model_bayt']
    if i in (4,5):
        d=z['ozet'];n=d['dunya'];assert n==len(z['dunyalar'])==24 and len(d['kollar'])==10
        for m,a in d['kollar'].items():
            assert a['eski']+a['atilan_yeni']==a['atilan'] and a['atilan_yeni']+a['kalan']==a['yeni']
            assert a['toplam_model']==7534*(n-d['ret'])+5*a['ek']
            assert 0<=a['ek']<=108*n
    if i in (6,7,8,9):
        assert set(z['gruplar'])=={'A','B'}
        for g in z['gruplar'].values():
            if i==6:assert [g[k]['bayt'] for k in ['2','4','8']]==[2332,4096,7624]
            if i==7:assert 'ses_kesin' in g and 'gorsel_halka' in g
            if i==8:assert g['kayit']['kalan']==126 and g['bozulma']['tek_bit_denenen']==4096
            if i==9:assert len(g)==6 and g['durgun']['yanlis_rapor']==0
    if i==10:assert z['etiketsiz']==126 and z['yeniden_uretim']==243
def verify(folder,log):
    prev=digest(lock())
    for i,r in enumerate(log,1):
        assert r['sira']==i and r['onceki']==prev and r['kaynak']==scripts[i-1]
        file=folder/f'{i:02}.json'
        assert sha(file)==r['sonuc']
        obj=json.loads(file.read_bytes())
        check(i,obj)
        if i in (3,10):
            assert obj['ornek']['dka_sha']==sha(folder/'ornek/olay.avb')
            assert obj['ornek']['ag_sha']==sha(folder/'ornek/ag.b3d')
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
        cmd=[sys.executable,'-B',str(P/script),str(i),str(folder)]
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
        for name in ['ornek/olay.avb','ornek/ag.b3d']:
            assert (P/'sonuclar'/name).read_bytes()==(Path(sys.argv[2])/name).read_bytes()
        print('On oturumun bütün ölçümleri aynı.')
    else:raise SystemExit('Kullanım: --kontrol | --kos YENİ_DİZİN | --karsilastir DİZİN')

"""QHM 119 • zincir, bütünlük, bağımsız süreçler. Python 3.12, NumPy."""
import os,sys,hashlib,json,subprocess,platform,time
from pathlib import Path
from datetime import datetime,timezone,timedelta
P=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
def now():return datetime.now(timezone(timedelta(hours=3))).isoformat(timespec='milliseconds')
def write(p,z):p.write_text(json.dumps(z,sort_keys=True,indent=1,ensure_ascii=False,allow_nan=False)+'\n')
def get(p):return json.loads(p.read_text())
def sources():
    names=list(P.glob('*.py'))+list(P.glob('*.md'))+list((P/'temel').rglob('*'))+list((P/'ornek118').glob('*'))
    return {str(p.relative_to(P)):sha(p) for p in sorted(names) if p.is_file() and p.suffix!='.pyc' and p.name!='README.md'}
def series(z):
    assert z['dunya']==len(z['dunyalar'])==len(set(r['tohum'] for r in z['dunyalar']))
    for row in z['dunyalar']:
        assert row['kod']==108*28 and row['yon']==2376 and 0<=row['ucuncu']<=108
        for key,k in row['kollar'].items():
            assert 0<=k['dogru']<=108 and k['dogru']==row['kollar']['ilk']['dogru']+k['duzelen']-k['bozulan']
            assert k['bayt']==7534+5*k['ek']
        assert row['kollar']['tarama']['cozum']==432
    for key,x in z['toplam'].items():
        for k,v in x.items():assert sum(row['kollar'][key][k] for row in z['dunyalar'])==v
def check(i,obj):
    assert i==obj['tur']
    z=obj['sonuc']
    if i==1:assert z['kayit']==126 and z['icerik']==28 and z['halka']==4096
    if i in [2,6,7]:series(z)
    if i==3:
        for s in z['kosullar'].values():
            for c in s.values():
                for m in c.values():assert m['dogru']+m['yanlis']+m['kararsiz']==m['sorgu']==z['ayirt_edici']
    if i==4:
        for s in z['kosullar'].values():
            assert s['yarar']['aktif']==s['esit']['aktif']
            for v in s.values():assert v['aktif']+v['kapali']==z['baslangic']
    if i==5:
        for s in z['kosullar'].values():
            assert s['uyku']==s['uyanik']
            for v in s.values():
                assert v['son_dogru']==v['ilk_dogru']+v['duzelen']-v['bozulan']
                assert v['son_eski']==v['ilk_eski']+v['eski_kazanc']-v['eski_kayip']
    if i==8:
        for s in z['kosullar'].values():series(s)
        for v in z['fayda']['kollar'].values():
            assert v['kapat']==v['cek_yararli']+v['cek_zararli']+v['cek_notr']
            assert v['son']==v['ilk']+v['duzelen']-v['bozulan']
    if i==9:
        for n,x in z['kosullar'].items():assert x['esit'] and x['yerel']['cozum']==16*int(n)
    if i==10:assert z['tekrar'] and z['es_yanit']==126 and z['ret']==6
def verify(folder):
    a=get(folder/'zincir.json');assert len(a)==10 and sources()==get(folder/'kilit.json')['dosyalar']
    for i,log in enumerate(a,1):
        doc=folder/f'{i:02}.json'
        assert log['tur']==i and log['sha']==sha(doc)
        check(i,get(doc))
        assert log['bitis']>=log['baslangic'] and (i==1 or log['baslangic']>=a[i-2]['bitis'])
        assert log['onceki']==(sha(folder/'kilit.json') if i==1 else a[i-2]['sha'])
    assert a[1]['ornek']=={f.name:sha(f) for f in sorted((folder/'ornek').glob('*'))}
    print('Doğrulandı',folder.name,'10/10',flush=True)
def run(folder):
    import numpy
    folder.mkdir()
    write(folder/'kilit.json',dict(dosyalar=sources(),python=platform.python_version(),numpy=numpy.__version__))
    prev=sha(folder/'kilit.json');log=[]
    env=os.environ.copy()
    for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:env[k]='1'
    env['PYTHONHASHSEED']='0';env['PYTHONUTF8']='1'
    for i in range(1,11):
        assert sources()==get(folder/'kilit.json')['dosyalar']
        if i>1:assert sha(folder/f'{i-1:02}.json')==prev
        start=now();tm=time.monotonic()
        print(start,'Başladı',i,flush=True)
        data=subprocess.check_output([sys.executable,'-B',str(P/'tur.py'),str(i),str(folder)],cwd=P,env=env)
        check(i,json.loads(data));out=folder/f'{i:02}.json';out.write_bytes(data)
        item=dict(tur=i,baslangic=start,bitis=now(),sn=round(time.monotonic()-tm,3),sha=sha(out),onceki=prev)
        if i==2:item['ornek']={f.name:sha(f) for f in sorted((folder/'ornek').glob('*'))}
        log.append(item);write(folder/'zincir.json',log);prev=item['sha']
        print(item['bitis'],'Doğrulandı',i,flush=True)
    verify(folder)
def compare(first,second):
    verify(first);verify(second)
    paths=[Path(f'{i:02}.json') for i in range(1,11)]+[f.relative_to(first) for f in (first/'ornek').glob('*')]
    for f in paths:assert sha(first/f)==sha(second/f),f
    print(len(paths),'çıktı bayt bayt eşleşti.')
if __name__=='__main__':
    if not __debug__:raise ValueError('Denetimleri etkinleştirin')
    args=sys.argv[1:]
    if len(args)==2 and args[0]=='--kos':run(Path(args[1]).resolve())
    elif len(args)==3 and args[0]=='--karsilastir':compare(*[Path(a).resolve() for a in args[1:]])
    elif not args:verify(P/'sonuclar')
    else:raise SystemExit('python3 -B yonet.py [--kos YENI_KLASOR | --karsilastir KLASOR1 KLASOR2]')

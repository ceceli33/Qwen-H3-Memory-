"""QHM 118 • zincir, bütünlük, bağımsız süreçler. Python 3.12, NumPy."""
import os,sys,hashlib,json,subprocess,platform,time
from pathlib import Path
from datetime import datetime,timezone,timedelta
P=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
def now():return datetime.now(timezone(timedelta(hours=3))).isoformat(timespec='milliseconds')
def write(p,z):p.write_text(json.dumps(z,sort_keys=True,indent=1,ensure_ascii=False,allow_nan=False)+'\n')
def get(p):return json.loads(p.read_text())
def sources():
    names=list(P.glob('*.py'))+list(P.glob('*.md'))+list((P/'temel').rglob('*'))+list((P/'ana117').glob('*'))
    return {str(p.relative_to(P)):sha(p) for p in sorted(names) if p.is_file() and p.suffix!='.pyc' and p.name!='README.md'}
def check(i,obj):
    assert i==obj['tur']
    z=obj['sonuc']
    if i==1:assert z['cevap']==126 and z['icerik']==28 and z['dkav']==2
    if i==2:
        assert z['buyume']['katsayi']==73 and len(z['yerel']['katsayi'])==4 and z['duyu']['limit96']>=0
    if i==3:
        for v in z['sonuclar'].values():
            for level in v.values():
                for group,count in zip(['eski','yeni','dis','benzer'],[108,126,117,27]):
                    for rec in level[group].values():assert sum(rec.values())==count*z['dunya']
    if i==4:
        for v in z.values():
            assert v['ikiz_kontrol'] and v['dunya']==64
            for scene in v['gruplar'].values():
                for arm in scene.values():
                    assert 0<=arm['dogru']<=v['yeni'] and arm['gecici_sekizli']==arm['kalici_sekizli']+arm['cekilen_sekizli']
    if i==5:
        for branch in z['kosullar'].values():
            assert branch['uyku']==branch['uyanik']
            for v in branch.values():assert v['dogru_kalici']+v['yanlis_kalici']+v['bekle']==v['n']==32*24
    if 6<=i<=9:
        assert z['n']==len(z['dunyalar'])==len(set(w['tohum'] for w in z['dunyalar']))
        for c,t in z['toplam'].items():
            assert t['eski']==108*z['n'] and t['yeni']==135*z['n']
            for k,v in t.items():assert sum(r['kollar'][c][k] for r in z['dunyalar'])==v
            for row in z['dunyalar']:
                a=row['kollar'][c]
                assert a['deneme']==a['kalan']+a['cekilen'] and a['ek']==a['kalan']+a['sonradan']
                assert a['cekilen']==a['cekilen_yararli']+a['cekilen_zararli']+a['cekilen_notr']
                assert a['ek']*5+7534==a['bayt']
                assert a['gece']==a['gunduz']+a['duzelen']-a['bozulan']
                assert a['dondur_ek']==a['deneme']<=a['tek_yon_ek']
                if 'gec_ek' in a:
                    assert a['gec_ek']==a['ek']-a['kalicidan_cekilen']+a['gec_eklenen']
                    assert a['gec_gurultulu_ek']==a['ek']-a['gurultulu_cekilen']+a['gurultulu_eklenen']
    if i==10:
        assert z['tekrar']==126 and z['tekrar_secim'] and z['bozuk_ret']==6
        for v in z['duyu'].values():assert v['dogru_es']+v['yanlis_es']+v['ret']==126
def verify(folder):
    a=get(folder/'zincir.json');assert len(a)==10 and sources()==get(folder/'kilit.json')['dosyalar']
    for i,log in enumerate(a,1):
        doc=folder/f'{i:02}.json'
        assert log['tur']==i and log['sha']==sha(doc)
        check(i,get(doc))
        assert log['bitis']>=log['baslangic'] and (i==1 or log['baslangic']>=a[i-2]['bitis'])
        assert log['onceki']==(sha(folder/'kilit.json') if i==1 else a[i-2]['sha'])
    assert a[5]['ornek']=={f.name:sha(f) for f in sorted((folder/'ornek').glob('*'))}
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
        if i==6:item['ornek']={f.name:sha(f) for f in sorted((folder/'ornek').glob('*'))}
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

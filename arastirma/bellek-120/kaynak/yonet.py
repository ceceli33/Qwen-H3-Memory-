"""Her oturum sonunda kilit, önceki sonuç ve ağ kaydı doğrulanır."""
import subprocess,sys,os,json,time,hashlib
from pathlib import Path
from datetime import datetime,timezone,timedelta
P=Path(__file__).resolve().parent
def ts():return datetime.now(timezone(timedelta(hours=3))).isoformat(timespec='milliseconds')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def oku(p):return json.loads(p.read_bytes())
def yaz(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=1,ensure_ascii=False)+'\n',encoding='utf-8')
def kilit():
    return {str(p.relative_to(P)):sha(p) for p in sorted([*P.glob('*.py'),P/'PLAN.md',P/'GECMIS.md',*(P/'temel').rglob('*')]) if p.suffix in ('.py','.md','.json')}
def kontrol(d,N=20):
    log=oku(d/'zincir.json');assert len(log)==N and kilit()==oku(d/'kilit.json')
    prev=sha(d/'kilit.json');last=None
    for i,x in enumerate(log,1):
        doc=d/f'{i:02}.json';a=d/f'{i:02}.q120'
        assert prev==x['onceki'] and x['sha']==sha(doc) and x['ag']==sha(a)
        r=oku(doc);h=r['hat'];v=r['kontrol']
        assert r['oturum']==x['oturum']==i and x['bas']<=x['son']
        if i>1:assert x['bas']>=log[i-2]['son'] and h['bas']==last
        assert len(h['adim'])==12 and h['son']==h['adim'][-1]['sha']==x['ag']
        assert [z['t'] for z in h['adim']]==list(range((i-1)*12+1,i*12+1))
        for k,n in h['toplam'].items():assert sum(z['sayim'][k] for z in h['adim'])==n
        if i in (1,2,19):
            b=v if i==2 else v['bozuk']
            assert b['ret']==b['deneme']==9 and b['devam_esit']
        if i in range(3,15) or i==16:
            assert v['N']==len(v['dunyalar'])
            for k,g in v['toplam'].items():
                assert g['deneme']==108*v['N']*v['T'] and not g['eski_kayip']
                assert g['ac']-g['kapat']==g['son_ek']
                for key,val in g.items():assert val==sum(r['kollar'][k][key] for r in v['dunyalar'])
        if i==15:assert len(v)==8
        if i in (17,18):assert v['esit'] and (d/f'sure{i}.json').is_file()
        if i==20:assert v['kesintisiz'] and v['adim']==240
        prev=x['sha'];last=x['ag']
def kos(d):
    d.mkdir();yaz(d/'kilit.json',kilit())
    prev=sha(d/'kilit.json');logs=[]
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONHASHSEED='0',PYTHONUTF8='1')
    for i in range(1,21):
        start=ts();print(start,'Başladı',i,flush=True)
        raw=subprocess.check_output([sys.executable,'-B',str(P/'tur.py'),str(i),str(d)],env=env,cwd=P)
        doc=d/f'{i:02}.json';doc.write_bytes(raw)
        logs.append(dict(oturum=i,bas=start,son=ts(),onceki=prev,sha=sha(doc),ag=sha(d/f'{i:02}.q120')))
        yaz(d/'zincir.json',logs);kontrol(d,i);prev=sha(doc)
        print(ts(),'Geçti',i,'• adım',i*12,flush=True)
if __name__=='__main__':
    if not __debug__:raise ValueError('Denetimler kapatılamaz')
    args=sys.argv[1:]
    if not args:kontrol(P/'sonuclar');print('20/20 doğrulandı')
    elif len(args)==2 and args[0]=='--kos':kos(Path(args[1]).resolve())
    elif len(args)==3 and args[0]=='--karsilastir':
        a,b=[Path(t).resolve() for t in args[1:]]
        kontrol(a);kontrol(b)
        for i in range(1,21):
            for ext in ['json','q120']:
                p=f'{i:02}.{ext}';assert sha(a/p)==sha(b/p),p
        print('20 sonuç ve 20 ağ durumu eşleşti.')
    else:raise SystemExit('yonet.py [--kos YENI | --karsilastir A B]')

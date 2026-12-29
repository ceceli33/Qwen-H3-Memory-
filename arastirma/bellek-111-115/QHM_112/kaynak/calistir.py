"""QHM 112. Geliştirme, ayar sabitleme, iki nihai sınama ve yerel doğrulama."""
import hashlib,sys,subprocess as sp,csv,json,tempfile,statistics as st
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
if not __debug__:raise ValueError("Python -O kullanılamaz")
modes=('ana','müdahalesiz','rastgele','sabit','eş','sabit_hız','donuk','rastgele_ağırlıklı','seçici_ağırlıksız')
worlds=('olağan','seyrek','rol_değişimi','kopya','aldatıcı')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(f,v):
    p=P/(f+'.json')
    if p.exists():
        assert json.loads(p.read_text())==v, f+' uyuşmadı'
    else:
        assert '--check' not in sys.argv, 'eksik '+f
        with p.open('x') as h:json.dump(v,h,ensure_ascii=False,allow_nan=False,indent=1)
def get(start,n,p):
    buff=sp.check_output([exe,str(start),str(n),*map(str,p)],text=True)
    rows=[{k:(float(v) if k in ('ly','ln') else int(v)) for k,v in row.items()} for row in csv.DictReader(buff.splitlines())]
    assert [(r['seed'],r['world'],r['mode']) for r in rows]==[(i,j,k) for i in range(start,start+n) for j in range(5) for k in range(9)]
    return {w:{m:[r for r in rows if r['world']==i and r['mode']==j] for j,m in enumerate(modes)} for i,w in enumerate(worlds)}
def total(rows):
    a={k:sum(r[k] for r in rows) for k in rows[0] if k not in ('seed','world','mode','brain','slot')}
    n=64*len(rows)
    a.update(N=n,events=192*n,brain=rows[0]['brain'],slot=rows[0]['slot'])
    assert a['effective']<=a['received']<=a['good']<=a['events'] and a['received']<=a['feedback']
    assert 0<=a['ha']<=a['a']<=n and 0<=a['hb']<=a['b']<=n and a['complete']<=a['both']<=n
    a['geçti']=bool(10*a['a']>=9*n and 10*a['b']>=9*n and 20*a['ha']<=a['a'] and 20*a['hb']<=a['b'] and 10*a['both']>=7*n)
    return a
def dev():
    d=[]
    for t in (1.15,1.65,2.15,2.65):
        for rate in (.06,.16):
            g=get(112000,6,[t,rate])
            res={w:total(g[w]['ana']) for w in worlds[:3]}
            score=[sum(r[k] for r in res.values()) for k in ['geçti','complete','both','hits']]
            d.append(dict(ayar=[t,rate],puan=score,sonuç=res))
    save('GELISTIRME',d)
    lock=dict(sha256={f:sha(P/f) for f in ('PLAN.md','ag112.cpp','calistir.py')},
              ayar=max(d,key=lambda t:t['puan'])['ayar'],geliştirme=sha(P/'GELISTIRME.json'),sinama=[112100,112200],adet=24)
    save('KILIT',lock)
    print('Kilit denetlendi',lock['ayar'],flush=True)
    return lock
def boot(g,seed):
    # Aynı dünyanın bütün adresleri ve bütün kolları birlikte çekilir.
    out={}
    ix=np.random.default_rng(seed).integers(0,24,(10000,24))
    for w,r in g.items():
        out[w]={}
        for m in modes[1:]:
            stats={}
            for k in ['complete','both','hits']:
                diff=np.array([x[k]-y[k] for x,y in zip(r['ana'],r[m])])
                stats[k]=[int(diff.sum()),*np.quantile(diff[ix].sum(1),[.025,.975],method='nearest').tolist()]
            out[w][m]=stats
    return out
def test(lock):
    p=lock['ayar']
    d={}
    for label,start in zip('AB',lock['sinama']):
        g=get(start,lock['adet'],p)
        d[label]=dict(toplam={w:{m:total(r) for m,r in h.items()} for w,h in g.items()},fark=boot(g,start))
        print(label,[d[label]['toplam'][w]['ana']['geçti'] for w in worlds],flush=True)
    d['denetim']={'eslesen_son_durum':48*5*9,'eslesen_karar':48*5*9*192*16*64,'eslesen_ikiz':48*9}
    save('SONUC',d)
    if '--check' in sys.argv:return
    lines=sp.check_output([exe,'112100','1',*map(str,p),'bench'],text=True)
    data=[list(map(float,row)) for row in csv.reader(lines.splitlines())]
    tm={}
    for k in (4,64):
        pairs=[[a,b] for j,i,a,b in data if j==k]
        assert len(pairs)==7
        tm[str(k)]=dict(ms=pairs,tam=st.median(a for a,b in pairs),uyku=st.median(b for a,b in pairs),oran=st.median(a/b for a,b in pairs))
    if not (P/'SURE.json').exists():save('SURE',tm)
    print(tm)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t:
        exe=str(Path(t)/'sim')
        sp.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-pedantic',str(P/'ag112.cpp'),'-o',exe],check=True)
        lock=dev()
        if '--sec' not in sys.argv:test(lock)

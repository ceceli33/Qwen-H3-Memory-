"""QHM 112 ek aktarım. Sabit sinir ağı biçimiyle kaynak çakışması ve iz sönümü."""
import ast, hashlib, json, os, sys
from pathlib import Path
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
SRC=Path(os.environ.get('QHM_111',ROOT.parent/'q111'/'teslim')).resolve()
sys.path.insert(0,str(SRC/'deney'))
import ag111 as ag
if not __debug__:raise RuntimeError('Python -O kullanmayın')
CAL=ROOT/'gecici'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def dump(p,d):p.write_text(json.dumps(d,ensure_ascii=False,sort_keys=True,indent=1,allow_nan=False)+'\n')
def veri(k):
    with np.load(CAL/(k+'.npz'),allow_pickle=False) as f:
        return {i:f[i] for i in (*ag.GOR,'alternatif','sonuc','y','deg','eylem')}
# Ek üreticinin içe aktarma sırasında başka veri kaynakları açmasına gerek yok.
env=dict(np=np,ORIG=ag.izle,GOR=ag.GOR)
ek=read(SRC/'EK_KILIT.json')
assert ek['sha']['ek_ogren.py']==digest(SRC/'ek_ogren.py')
assert read(SRC/'KILIT.json')['sha256']['deney/ag111.py']==digest(SRC/'deney/ag111.py')
for node in ast.parse((SRC/'ek_ogren.py').read_text()).body:
    if isinstance(node,ast.FunctionDef) and node.name in ('cogul','gor_ek'):
        exec(compile(ast.Module([node],type_ignores=[]),'ek_ogren.py','exec'),env)
view=env['gor_ek']
original=env['cogul']
STAGES=('bir_kopya_normal','seyrek_normal','gurultulu_uc_bagimsiz','gurultulu_bir_kopya',
        'gurultulu_seyrek','tam','ikiz','tum_yollar_acik')
# İlk beş çevrede sınanır, son üç çevre teşhis içindir.
REF=ek['kol']['kanit']
PLAN={'referans':('yeg',False,.89,.89),'yeniden':('egitim',False,.89,.89),
      'kaynak':('egitim',True,.89,.89),'sonum':('egitim',False,.94,.76),
      'birlesik':('egitim',True,.94,.76),'ters':('egitim',True,.76,.94)}
def puanli(w,gating,p,n,dal):
    x,c,s=env['ORIG']({k:w[k] for k in ag.GOR},dal)
    T,N=c.shape
    assert N%10==0 and np.array_equal(w['k'][0],np.arange(N)%10)
    idx=np.arange(N); dünya=idx//10
    # Tek bir dünyanın on adresi için üç kaynağın birlikte gözlenme sayısı.
    counted=np.zeros((N//10,3),dtype=np.int32)
    diff=np.zeros_like(counted)
    yes=np.zeros((N,10,3),dtype='f'); no=np.zeros_like(yes)
    cols=[]
    for t in range(T):
        yes*=p
        no*=n
        assert np.all((w['no'][t]>10*t)&(w['no'][t]<=10*t+10))
        for j in (t-2,t-1):
            if j<0:continue
            due=w['varis'][j]
            if gating:
                # Tamamlanan bir önceki turun sonuna kadar ulaşmış işaretler.
                b=(due>10*(t-1))&(due<=10*t)&(w['ek'][j]!=0)&(w['ilk'][j]!=0)
                r=w['yol'][j,b]
                assert np.all(r>=0)
                np.add.at(counted,(dünya[b],r),1)
                np.add.at(diff,(dünya[b],r),(w['ek'][j,b]!=w['ilk'][j,b]).astype(int))
            avail=(due>w['no'][t-1])&(due<=w['no'][t])&(w['sonuc'][j]!=0)
            q=idx[avail]; src=w['yol'][j,q]
            assert np.all(src>=0)
            z=w['sonuc'][j,q,None]*w['alternatif'][j,q]
            yes[q,:,src]+=z>0
            no[q,:,src]+=z<0
        y=yes[idx,c[t]]
        h=no[idx,c[t]]
        if gating:
            # İki model ve eşit önsel. Kopya modelinde hiç ayrışma olmaz.
            # Diğer modelin ayrışma olasılığı tekdüze önselle marjinalleştirilir.
            r=np.where(diff>0,1.,1./(counted+2)).astype('f')[dünya]
            y=y*r; h=h*r
        net=y-h
        cols.append(np.column_stack([np.sort(np.tanh(a),axis=1) for a in (y,h,net)]+[
            np.tanh(net.sum(1)),np.tanh(np.minimum(y,h).sum(1))]))
    return np.concatenate([x,np.asarray(cols,dtype='f')],axis=2),c,s

def fit(name):
    eg,g,p,n=PLAN[name]
    # Ağın eğitim verisi görünür işaretler ile sınırlı.
    z=view(veri(eg))
    ag.gor=view
    ag.izle=original if name in ('referans','yeniden') else lambda w,dal:puanli(w,g,p,n,dal)
    if name=='yeniden':
        assert all(np.array_equal(a,b) for a,b in zip(original(z),puanli(z,False,.89,.89,'cift')))
    a=ag.Sinir('3b','cift')
    train=a.egit(z)
    if name=='referans':
        assert train['orneksayisi']==REF['egitim']['orneksayisi']
        assert abs(train['amac']-REF['egitim']['amac'])<1.e-6
    return a,train

def apply(a,d,name):
    w=view(d)
    h=a.oku(w)
    pred,m,b,_=ag.hatirla(w,h,REF['ayar'],True)
    for u,tail in ((pred,1),(m,10),(b,10),(h[0],1)):
        assert np.isfinite(u).all()
        u=u.reshape(-1,8,10,tail)
        assert np.array_equal(u[:,5],u[:,6])
    # Yeni işaretlerin eski kararları değiştirmemesi.
    w2={k:v.copy() for k,v in w.items()}
    for k in ('ek','sonuc'):
        w2[k][w2['varis']>480]*=-1
    h2=a.oku(w2)
    assert np.array_equal(pred[:48],ag.hatirla(w2,h2,REF['ayar'])[:48])
    scores=ag.puan(d,pred)
    del scores['eylem']  # Değişmeyen duyu politikasının eylemi bellek başarısı değildir.
    rows=ag.tablo(scores)
    for row,label in zip(rows,STAGES):row['ortam']=label
    return rows,scores

def spec():
    return {'kod':digest(Path(__file__)), 'taban':{f:digest(SRC/f) for f in
            ['ek_ogren.py','deney/ag111.py','EK_KILIT.json','KILIT.json']},
            'egitim_ayar':{f:digest(CAL/(f+'.npz')) for f in ('egitim','sec','yeg')},
            'ayar':REF['ayar'],'kollar':PLAN,'tohumlar':{'A':[112700,112723],'B':[112800,112823]}}
def choose():
    z=spec()
    d=veri('sec')
    z['gelistirme']={}
    for name in PLAN:
        a,e=fit(name)
        rows,_=apply(a,d,name)
        z['gelistirme'][name]=dict(egitim=e,sira=ag.sirala(rows),satirlar=rows[:5])
        print(name,ag.sirala(rows),[(r['hasar'],r['cift']) for r in rows[:5]],flush=True)
    z['secim']=max(('kaynak','birlesik','ters'),key=lambda n:z['gelistirme'][n]['sira'])
    return z
def test(lock):
    assert all(lock[k]==json.loads(json.dumps(v)) for k,v in spec().items())
    out={'kilit':digest(P/'AYAR.json'),'aday':lock['secim'],'grup':{}}
    sets={k:veri(k) for k in ('A','B')}
    score={k:{} for k in sets}
    for name in PLAN:
        a,e=fit(name)
        for k,d in sets.items():
            assert d['k'].shape==(64,1920)
            rows,sc=apply(a,d,name)
            score[k][name]=sc
            out['grup'].setdefault(k,{})[name]={'ortam':rows,'gecis':sum(r['gecti'] for r in rows[:5])}
            print(k,name,[(r['hasar'],r['cift']) for r in rows],flush=True)
    rng=np.random.default_rng(112944)
    for k,d in score.items():
        ix=rng.integers(0,24,size=(10000,24))
        for method,base in [('yeniden','referans'),('kaynak','yeniden'),('birlesik','sonum'),
                            ('birlesik','kaynak'),(lock['secim'],'referans')]:
            delta={}
            for i,label in enumerate(STAGES[:5]):
                delta[label]={}
                for metric in ('hasar','cift','dogru'):
                    v=d[method][metric][:,i]-d[base][metric][:,i]
                    ci=np.quantile(v[ix].sum(1),[.025,.975],method='nearest')
                    delta[label][metric]=[int(v.sum()),*map(int,ci)]
            out['grup'][k][method]['fark_'+base]=delta
    return out
if __name__=='__main__':
    action=sys.argv[1]
    if action=='sec':
        result=choose()
        if (P/'AYAR.json').exists():
            assert read(P/'AYAR.json')==json.loads(json.dumps(result))
        else:dump(P/'AYAR.json',result)
    elif action=='sinama':
        result=test(read(P/'AYAR.json'))
        if (P/'SONUC.json').exists():
            assert read(P/'SONUC.json')==result
        else:dump(P/'SONUC.json',result)
    else:raise SystemExit('sec veya sinama')

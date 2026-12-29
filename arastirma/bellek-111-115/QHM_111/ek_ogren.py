"""Aynı mimari yeni geliştirme dağılımında ve çoklu kanıt denetimi."""
from ek import *
import ag111 as mod
import hashlib, json
ORIG=mod.izle
VARS={'eski':'3b','yeni':'3b','yeni2':'2b','kanit':'3b','kanit2':'2b'}
NAMES=['bir_kopya_normal','seyrek_normal','gurultulu_uc_bagimsiz','gurultulu_bir_kopya','gurultulu_seyrek','tam','ikiz','tum_yollar_acik']
def cogul(w,dal='cift'):
    x,c,s=ORIG({k:w[k] for k in GOR},dal)
    T,N=c.shape
    pp=np.zeros((N,10,3),np.float32); nn=np.zeros_like(pp)
    out=[];ii=np.arange(N)
    for t in range(T):
        pp*=.89;nn*=.89
        for j in (t-2,t-1):
            if j<0:continue
            due=w['varis'][j]
            ind=(due>w['no'][t-1])&(due<=w['no'][t])&(w['sonuc'][j]!=0)
            ids=ii[ind];l=w['yol'][j,ids]
            assert np.all(l>=0)
            # Varışta ilk işarete göre ayrışan adayların her biri kendi izini bir kez alır.
            # Her yol için aynı olay bir oy olarak kalır.
            val=w['sonuc'][j,ids,None]*w['alternatif'][j,ids,:]
            pp[ids,:,l]+=(val>0)
            nn[ids,:,l]+=(val<0)
        a=pp[ii,c[t]];b=nn[ii,c[t]]
        net=a-b
        out.append(np.column_stack([np.sort(np.tanh(u),axis=1) for u in (a,b,net)]+[np.tanh(net.sum(1)),np.tanh(np.minimum(a,b).sum(1))]))
    return np.concatenate([x,np.array(out,dtype='f')],axis=2),c,s
def gor_ek(d):return {k:d[k] for k in (*GOR,'alternatif','sonuc')}
# Genişletilmiş sarmalayıcı da yalnızca ürünün kendi istediği, ulaşmış ek işareti gözler.
def kur(n,eg,d):
    if n.startswith('kanit'):
        mod.izle=cogul; mod.gor=gor_ek
    else: mod.izle=ORIG;mod.gor=gor
    a=Sinir(VARS[n],'cift')
    e=a.egit(eg)
    w=mod.gor(d)
    h=a.oku(w)
    return w,h,e,a
def ayarla(n):
    d=oku('ysec')
    w,h,e,a=kur(n,oku('yeg'),d)
    eniyi=None
    for params in itertools.product([.18,.33,.5],[.4,.9,1.4,1.9,2.4,2.9,3.4,4.],[0.,.45,1.1]):
        sc=tablo(puan(d,hatirla(w,h,params)))
        z=(sirala(sc),params,sc)
        if eniyi is None or eniyi[0]<z[0]:eniyi=z
    print(n,eniyi[:2],[(j['hasar'],j['cift']) for j in eniyi[2]],flush=True)
    return {'ayar':eniyi[1],'sira':eniyi[0],'egitim':e}
def kayn():
    return {k:hashlib.sha256((BASE/k).read_bytes()).hexdigest() for k in ('ek_ogren.py','ek_veri.py','ek.py','EK_PLAN.md','KILIT.json')}
if __name__=='__main__':
    ay=yontemler()
    if sys.argv[1]=='egitim':
        assert not (BASE/'EK_KILIT.json').exists()
        import concurrent.futures as cf
        names=list(VARS)[1:]
        with cf.ProcessPoolExecutor(2) as ex:z=dict(zip(names,ex.map(ayarla,names)))
        z['eski']=dict(ayar=ay['uzay'])
        save(BASE/'EK_KILIT.json',dict(kol=z,sha=kayn()))
    elif sys.argv[1]=='son':
        info=json.loads((BASE/'EK_KILIT.json').read_text())
        assert info['sha']==kayn()
        d=oku('yson')
        o={};allp={}
        for n in ['t170',*VARS]:
            if n=='t170':an=d['temel']
            else:
                w,h,e,a=kur(n,oku('egitim' if n=='eski' else 'yeg'),d)
                q0=info['kol'][n]['ayar']
                an=hatirla(w,h,q0)
                w2={k:v.copy() for k,v in w.items()}
                for k in ('sonuc','ek'):
                    if k in w2:w2[k][w2['varis']>480]*=-1
                assert np.array_equal(an[:48],hatirla(w2,a.oku(w2),q0)[:48])
            ikiz(an)
            pu=puan(d,an)
            rows=tablo(pu)
            for j,row in enumerate(rows):row['ortam']=NAMES[j]
            allp[n]=pu;o[n]=dict(ortam=rows)
            print(n,[(k['hasar'],k['cift']) for k in rows],flush=True)
        rng=np.random.default_rng(111700)
        ix=rng.integers(0,24,size=(10000,24))
        for n in allp:
            f={}
            for i,name in enumerate(NAMES):
                f[name]={}
                for k in ('hasar','cift','dogru'):
                    v=allp[n][k][:,i]-allp['eski'][k][:,i]
                    ar=np.quantile(v[ix].sum(1),[.025,.975],method='nearest')
                    f[name][k]=[int(v.sum()),*map(int,ar)]
            o[n]['eski_fark']=f
        save(BASE/'EK_SON.json',o)


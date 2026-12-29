from sec111 import *
import hashlib
import time
def save(p,j):
    p.write_text(json.dumps(j,ensure_ascii=False,sort_keys=True,indent=1,allow_nan=False)+'\n')
def kimlik():
    files=sorted(K.glob('*.py'))+[K.parent/'PLAN.md']
    return {str(f.relative_to(K.parent)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
def kilitle():
    t=K.parent/'KILIT.json'
    assert not t.exists()
    kay={n:json.loads((OUT/(n+'.json')).read_text()) for n in KOLLAR}
    save(t,dict(ayarlar={n:v['ayar'] for n,v in kay.items()},sha256=kimlik(),kume=['A','B']))
    save(K.parent/'GELISTIRME.json',kay)
def yontemler():
    k=json.loads((K.parent/'KILIT.json').read_text())
    assert k['sha256']==kimlik()
    return k['ayarlar']
def ikiz(a):
    x=a.reshape(-1,8,10)
    assert np.array_equal(x[:,5],x[:,6])
def satir(oku_son,m,b,g):
    ikiz(oku_son)
    for a in [m,b]:
        a=a.reshape(-1,8,10,10)
        assert np.array_equal(a[:,5],a[:,6])
    assert np.isfinite(m).all() and np.isfinite(b).all()
    return int(g.sum())
def bir(name):
    sec=yontemler()
    eg=oku('egitim')
    ag=Sinir(*KOLLAR[name]); d0=ag.egit(eg)
    ayar=sec[name]
    for tag in ('A','B'):
        d=oku(tag)
        w=gor(d)
        st=time.perf_counter()
        h=ag.oku(w)
        # Son 16 turda bekleyen yanıt ve girişleri boz. Eski kararlar değişmemeli.
        if name=='uzay':
            w2={k:v.copy() for k,v in w.items()}
            for key in ['ek','ilk']:w2[key][48:]*=-1
            w2['c'][48:]=(w2['c'][48:]+2)%10
            # Sonucu 48. turdan sonraya kalanlar da geçmiş kararı değiştiremez.
            w2['ek'][w2['varis']>480]*=-1
            h2=ag.oku(w2)
            assert np.array_equal(h[0][:48],h2[0][:48])
            assert np.array_equal(hatirla(w,h,ayar)[:48],hatirla(w2,h2,ayar)[:48])
            net=puan(d,d['temel'])
            np.savez(OUT/(tag+'_t170.npz'),**net)
        opt={name:ayar}
        if name=='uzay': opt.update(canli=[*ayar[:2],.45],sabit=[*ayar[:2],0.])
        for key,x in opt.items():
            an,m,b,g=hatirla(w,h,x,True)
            gecen=time.perf_counter()-st
            upt=satir(an,m,b,g)
            pu=puan(d,an)
            assert (pu['hasar'][:,6]>=pu['cift'][:,5]).all()
            assert (pu['hasar'][:,5]>=pu['cift'][:,6]).all()
            np.savez(OUT/(tag+'_'+key+'.npz'),**pu)
            adimlar=dict(ayar=x,ogrenim=d0,yerel_guncelleme=upt,
                         gorulen_ayirici_ek=h[2],ikiz=24,gecmis_kontrolu=name=='uzay')
            if key==name:adimlar['okuma_sn']=gecen
            save(OUT/(tag+'_'+key+'.json'),adimlar)
        print(tag,name,flush=True)
def derle(tag):
    adlar=['t170',*KOLLAR,'canli','sabit']
    sonuc={n:oku(tag+'_'+n) for n in adlar}
    t={n:tablo(v) for n,v in sonuc.items()}
    a={}
    for n in adlar:
        if n!='t170':a[n]=json.loads((OUT/(tag+'_'+n+'.json')).read_text())
        assert (sonuc[n]['eylem']==sonuc['t170']['eylem']).all()
    s={}
    for n in adlar:
        s[n]=dict(gecen=sum(v['gecti'] for v in t[n][:6]),**{k:sum(v[k] for v in t[n][:6]) for k in ('cift','hasar','son_hasar','dogru','eylem')})
    ids=np.random.default_rng(8111).integers(0,24,size=(10000,24))
    f={}
    for n in adlar:
        if n=='uzay':continue
        f[n]={}
        for grup,rng in [('alti',slice(0,6)),('bes',slice(0,5)),('tek_kopya',slice(3,4)),('seyrek',slice(4,5)),('tam',slice(5,6)),('tek_acik',slice(7,8))]:
            kars={}
            for k in ('hasar','cift','dogru'):
                diff=(sonuc['uzay'][k][:,rng]-sonuc[n][k][:,rng]).sum(1)
                lo,hi=np.quantile(diff[ids].sum(1),[.025,.975],method='nearest')
                kars[k]=[int(diff.sum()),int(lo),int(hi)]
            f[n][grup]=kars
    return dict(toplam=s,ortam=t,denetim=a,esli=f)
if __name__=='__main__':
    if sys.argv[1]=='kilit':kilitle()
    elif sys.argv[1]=='hesap':
        import concurrent.futures as cf
        with cf.ProcessPoolExecutor(3) as ex:list(ex.map(bir,KOLLAR))
        save(K.parent/'SONUC.json',{t:derle(t) for t in ('A','B')})


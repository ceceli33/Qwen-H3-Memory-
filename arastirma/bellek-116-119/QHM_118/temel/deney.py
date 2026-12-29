"""On sınamanın kodu. Oyuncu yalnız çözülen izler ve yaşadığı geri bildirimi alır."""
from kopru import (P,np,y,duyu,kafes,bellek,ogren,oku_dka,sor,dogrula_ornek,sha,ac,tamamla)
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from functools import lru_cache
import sys,json,subprocess
import red

YONTEM=('birlesik','ag','sabit','tam','rastgele','basit','uyarlanir','korumasiz','denk_basit','denk_rastgele')
@lru_cache(None)
def secici():
    return y.teach(range(117300,117340))

def akis(h,b=4,f=3):
    x,d=duyu.akis(h,b,f)
    v=x.transpose(1,0,2).reshape(243,56)
    assert np.array_equal(bellek.RelativeRing.load(d).rows()[2],v[-126:]) if f==3 else True
    return v,d

def hedef(seed):
    # Rastgele işaretler, duyusal yönlendirme prototiplerinden ve ağdan bağımsızdır.
    return np.random.default_rng([seed,90]).choice([-1,1],243)

def kontrol(v):
    r=duyu.yon(v)
    return int((r==np.arange(243)%27).sum())

def kos(v,ilk,deney,seed,m):
    # Her evreyi kendi içinde karıştır. Konumdan veya zaman adımından bölge çıkarılamaz.
    r=np.random.default_rng([seed,1143])
    a=r.permutation(108);b=r.permutation(135)
    return ogren(v[np.r_[a,b+108]],ilk[a],deney[b],secici(),m,seed+30000)

def puan(v,net,t,log):
    out=sor(net,v)
    k=out==t
    ans=dict(log)
    ans.update(eski=int(k[:108].sum()),yeni=int(k[108:].sum()),
               atilan=int(k[:117].sum()),atilan_yeni=int(k[108:117].sum()),kalan=int(k[117:].sum()),
               toplam_model=len(net))
    return ans

def tum(seed,h,kol=YONTEM,bit=4,rapor=None):
    t=hedef(seed);v,d=akis(h,bit)
    if rapor is None:rapor=t[108:].copy()
    res={}
    balanced=all((np.bincount(duyu.yon(x),minlength=27)==n).all() for x,n in [(v[:108],4),(v[108:],5)])
    for m in kol:
        if not balanced:
            # Dengesiz yönlendirmede tek bir zor dünyayı bile paydadan çıkarma.
            res[m]=dict(ek=0,buyuyen=0,eski_kayip=0,eski_once=0,bayt=0,degisim=0,
                sayisal_geri=0,uyuyan=0,eski=0,yeni=0,atilan=0,atilan_yeni=0,kalan=0,toplam_model=0)
            if m=='birlesik':res[m]['yanlis_es']=0
            continue
        net,log=kos(v,t[:108].copy(),rapor.copy(),seed,m)
        a=puan(v,net,t,log)
        if bit==4:assert np.array_equal(oku_dka(net,d),sor(net,v[117:]))
        if m=='birlesik':
            # Yanlış olayla eşlenen işaret denetimi. Aynı bölgenin başka olayını sor.
            wrong=v.reshape(9,27,56).copy()
            wrong[4:]=np.roll(wrong[4:],1,axis=0)
            a['yanlis_es']=int((sor(net,wrong.reshape(243,56))[108:]==t[108:]).sum())
            order=np.random.default_rng([seed,192]).permutation(243)
            assert np.array_equal(sor(net,v[order]),sor(net,v)[order])
        res[m]=a
    return dict(tohum=seed,yon=kontrol(v),bayt=len(d),kollar=res,ret=int(not balanced))

def topla(rows):
    kind=list(rows[0]['kollar'])
    k={a:{b:sum(q['kollar'][a][b] for q in rows) for b in rows[0]['kollar'][a]} for a in kind}
    return dict(dunya=len(rows),ret=sum(q["ret"] for q in rows),yon=sum(q['yon'] for q in rows),eski=108*len(rows),
                yeni=135*len(rows),dis=117*len(rows),ic=126*len(rows),kollar=k)

def bir(seed):
    return tum(seed,duyu.ham(seed))

def ana(seeds):
    with ProcessPoolExecutor(4) as pool:
        rows=list(pool.map(bir,seeds))
    z=topla(rows);ci={}
    n=len(rows)
    draws=np.random.default_rng([seeds[0],177]).integers(n,size=(5000,n))
    for m in YONTEM[1:]:
        delta=np.array([d['kollar']['birlesik']['yeni']-d['kollar'][m]['yeni'] for d in rows])*100/135
        ci[m]=np.round([delta.mean(),*np.quantile(delta[draws].mean(1),(.025,.975))],5).tolist()
    k=z['kollar'];a=k['birlesik']
    assert all(k[m]['ek']==a['ek'] for m in ('denk_basit','denk_rastgele'))
    flags=dict(okuma=z['yon']==n*243 and a['degisim']>0 and a['ek']>0,
               koruma=a['eski_once']==a['eski']==n*108 and a['eski_kayip']==0,
               yeni=a['yeni']>=.85*n*135 and a['atilan_yeni']>=.85*n*9,
               sabit=ci['sabit'][1]>0 and a['ek']<108*n,
               secim=all(ci[m][1]>0 for m in ('denk_basit','denk_rastgele')),
               basit_kural=ci['uyarlanir'][1]>0 and a['ek']<=k['uyarlanir']['ek'])
    if z['ret']:flags={m:False for m in flags}
    return dict(ozet=z,fark=ci,karar=flags,dunyalar=rows)

def boyut(seed):
    h=duyu.ham(seed)
    a={}
    for b in (2,4,8):
        d=tum(seed,h,kol=('birlesik','sabit','tam'),bit=b)
        v,_=akis(h,b)
        d['kare']=float(np.square(v-h.transpose(1,0,2).reshape(-1,56)).sum(dtype=np.float64))
        a[str(b)]=d
    return a

def duyular(seed):
    h=duyu.ham(seed);t=hedef(seed)
    v,d=akis(h)
    if not all((np.bincount(duyu.yon(x),minlength=27)==n).all() for x,n in [(v[:108],4),(v[108:],5)]):
        base=dict(yon=0,dis=0,ic=0,eski=0,yeni=0)
        zz={k:dict(base) for k in ('tam','0.03','0.1','gorsel','ses')}
        for k in ('gorsel','ses'):
            for a in ('_halka','_kesin','_sapma'):
                zz[k+a]=dict(base,dis_tamamlama=0,ic_tamamlama=0,ic_dogru_ozet=0)
        zz['ret']=1
        return zz
    net,_=kos(v,t[:108],t[108:],seed,'birlesik')
    def say(x):
        ok=sor(net,x)==t
        return dict(yon=kontrol(x),dis=int(ok[:117].sum()),ic=int(ok[117:].sum()),
                    eski=int(ok[:108].sum()),yeni=int(ok[108:].sum()))
    z={'tam':say(v),'ret':0}
    rng=np.random.default_rng([seed,847])
    for noise in (.03,.10):
        # Test sırasında duyusal özelliklerde sapma, ham piksel gürültüsü değil.
        hx=np.clip(h+rng.normal(0,noise,h.shape),-1,1).astype('f')
        z[str(noise)]=say(akis(hx)[0])
        if noise==.03:xn=[akis(hx,4,f)[0] for f in [1,2]]
    bank=bellek.RelativeRing.load(d)
    for j,name in enumerate(('gorsel','ses')):
        x,_=akis(h,4,1<<j);z[name]=say(x)
        s=slice(0,24) if j==0 else slice(24,56)
        u=slice(24,56) if j==0 else slice(0,24)
        filled=x.copy();oks=np.zeros(len(x),bool)
        for i,row in enumerate(x):
            ret=bank.recall(row[s],'image' if j==0 else 'audio')
            if ret is not None:
                oks[i]=True
                filled[i,u]=ret[1]
        a=say(filled)
        a.update(dis_tamamlama=int(oks[:117].sum()),ic_tamamlama=int(oks[117:].sum()))
        a['ic_dogru_ozet']=int((oks[117:]&(filled[117:,u]==v[117:,u]).all(1)).sum())
        z[name+'_halka']=a
        for l,w in [('kesin',x),('sapma',xn[j])]:
            xf,maske=tamamla(bank,w,'image' if j==0 else 'audio')
            a=say(xf)
            a.update(dis_tamamlama=int(maske[:117].sum()),ic_tamamlama=int(maske[117:].sum()))
            a['ic_dogru_ozet']=int((maske[117:]&(xf[117:,u]==v[117:,u]).all(1)).sum())
            z[name+'_'+l]=a
    return z

def saldiri(seed):
    h=duyu.ham(seed);t=hedef(seed)
    y0=t[108:];r=np.random.default_rng([seed,487])
    fake=y0*np.where(r.random(135)<.25,-1,1)
    tanik=[y0*np.where(r.random(135)<.1,-1,1) for _ in range(2)]
    oy=y.sign(fake+tanik[0]+tanik[1])
    noise=fake*y0
    esit=y.sign(fake+y0*r.permutation(noise)+y0*r.permutation(noise))
    out={}
    for k,u in [('temiz',y0),('kopya',fake),('esit',esit),('ayri',oy)]:
        # Kopya üç kez aynı raporu verir, çoğunluk yine aynıdır.
        out[k]=tum(seed,h,kol=('birlesik','ag','uyarlanir'),rapor=u)
        out[k]['yanlis_rapor']=int((u!=y0).sum())
    # Eski olayların kendileri beş tur daha geliyor. Aynı ipucu için büyümenin gerekmediği bilinir.
    tekrar=np.arange(5)%4
    h[:,4:]=h[:,tekrar].copy()
    old=t[:108]
    current=old.reshape(4,27)[tekrar].reshape(-1)
    v,_=akis(h)
    for k,u in [('durgun',current),('sahte',current*np.where(r.random(135)<.25,-1,1))]:
        d={}
        for m in ('birlesik','ag','uyarlanir','korumasiz'):
            if not all((np.bincount(duyu.yon(x),minlength=27)==n).all() for x,n in [(v[:108],4),(v[108:],5)]):
                d[m]=dict(ek=0,buyuyen=0,eski_kayip=0,eski_once=0,bayt=0,degisim=0,sayisal_geri=0,
                          uyuyan=0,eski=0,yeni=0,atilan=0,atilan_yeni=0,kalan=0,toplam_model=0)
                continue
            net,log=kos(v,old,u,seed,m)
            d[m]=puan(v,net,np.r_[old,current],log)
        out[k]=dict(kollar=d,yon=kontrol(v),ret=int(d['birlesik']['bayt']==0),yanlis_rapor=int((u!=current).sum()))
    return out

def toplam(rows):
    if isinstance(rows[0],dict):return {k:toplam([r[k] for r in rows]) for k in rows[0]}
    return sum(rows)

def paneller(num):
    setup={6:(boyut,177200,8),7:(duyular,177300,8),9:(saldiri,177500,8)}
    func,start,n=setup[num]
    with ProcessPoolExecutor(4) as pool:
        rows=list(pool.map(func,range(start,start+2*n)))
    panels={}
    for g,rs in [('A',rows[:n]),('B',rows[n:])]:
        if num==6:
            rr={}
            for b in ('2','4','8'):
                qq=[v[b] for v in rs]
                rr[b]=topla(qq)
                rr[b].update(bayt=qq[0]['bayt'],rmse=round(float((sum(x['kare'] for x in qq)/(n*243*56))**.5),7))
        elif num==9:
            rr={k:dict(kollar=toplam([v[k]['kollar'] for v in rs]),
                       ret=sum(v[k]['ret'] for v in rs),yanlis_rapor=sum(v[k]['yanlis_rapor'] for v in rs)) for k in rs[0]}
        else:rr=toplam(rs)
        panels[g]=rr
    return dict(oturum=num,dunya=n,gruplar=panels)

def sinir(seed):
    h=duyu.ham(seed)
    return red.sinama(h,akis(h)[1])

def ornek(folder,seed):
    # İki özel örnek dosyası. Ham ses, fotoğraf, görev hedefi ve örnek etiketi saklanmaz.
    h=duyu.ham(seed);v,d=akis(h);t=hedef(seed)
    net,log=kos(v,t[:108],t[108:],seed,'birlesik')
    path=folder/'ornek';path.mkdir()
    (path/'ag.b3d').write_bytes(net);(path/'olay.avb').write_bytes(d)
    return dict(oturum=3,tohum=seed,ornek=dogrula_ornek(path),puan=puan(v,net,t,log),
                tum_sha=sha(sor(net,v).astype('i1').tobytes()),yon=kontrol(v))

def yeniden(folder):
    prev=json.loads((folder/'03.json').read_text())
    z=folder/'ornek'
    r=json.loads(subprocess.check_output([sys.executable,'-B',str(P/'kopru.py'),str(z)]))
    assert r==prev['ornek']
    net=(z/'ag.b3d').read_bytes();data=(z/'olay.avb').read_bytes()
    seed=prev['tohum']
    v,d=akis(duyu.ham(seed));assert data==d
    assert sha(sor(net,v).astype('i1').tobytes())==prev['tum_sha']
    def yasak(*args,**kwargs):raise AssertionError('Üretici veya eğitim çağrıldı')
    duyu._prototip=duyu._desen=duyu.ham=kafes.egit=y.teach=y.extend=y.fit=y.world=y.batch=y.trial=y.start=y.signal=y.evaluate=y.main=y.sign=yasak
    test=oku_dka(net,data)
    r2=bellek.RelativeRing(4,126,(.65,.65))
    order=np.random.default_rng(177600).permutation(126)
    x=v[117:]
    for i,j in enumerate(order):r2.put(x[j],i+512)
    assert np.array_equal(oku_dka(net,r2.dump()),test[order])
    assert np.array_equal(sor(net,v)[117:],test)
    # Yeniden eğitim yok. Dahili ağ ve dış dosyanın boyutlarını ayrı doğrula.
    count=0
    for i in range(len(net)):
        bad=bytearray(net);bad[i]^=1
        try:ac(bytes(bad))
        except ValueError:count+=1
    assert count==len(net)
    return dict(oturum=10,ornek=r,ag=kafes.dogrula(ac(net)[0]),bozuk_ret=count,
        yeniden_uretim=243,etiketsiz=126,siradan_bagimsiz=126,
        tum_sha=prev['tum_sha'],model_halka_bayt=len(data)+len(net))

def run(i,folder):
    if i==1:
        assert y.main(7)==json.loads((P/'temel/07.json').read_text())
        assert sha((P/'temel/bellek.py').read_bytes())=='d76dc905b8aadf2f30339c6f154bd4c99f8c773814bee7a23abd5fed4e2604e5'
        assert sha((P/'temel/yerel117.py').read_bytes())=='3a2751f6935cbde12f36bb372339597ce523adef2c7742d7fd296c94e2279745'
        return dict(oturum=1,tekrar=True,secici_sha=sha(secici().astype('<f8').tobytes()),bolge=27,ilk_bag=135,tavan=243)
    if i==2:
        h=duyu.ham(177010)
        v,d=akis(h)
        rows=bellek.RelativeRing.load(d)
        return dict(oturum=2,yuva=rows.cap,yazilan=rows.total,yon=kontrol(v),bayt=len(d),
                    ilk_son=rows.rows()[0][[0,-1]].tolist(),tampon=v.nbytes,
                    pilot=tum(177010,h))
    if i==3:return ornek(folder,177011)
    if i in (4,5):
        start={4:177100,5:177150}[i]
        return dict(oturum=i,grup='A' if i==4 else 'B',**ana(range(start,start+24)))
    if i in (6,7,9):return paneller(i)
    if i==8:
        with ProcessPoolExecutor(2) as pool:
            rows=list(pool.map(sinir,[177400,177401]))
        return dict(oturum=8,gruplar=dict(A=rows[0],B=rows[1]))
    if i==10:return yeniden(folder)
    raise ValueError(i)
if __name__=='__main__':
    print(json.dumps(run(int(sys.argv[1]),Path(sys.argv[2])),allow_nan=False,ensure_ascii=False))

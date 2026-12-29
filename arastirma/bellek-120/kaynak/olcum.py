"""Gerçek etiket yalnız puanlayıcıda. Her aday aynı işaretleri aynı sırada alır."""
from collections import Counter
from ag import Ag,KIP,np,n,y,sinir
from ortam import hazirla,akis
from hashlib import sha256

def sha(data):return sha256(data).hexdigest()
def adim(net,h0,old,label,f):
    p=net.tahmin()
    on=p==label
    prev=net.m[:,5:].copy()
    before=net.w.copy()
    info=net.adim(f.copy())
    son=net.tahmin()==label
    olderr=n(y.sign((h0@net.w[...,None])[...,0])!=old)
    assert not olderr and np.isfinite(net.w).all()
    assert info['ek']==n(prev)+info['ac']-info['kapat']
    assert not np.any(net.w[~net.m]) and not np.any(net.kalici&~net.m[:,5:])
    sil=(prev&~net.m[:,5:]).any(1)[:,None]
    assert not np.any(net.w[~net.m])
    return dict(**info,dogru=n(on),son_dogru=n(son),duzelen=n(~on&son),bozulan=n(on&~son),
        bolge_geri=n(sil),geri_iyi=n(sil&~on&son),geri_kotu=n(sil&on&~son),
        yaz=n((before!=net.w).any(1)),eski_kayip=olderr,eski=135,deneme=108,rapor=n(f))

def karma(seed,Y):
    stages=[]
    for mode in ('ana','seyrek','kopya','hizli','durgun'):
        a,b=akis(seed,Y,mode)
        if mode=='durgun':b[4:44,:4,:]=0
        stages.append((a,b))
    return tuple(np.concatenate(x) for x in zip(*stages))

def ozet(rows):
    return {k:sum(r[k] for r in rows) for k in rows[0]}

def dunya(seed,scene='ana',T=48,modes=KIP):
    a=hazirla(seed)
    X,h0,old,Y=a[:5],*a[5:]
    truth,feedback=akis(seed,Y,scene,T)
    nets={k:Ag(*X,k) for k in modes}
    top={k:Counter() for k in modes}
    ham=nets['tam'].tahmin()
    oy=np.zeros_like(ham)
    oy_ok=0
    ok_oy=0
    es={k:0 for k in modes}
    maske={k:0 for k in modes}
    for i,(label,f) in enumerate(zip(truth,feedback)):
        oy_ok+=n(ham==label)
        ok_oy+=n(ham!=nets['tam'].tahmin())
        oy=sinir(oy+f)
        ham=np.where(oy==0,ham,np.sign(oy)).astype('i1')
        for k,net in nets.items():
            r=adim(net,h0,old,label,f)
            r['once']=r['dogru'] if i<12 else 0
            r['gec_ac']=r['ac'] if i>=12 else 0
            r['gec_kapat']=r['kapat'] if i>=12 else 0
            r['son_12']=r['dogru'] if i>=T-12 else 0
            if scene=='seyrek' and i==36:r['donus']=r['dogru']
            if scene=='kopya' and i in (18,22,26):r['t'+str(i)]=r['dogru']
            top[k].update(r)
            if k!='tam':
                es[k]+=n(nets['tam'].tahmin()!=net.tahmin())
                maske[k]+=n(nets['tam'].m!=net.m)
        if 'tara' in nets:
            assert nets['tam'].kaydet()[17:]==nets['tara'].kaydet()[17:]
            assert nets['tam'].t==nets['tara'].t
        if (i+1)%12==0:
            for k,v in nets.items():
                blob=v.kaydet();nets[k]=Ag.ac(blob)
                assert nets[k].kaydet()==blob
    for k,v in nets.items():
        r=top[k]
        r.update(son_ek=n(v.m[:,5:]),son_bayt=len(v.ag_bayt()),maske_fark=maske[k],tahmin_fark=es[k])
        assert r['ac']-r['kapat']==r['son_ek'] and r['dogru']+r['duzelen']-r['bozulan']==r['son_dogru']
    return dict(tohum=seed,oy=oy_ok,oy_fark=ok_oy,kollar=top)

def seri(seed,N,scene='ana',T=48,modes=KIP):
    assert modes[0]=='tam'
    rows=[dunya(seed+i,scene,T,modes) for i in range(N)]
    toplam={k:ozet([r['kollar'][k] for r in rows]) for k in modes}
    draw=np.random.default_rng([seed,511]).integers(N,size=(5000,N))
    ci={}
    for k in [*modes,'oy']:
        delta=np.array([r['kollar']['tam']['dogru']-(r['oy'] if k=='oy' else r['kollar'][k]['dogru']) for r in rows])*100/(108*T)
        ci[k]=[float(delta.mean()),*np.quantile(delta[draw].mean(1),[.025,.975]).tolist()]
    d=toplam['tam']
    return dict(akim=scene,T=T,N=N,dunyalar=rows,toplam=toplam,fark=ci,oy=sum(r['oy'] for r in rows),
      oy_fark=sum(r['oy_fark'] for r in rows),oran=100*d['dogru']/d['deneme'])

def karar(g):
    a=g['toplam']['tam'];b=g['toplam']['tara'];ci=g['fark']
    return dict(isabet=g['oran']>=85,eski=a['eski_kayip']==0,
        hesap=a['cozum']<b['cozum'] and b['maske_fark']==b['tahmin_fark']==0,
        sabit=ci['sabit'][1]>0,son=ci['son'][1]>0,basit_yakin=ci['basit'][1]>-1)

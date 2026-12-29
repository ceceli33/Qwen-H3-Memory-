"""Öğrenici dışındaki dünya, eşli karşılaştırmalar ve sayımlar."""
import json
from pathlib import Path
import dunya118 as b
from yerel import np, y, kafes, bellek, girdi, sor, oku_dka, ac, guard, apply_local, ask, open_net
P=Path(__file__).resolve().parent
CO=json.loads((P/'ornek118/02.json').read_text())['sonuc']['yerel']['katsayi']
def n(x):return int(np.sum(x))
def sample(seed,scene='ana'):
    q=b.World(seed)
    order=np.argsort(q.keys,axis=1)
    q.keys=np.take_along_axis(q.keys,order,axis=1)
    for name in ('initial','labels'):
        setattr(q,name,np.take_along_axis(getattr(q,name),order,axis=1))
    q.a=np.take_along_axis(q.a,order[:,:,None],axis=1)
    assert np.array_equal(q.keys[:,-4:],np.arange(135,243).reshape(4,27).T)
    truth=q.labels[:,4:].copy()
    if scene=='sahte':truth=q.initial[:,4:].copy()
    rng=np.random.default_rng([seed,1234])
    def report(prob):
        ans=truth*np.where(rng.random(truth.shape)<prob,-1,1)
        ans[:,0]=truth[:,0]
        return ans
    f=report(.25)
    if scene=='durgun':f=report(0.)
    r,s=report(.10),report(.10)
    if scene in ('temiz','durgun'):r,s=report(0),report(0)
    elif scene=='kopya':r,s=f.copy(),f.copy()
    pool=b.Pool(q,f,[]);idx=pool.choose(CO)
    first,_=pool.emit(q,idx)
    v,c,m,w=open_net(first)
    G=guard(q.a[:,:5],w)
    bank=bellek.RelativeRing.load(q.bank)
    recent=bank.rows()[2][-108:].reshape(4,27,56).transpose(1,0,2)
    code=np.frombuffer(bellek.encode(recent.ravel(),4),'u1').reshape(27,4,28).copy()
    assert np.array_equal(bellek.decode(code.tobytes(),4).reshape(27,4,56),q.x[q.keys[:,5:]])
    return q,first,G,code,truth,f,r,s,idx

def count(net,q,t,original):
    pre=sor(net,q.x)[q.keys]
    early=(original[:,:4]==q.labels[:,:4])
    late=original[:,4]==t[:,0]
    ok=pre[:,5:]==t[:,1:]
    start=original[:,5:]==t[:,1:]
    return dict(dogru=n(ok),duzelen=n(ok&~start),bozulan=n(~ok&start),
       korunan_dogru=n(early),eski_kayip=n(early&(pre[:,:4]!=q.labels[:,:4])),
       gec_dogru=n(late),gec_kayip=n(late&(pre[:,4]!=t[:,0])),
       eski_degisim=n(pre[:,:5]!=original[:,:5]),gec_degisim=n(pre[:,4]!=original[:,4]),
       ek=kafes.dogrula(ac(net)[0])['ek'],bayt=len(net))

def run_once(seed,scene='ana',save=None):
    q,initial,G,code,t,f,r,s,idx=sample(seed,scene)
    prior=sor(initial,q.x)[q.keys]
    base=f[:,1:];r1=r[:,1:];r2=s[:,1:]
    goal,cost=ask(base,r1,r2,'sec',seed)
    random,cost2=ask(base,r1,r2,'rastgele',seed)
    assert cost==cost2 and np.array_equal(goal,ask(base,r1,r2,'tum',seed)[0])
    # Bu karşılaştırma kolu özellikle önceki ağırlıkları ve tüm geçmişi kullanıyor.
    full=b.Pool(q,f,[r,s])
    ref,_=full.emit(q,full.choose(CO,'kural',idx))
    rows={}
    for name,net in [('ilk',initial),('tam',ref)]:
        rows[name]=count(net,q,t,prior)
    evaluated={}
    for mode in ('yerel','tek','kapat','acik','tarama','rastgele'):
        net,info=apply_local(initial,G,code,random if mode=='rastgele' else goal,'yerel' if mode=='rastgele' else mode)
        evaluated[mode]=net
        rows[mode]={**count(net,q,t,prior),**info}
        assert rows[mode]['ek']==rows['ilk']['ek']+info['ac']-info['kapat']
    assert evaluated['yerel']==evaluated['tarama']
    assert all(v['dogru']==rows['ilk']['dogru']+v['duzelen']-v['bozulan'] for v in rows.values())
    # Sadece değerlendirici sonraki gerçek hedefi bilir.
    if save:
        save.mkdir()
        for name,arr in [('yon',G),('kod',code),('hedef',goal)]:
            np.save(save/(name+'.npy'),arr,allow_pickle=False)
        for name,data in [('ilk.b3d',initial),('yerel.b3d',evaluated['yerel']),('olay.avb',q.bank)]:
            (save/name).write_bytes(data)
    return dict(tohum=seed,kollar=rows,ucuncu=cost,ucuncu_tam=108,
          sec_oy=n(goal==t[:,1:]),rastgele_oy=n(random==t[:,1:]),kod=code.nbytes,
          yon=G.nbytes,son_108_dogrulandi=True)

def series(seed,N,scene='ana',save=None):
    rows=[run_once(seed+i,scene,save if i==0 else None) for i in range(N)]
    total={name:{field:sum(x['kollar'][name][field] for x in rows) for field in a} for name,a in rows[0]['kollar'].items()}
    draws=np.random.default_rng([seed,914]).integers(N,size=(5000,N));ci={}
    for name in total:
        v=np.array([x['kollar']['yerel']['dogru']-x['kollar'][name]['dogru'] for x in rows])*100/108
        ci[name]=[float(v.mean()),*np.quantile(v[draws].mean(1),[.025,.975]).tolist()]
    n3=sum(x['ucuncu'] for x in rows)
    return dict(tohum=seed,dunya=N,deneme=N*108,kosul=scene,ucuncu=n3,ucuncu_tavan=108*N,
     sec_oy=sum(x['sec_oy'] for x in rows),rastgele_oy=sum(x['rastgele_oy'] for x in rows),
     toplam=total,aralik=ci,dunyalar=rows)

def retention(seed,N):
    """Yerel prova. Ayırt edici olayda işaretli fayda, etkisiz kalan ek bağlarda geri çekme."""
    from yerel import decode_recent,paket
    totals={}
    for k in range(seed,seed+N):
        q,first,G,code,t,f,r,s,idx=sample(k)
        v,c,m,w=open_net(first)
        h=decode_recent(v,c,code)
        D=G[:,:20].reshape(-1,5,4).astype(float)
        effect=h[:,:,:5]@D+h[:,:,5:]
        truth=t[:,1:]
        g=np.random.default_rng([k,497])
        fb=truth[None,:,:]*np.where(g.random((8,27,4))<.1,-1,1)
        init=y.sign((h@w[...,None])[:,:,0])
        # Yalnız etkin bağın çıkarılmasının değiştirdiği kararlarda fayda güncelle.
        diff=(init[:,:,None]!=y.sign((h@w[...,None])-effect*w[:,None,5:]))
        credit=np.zeros((27,4),'f')
        for z in fb:
            v1=((init==z)*2-1)[:,:,None]
            delta=(v1*diff).sum(1)/np.maximum(1,diff.sum(1))
            credit=np.where(diff.any(1),.75*credit+.25*delta,credit).astype('f')
        # Adayın etkisi gözlenen raporlardan kestirilir. Doğru hedef yalnız aşağıda ölçülür.
        muted=y.sign((h@w[...,None])-effect*w[:,None,5:])
        netgain=(init==truth).sum(1)[:,None]-(muted==truth[:,:,None]).sum(1)
        mask=m[:,5:]
        key=credit<0
        random=np.zeros_like(mask)
        for i in range(27):
            use=np.flatnonzero(mask[i]);budget=int((key[i]&mask[i]).sum())
            random[i,g.permutation(use)[:budget]]=True
        choice={'koru':np.zeros_like(mask),'yarar':key,'rastgele':random,'etkisiz':~diff.any(1),'yarar_ve_etkisiz':key|~diff.any(1)}
        for name,sel in choice.items():
            drop=sel&mask
            ww=w.copy()
            correction=D@(drop*w[:,5:])[:,:,None]
            ww[:,:5]=(ww[:,:5]-correction[:,:,0]).astype('<f4')
            ww[:,5:][drop]=0.
            keep=m.copy();keep[:,5:][drop]=False
            # Korumaya ayrılan pay aşılırsa aynı bölgeyi hiç değiştirme.
            bound=G[:,20]*abs(drop*w[:,5:]).sum(1)+abs(ww[:,:5].astype(float)-(w[:,:5]-correction[:,:,0])).sum(1)
            stop=bound>=.95*G[:,21]
            keep[stop]=m[stop];ww[stop]=w[stop];drop[stop]=False
            net=paket(kafes._kaydet(v,keep,ww),c)
            pred=sor(net,q.x)[q.keys];prior=sor(first,q.x)[q.keys]
            old=n(pred[:,:5]!=prior[:,:5])
            a=pred[:,5:]==truth;before=init==truth
            vals=dict(ilk=n(before),son=n(a),kapat=n(drop),ek=n(mask),eski_degisim=old,
                duzelen=n(a&~before),bozulan=n(~a&before),zararli=n((netgain<0)&mask),
                cek_zararli=n((netgain<0)&drop),cek_yararli=n((netgain>0)&drop),cek_notr=n((netgain==0)&drop))
            row=totals.setdefault(name,{})
            for name2,num in vals.items():row[name2]=row.get(name2,0)+num
    return dict(dunya=N,tohum=seed,deneme=N*108,kollar=totals,iz_bayt=432)

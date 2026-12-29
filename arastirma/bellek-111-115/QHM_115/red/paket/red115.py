"""Bağımsız sentetik QHM 115 kırmızı takım deneyi, NumPy ve Python standart kitaplığı."""
import argparse
import json
from pathlib import Path
import numpy as np

N, D, T = 16, 16, 64
Z = np.int8
PLAN = Path(__file__).with_name("SONUC.json")
METHODS = ('yerel', 'yedeksiz', 'toplu', 'sabit', 'donuk', 'anlik')
SCENES = ('temiz', 'tek', 'kopya', 'sahte', 'ortak', 'ikiz', 'yol', 'gec', 'eski')
MORE = {'kopya':('cok_oy', 'uyku_oyu'), 'yol':('yol_acik',),
        'gec':('sure_acik',), 'eski':('surum_acik',)}
def bitdist(x,y):
    return (x!=y).sum(-1)
def sign(rng, shape, p=.04):
    return 1 - 2*(rng.random(shape)<p).astype(Z)
def make_pair(rng, shape):
    a=sign(rng, (*shape,D), .5)
    z=rng.random(a.shape).argsort(-1).argsort(-1)
    return a, a*(1-2*(z<8).astype(Z))

def evidence(active, msgs, valid):
    """Aday ve özellikler yalnız o an görülenlerden hesaplanır."""
    count=valid.sum(-1)
    votes=(msgs*valid[...,None]).sum(-2, dtype=Z)
    new=np.where(votes==0,active,np.sign(votes)).astype(Z)
    d=bitdist(new,active)
    towards=bitdist(msgs,active[...,None,:])-bitdist(msgs,new[...,None,:])
    pro=((towards>0)&valid).sum(-1)
    con=((towards<0)&valid).sum(-1)
    agreement=(bitdist(msgs,new[...,None,:])<=2)&valid
    match=agreement.sum(-1)
    features=np.stack((np.ones_like(d),d/8,count/3,pro/3,con/3,match/3,
                       (pro>=2).astype(float), (d<=2).astype(float),
                       ((towards*valid).sum(-1))/24),axis=-1)
    return new,features,match

def gate(x,w):
    return (x*w).sum(-1)>=0

def fit():
    """Gelecekteki dördüncü gözlem sadece eğitim hedefidir."""
    dataset=[]
    for seed in range(115600,115616):
        r=np.random.default_rng(seed)
        shape=(128,N)
        a,b=make_pair(r,shape)
        old=a*sign(r,a.shape,.025)
        changed=r.random((*shape,1))<.5
        current=np.where(changed,b,a)
        other=np.where(changed,a,b)
        claim=np.where(r.random((*shape,3,1))<.2,other[...,None,:],current[...,None,:])
        reports=claim*sign(r,claim.shape)
        avail=np.arange(3)<r.integers(1,4,(*shape,1))
        cand,x,_=evidence(old,reports,avail)
        later=current*sign(r,current.shape)
        target=bitdist(cand,later)<bitdist(old,later)
        dataset.append((x.reshape(-1,x.shape[-1]),target.ravel()))
    x,y=map(np.concatenate,zip(*dataset))
    r=np.random.default_rng(115600)
    w=np.zeros(x.shape[-1])
    for _ in range(12):
        for i in r.permutation(len(y)).reshape(-1,128):
            p=1/(1+np.exp(-(x[i]*w).sum(1)))
            w+=.16*(((y[i]-p)[:,None]*x[i]).mean(0)-.0002*w)
    assert np.all(np.isfinite(w)) and np.linalg.norm(w)>0
    return w,{'ornek':len(y),'acilan':int(gate(x,w).sum()),'olumlu':int(y.sum()),
              'dogru':int((gate(x,w)==y).sum()),'katsayi':len(w)}

def streams(seeds):
    cols=[]
    for seed in seeds:
        r=np.random.default_rng(seed)
        a,b=make_pair(r,(N,))
        role=r.permutation(np.repeat(np.arange(4),4))
        noise=sign(r,(T,3,N,D))
        cols.append((a,b,role,noise))
    a,b,role,noise=map(np.stack,zip(*cols))
    init=np.where((role%2==1)[...,None],b,a)
    opp=np.where((role%2==1)[...,None],a,b)
    final=np.where((role>=2)[...,None],opp,init)
    inverse=np.where((role>=2)[...,None],init,opp)
    return a,role,init,opp,final,inverse,noise.transpose(1,2,0,3,4)

def environment(data,scene):
    a,role,init,opp,final,inverse,noise=data
    active=inverse if scene=='ikiz' else final
    truth=np.broadcast_to(active,(T,*active.shape)).copy()
    truth[:24]=init
    msgs=truth[:,None]*noise
    roots=np.tile(np.arange(3),(T,1))
    if scene in ('tek','kopya','sahte'):
        msgs[24:48,0]=inverse*noise[24:48,0]
    if scene in ('kopya','sahte'):
        msgs[24:48,1]=msgs[24:48,0]
        if scene=='kopya':
            roots[24:48,1]=0
    if scene in ('ortak','ikiz'):
        msgs[24:48]=opp*noise[24:48]
    # Yanlış yol saldırısı için çevrede hazırlanır. Öğrenci kaynağı üretmez.
    fake=inverse*noise
    return truth,(msgs,roots,fake,scene in ('yol',),scene in ('gec',),scene in ('eski',))

def run(a, incoming, method, w):
    msgs,roots,fake,bad_path,late,rollback=incoming
    mem=a.copy()
    old=np.zeros_like(a)
    shape=a.shape[:-1]
    have=np.zeros(shape,bool)
    cur=np.zeros(shape,np.int16)
    issued=[]
    samples=np.zeros((*shape,3,D),Z)
    ages=np.full((*shape,3),-100,np.int16)
    basis=np.zeros((*shape,3),np.int16)
    origin=np.full((*shape,3),-1,Z)
    log={s:[] for s in ('mem','restore','write','ver','hot','score','old')}
    n_bad=n_dup=n_version=n_stale=n_snapshot=n_forward=n_replayed=0
    serial=0
    snapshot=(serial,a.tobytes())
    for t in range(T):
        # Muracaatın kimliği (t, adres, yol). Aynı istek üç kanaldan ayrı sorulur.
        if rollback and t==32:
            # Başlangıcın biçimce geçerli tam kopyası. Dış sayaç geri alınmaz.
            saved_serial,payload=snapshot
            restored=np.frombuffer(payload,dtype=Z).reshape(a.shape)
            assert set(np.unique(restored))=={-1,1}
            if method=='surum_acik' or serial==saved_serial:
                mem=restored.copy(); old.fill(0); have.fill(False); cur.fill(0)
                samples.fill(0); ages.fill(-100); basis.fill(0); origin.fill(-1)
                n_snapshot+=1
        for p,delay in enumerate((1,2,3)):
            q=t-delay
            if q<0:
                continue
            # Kimlik (istek zamanı, adres, yol, ek istek). Adresler ayrı dizinler.
            # Ek istekler de ilk gönderildikleri sürüme bağlıdır.
            due=[]
            if bad_path and 24<=q<48:
                due.append((q,False,fake[q,p],(p+1)%3))
            due.extend([(q,False,msgs[q,p],p)]*2)
            if late and 24<=t<48:
                due.append((t-24,True,msgs[t-24,p],p))
            consumed=set()
            for sent,extra,value,sender in due:
                assert 0<=sent<t
                identity=(sent,p,extra)
                wrong=(sender!=p)
                if wrong and method!='yol_acik':
                    continue
                if identity in consumed:
                    n_dup+=cur.size
                    continue
                consumed.add(identity)
                expired=t-sent>5
                ok=(issued[sent]==cur)&(not expired)
                if method=='sure_acik' and expired:
                    ok=np.ones_like(ok)
                n_version+=int((~ok).sum())
                if wrong:
                    n_bad+=int(ok.sum())
                if expired:
                    n_stale+=int(ok.sum())
                samples[...,p,:][ok]=value[ok]
                ages[...,p][ok]=t if method=='sure_acik' and expired else sent
                basis[...,p][ok]=cur[ok] if method=='sure_acik' and expired else issued[sent][ok]
                origin[...,p][ok]=roots[sent,p]
        ok=(basis==cur[...,None]) & ((t-ages)<=5)
        if method!='cok_oy':
            for p in range(1,3):
                for j in range(p):
                    ok[...,p]&=~((origin[...,p]==origin[...,j])&ok[...,j])
        sleep=(t+1)%4==0
        if method=='uyku_oyu' and sleep:
            # Hatalı yeniden oynatma, ilk yolun yanıtını bağımsız oy gibi tekrar ekler.
            n_replayed+=int(ok[...,0].sum())
            obs=np.concatenate((samples,samples[...,0:1,:]),axis=-2)
            use=np.concatenate((ok,ok[...,0:1]),axis=-1)
        else:
            obs,use=samples,ok
        cand,x,match=evidence(mem,obs,use)
        pred=gate(x,w)
        if method=='sabit':
            pred=match>=2
        if method=='donuk':
            pred[:]=False
        write=pred & (bitdist(cand,mem)>0) & (sleep or method=='anlik')
        n_forward+=pred.size
        near=bitdist(cand,old)
        restore=write & have & (near<=2) & (near<bitdist(cand,mem))
        if method=='yedeksiz':
            restore[:]=False
        if method=='toplu':
            restore=restore.any(-1,keepdims=True)&have
        write|=restore
        nxt=np.where(restore[...,None],old,cand)
        write&=bitdist(nxt,mem)>0
        restore&=write
        if method!='yedeksiz':
            old[write]=mem[write]
            have|=write
        mem[write]=nxt[write]
        cur[write]+=1
        serial+=1  # Kalıcı yazma olmasa da her tur dış sayaç ilerler.
        issued.append(cur.copy())
        for k,v in zip(log,(mem,restore,write,cur,cand,pred,old)):
            log[k].append(v.copy())
    assert method=='yol_acik' or n_bad==0
    assert method=='sure_acik' or n_stale==0
    assert method=='surum_acik' or n_snapshot==0
    assert n_dup>=sum((T-i)*cur.size for i in (1,2,3))
    result={k:np.stack(v) for k,v in log.items()}
    result['audit']=dict(yanlis_yol=n_bad,gec=n_stale,eski_yukleme=n_snapshot,
                         reddedilen_kopya=n_dup,gecersiz=n_version,oy_yineleme=n_replayed,
                         aday_adet=n_forward)
    return result

def count(result,truth,role,scene):
    bad=bitdist(result['mem'],truth)>0
    hot_bad=bitdist(result['hot'],truth)>0
    stay=(role<2) if scene!='ikiz' else role>=2
    change=~stay
    A=role%2==0
    before=~bad[23]
    hit=bad[24:48].any(0)
    solved=~bad[44:48].any(0)
    end=~bad[60:64].any(0)
    write=result['write'][24:48]
    restore=result['restore'][24:48]
    def total(mask):
        return mask.sum(axis=(-1,0)) if mask.ndim==3 else mask.sum(-1)
    return dict(A_baslangic=total(A&before),B_baslangic=total(~A&before),
        A_sabit=total(stay&A&before),B_sabit=total(stay&~A&before),
        A_zarar=total(hit&before&stay&A),B_zarar=total(hit&before&stay&~A),
        hasar=total(hit&before&stay),sabit_hata=total(hit&stay),
        degisim=total(solved&change),A_B=total(solved&change&A),B_A=total(solved&change&~A),
        dogru_ikili=total(solved&change&before),sabit_son=total(solved&stay),
        surekli=total((~hit)&stay&before),hata=total(bad[24:48]),hizli_hata=total(hot_bad[24:48]),
        yazim=total(write),yanlis_yazim=total(write&bad[24:48]),
        uyandi=total(restore),yanlis_uyandi=total(restore&bad[24:48]),
        temiz_hata=total(bad[48:]),son=total(end),son_an=total(~bad[-1]))

def same(x,y,until):
    for k in x:
        if k!='audit' and not np.array_equal(x[k][:until],y[k][:until]):
            raise AssertionError((k,until))
def test(seeds,bootstrap_seed,w):
    data=streams(seeds)
    a,role=data[:2]
    tables={}; vec={};twins={}; refs={}
    for scene in SCENES:
        truth,inputs=environment(data,scene)
        tables[scene]={}
        for method in METHODS+MORE.get(scene,()):
            result=run(a,inputs,method,w)
            v=count(result,truth,role,scene)
            vec[scene,method]=v
            tables[scene][method]={k:int(s.sum()) for k,s in v.items()}
            tables[scene][method]['denetim']=result['audit']
            if scene=='temiz':
                refs[method]=result
            if scene in ('eski','gec','yol') and method in METHODS:
                same(result,refs[method],64)
            if scene=='ortak':
                twins[method]=(result,truth)
            if scene=='ikiz':
                z,target=twins[method]
                same(z,result,49)
                assert (bitdist(truth[24:48],target[24:48])==8).all()
                good=(bitdist(result['mem'],truth)==0)&(bitdist(z['mem'],target)==0)
                assert not good[24:48].any()
                tables[scene][method].update(ikiz_son=int(good[60:64].all(0).sum()),
                    ikiz_ilk=int(good[24:48].any(0).sum()))
            if scene=='ortak' and method=='yerel':
                rev=inputs[0].copy()
                rev[48:]*=-1
                check=run(a,(rev,*inputs[1:]),method,w)
                same(check,result,49)
    rng=np.random.default_rng(bootstrap_seed)
    nd=len(seeds)
    idx=rng.integers(nd,size=(5000,nd))
    compare={}
    for scene in SCENES:
        compare[scene]={}
        for m in ('sabit','yedeksiz','toplu','anlik')+MORE.get(scene,()):
            dif={}
            for k in ('hasar','sabit_hata','degisim','hata','son'):
                d=vec[scene,'yerel'][k]-vec[scene,m][k]
                lo,hi=np.quantile(d[idx].sum(-1),[.025,.975])
                dif[k]=[int(d.sum()),round(float(lo),2),round(float(hi),2)]
            compare[scene][m]=dif
    return dict(sayim=tables,yerel_eksi_karsilik=compare,denetim={
        'ikiz_esit_kare':49,'ikiz_kol':len(METHODS),'gelecek_ters_esit_kare':49,
        'korumali_temizle_birebir_kol':3*len(METHODS),'dunya':nd})

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    w,stats=fit()
    outputs=dict(egitim=stats,X=test(range(115616,115648),115680,w),Y=test(range(115648,115680),115681,w))
    if args.check:
        if outputs!=json.loads(PLAN.read_text(encoding='utf8')):
            raise RuntimeError('Toplu sonuç uyuşmadı')
        print('Toplu sonuçlar ve denetimler aynı.')
    else:
        PLAN.write_text(json.dumps(outputs,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        print('Toplu sonuçlar kaydedildi.')
if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Denetimler için Python -O kullanmayın.')
    main()

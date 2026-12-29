"""QHM 118. DKA1 akışı, 27 bölgeli 117 ağı, geçici adaylar ve geri alınabilir seçim."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'temel'))
from kopru import np, y, duyu, kafes, bellek, paket, girdi, sor, oku_dka, ac
from functools import lru_cache

R=27
MASK=np.ones((17,9),bool)
MASK[0,5:]=False
MASK[1:,5:]=(np.arange(16)[:,None] & (1<<np.arange(4)))>0
COST=.06
SIZE=MASK[:,5:].sum(1)
I=np.arange(R)
def n(a):return int(np.sum(a))

class World:
    def __init__(self,seed):
        self.seed=int(seed)
        self.raw=duyu.ham(seed)
        decoded,self.bank=duyu.akis(self.raw)
        self.x=decoded.transpose(1,0,2).reshape(243,56)
        self.c=duyu.merkezler()
        u,region=girdi(self.x,self.c)
        # İlk 108 ile sonraki 135 adresi kendi içinde karıştır. Yönü yalnız duyu verir.
        rng=np.random.default_rng([seed,1143])
        seq=np.r_[rng.permutation(108),108+rng.permutation(135)]
        keys=[seq[region[seq]==i] for i in range(R)]
        assert all(len(k)==9 and (k[:4]<108).all() and (k[4:]>=108).all() for k in keys)
        self.keys=np.array(keys)
        rng=np.random.default_rng(seed+30000)
        self.v=rng.normal(size=(R,56)).astype('<f4')
        self.a=np.tanh(np.einsum('rid,rjd->rij',u[self.keys].astype(float),self.v[y.SRC].astype(float)))
        self.labels=np.random.default_rng([seed,90]).choice([-1,1],243)[self.keys]
        self.w0=np.zeros((R,9),dtype='<f4')
        self.w0[:,:5]=(np.linalg.pinv(self.a[:,:4,:5],rcond=1e-6)@self.labels[:,:4,None])[...,0]
        self.initial=y.sign(np.einsum('rij,rj->ri',self.a,self.w0))
        assert np.array_equal(self.initial[:,:4],self.labels[:,:4])
    def targets(self,case):
        return self.initial[:,4:] if case in ('durgun','sahte','sahte_kopya') else self.labels[:,4:]
    def evidence(self,case):
        truth=self.targets(case)
        g=np.random.default_rng([self.seed,708])
        def report(prob):return truth*np.where(g.random(truth.shape)<prob,-1,1)
        first=report(.25)
        extra=[report(.10),report(.10)]
        if case in ('durgun','temiz'): first=report(0);extra=[first,first]
        if case in ('duzelt','sahte'):extra=[report(0),report(0)]
        if case in ('gizli','sahte_kopya'):extra=[first,first]
        if case=='bilinen':extra=[] # Aynı kaynak bir kez sayıldı.
        return first,extra,[report(0),report(0)],[report(.10),report(.10)]
    def blob(self,idx,weights):
        return paket(kafes._kaydet(self.v,MASK[idx],weights),self.c)

class Pool:
    """0: ilk ağa dokunma. 1: yeniden yaz. 2–16: 1–4 ek bağlantının tüm altkümeleri."""
    def __init__(self,q,first,extra):
        if extra:
            a,b=extra
            self.tag=np.where(a!=b,3,np.where(a==first,1,2))
            update=np.sign(first+a+b)
        else:
            self.tag=np.zeros_like(first,int);update=first
        self.update=update
        a,w=q.a,q.w0
        weights=kafes._koru(np.repeat(a,16,axis=0),np.repeat(w,16,axis=0),
                            np.repeat(update,16,axis=0),np.tile(MASK[1:],(R,1)),
                            np.zeros(R*16,bool))
        self.weights=np.concatenate([w[:,None],weights.reshape(R,16,9)],axis=1)
        pred=y.sign(np.einsum('rij,rkj->rki',a,self.weights))
        self.bad=(pred[:,:,:4]!=q.initial[:,None,:4]).any(2)
        self.pred=pred[:,:,4:]
        gain=(self.pred==update[:,None,:]).astype(float)-(q.initial[:,None,4:]==update[:,None,:])
        self.feat=np.stack([(gain*(self.tag[:,None,:]==i)).sum(2) for i in range(4)],2)
    def choose(self,coef,policy='ag',prev=None):
        # Net fayda aynıysa önce az bağ, ardından mevcut maskeye yakınlık ve sabit sıra.
        values=self.feat@np.array(coef)-COST*SIZE
        if policy=='kural':values=self.feat.sum(2)-COST*SIZE
        if policy=='sabit':values[:,2:]=-np.inf
        if policy=='dondur':values[~np.all(MASK[prev,None]==MASK[None,:],axis=2)]=-np.inf
        if policy=='tek_yon':values[np.any(MASK[prev,None]&~MASK[None,:],axis=2)]=-np.inf
        if prev is not None:values-=1e-8*(MASK[prev,None]!=MASK[None]).sum(2)
        values[self.bad]=-np.inf
        assert np.isfinite(values.max(1)).all()
        return values.argmax(1)
    def emit(self,q,idx):
        blob=q.blob(idx,self.weights[I,idx])
        p=sor(blob,q.x)[q.keys]
        assert np.array_equal(p[:,4:],self.pred[I,idx])
        assert np.array_equal(p[:,:4],q.initial[:,:4])
        return blob,p[:,4:]

def train():
    # Bir bağlantı grubunun getirisini kendi sonraki geri bildiriminden kestir.
    X=[];T=[]
    for seed in range(418100,418116):
        q=World(seed);f,e,_,_=q.evidence('karma')
        future=q.labels[:,4:]*np.where(np.random.default_rng([seed,444]).random((R,5))<.06,-1,1)
        for obs in ([],e):
            p=Pool(q,f,obs)
            X.append(p.feat[~p.bad])
            t=(p.pred==future[:,None,:]).sum(2)-(q.initial[:,None,4:]==future[:,None,:]).sum(2)
            T.append(t[~p.bad])
    x=np.vstack(X);t=np.concatenate(T)
    return dict(tohum=[418100,418115],ornek=len(t),bedel=COST,
                katsayi=np.linalg.solve(x.T@x+.01*np.eye(4),x.T@t).tolist())

def transition(pool,old,new,t):
    # Tek bağı kaldır, aynı ilk bildirimlerle kalanları tekrar çöz. Gerçek yalnız ölçümde.
    active=MASK[old,5:];nextmask=MASK[new,5:]
    removed=active&~nextmask
    r,j=np.where(active)
    alt=old[r]-(1<<j)
    assert not pool.bad[r,alt].any()
    change=(pool.pred[r,alt]==t[r]).sum(1)-(pool.pred[r,old[r]]==t[r]).sum(1)
    drop=removed[r,j]
    return dict(deneme=n(active),kalan=n(active&nextmask),cekilen=n(removed),
        sonradan=n(nextmask&~active),zararli=n(change>0),yararli=n(change<0),
        cekilen_zararli=n(drop&(change>0)),cekilen_yararli=n(drop&(change<0)),
        cekilen_notr=n(drop&(change==0)),kuculen_bolge=n(SIZE[new]<SIZE[old]),
        buyuyen_bolge=n(SIZE[new]>SIZE[old]),degisen_bolge=n((active!=nextmask).any(1)))

def measure(q,case,coef,save=None):
    f,e,late_evidence,late_noisy=q.evidence(case);t=q.targets(case)
    day=Pool(q,f,[]);night=Pool(q,f,e)
    d=day.choose(coef);s=night.choose(coef,prev=d)
    dn,dp=day.emit(q,d);sn,sp=night.emit(q,s)
    result=dict(eski=108,yeni=135,ilk_hata=n(f!=t),ilk_gereken=n((q.initial[:,4:]!=t).any(1)),
        gunduz_yaz=n(d>0),gece_yaz=n(s>0),eski_kayip=n(sor(sn,q.x)[q.keys][:,:4]!=q.labels[:,:4]),
        ilk=n(q.initial[:,4:]==t),gunduz=n(dp==t),gece=n(sp==t),
        duzelen=n((dp!=t)&(sp==t)),bozulan=n((dp==t)&(sp!=t)),
        ek=n(SIZE[s]),bayt=len(sn),**transition(day,d,s,t))
    assert result['deneme']==result['kalan']+result['cekilen']
    assert result['ek']==result['kalan']+result['sonradan'] and result['gece']==result['gunduz']+result['duzelen']-result['bozulan']
    # Aynı kanıtı ilk denemeyi kaydetmeden doğrudan kullan. Bağ tercihi eşitlikte değişebilir.
    awake=night.choose(coef)
    _,awakepred=night.emit(q,awake)
    result.update(uyanik=n(awakepred==t),uyanik_ek=n(SIZE[awake]),
                  uyanik_ayri_cevap=n(awakepred!=sp),nitelik_degisim=n((dp!=sp).any(1)))
    for name in ('kural','sabit','tek_yon','dondur'):
        ix=night.choose(coef,name,d)
        _,pred=night.emit(q,ix)
        result[name]=n(pred==t);result[name+'_ek']=n(SIZE[ix])
        if name=='kural':
            result['kural_ayri_cevap']=n(pred!=sp)
            result['kural_ayri_bolge']=n(ix!=s)
    if case in ('gizli','bilinen','sahte','sahte_kopya'):
        # Üçüncü evre. Önceden kalıcılaştırılmış maskeye iki yeni, temiz tanık ekle.
        after=Pool(q,f,late_evidence)
        late=after.choose(coef,prev=s);ln,lp=after.emit(q,late)
        result.update(gec=n(lp==t),gec_ek=n(SIZE[late]),kalicidan_cekilen=n(MASK[s]&~MASK[late]),
                      gec_eklenen=n(MASK[late]&~MASK[s]),gec_duzelen=n((sp!=t)&(lp==t)),gec_bozulan=n((sp==t)&(lp!=t)))
        realistic=Pool(q,f,late_noisy);ix=realistic.choose(coef,prev=s)
        _,rp=realistic.emit(q,ix)
        result.update(gec_gurultulu=n(rp==t),gec_gurultulu_ek=n(SIZE[ix]),
                      gurultulu_cekilen=n(MASK[s]&~MASK[ix]),gurultulu_eklenen=n(MASK[ix]&~MASK[s]))
        # Ek kontrol: başlangıç ağırlıklarını açmadan, mevcut ağı tek tek sessize al.
        # İlk dört işaret korunur, diğer beşin gözlenen çoğunluk hatası artmaz.
        ww=night.weights[I,s].copy()
        keep=MASK[s].copy()
        preds=y.sign(np.einsum('rij,rj->ri',q.a,ww))
        target=realistic.update
        for col in range(8,4,-1):
            trial=ww.copy();trial[:,col]=0.
            out=y.sign(np.einsum('rij,rj->ri',q.a,trial))
            ok=keep[:,col]&(out[:,:4]==preds[:,:4]).all(1)&((out[:,4:]!=target).sum(1)<=(preds[:,4:]!=target).sum(1))
            ww[ok]=trial[ok];keep[ok,col]=False;preds[ok]=out[ok]
        live=paket(kafes._kaydet(q.v,keep,ww),q.c)
        assert np.array_equal(sor(live,q.x)[q.keys],preds)
        assert np.array_equal(preds[:,:4],q.initial[:,:4])
        result.update(dogrudan_cekilen=n(MASK[s]&~keep),dogrudan=n(preds[:,4:]==t))
    if save:
        save.mkdir()
        for name,data in [('gunduz.b3d',dn),('gece.b3d',sn),('olay.avb',q.bank)]:
            (save/name).write_bytes(data)
        np.savez(save/'iz.npz',kod=np.stack([np.frombuffer(bellek.encode(r,4),'u1') for r in q.x]),
                 anahtar=q.keys,ilk=f,ek=np.array(e),deneme=d,kalici=s,hedef=t,
                 baslangic=q.w0,gece=sp,gunduz=dp)
    return result

def run(cal,seed,count,cases,save=None):
    rows=[]
    for k in range(seed,seed+count):
        q=World(k)
        rows.append(dict(tohum=k,kollar={c:measure(q,c,cal['katsayi'],save if k==seed and c=='duzelt' else None) for c in cases}))
    total={c:{m:sum(x['kollar'][c][m] for x in rows) for m in rows[0]['kollar'][c]} for c in cases}
    ci={}
    draws=np.random.default_rng([seed,983]).integers(count,size=(5000,count))
    for c in cases:
        ci[c]={}
        for m in ['gunduz','kural','sabit','tek_yon','dondur','uyanik']:
            v=np.array([x['kollar'][c]['gece']-x['kollar'][c][m] for x in rows])*100/135
            ci[c][m]=[float(v.mean()),*np.quantile(v[draws].mean(1),[.025,.975]).tolist()]
    return dict(n=count,ilk_tohum=seed,toplam=total,aralik=ci,dunyalar=rows)

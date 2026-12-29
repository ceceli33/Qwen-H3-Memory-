"""QHM 119. DKA1 özetli prototip bağlantıları. Sınırlı iz ve aradan sonra hatırlama."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent/'temel'))
from kopru import bellek

G=12
N=4*G
SCENES=('uyumlu','ilgisiz','ters')
MODES=('koru','zaman','yarar','esit')
def code(x):
    raw=bellek.encode(np.asarray(x,'f').ravel(),4)
    assert len(raw)==28*len(x)
    return raw

def view(raw):
    return bellek.decode(raw,4).reshape(-1,56).astype('f')

def query(keys,signals):
    """İşaret çıkışı için en yakın etkin radyal birim. Tüm anahtarlara bakar."""
    if not len(keys):return np.full(len(signals),-1,dtype=int)
    dist=((signals[:,None,:]-keys[None,:,:])**2).mean(2)
    j=dist.argmin(1)
    return np.where(dist[np.arange(len(j)),j]<.04,j,-1)

class Local:
    # Her satır 28 bayt kod, 1 bayt imzalı güç, 2 bayt son sıra, gerekirse 1 bayt yarar.
    def __init__(self,mode):
        self.mode=mode
        fields=[('key','u1',28),('w','i1'),('tick','<u2')]
        if mode=='yarar':fields.append(('u','u1'))
        self.mem=np.zeros(0,dtype=fields)
        self.cost=self.updates=self.scans=0
        self.t=0
    def read(self,raw):
        q=view(raw);self.cost+=len(q)*len(self.mem)
        j=query(view(self.mem['key'].tobytes()),q)
        ans=np.zeros(len(j),dtype=np.int8)
        hit=j>=0
        ans[hit]=np.sign(self.mem['w'][j[hit]])
        return ans,j
    def learn(self,raw,label,reward,budget=None):
        # Bir dalgada bir örüntü yalnız bir kez sunulur. Ödül çıktıdan sonra gelir.
        old,j=self.read(raw)
        new=j<0
        j[new]=len(self.mem)+np.arange(new.sum())
        assert len(np.unique(j))==len(j)
        if new.any():
            ext=np.zeros(new.sum(),dtype=self.mem.dtype)
            ext['key']=np.frombuffer(raw,'u1').reshape(-1,28)[new]
            self.mem=np.concatenate([self.mem,ext])
        m=self.mem
        self.updates+=len(j)
        m['tick'][j]=self.t+np.arange(1,len(j)+1)
        self.t+=len(j)
        ok=old==label
        m['w'][j]=label*np.minimum(12,np.where(ok,abs(m['w'][j]),0)+4)
        if self.mode=='yarar':
            # Karşı olgusal çıktı susturulursa çekimserlik ödülü sıfır.
            gain=np.where(ok,reward,0)
            m['u'][j]=np.minimum(12,np.where(ok,m['u'][j],0)+gain)
        if self.mode in ('zaman','yarar'):
            self.scans+=len(m)
            idle=m['tick']<=self.t-len(j)
            delta=np.where(m['u']>=7,1,2) if self.mode=='yarar' else 2
            m['w']=np.sign(m['w'])*np.maximum(0,np.abs(m['w'])-idle*delta)
            self.mem=m[m['w']!=0].copy()
        elif self.mode=='esit':
            assert budget is not None and 0<budget<=N
            if len(m)>budget:
                self.scans+=len(m)
                self.mem=m[np.argsort(m['tick'])[-budget:]].copy()
        assert len(self.mem)<=N and self.mem.nbytes<=N*32

def world(seed):
    # Yalnız üretici ve puanlayıcı bu kimlikleri bilir. Dört grubun işaretleri bağımsız.
    rng=np.random.default_rng([seed,7191])
    x=rng.uniform(-.88,.88,(N,56)).astype('f')
    y=rng.choice([-1,1],N)
    ylate=y.copy();ylate[2*G:3*G]*=-1
    noise=lambda a:code(np.clip(x[a]+rng.normal(0,.025,(len(a),56)),-1,1))
    feed=[]
    for epoch in range(11):
        idx=rng.permutation(N if epoch<3 else G)
        raw=code(x[idx]) if epoch==0 else noise(idx)
        feed.append((idx,raw,rng.random(len(idx))))
    probe=np.arange(N);rawtest=noise(probe)
    back=np.arange(3*G,4*G)
    retrain=noise(back);follow=noise(back)
    scores={}
    for scene,probs in [('uyumlu',[.5,.85,.15,.50]),('ilgisiz',[.5]*4),('ters',[.5,.15,.85,.50])]:
        L={name:Local(name) for name in MODES}
        for idx,raw,luck in feed:
            # İlk üç dalgada her gruba aynı sayıda örnek verilir. Ödül 1 veya 4.
            rew=np.where(luck<np.array(probs)[idx//G],4,1)
            for name,net in L.items():
                net.learn(raw,y[idx],rew,len(L['yarar'].mem))
            assert len(L['yarar'].mem)==len(L['esit'].mem)
        scores[scene]={}
        for name,net in L.items():
            num=len(net.mem);bb=net.mem.nbytes
            start=net.cost
            pred,_=net.read(rawtest)
            probe_cost=net.cost-start
            ok=(pred==ylate).reshape(4,G)
            fail=(pred!=ylate)&(pred!=0)
            unknown=(pred==0).reshape(4,G)
            assert not fail.reshape(4,G)[[0,1,3]].any()
            assert not ok[2].any() and (pred!=0).sum()==num
            net.learn(retrain,y[back],np.ones(G,int),N)
            after,_=net.read(follow)
            post=after==y[back]
            stats=dict(aktif=num,bayt=bb,kapali=N-num,sik_dogru=ok[0].sum(),nadir_dogru=ok[1].sum(),
                donus_dogru=ok[3].sum(),gecersiz_yanlis=fail[2*G:3*G].sum(),gecersiz_ret=unknown[2].sum(),
                silinen_yararli=unknown[[0,1,3]].sum(),silinen_nadir=unknown[1].sum(),
                geri_kazanilan=(post&unknown[3]).sum(),tekrar_dogru=post.sum(),
                karsilastirma=net.cost,sorgu_karsilastirma=probe_cost,bakim_satiri=net.scans,
                guncelleme=net.updates,deger_farki=ok[0].sum()+4*ok[1].sum()+ok[3].sum()-fail[2*G:3*G].sum())
            scores[scene][name]={k:int(v) for k,v in stats.items()}
        assert scores[scene]['yarar']['karsilastirma']>=0
        assert scores[scene]['yarar']['sorgu_karsilastirma']==scores[scene]['esit']['sorgu_karsilastirma']
    return scores

def evaluate(seed,n_worlds):
    seed,n_worlds=int(seed),int(n_worlds)
    assert seed>=0 and n_worlds>0
    total={k:{m:{} for m in MODES} for k in SCENES}
    paired={k:[] for k in SCENES}
    for i in range(n_worlds):
        s=world(seed+i)
        for k,v in s.items():
            paired[k].append(v['yarar']['nadir_dogru']-v['esit']['nadir_dogru'])
            for m,stat in v.items():
                a=total[k][m]
                for key,num in stat.items():a[key]=a.get(key,0)+num
    ci={}
    rng=np.random.default_rng([seed,11992])
    draws=rng.integers(n_worlds,size=(5000,n_worlds))
    for k,v in paired.items():
        x=np.asarray(v)*100/G
        ci[k]=[float(x.mean()),*np.quantile(x[draws].mean(1),[.025,.975]).tolist()]
    return dict(seed=seed,dunya=n_worlds,baslangic=N*n_worlds,grup=G*n_worlds,
                kod_bayt=28,tepe_baglanti=N,tepe_bayt=N*32,kosullar=total,
                nadir_fark_yuzde_puan=ci,nadir_dunya_fark=paired)

def clock(seed,n_worlds):
    """İki sinyalin yararını, gözlem saati veya ayırt edici kanıt saatiyle güncelle."""
    seed,n_worlds=int(seed),int(n_worlds)
    assert seed>=0 and n_worlds>0
    cases={}
    # 32 ayırt edici gözlem, aralarda tamamen aynı şeyi söyleyen iki duyu.
    a=.125
    rng=np.random.default_rng([seed,11930])
    source=rng.choice([-1,1],(n_worlds,1))
    flip=np.where(rng.random((n_worlds,32))<.10,-1,1)
    sign=rng.choice([-1,1],(n_worlds,32))
    for period in (2,16,64):
        # Görüntü ve sesin ilk bileşenleri ayrı işaretler taşır.
        length=32*period
        x=np.zeros((n_worlds,length,56),dtype='f')
        x[:,:,0]=rng.choice([-1,1],(n_worlds,length))
        x[:,:,24]=x[:,:,0]
        x[:,period-1::period,0]=sign
        x[:,period-1::period,24]=-sign
        z=view(code(x.reshape(-1,56))).reshape(n_worlds,length,56)
        visual=np.sign(z[:,:,0]);audio=np.sign(z[:,:,24])
        assert np.all((visual!=audio).sum(1)==32)
        for scenario in ('sabit','degisim'):
            # Hangi kaynak geçerli, yalnız simülatör ve ölçüm bilir.
            actual=np.broadcast_to(source,(n_worlds,32)).copy()
            if scenario=='degisim':actual[:,16:]*=-1
            target=sign*actual
            reports=target*flip
            states={k:np.zeros(n_worlds) for k in ('saat','kanit')}
            before={k:[] for k in states}
            j=0
            for tick in range(length):
                same=visual[:,tick]==audio[:,tick]
                if same.all():
                    states['saat']*=(1-a)
                    continue
                assert not same.any()
                # Geri bildirime daha çok uyan kaynak +1 (görüntü) veya −1 (ses).
                difference=((visual[:,tick]==reports[:,j]).astype(float)-
                            (audio[:,tick]==reports[:,j]).astype(float))
                for k,s in states.items():
                    before[k].append(s.copy())
                    s[:]=(1-a)*s+a*difference
                j+=1
            assert j==32
            record={}
            for k,buf in before.items():
                b=np.stack(buf,axis=1)
                hit=b*actual
                loss=((b-actual)/2)**2
                record[k]=dict(dogru=int((hit>0).sum()),yanlis=int((hit<0).sum()),
                    kararsiz=int((hit==0).sum()),sorgu=int(hit.size),olay=int(length*n_worlds),
                    brier=float(loss.mean()),son16_brier=float(loss[:,16:].mean()),
                    son16_dogru=int((hit[:,16:]>0).sum()),guven=float(abs(b).mean()),
                    guncelleme=int(n_worlds*(length if k=='saat' else 32)))
            cases.setdefault(scenario,{})['1/'+str(period)]=record
    for scene in cases.values():
        assert len({round(r['kanit']['brier'],12) for r in scene.values()})==1
    return dict(seed=seed,dunya=n_worlds,adim=a,ayirt_edici=32*n_worlds,hata=.10,kosullar=cases)

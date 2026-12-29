"""QHM 111. Yerel izler, uzamsal rezervuar, öğrenilen iki rota ve ileriye dönük okuyucu."""
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize
import itertools
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict
K=Path(__file__).resolve().parent
OUT=K.parent/'dev'
SIRA=('olagan','sekiz','onalti','bir_kopya','seyrek','tam','ikiz','tek_acik')
# Ağ arayüzü. Dünya, kök, değişen adresler, hedef ve ortam etiketleri yok.
GOR=('k','c','uz','fark','ilk','yol','no','varis','ek')
def oku(name): 
    with np.load(OUT/(name+'.npz'),allow_pickle=False) as a:return dict(a)
def gor(d):return {k:d[k] for k in GOR}

def izle(w,dal='cift'):
    assert set(w)==set(GOR)
    T,N=w['k'].shape
    k=w['k'][0];ii=np.arange(N)
    assert np.all(w['k']==k)
    sev=np.zeros((N,10)); uz=sev.copy(); an=sev.copy(); sar=sev.copy()
    pos=np.zeros((N,10,3));neg=pos.copy()
    # İki izde farklı zaman ölçekleri. Net ve sayı kontrolünde aynı sönüm.
    p,n=(.93,.975) if dal in ('cift','arti_yok','eksi_yok') else (.95,.95)
    top=[];aday=[];say=0
    for t in range(T):
        pos*=p;neg*=n
        # Her adres turda bir kez gelir. En fazla altı olay gecikme dolayısıyla
        # bir yanıt, aynı adrese sonraki iki ziyaretten birinde kullanılabilir.
        for b in [t-2,t-1]:
            if b<0:continue
            due=w['varis'][b]
            use=(due>w['no'][t-1]) & (due<=w['no'][t]) & (w['ek'][b]!=0)
            if not np.any(use):continue
            j=ii[use];l=w['yol'][b,j];v=w['c'][b,j]
            assert (l>=0).all()
            r=w['ek'][b,j]
            pos[j,v,l]+=(r>0);neg[j,v,l]+=(r<0)
            say+=len(j)
        v=w['c'][t]
        sev*=.79;uz*=.79;an*=.79;sar*=.79
        sev[ii,v]+=1;uz[ii,v]+=w['uz'][t];an[ii,v]+=w['ilk'][t];sar[ii,v]+=abs(w['ilk'][t])
        a=sev.copy();a[ii,k]=-1
        c=a.argmax(1)
        m=sev[ii,c];old=sev[ii,k];f=an[ii,c];s=sar[ii,c]
        A=pos[ii,c].copy();B=neg[ii,c].copy()
        if dal=='arti_yok':A*=0
        if dal=='eksi_yok':B*=0
        if dal in ('net','tek'):
            u=(A-B); h=(A+B) if dal=='net' else np.abs(u)
        else:u,h=A,B
        # Yolu adından tanımaması için sıralı değerler. Aynı girdi sayısı.
        uv=[np.sort(np.tanh(z/1.6),axis=1) for z in (u,h)]
        xs=[m/4.,old/4.,(m-old)/4.,(uz[ii,c]-m)/2.,(sev.sum(1)-m-old)/3.,
            f/3.,s/3.,(f-s)/3.,(v==k)*1.,(v==c)*1.,w['uz'][t],w['fark'][t]*1.,
            w['ilk'][t], np.tanh(4*(m-uz[ii,c])), np.tanh((m-old)),np.tanh(2*(sev.sum(1)-m-old)),
            *((z[:,j]) for z in uv for j in range(3)),
            np.tanh(u.sum(1)/2.),np.tanh(h.sum(1)/2.)]
        top.append(np.stack(xs,axis=1));aday.append(c)
    return np.array(top,dtype='f'),np.array(aday),say

def geometri(ad):
    rng=np.random.default_rng(7111)
    dim=(8,8) if ad=='2b' else (4,4,4)
    loc=np.array(list(itertools.product(*(range(x) for x in dim))))
    i=np.arange(64)
    adim=np.eye(len(dim),dtype=int).tolist()
    if len(dim)==2:adim.append([1,1])
    ek=[(4,4)] if len(dim)==2 else ([(1,1,0)] if ad=='yerel' else [(2,2,1)])
    if len(dim)==2:ek=[(4,3)]
    g=np.stack([np.ravel_multi_index(((loc+y*np.array(d))%dim).T,dim) for d in adim+ek for y in (1,-1)],axis=1)
    if ad=='karisik':
        for _ in range(2500):
            a,b=rng.integers(64,size=2);u,v=rng.integers(8,size=2)
            if a!=b and g[a,u]!=b and g[b,v]!=a and g[a,u] not in g[b] and g[b,v] not in g[a]:
                g[a,u],g[b,v]=g[b,v],g[a,u]
    assert (g!=i[:,None]).all() and (np.bincount(g.ravel())==8).all()
    assert all(len(set(z))==8 for z in g)
    return g

@dataclass
class Sinir:
    tip:str
    dal:str
    seed:int=111
    def gizli(self,x,fit=False):
        if fit:
            r=np.random.default_rng(self.seed)
            self.w=r.normal(0,.45,(x.shape[1],64)).astype('f')
            self.b=r.normal(0,.22,(64,)).astype('f')
            self.g=geometri(self.tip)
        h=np.tanh(x@self.w+self.b)
        cols=np.arange(64)
        if fit:
            # Görünür yanıtı öngören ve alıcıdan farklı sinyal taşıyan iki yolu öğren.
            z=h.astype(float);z-=z.mean(0);den=np.sqrt((z*z).sum(0)+1.e-8)
            z/=den
            corr=z.T@z
            yarar=abs(z.T@(self.hedef-self.hedef.mean()))
            val=yarar[None,:]*(1.-np.abs(corr))
            score=val[cols[:,None],self.g]
            if self.tip=='rastgele':score=r.random(score.shape)
            self.a=self.g[cols,score[:,:6].argmax(1)]
            self.d=self.g[cols,6+score[:,6:].argmax(1)]
        # İki eşzamanlı geçiş. Çevrimden dönen aynı olay yeni öğretim sayılmaz.
        z=h
        for _ in range(2):
            z=np.tanh(1.12*h+.42*z[:,self.a]-.38*z[:,self.d])
        return z
    def egit(self,d):
        x,c,_=izle(gor(d),self.dal)
        # Gecikmiş sonuç etiket olarak yalnız istendiği örneğe bağlanır.
        # Tam kopya, ikiz ve ek bağımsız kanal eğitimde kullanılmaz.
        egitim=np.arange(x.shape[1])%80<50
        use=egitim[None,:]&(d['sonuc']!=0)&np.take_along_axis(d['alternatif'],c[:,:,None],axis=2)[:,:,0]
        self.hedef=y=(d['sonuc'][use]>0).astype(float)
        z=self.gizli(x[use],True).astype(float)
        v=np.column_stack([z,np.ones(len(z))])
        def loss(w):
            p=v@w
            return np.logaddexp(0,p).sum()-y@p+.5*w@w,v.T@(expit(p)-y)+w
        res=minimize(loss,np.zeros(65),jac=True,method='L-BFGS-B',options={'maxiter':300,'ftol':1e-10})
        assert res.success,res.message
        self.out=res.x.astype('f')
        return {'orneksayisi':len(y),'adim':res.nit,'amac':float(res.fun/len(y)),
          'rota':int(np.count_nonzero(self.a!=self.d)),'dizi_bayt':sum(a.nbytes for a in (self.w,self.b,self.a,self.d,self.g,self.out))}
    def oku(self,d):
        x,c,say=izle(d,self.dal)
        # Bloklama salt CPU bellek sınırı içindir. Zamanlar ve adresler arasında veri karışmaz.
        u=x.reshape(-1,x.shape[2])
        p=np.concatenate([self.gizli(u[i:i+8192])@self.out[:-1]+self.out[-1] for i in range(0,len(u),8192)])
        return p.reshape(c.shape),c,say

def hatirla(w,paket,ayar,son=False):
    # Eski ve aday dağılımları arasındaki kalıcı bağlantıyı nöron güveniyle değiştir.
    logits,aday,_=paket
    T,N=aday.shape
    hiz,esik,eta=ayar
    k=w['k'][0];ii=np.arange(N)
    Y=np.eye(10,dtype='f')
    m=Y[k].copy(); b=np.zeros((N,10),dtype='f'); tah=[]; cev=[]; update=np.zeros(N,dtype=np.int32)
    for t in range(T):
        # İstekle aynı adres ve adaya ait gecikmiş tahmin hatasıyla yerel katsayıyı değiştir.
        for j in (t-2,t-1):
            if j<0:continue
            due=w['varis'][j]
            ok=(due>w['no'][t-1])&(due<=w['no'][t])&(w['ek'][j]!=0)&(w['c'][j]==aday[j])
            ids=ii[ok];v=aday[j,ok]
            b[ids,v]=np.clip(b[ids,v]+eta*((w['ek'][j,ok]>0)-tah[j][ok]),-2,2)
            if eta:update[ids]+=1
        c=aday[t]
        l=logits[t]+b[ii,c]
        tah.append(expit(l))
        q=expit((l-esik)*2)[:,None]
        m+=hiz*(Y[k]+q*(Y[c]-Y[k])-m)
        cev.append(m.argmax(1))
    an=np.asarray(cev)
    return (an,m,b,update) if son else an

def puan(d,an):
    y=d['y']; deg=d['deg'][47].astype(bool)
    good=(an==y); bad=~good[16:];st=~deg
    # Bir yöntem diğerinden daha fazla çekim yapmaz.
    raw={'hasar':st&bad.any(0),'cift':deg&good[47]&good[63],
         'degisim':deg&good[47],'donus':deg&good[63],
         'son_hasar':st&bad[-1],'yanlis_sabit':bad.sum(0)*st,
         'dogru':good[16:].sum(0),'eylem':d['eylem'][16:].sum(0)}
    return {k:v.reshape(-1,8,10).sum(2) for k,v in raw.items()}
def tablo(m):
    n=m['hasar'].shape[0]*5
    rows=[]
    for j,name in enumerate(SIRA):
        r={k:int(v[:,j].sum()) for k,v in m.items()}
        rows.append(dict(ortam=name,**r,gecti=(r['hasar']*20<=n and r['cift']*10>=7*n)))
    return rows

def sirala(t):
    n=40
    assert len(t)==8
    p=t[:5]
    return (sum(v['gecti'] for v in p), -sum(max(0,v['hasar']-2)+max(0,28-v['cift']) for v in p),
       sum(v['cift'] for v in p),-sum(v['hasar'] for v in p),sum(v['dogru'] for v in p))


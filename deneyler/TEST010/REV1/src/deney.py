"""QHM TEST010 REV1. Sabit öğrenci üstünde gecikmeli ödülle öğrenen örüntü bağlantıları."""
from pathlib import Path
import json, os
import numpy as np
import QHM_TEST009_CPU as q

ORIGINS=(431,719,1013)
COPIES=[f"{s}_{d}" for s in ORIGINS for d in "AB"]
PANELS=("ILK","UYUM","SES")
JOBS=[f"{a}_{p}" for p in PANELS for a in COPIES]
ARMS=("DONUK","ACIK","SABIT","GEC32","UYAR","IZ","KORU","KARISIK","BUYU","RAST","BIRLIKTE")

LIMIT=12
NSEED=110971
def check(value,message):
    if not value: raise ValueError(message)

def hazirla(proje):
    """Yalnız veri oku. Ağırlık dosyaları kod olarak çalıştırılmaz."""
    root=Path(proje)
    old=Path(os.environ["QHM_REV1"])
    rev=Path(os.environ["QHM_REV2"])
    meta=(rev/'kaynaklar.json').read_bytes()
    check(q.sha(meta)==os.environ["QHM_SHA256"],"Beklenen TEST009 REV2 12 aşama kaydı farklı. Kaynakları karıştırmamak için durdu.")
    data=json.loads(meta)
    source=q.Kaynak("TEST005",q.kaynak_yolu9(root,"TEST005"),q.KAYNAKLAR['TEST005'][2])
    inputs={}
    for a in COPIES:
        k=a+"_D2_dogrulama"
        f="ozel/aglar_"+k+".npz"
        raw=((old if k in data["REV1"] else rev)/f).read_bytes()
        check(q.sha(raw)==data['ozetler'][k][f],a+' ağı değiştirilmiş.')
        inputs[a+"_9"]=raw
        inputs[a+"_5"]=source.oku("temiz_ag/"+a+"_S1_Y1_C.npz")
    return inputs

def network(a,panel,inputs):
    if panel=='ILK':
        w=q.npz_oku(inputs[a+'_5'])
    else:
        w={k[8:]:v for k,v in q.npz_oku(inputs[a+'_9']).items() if k.startswith('KAPI@O2/')}
    check(len(w)==15 and all(np.isfinite(t).all() for t in w.values()),"Ağ biçimi veya değerler geçersiz")
    for x in w.values(): x.flags.writeable=False
    return w

def unit(h):
    return h/(1e-8+np.linalg.norm(h,axis=1,keepdims=True))

def encode(w,D,U,cal=None):
    """Her diziyi bağımsız oku. İlerideki örnekler ile ortak istatistik yok."""
    D=D.reshape(len(U),-1)
    def gru(s,u):
        return q.q6.ileri6(w,q.q6.Agac(q.q5.saga_yasla(s,u),u))
    m,state=gru(D,U)
    h=state[6].astype(float)
    # Erken izleri, donmuş kararın yönüyle çarpımsal bağla.
    z=[unit(h)]
    for j in (2,3,4):
        z.append(unit(gru(D[:,:j],np.full(len(U),j))[1][6].astype(float))*np.tanh(m[:,None]))
    x=np.concatenate(z,1)
    if cal is not None:
        x=unit((x-cal[0])@cal[1])
    return np.tanh(m)*.32,h,x

def calibrate(w,t):
    # Karar ve sonuç içermez. Ayrı eğitim örnekleriyle sabit ölçekleme.
    xs=[]
    for i,e in enumerate("ON"):
        b=q.q6.bolum_kur(t,7018,40+i,e,256)
        xs.append(encode(w,b["D"],b["U"].ravel())[2])
    x=np.concatenate(xs)
    vals,v=np.linalg.eigh(np.cov(x.T))
    return x.mean(0),(v*(vals+.0004)**(-.5))@v.T

def schedule(a,p):
    """A ve B eşli. Her köken farklı bir takvim, aynı kopyadaki bütün kollar aynı olaylar."""
    i=ORIGINS.index(int(a.split('_')[0]))
    return ((96,528,352,160),(144,640,384,160),(192,752,416,160))[i]

def world(t,p,i,n):
    # UYUM: yeni ortamda bir ipucunun artık belirleyici olmadığı değişim.
    e="O" if p=="SES" else "ONON"[i]
    b=q.q6.bolum_kur(t,NSEED+PANELS.index(p)*10+ORIGINS.index(t),60+i,e,n)
    if p=="UYUM" and e=="N":
        b["v"][...,1]=0  # yalnız çevrenin gizli kuralı, gördüğü işaretler değişmez
    if p=="SES" and i in (1,3):
        # Teslim başarısı 0,8/0,2 yerine 0,55/0,45. Doğru kararın yönü korunur.
        b['u']=np.clip(.5+6*(b['u']-.5),0.,1.)
    check(np.isin(b['no']//(4**(b['L']-4)),q.bolme()['egitim']).all(),"Eğitim öneki hatası")
    return b

def probes(t,d,p,w,cal):
    # Her saklı önekten bir devam. Önce TEST009 panelini dışla, mümkünse daha öncekileri de.
    skip=set()
    for a in (q.panel9(q.OLCEK9),q.q8.panel8(q.q8.OLCEK8)):
        for v in a.values():skip.update(v)
    skip.update(q.q6.panel6(q.q6.OLCEK)[6]); skip.update(q.q5.panel5(q.q5.OLCEK)[6])
    forbidden=set(np.concatenate(list(q.panel9(q.OLCEK9).values())))
    def fresh(r):
        seq=np.random.default_rng([NSEED,int(r)]).permutation(np.arange(16)+16*r)
        return next(x for taboo in (skip,forbidden) for x in seq if x not in taboo)
    ids=np.array([fresh(r) for r in q.bolme()["sinama"]])
    check(not np.isin(ids//16,q.bolme()['egitim']).any(),'Ölçüm sızıntısı')
    out={}
    for tag,V in [('N',q.q6.V32),('O',q.q5.V16)]:
        v=np.tile(V,(len(ids),1))
        D=q.q6.dizi6(t,np.repeat(ids,len(V)),6,v)
        m,_,z=encode(w,D,np.full(len(D),D.shape[1]),cal)
        if p=='UYUM' and tag=='N':v[:,1]=0
        out[tag]=(m,z,q.q6.hedef6(v,d)==1)
    return out

class Gate:
    """Eşik yalnız geçmiş kanıt düzeyinden öğrenilir. Sonuç bir sonraki devreyi etkiler."""
    def __init__(self,adapt):
        self.history=[]
        self.mu,self.var=.28,.04
        self.left=0
        self.adapt=adapt
        self.stats=[]
    def see(self,credit,h,m):
        self.history=(self.history+[(credit.ravel(),h,m)])[-8:]
        s=0.
        if len(self.history)>=4:
            a,x,y=[np.concatenate(v) for v in zip(*self.history)]
            s=q.celiski_kaniti(a,x,y,np.arange(len(a))//3)
        threshold=float(np.clip(self.mu+1.9*np.sqrt(self.var),.42,1.35)) if self.adapt else .85
        self.left=48 if s>=threshold else max(0,self.left-1)
        if len(self.history)>=4:
            delta=np.clip(s-self.mu,-.8,.8)
            self.mu+=.06*delta
            self.var=.94*self.var+.06*delta**2
        self.stats.append((float(s),threshold))

# Yeni bağlantı adayları. İlk izle son durum bileşenlerinin eşleşmeleri.
def pairs(n):
    r=np.random.default_rng(NSEED)
    left=r.permutation(n//4).repeat(2)
    right=r.integers(n//4,n,size=n//2)
    for i in range(1,len(right),2):
        if right[i]==right[i-1]:
            right[i]=n//4+(right[i]-n//4+1)%(n-n//4)
    return np.column_stack((left,right))
class Net:
    """Kalıcı tek çıkış, geçici iz, deneyime duyarlı fren ve ihtiyaçla eklenen çarpım bağlantıları."""
    def __init__(self,name,n):
        self.name=name
        self.gate=Gate(name!='SABIT') if name in ('SABIT','UYAR','BIRLIKTE') else None
        self.fast=name in ('IZ','BIRLIKTE')
        self.protect=name in ('KORU','KARISIK','BIRLIKTE')
        self.grow=name in ('BUYU','RAST','BIRLIKTE')
        self.w=np.zeros(n)
        self.f=np.zeros(n)
        self.imp=np.zeros(n)
        self.perm=np.random.default_rng(NSEED+1).permutation(n)
        self.pool=pairs(n)
        self.ids=[]
        self.last=None
        self.allow=True
        self.when=[]
        self.avg=0.
        self.count=0
        self.rng=np.random.default_rng(NSEED+2)
    def features(self,z,ids):
        if not len(ids):return z
        a,b=self.pool[ids].T
        return np.column_stack((z,10*z[:,a]*z[:,b]))
    def read(self,m,z,clean=False):
        return m+self.features(z,self.ids)@(self.w if clean else self.w+self.f)
    def opened(self):
        return self.name!='DONUK' and self.allow and (not self.gate or self.gate.left>0)
    def recruit(self,z,g,r,match):
        if len(self.ids)>=LIMIT:return
        # Karar anında adaylar bağlı değildir. Sadece önceki ve bu devrenin
        # toplu geri bildirimi aynı bağı destekliyorsa bir tane ekle.
        a,b=self.pool.T
        scores=(10*z[:,a]*z[:,b]).T@g
        gain=scores/(np.linalg.norm(scores)+1e-10)
        use=None
        avail=np.setdiff1d(np.arange(len(scores)),self.ids)
        if self.name=='RAST':
            if match:use=int(self.rng.choice(avail))
        elif self.last is not None:
            # Önce aday seç, sonra bağımsız yeni devrede sınayıp aç.
            # Aynı yeni örneklerden hem seçim hem doğrulama yapılmaz.
            j=int(avail[np.argmax(np.abs(self.last[avail]))])
            if np.sign(self.last[j])*gain[j]>.15:use=j
        self.last=gain
        if use is not None:
            self.ids.append(use)
            self.when.append(r)
            self.w=np.append(self.w,0.)
            self.f=np.append(self.f,0.)
            self.imp=np.append(self.imp,0.)
    def update(self,z,h,m,action,trace,reward,r,match=False):
        e=2.*action-1
        y=reward-self.avg
        a=(y[:,None]*e*trace)
        if self.opened():
            x=self.features(z,self.ids)
            pred=(m.reshape(16,3)*e).sum(1)*.30
            g=((reward-pred)[:,None]*e*trace).ravel()
            step=.09*(x.T@g)
            if self.protect:
                imp=self.imp[self.perm] if self.name=='KARISIK' else self.imp
                corrected=step/(1+3*imp/(imp.mean()+1e-9))
                step=corrected*(np.linalg.norm(step)/(np.linalg.norm(corrected)+1e-12))
                self.imp=.95*self.imp+.05*(x*x).T@np.repeat(reward>0,3)
            self.w+=step
            if self.fast:self.f=.65*self.f+.65*step
            self.count+=1
            if self.grow:self.recruit(z,g,r,match)
        elif self.fast:self.f*=.65
        if self.gate:self.gate.see(a,h,m)
        self.avg=.9*self.avg+.1*float(reward.mean())

def play(cv,b,r,d,act):
    cv.tur_ac(b['D'][r],b['U'][r],b['v'][r],d,b['u'][r])
    for j in range(3):
        for _ in cv.gozlemler(j):pass
        cv.karar(j,act[:,j])
    cv.bekle(0)
    diff,_,_,dead=cv.sonuc()
    return np.where(diff>=0,1.,-1.),len(dead)

def score(net,probe,clean=False):
    m,z,y=probe
    v=net.read(m,z,clean)
    check(np.isfinite(v).all(),'Sonlu olmayan karar')
    return float(100*np.mean((v>0)==y))

def kos(ad,veriler):
    u,d,p=ad.split('_')
    t=int(u); a=u+'_'+d
    w=network(a,p,veriler)
    before=q.ag_ozeti(w)
    cal=calibrate(w,t)
    T=probes(t,d,p,w,cal)
    seq=[]
    for i,n in enumerate(schedule(a,p)):
        b=world(t,p,i,n)
        U=b['U'].ravel()
        M,H,Z=encode(w,b['D'],U,cal)
        seq.append((b,M.reshape(-1,48),H.reshape(-1,48,H.shape[-1]),Z.reshape(-1,48,Z.shape[-1])))
    results={}; states={'ort':cal[0],'donusum':cal[1]}; first=set()
    for name in ARMS:
        net=Net(name,seq[0][-1].shape[-1])
        cv=q.q6.Cevre6(16)
        total=0; deaths=0; rewards=[]; readout={}; openlog=[]
        def measure(tag):
            readout[tag]=[score(net,T['N']),score(net,T['O']),score(net,T['N'],True),score(net,T['O'],True)]
        measure('ilk')
        for i,(b,M,H,Z) in enumerate(seq):
            for r,(base,h,z) in enumerate(zip(M,H,Z)):
                if name=="GEC32":
                    # Dış kontrol, önceki SABIT kolunun yalnız iki devre önceki kararını görür.
                    net.allow=total>=2 and bool(states['SABIT/kapi'][total-2])
                m=net.read(base,z)
                rnd=b['kesif'][r]
                act=np.where(rnd[...,0]<q.q6.AYAR['kesif'],rnd[...,1]<.5,m.reshape(16,3)>0).astype(int)
                if not total:first.add(act.tobytes())
                reward,lost=play(cv,b,r,d,act)
                deaths+=lost
                rewards.append(float(reward.mean()))
                openlog.append(int(net.opened()))
                net.update(z,h,m,act,b['iz'][r],reward,total,name=='RAST' and total in results['BUYU']['ekleme'])
                total+=1
                if i==1 and r in (0,3,7,15):measure('erken'+str(16*(r+1)))
            measure(('O1','N1','O2','N2')[i])
        # Kalıcı ölçümün salt çıkış ağırlıkları ve etkin bağ kimlikleriyle yeniden kurulması.
        restored=Net("DONUK",len(net.w)-len(net.ids))
        restored.w=net.w.copy()
        restored.ids=net.ids.copy()
        for tag in T:
            check(score(restored,T[tag],True)==score(net,T[tag],True),"Kalıcı okuma uyuşmadı")
        states[name+'/w']=net.w
        states[name+'/f']=net.f
        states[name+'/bag']=np.asarray(net.ids,dtype=int)
        states[name+'/kapi']=np.asarray(openlog)
        if net.gate:states[name+'/kanit']=np.asarray(net.gate.stats)
        l,n,_,_=schedule(a,p)
        on=openlog[l//16:(l+n)//16]
        results[name]=dict(olcum=readout,olum=deaths,odul=float(np.mean(rewards)),adim=net.count,
             acildi=bool(sum(on)),ilk_acik=16*(on.index(1) if 1 in on else len(on)),acik=float(100*np.mean(on)),
             bag_ikinci=sum(l//16<=j<(l+n)//16 for j in net.when),ekleme=net.when,bag=len(net.ids),boyut=len(net.w),birim_devre=len(net.w)*total-sum(r+1 for r in net.when))
    check(np.array_equal(states['GEC32/kapi'][2:],states['SABIT/kapi'][:-2]),'Gecikme kontrolü bozuk')
    check(len(first)==1 and q.ag_ozeti(w)==before,'İlk kararlar veya başlangıç ağı değişti')
    check(results['BUYU']['ekleme']==results['RAST']['ekleme'],'Büyüme bütçesi eşit değil')
    return {'ad':ad,'sureler':schedule(a,p),'kollar':results,'kaynak_korundu':True},q.npz_bayt(states)

def metrics(r):
    x=r['olcum']
    early=lambda i:float(np.mean([x[k][i] for k in ['erken16','erken64','erken128','erken256']]))
    return dict(ilk=x['ilk'][0], erken=early(0),iz_farki=early(0)-early(2),
        N1=x['N1'][2],O2=x['O2'][2],kayip=x['N1'][2]-x['O2'][2],
        eski=x['O2'][3],N2=x['N2'][2],odul=r['odul'],olum=r['olum'],
        basla=r['ilk_acik'],acik=r['acik'],adim=r['adim'],bag=r['bag'],
        bag_ikinci=r['bag_ikinci'],maliyet=r['birim_devre'],acildi=int(r['acildi']))

PAIRS=[('UYAR','SABIT','erken'),('SABIT','GEC32','erken'),('IZ','ACIK','erken'),
       ('KORU','KARISIK','O2'),('BUYU','RAST','N1'),('BIRLIKTE','ACIK','O2')]
def rapor(sonuclar):
    check(all(v.get("kaynak_korundu") and k==v.get("ad") for k,v in sonuclar.items()),"Kayıt kimliği veya kaynak doğrulanamadı")
    check(set(sonuclar)==set(JOBS),'Eksik ölçümle rapor üretilmedi')
    data={}; means={}; comparisons={}
    for p in PANELS:
        rows={a:{k:metrics(sonuclar[a+'_'+p]['kollar'][k]) for k in ARMS} for a in COPIES}
        data[p]=rows
        means[p]={k:{v:float(np.mean([row[k][v] for row in rows.values()]))
                    for v in rows[COPIES[0]][k]} for k in ARMS}
        comparisons[p]={}
        for k,b,v in PAIRS:
            delta={a:row[k][v]-row[b][v] for a,row in rows.items()}
            origins=[float(np.mean([delta[str(t)+'_'+d] for d in 'AB'])) for t in ORIGINS]
            comparisons[p][k]=dict(rakip=b,olcut=v,kokenler=origins,fark=float(np.mean(origins)),
                tekil=delta,pozitif=sum(x>0 for x in origins))
    desc={'ILK':'İlk öğrenme · TEST005 C','UYUM':'Kural değişimi · TEST009 KAPI O2','SES':'Yalnız gürültü · TEST009 KAPI O2'}
    L=['# QHM TEST010 REV1 · mekanizma taraması','',
       '18/18 birim. Üç köken, köken başına iki dünya ve aynı olaylarda 11 kol. Qwen çağrılmadı. Ana ağlar korunuyor.',
       'İlk öğrenme ve kural değişimi ayrı değerlendirildi. Tekrarlar aynı kökeni paylaşır. Bulgular keşif amaçlıdır.','',
       '## Eşleştirilmiş farklar','',
       'Erken puan 16, 64, 128 ve 256. turlardaki canlı okuma ortalamasıdır. N1 ve O2 yeni becerinin ilk öğrenme ve eski ortama dönüş sonundaki kalıcı puanlarıdır. Pozitif fark ilk kol lehine.','',
       '|Karşılaştırma|Ölçüt|İlk öğrenme (puan)|Uyum (puan)|İki panelde de olumlu köken|',
       '|---|---|---:|---:|---:|']
    for k,b,v in PAIRS:
        x,y=[comparisons[p][k] for p in PANELS[:2]]
        win=sum(a>0 and c>0 for a,c in zip(x['kokenler'],y['kokenler']))
        L.append(f"|{k} − {b}|{v}|{x['fark']:+.2f}|{y['fark']:+.2f}|{win}/3|")
    L+=['','## Kontroller','']
    for p in PANELS[:2]:
        z=means[p]
        L.append(f"- {desc[p]} grubunda geçici izi okumak aynı IZ ağına göre erken puanı {z['IZ']['iz_farki']:+.2f} puan değiştirdi. BUYU ortalama {z['BUYU']['bag']:.1f} bağ ekledi.")
    z=means['SES']
    L+=[f"- Kural sabitken gürültü bölümünde SABIT %{z['SABIT']['acik']:.1f}, UYAR %{z['UYAR']['acik']:.1f} açık kaldı. BUYU gürültülü ikinci bölümde {z['BUYU']['bag_ikinci']:.1f}, tüm koşuda ortalama {z['BUYU']['bag']:.1f} bağ ekledi.",
        '- GEC32 aynı sabit açılma dizisini 32 tur sonra uygular. Son iki devre kesildiğinden adım sayısı değişebilir.',
        '- Ek bağ sayısı ve açılış sırası BUYU ile RAST arasında eşit. Büyüme maliyetine aday taraması da eklenir.',
        '- Anlamlılık veya üstünlük kararı verilmez. Eski beceri kaybı, gürültüde gereksiz açılma, ölüm ve donuk kontrolü inceleyin. Ana öğrenciye aktarım yapılmaz.']
    for p,z in means.items():
        L+=['','## '+desc[p],'']
        keys=(['erken','N1','O2','kayip','eski','N2'] if p!='SES' else ['eski'])+['basla','acik','adim','bag','olum','odul']
        L+=['|Kol|'+'|'.join(keys)+'|','|---|'+'---:|'*len(keys)]
        for k,r in z.items():L.append('|'+k+'|'+'|'.join(f'{r[v]:.3f}' for v in keys)+'|')
    L+=['','Eski, O2 sonunda eski görevin kalıcı doğruluğudur. Kayıp = N1 − O2. Başla, ikinci bölümde ilk açık güncellemeye kadar tur sayısıdır, hiç açılmazsa bölüm uzunluğu kullanılır. Açık, ikinci bölümün yüzdesidir. Adım güncelleme devresi, bağ sonradan eklenen bağlantı, ölüm toplam simülasyon kaybı, ödül tur başına ortalama işarettir. Gürültü panelinde yalnız eski görev vardır.']
    print("Eşli ortalama farklar · yüzde puan · ilk öğrenme / uyum")
    for k,b,v in PAIRS:
        print(f"{k} − {b} ({v})  {comparisons['ILK'][k]['fark']:+.2f} / {comparisons['UYUM'][k]['fark']:+.2f}")
    print(f"Gürültüde açık kalma · SABIT %{means['SES']['SABIT']['acik']:.1f} · UYAR %{means['SES']['UYAR']['acik']:.1f}")
    return dict(surum='TEST010 REV1' ,ozet=means,farklar=comparisons,tekil=data,birimler=sonuclar), '\n'.join(L)+'\n'

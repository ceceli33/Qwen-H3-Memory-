"""Öğrenci. Bu modül çevreyi, evre etiketlerini veya puanlayıcıyı içe aktarmaz."""
import numpy as np


def basis(x,centers):
    return (x[:,:16]@centers.T).argmax(1)

def codes(x):
    # TEST014 geçmişindeki erken yönleri benzerliğe göre ayır. Sınıf veya kural yok.
    u,ind=np.unique(x[:,:16].round(3),axis=0,return_index=True)
    out=[]
    for v in x[ind,:16]:
        if not out or (np.array(out)@v).max()<.9999:out.append(v)
    if len(out)>128:raise ValueError('Erken işaret bütçesi aşıldı')
    return np.stack(out)

def encode(x,c,center,axis):
    i=basis(x,c)
    r=((x[:,16:]-center[i])*axis[i]).sum(1)
    # İlk sinyal öncesinde edinilmiş yerel eksen. İkinci terim yön gerektirmeyen ilişkiler için.
    return i,np.where(r>0,1.,-1.)

def design(i,r,n):
    v=np.zeros((len(i),2*n));k=np.arange(len(i))
    v[k,i]=r;v[k,i+n]=.55
    return v

def featfit(x):
    C=codes(x);id=basis(x,C)
    center=[];axis=[]
    for j in range(len(C)):
        f=x[id==j,16:];mu=f.mean(0);f=f-mu
        u=np.linalg.eigh(f.T@f)[1][:,-1]
        if u[np.argmax(abs(u))]<0:u=-u
        center.append(mu);axis.append(u)
    return C,np.stack(center),np.stack(axis)

def reward_log(scores,e,y,linear=False):
    # Üç gürültülü teslimin çoğunluk olasılığı. Güvenilirlik gizli.
    # Satırlar uzman, sütunlar sonuç. Her uzman tüm devre için tek gürültü gücüyle sınanır.
    a=(np.clip(scores,-1,1)*e.ravel()).reshape(-1,len(y),3)
    s=a.sum(2);q=a[:,:,0]*a[:,:,1]*a[:,:,2]
    if linear:q=0.
    # y ±1. Üç güvenilirlikte log-sum-exp, sabit log(2) bütün rakiplerde ortaktır.
    r=np.array([.18,.39,.60])[:,None,None]
    z=np.log1p(.5*y*(r*s-r**3*q)).sum(2)
    return np.log(np.exp(z).mean(0))

def fit(x,y):
    v=x.reshape(len(y),3,-1).sum(1)*.3
    g=v.T@v
    g.flat[::len(g)+1]+=.54
    return np.linalg.solve(g,v.T@y)

def signature(x):
    a=x[:,:16].reshape(-1,3,16)
    return ((a[:,0].T@a[:,1]+a[:,1].T@a[:,2])/32).reshape(-1)

def cosine(a,b):
    return (a@b)/(np.linalg.norm(a)*np.linalg.norm(b)+1.e-12)

def norm(v):return v/(np.linalg.norm(v)+1.e-12)

class Area:
    """Eski yolların sıkıştırılmış okuması + geçici örnekler + ayrı, doğrulanmış katsayılar."""
    def __init__(self,x,old,owner,mode):
        self.enc=featfit(x)
        self.n=len(self.enc[0]);self.mode=mode
        self.W=[];self.tags=[];self.birth=[];self.source=[]
        self.buf=[];self.age=0;self.cur=-1;self.logs=None
        self.w=None;self.ref=None;self.cue=None;self.alarm=[];self.last=-1
        self.receipts=[]
        self.cent=x[:,:16].mean(0)
        self.base=np.outer(self.cent,self.cent).ravel()
        M=self.F(x)
        if mode=='single':
            old=[old[owner]];owner=0
        if mode=='nolegacy':
            old=[np.zeros_like(old[owner])];owner=0
        for j,f in enumerate(old):
            w=np.linalg.lstsq(M,np.sign(f),rcond=1e-8)[0]
            self.W.append(w);self.tags.append(None);self.birth.append(-1);self.source.append('devralınan')
        self.cur=owner
        self.ref=self.W[owner].copy()
        self.w=self.ref.copy()
        self.reset()
        self.prior=np.stack(self.W)
    def F(self,x):
        idx,r=encode(x,*self.enc)
        if self.mode=='flat':r=np.ones_like(r)
        return design(idx,r,self.n)
    def reset(self):
        self.logs=np.zeros(len(self.W));self.sample=[];self.cue=None
    def cue_data(self,x):return signature(x)-self.base
    def observe(self,x):
        self.sample=(self.sample+[self.cue_data(x)])[-3:]
        self.cue=np.mean(self.sample,axis=0)
    def pick(self):
        if self.mode in ("single","fresh"):return self.cur
        a=self.logs.copy()
        if not len(a):return self.cur
        if self.cue is not None and self.mode!="nocue" and not self.logs.any():
            for i,t in enumerate(self.tags):
                if t is not None:a[i]+=10*np.clip(cosine(t,self.cue)-.19,0,1)
        a[self.cur]+=.35
        return int(a.argmax())
    def read(self,F,mode):
        if mode=='MIN':return F@self.W[self.cur]
        if mode=='COLD':return F@self.W[self.pick()]
        if mode=='SECIM' or self.cue is not None or mode=='DONUK':return F@self.W[self.pick()]
        return F@self.w
    def select(self,F,e,y):
        pred=np.stack(self.W)@F.T
        L=reward_log(np.clip(pred*1.7,-1,1),e,y,self.mode=='linear')
        self.logs=np.maximum(-18.,self.logs+L-(self.logs+L).max())
        self.cue=None
    def save(self,n):
        # Gelecek bloklardaki dürüst öngörü ile katsayı kabulü.
        if self.mode=='nosave' or len(self.buf)<6:return
        A,E,y,s=zip(*self.buf)
        cut=max(3,len(A)*2//3)
        P=np.concatenate(A);a=np.concatenate(E);b=np.concatenate(y);q=16*cut
        u=fit(P[:q*3]*a[:q].reshape(-1,1),b[:q])
        L=reward_log((P[q*3:]@u*1.8)[None,:],a[q:],b[q:],self.mode=='linear')[0]
        if self.mode=='guard':
            # Eski katsayıları aynı sonraki örneklerde yeniden sınayan tutucu seçenek.
            base=reward_log(1.8*(np.stack(self.W)@P[q*3:].T),a[q:],b[q:])
            winner=int(base.argmax())
            if L<base[winner]+1.5 and base[winner]>1.25:
                self.cur=winner
                self.receipts.append([n,len(A),float(L),'eski'])
                self.reset()
                return
        if L<1.25 and self.mode!='unchecked':
            self.receipts.append([n,len(A),float(L),'bekle']);return
        temp=fit(P*a.reshape(-1,1),b)
        # Geri çağırma: önce bellekteki yolları sınıyoruz. Aynı işi yapanı çoğaltma.
        sim=np.array([cosine(k,temp) for k in self.W])
        tag=np.mean(s,axis=0)
        if self.mode=='single':
            i=0;self.W[i]=temp
        elif sim.max()>.80:
            i=int(sim.argmax());self.W[i]=.30*self.W[i]+.70*temp
        else:
            cap={'two':2,'four':4}.get(self.mode,10)
            if len(self.W)>=cap:
                i=int(np.argmin(self.birth));self.W[i]=temp;self.tags[i]=None
            else:
                i=len(self.W);self.W.append(temp);self.tags.append(None);self.birth.append(n);self.source.append('deneyim')
        self.tags[i]=tag;self.cur=i;self.birth[i]=n;self.source[i]='deneyim'
        self.receipts.append([n,len(A),float(L),'kabul'])
        self.reset()
    def finish(self,n):
        if self.buf:
            self.save(n);self.buf=[]
        self.reset()
        self.ref=self.W[self.cur].copy();self.w=self.ref.copy();self.prior=np.stack(self.W)
    def update(self,F,x,e,y,n):
        if self.mode=='single':self.cur=0
        self.buf.append((F.copy(),e.copy(),y.copy(),self.cue_data(x)))
        if len(self.buf)>56:self.buf.pop(0)
        self.age+=1
        # Tüm yollar kendi geçmiş sonucunu tahmin eder. Hedef veya evre hiç görülmez.
        L=len(self.buf);split=None
        if L>=9 and self.mode!='single':
            block=self.buf; A,E,Y,T=zip(*block)
            A=np.concatenate(A);E=np.concatenate(E);Y=np.concatenate(Y)
            # Geçmişteki yerleşmiş açıklamayı kısa bir son pencereyle karşılaştır.
            best=0.
            for k in (2,4,7,10):
                if L-k<6:continue
                q=(L-k)*16
                old=fit(A[:q*3]*E[:q].reshape(-1,1),Y[:q])
                P=A[3*q:];ee=E[q:];y0=Y[q:]
                W=np.array([old,-old]+(list(self.prior) if self.mode!='fresh' else []))
                scores=reward_log(1.6*(W@P.T),ee,y0,self.mode=='linear')
                gain=max(0.,float(scores[1:].max()))-scores[0]
                # Yeni bir açıklama ayrı veriden sınanır.
                if k>=4:
                    mid=16*(k//2)
                    new=fit(P[:mid*3]*ee[:mid].reshape(-1,1),y0[:mid])
                    cmp=reward_log(1.6*(np.stack([new,old])@P[mid*3:].T),ee[mid:],y0[mid:],self.mode=='linear')
                    gain=max(gain,cmp[0]-cmp[1])
                # Zamansal bağıntının yönü değişmişse bağımsız bir ayrım ipucu.
                if self.mode!='nocue':
                    a=np.mean(T[:-k],0);b=np.mean(T[-k:],0)
                    if cosine(a,b)<-.43:gain+=5.5
                if gain>best:best=gain;split=k
            if best<8.5:split=None
            if split:
                newpart=self.buf[-split:]
                self.buf=self.buf[:-split];self.save(n)
                self.buf=newpart;self.alarm.append(n);self.reset()
                self.ref=self.W[self.cur].copy();self.prior=np.stack(self.W)
        A,E,Y,T=zip(*self.buf)
        A=np.concatenate(A);E=np.concatenate(E);Y=np.concatenate(Y)
        u=fit(A*E.reshape(-1,1),Y)
        W=self.prior
        if self.mode=='fresh':W=self.ref[None,:]
        W=np.concatenate([W,-W])
        scores=reward_log(1.7*(W@A.T),E,Y,self.mode=='linear')
        j=int(scores.argmax())
        # Kimlik yerine vektör benzerliği, yenilenen iki yuvalı bellekte indis değişebilir.
        if self.mode!='fresh' and scores[j]>1.2:
            self.cur=int(np.argmax([cosine(v,self.prior[j%len(self.prior)]) for v in self.W]))
        alpha=np.clip((scores[j]-1.2)/6,0,1)*np.exp(-len(self.buf)/13.)
        self.w=alpha*W[j]+(1-alpha)*u
        self.cue=None
        if len(self.buf) in (16,32,48):self.save(n)
        self.last=n
class Memory:
    def __init__(self,parent,mode='full'):
        self.mode=mode;self.MOD='TAM';self.regions={};self.n=parent.n;self.active=None;self.pending=None
        h=parent.Hr;L=len(h['m'])
        x=parent.H[0][-3*L:]
        F=parent.k.ozellik(h['z'].astype(float).reshape(-1,192),x)
        V=parent.oku_yol(h['m'].ravel(),F,x,False)
        tags=parent.alanlar(x)
        for label in np.unique(tags):
            k=tags==label
            old=[f[k] for f in V]
            self.regions[int(label)]=Area(x[k],old,parent.et,mode)
        self.index=list(self.regions)
        self.C=np.concatenate([r.enc[0] for r in self.regions.values()])
        self.labels=np.concatenate([np.full(r.n,k) for k,r in self.regions.items()])
    def locate(self,x):
        keys=self.labels[basis(x,self.C)]
        if not np.all(keys==keys[0]):raise ValueError("Bir öğrenme devresinde iki farklı gözlem alanı")
        return int(keys[0])
    def gozle(self,m,z,x):
        self.regions[self.locate(x)].observe(x)
    def oku(self,m,z,x,how=None):
        keys=self.labels[basis(x,self.C)]
        v=np.empty(len(keys))
        for k in np.unique(keys):
            mask=keys==k;s=self.regions[k]
            v[mask]=s.read(s.F(x[mask]),self.MOD if how is None else how)
        return v
    def karar(self,m,z,x):
        if self.pending is not None:raise ValueError('Önce önceki sonucu işle')
        k=self.locate(x)
        s=self.regions[k]
        if self.MOD=='TAM' and k!=self.active:
            if self.active is not None:self.regions[self.active].finish(self.n)
            self.active=k
        F=s.F(x)
        self.pending=(k,F,x)
        return s.read(F,self.MOD)
    def sonuc(self,e,y):
        k,F,x=self.pending;self.pending=None;s=self.regions[k]
        if self.MOD=='SECIM':s.select(F,e,y)
        elif self.MOD=='TAM':s.update(F,x,e,y,self.n);self.n+=1
        elif self.MOD!='DONUK':raise ValueError('kip')

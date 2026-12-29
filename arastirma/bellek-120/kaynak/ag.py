"""QHM 120. Tek ağırlık kümesi, dört bitlik Bağlarca ve yerel değişim."""
from yerel import np, decode_recent, masks, y, bellek, paket, kafes
import struct, zlib

KIP=('tam','tara','sabit','basit','puansiz','sonumsuz','buyu','uykusuz','aninda','son','secimsiz')
def n(a):return int(np.count_nonzero(a))
def sinir(x):return np.clip(x,-3,3).astype('i1')

class Ag:
    def __init__(self,v,c,G,w,code,kip='tam'):
        if kip not in KIP:raise ValueError(kip)
        self.kip=kip
        self.v=v.copy()
        self.c=c.copy()
        self.G=G.copy()
        self.w=w.copy()
        self.b=w[:,:5].copy()
        self.code=code.copy()
        self.h=decode_recent(self.v,self.c,self.code)
        self.D=G[:,:20].astype(float).reshape(27,5,4)
        self.E=self.h[:,:,:5]@self.D+self.h[:,:,5:]
        self.m=np.ones((27,9),bool)
        self.m[:,5:]=False
        self.t=0
        self.oy=np.zeros((27,4),'i1')
        self.puan=np.zeros((27,4),'i1')
        self.yas=np.zeros((27,4),'u1')
        self.kalici=np.zeros((27,4),bool)
        self.bos=np.zeros((27,4),'u1')

    def skor(self):
        return (self.h@self.w[...,None])[...,0]

    def tahmin(self):
        return y.sign(self.skor()).astype('i1')

    def sessiz(self):
        # Bir ek bağ çıkarılırken ilk beş ağırlığın telafisi de hesaba katılır.
        return y.sign(self.skor()[:,:,None]-self.E*self.w[:,None,5:])

    def adim(self,f):
        if f.shape!=(27,4) or not np.isin(f,(-1,0,1)).all():raise ValueError('bildirim')
        kip=self.kip
        self.t+=1
        p=self.tahmin()
        seen=f!=0
        ms=self.m[:,5:].copy()
        isaret=np.sign(self.w[:,5:])
        self.bos=np.where(seen,0,np.minimum(self.bos,250)+1).astype('u1')
        self.oy=sinir(self.oy+f)
        # Son raporu hemen kabul etme ve yalın doygun oy ayrı kıyas kolları.
        if kip=='son':self.oy=np.where(seen,f,self.oy).astype('i1')
        hedef=np.where(self.oy==0,p,np.sign(self.oy)).astype('i1')
        if kip=='sabit':hedef=p
        sade=kip in ('basit','son','sabit')
        fark=(self.sessiz()!=p[:,:,None])&seen[:,:,None]&ms[:,None,:]
        kull=fark.any(1)
        bilgi=np.sign((fark*np.where(p==f,1,-1)[:,:,None]).sum(1)).astype('i1')
        if not sade:
            self.puan=sinir(self.puan+bilgi) if kip!='puansiz' else self.puan
            self.yas=np.where(ms&~kull,np.minimum(self.yas,250)+1,0).astype('u1')
        # Sonraki bağımsız bildirimler desteklerse uzun süre tut. Uyku yeni oy üretmez.
        gece=(self.t%4==0 or kip=='aninda') and not sade and kip!='uykusuz'
        once=self.kalici.copy()
        self.kalici&=self.puan>=0
        if gece:self.kalici|=ms&(self.puan>=2)
        esik=np.where(self.kalici,32,8)
        sil=(self.yas>=esik)&ms
        if kip in ('sonumsuz','buyu') or sade:sil[:]=False
        # Gözlemi kalmayan bir ipucu artık ek bağlantı zorlamaz.
        onem=(self.bos<8) | (kip in ('sonumsuz','buyu') or sade)
        yanlis=((p!=hedef)&onem).any(1)
        ihtiyac=yanlis|sil.any(1)
        sec=np.arange(27) if kip=='tara' else np.flatnonzero(ihtiyac)
        ret=0
        if len(sec):
            H=self.E[sec]
            h=self.h[sec]
            b=self.b[sec].astype(float)
            keys=ms[sec]
            # Bölge içinde olası 16 maskeden birine tek seferde geç.
            X=H[:,None]*masks[None,:,None,:]
            xt=X.swapaxes(2,3)
            gap=hedef[sec]-(h[:,:,:5]@b[:,:,None])[...,0]
            z=np.linalg.solve(xt@X+1e-6*np.eye(4),xt@gap[:,None,:,None])[...,0]
            # Her defasında sabit kesişimden üret. Yuvarlama hatası üst üste binmez.
            W=np.concatenate((b[:,None]+z@self.D[sec].swapaxes(1,2),z),2)
            out=W.astype('<f4')
            hata=abs(out.astype(float)-W).sum(2)+self.G[sec,20,None]*abs(z).sum(2)
            izin=hata<.95*self.G[sec,21,None]
            ret=n(~izin&ihtiyac[sec,None])
            # Tam sessizlikte süresi dolan bir bağ, güçlü komşusunu düşürmesin.
            kilit=(self.bos[sec]>=8).all(1)[:,None]&self.kalici[sec]&~sil[sec]
            izin&=~(kilit[:,None]&~masks[None]).any(2)
            if kip=='buyu':izin&=~(keys[:,None]&~masks[None]).any(2)
            aday=y.sign(out.astype(float)@h.swapaxes(1,2))
            err=((aday!=hedef[sec,None])&onem[sec,None]).sum(2)
            # Önce hata, ardından süresi geçen bağlantılar, boyut, fayda ve değişim.
            deger=self.puan[sec,None] if kip!='secimsiz' else 0
            def bedel(m):
                return (1000*(m&sil[sec,None]).sum(2)+100*m.sum(2)
                        -2*(m*deger).sum(2)-(m*self.kalici[sec,None]).sum(2)
                        +(m!=keys[:,None]).sum(2))
            cost=10000*err+bedel(masks[None])
            cost=np.where(izin,cost,10**7)
            yalniz=10000*((p[sec]!=hedef[sec])&onem[sec]).sum(1)+bedel(keys[:,None])[:,0]
            j=cost.argmin(1)
            ok=(cost[np.arange(len(sec)),j]<yalniz)&ihtiyac[sec]
            self.w[sec[ok]]=out[ok,j[ok]]
            self.m[sec[ok],5:]=masks[j[ok]]
        simdi=self.m[:,5:]
        cikan=ms&~simdi
        giren=simdi&~ms
        zarar=cikan&(self.puan<0)
        degis=ms&simdi&(isaret!=np.sign(self.w[:,5:]))
        self.kalici&=simdi&~degis
        self.puan[degis]=0
        self.yas[degis]=0
        self.puan[~simdi]=0
        self.yas[~simdi]=0
        return dict(yon=n(degis),ac=n(giren),kapat=n(cikan),son=n(cikan&sil),eksi=n(zarar),ek=n(simdi),
           puan=n(bilgi) if not sade and kip!='puansiz' else 0,
           pekis=n(self.kalici&~once),guclu=n(self.kalici),etkin=n(ihtiyac),
           cozum=16*len(sec),ret=ret)

    def ag_bayt(self):
        return paket(kafes._kaydet(self.v,self.m,self.w),self.c)

    def kaydet(self):
        # Yalnız devam için gereken öğrenilmiş durum, kod ve sabit koruma özeti.
        data=struct.pack('<IB',self.t,KIP.index(self.kip))+bellek.encode(self.c.ravel(),4)
        data+=b''.join(x.tobytes() for x in (self.v,self.G,self.b,self.w,self.m,self.code,self.oy,
                                             self.puan,self.yas,self.kalici,self.bos))
        return struct.pack('<4sII',b'Q120',len(data),zlib.crc32(data))+data

    @classmethod
    def ac(cls,blob):
        if not isinstance(blob,bytes) or len(blob)<17:raise ValueError('eksik')
        magic,l,crc=struct.unpack_from('<4sII',blob)
        data=blob[12:]
        if magic!=b'Q120' or l!=len(data) or zlib.crc32(data)!=crc:raise ValueError('bozuk')
        t,k=struct.unpack_from('<IB',data)
        c=bellek.decode(data[5:761],4).reshape(27,56).astype('f')
        pos=761
        def oku(dtype,dims):
            nonlocal pos
            ar=np.frombuffer(data,dtype,count=int(np.prod(dims)),offset=pos).copy().reshape(dims)
            pos+=ar.nbytes
            return ar
        v=oku('<f4',(27,56));G=oku('<f4',(27,22));b=oku('<f4',(27,5))
        w=oku('<f4',(27,9));m=oku('?',(27,9));code=oku('u1',(27,4,28))
        if k>=len(KIP) or not m[:,:5].all() or (w[~m]!=0).any():raise ValueError('maske')
        a=cls(v,c,G,w,code,KIP[k])
        a.b=b;a.m=m;a.t=t
        a.oy,a.puan,a.yas,a.kalici,a.bos=[oku(d,(27,4)) for d in ('i1','i1','u1','?','u1')]
        if pos!=len(data) or a.kaydet()!=blob:raise ValueError('uyumsuz')
        return a

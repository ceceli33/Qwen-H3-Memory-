"""AVUL bağımsız olay belleği. Giriş RGB8 320x400 ve 8.000 mono int16. Ağ ve ham veri dosyaya yazılmaz."""
import numpy as np
from pathlib import Path
import struct,zlib

HEADER=64
MAGIC=b'DKA1'
FORM='<4sBBHIIIffII'
def extract(image,audio):
    # Bölge ortalaması: 4x4 parlaklık, 2x2 iki karşıt renk.
    if image.shape!=(320,400,3) or image.dtype!=np.uint8: raise ValueError('RGB8')
    if audio.shape!=(8000,) or audio.dtype!=np.dtype('<i2'): raise ValueError('PCM16')
    p=image.reshape(4,80,4,100,3).mean(axis=(1,3),dtype=np.float32)
    y=(p@np.array([.299,.587,.114],dtype='f')).ravel()
    c=p.reshape(2,2,2,2,3).mean(axis=(1,3))
    v=np.r_[(y-y.mean())/52,(c[...,0]-c[...,1]).ravel()/48,(c[...,2]-c[...,1]).ravel()/48]
    # Dört kısa zamanda sekiz frekans aralığının log enerjisi.
    w=audio.reshape(4,2000).astype('f')
    e=np.abs(np.fft.rfft(w,axis=1)[:,1:])**2
    a=np.log1p(e.reshape(4,8,125).mean(axis=2)).ravel()
    features=np.clip(np.r_[v,(a-a.mean())/3.5],-1.,1.).astype('f')
    return features

def quant(x,b):
    if b==32: return x.astype('<f4')
    if not 1<=b<=8: raise ValueError('bits')
    return np.rint((np.clip(x,-1,1)+1)*(((1<<b)-1)/2)).astype(np.uint8)
def dequant(x,b):
    if b==32: return x.astype('f')
    return x.astype('f')*(2/((1<<b)-1))-1
def encode(x,b):
    q=quant(x,b)
    if b==32: return q.astype('<f4').tobytes()
    if b==4: return ((q[::2]<<4)|q[1::2]).tobytes()
    return np.packbits((q[:,None]>>np.arange(b-1,-1,-1))&1).tobytes()
def decode(data,b):
    if b==32: return np.frombuffer(data,'<f4').copy()
    t=np.unpackbits(np.frombuffer(data,np.uint8)).reshape(-1,b)
    return dequant(t@(1<<np.arange(b-1,-1,-1)),b)
def file_size(n,b): return HEADER+n*(4+7*b)
class Ring:
    version=1
    def __init__(self,b=4,cap=126,thresholds=(0.,0.)):
        self.b=b; self.cap=cap; self.step=4+7*b
        self.data=bytearray(cap*self.step); self.total=0
        self.thresholds=tuple(float(x) for x in thresholds)
    def put(self,x,tick,flags=3):
        if not 0<=tick<2**24 or flags not in (1,2,3) or len(x)!=56: raise ValueError('frame')
        # Geçersiz duyu için saklanan özellikler daima boşaltılır.
        if not np.isfinite(x).all():raise ValueError('finite')
        if flags!=3:
            x=x.copy()
            if not flags&1: x[:24]=0
            if not flags&2: x[24:]=0
        self.raw_put(encode(x,self.b),tick,flags)
    def raw_put(self,code,tick,flags=3):
        if len(code)!=self.step-4 or not 0<=tick<2**24 or flags not in (1,2,3):raise ValueError('size/time')
        k=(self.total%self.cap)*self.step
        struct.pack_into('<I',self.data,k,(tick<<8)|flags)
        self.data[k+4:k+self.step]=code; self.total+=1
    def dump(self):
        h=struct.pack(FORM,MAGIC,self.version,self.b,self.step,self.cap,self.total,500,*self.thresholds,400,320)
        plain=h.ljust(HEADER-4,b'\0')
        crc=zlib.crc32(self.data,zlib.crc32(plain))
        return plain+struct.pack('<I',crc)+self.data
    @classmethod
    def load(cls,data):
        if len(data)<HEADER: raise ValueError('short')
        magic,ver,b,step,cap,total,dt,tv,ta,w,h=struct.unpack_from(FORM,data)
        if (magic,ver,dt,w,h)!=(MAGIC,cls.version,500,400,320) or b not in [1,2,3,4,8,32] or step!=4+7*b or not cap or len(data)!=HEADER+cap*step: raise ValueError('layout')
        if zlib.crc32(data[HEADER:],zlib.crc32(data[:HEADER-4]))!=struct.unpack_from('<I',data,HEADER-4)[0]:raise ValueError('crc')
        if not np.isfinite([tv,ta]).all() or min(tv,ta)<0 or (cls.version==2 and (b==32 or max(tv,ta)>1)): raise ValueError('thresholds')
        out=cls(b,cap,(tv,ta));out.data[:]=data[HEADER:];out.total=total
        return out
    def rows(self):
        times=[]; flags=[]; features=[]
        for j in range(max(0,self.total-self.cap),self.total):
            k=(j%self.cap)*self.step
            meta=struct.unpack_from('<I',self.data,k)[0]
            times.append(meta>>8);flags.append(meta&255)
            features.append(decode(self.data[k+4:k+self.step],self.b))
        return np.array(times),np.array(flags),np.array(features).reshape(-1,56)
    def recall(self,query,sense):
        # Yalnız sorgulanan duyu karşılaştırılır. Tek ipucunda kayıttaki diğer ÖZET döner.
        if sense not in ('image','audio'): raise ValueError('sense')
        if query is None or not np.isfinite(query).all(): return None
        i=int(sense=='audio'); sl=[slice(0,24),slice(24,56)]
        t,f,mem=self.rows(); valid=(f==3);idx=np.flatnonzero(valid)
        if not len(idx): return None
        q=dequant(quant(np.asarray(query,dtype='f'),self.b),self.b)
        if q.shape!=(24+8*i,): raise ValueError('query')
        distances=np.mean((mem[idx,sl[i]]-q)**2,axis=1)
        if self.version==2:
            dif=quant(mem[idx,sl[i]],self.b).astype(np.int32)-quant(q,self.b).astype(np.int32)
            distances=np.sum(dif*dif,axis=1,dtype=np.int32)
        k=distances.argmin()
        if np.sum(distances==distances[k])!=1:return None
        score=distances[k]
        if self.version==2:
            if len(idx)<2:return None
            score=np.float32(score)/np.float32(np.partition(distances,1)[1])
        if score>=self.thresholds[i]:return None
        return int(t[idx[k]]),mem[idx[k],sl[1-i]].copy()
class RelativeRing(Ring):
    version=2
if __name__=='__main__':
    import sys
    raw=Path(sys.argv[1]).read_bytes()
    bank=(RelativeRing if raw[4]==2 else Ring).load(raw)
    t,f,v=bank.rows()
    print('Yuva',len(t),'Toplam',bank.total,'Bayt',len(bank.dump()),'İlk/son zaman (sn)',t[[0,-1]]*.5)
    print('İlk ses özetiyle arama (zaman adımı, görsel özet)', bank.recall(v[0,24:],'audio'))

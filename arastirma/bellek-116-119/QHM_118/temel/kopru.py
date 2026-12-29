"""Bağlarca DKA1 v2 → QHM 117 3B. Okuma için kayda ait zaman, hedef veya bölge gerekmez."""
import sys,os,struct,zlib
from pathlib import Path
import hashlib
P=Path(__file__).resolve().parent
sys.path[:0]=[str(P/'src'),str(P/'temel')]
import yerel117 as y
import bellek,duyu,kafes
np=y.np
HEADER=struct.Struct('<4sIII')
def sha(b):return hashlib.sha256(b).hexdigest()
def girdi(v,c):
    v=np.asarray(v,dtype='f')
    if v.ndim!=2 or v.shape[1]!=56 or not np.isfinite(v).all():raise ValueError('Girdi')
    region=duyu.yon(v,c)
    diff=v-c[region]
    for s in (slice(0,24),slice(24,56)):
        diff[~np.any(v[:,s],axis=1),s]=0
    return diff/np.maximum(np.linalg.norm(diff,axis=1,keepdims=True),1e-7),region
def paket(kaf,merkez):
    codes=b''.join(bellek.encode(row,4) for row in merkez)
    assert len(codes)==756
    data=codes+kaf
    return HEADER.pack(b'B3D1',len(codes),len(kaf),zlib.crc32(data))+data
def ac(blob):
    if len(blob)<HEADER.size:raise ValueError('Eksik model')
    magic,k,n,crc=HEADER.unpack_from(blob)
    data=blob[HEADER.size:]
    if (magic!=b'B3D1' or k!=756 or k+n!=len(data) or zlib.crc32(data)!=crc):raise ValueError('Geçersiz model')
    c=np.stack([bellek.decode(data[j:j+28],4) for j in range(0,k,28)]).astype('f')
    kafes.dogrula(data[k:])
    return data[k:],c
def ogren(x,eski,geri,model,kol,seed):
    # x sıralı iki dönem içerir. Bölge numarası sağlanmaz. Her dönemin iç sırası serbest.
    if x.shape!=(243,56) or eski.shape!=(108,) or geri.shape!=(135,):raise ValueError('Görev boyutu')
    if not np.isin(np.r_[eski,geri],[-1,1]).all():raise ValueError('Geri bildirim')
    c=duyu.merkezler()
    u,r=girdi(x,c)
    ids=[]
    for lo,hi,n in [(0,108,4),(108,243,5)]:
        a=r[lo:hi]
        if not np.all(np.bincount(a,minlength=27)==n):
            raise ValueError('Dengesiz yönlendirme')
        ids.append(np.argsort(a,kind='stable').reshape(27,n)+lo)
    old,new=ids
    raw,log=kafes.egit(u[np.c_[old,new]],eski[old],geri[new-108],model,kol,seed)
    blob=paket(raw,c)
    raw2,c2=ac(blob)
    assert np.array_equal(c2,c) and raw2==raw
    return blob,log
def sor(blob,decoded):
    raw,c=ac(blob)
    u,r=girdi(np.asarray(decoded,'f'),c)
    return np.asarray(kafes.oku(raw,u,r)).reshape(-1)
def oku_dka(blob,bank):
    # Zamandan ve kayıt konumundan bağımsız. Eksik duyu fiziksel olarak kapatılır.
    z=bellek.RelativeRing.load(bank)
    if z.b!=4 or z.cap!=126 or len(bank)!=4096:raise ValueError('DKA1 v2 4 bit × 126')
    _,f,v=z.rows()
    if not len(f) or not np.isin(f,[1,2,3]).all():raise ValueError('Olay yok veya hatalı duyu')
    v[f==1,24:]=0;v[f==2,:24]=0
    return sor(blob,v)
def tamamla(bank,tek,duyu):
    """Aynı dört bitlik ipucunu bul, başka bir olayı sessizce yapıştırma.
    Bu katı kural anlamsal doğruluk veya gerçek dünya tanıması sağlamaz."""
    if duyu not in ('image','audio') or bank.b!=4:raise ValueError('4 bit tek duyu')
    s=slice(0,24) if duyu=='image' else slice(24,56)
    u=slice(24,56) if duyu=='image' else slice(0,24)
    _,f,v=bank.rows()
    q=np.asarray(tek,'f')
    if q.ndim!=2 or q.shape[1]!=56 or not np.isfinite(q).all():raise ValueError('Tek duyu vektörleri')
    out=np.zeros_like(q);out[:,s]=q[:,s]
    sec=np.zeros(len(q),bool)
    if int((f==3).sum())<2:return out,sec
    a=bellek.quant(v[:,s],4)
    for i,r in enumerate(bellek.quant(q[:,s],4)):
        ids=np.flatnonzero((f==3)&(a==r).all(1))
        if len(ids)==1:
            out[i,u]=v[ids[0],u]
            sec[i]=True
    return out,sec

def yeni_olay(blob,image,pcm):
    r=bellek.RelativeRing(4,126,(.65,.65))
    r.put(bellek.extract(image,pcm),0,3)
    return int(oku_dka(blob,r.dump())[0])
def dogrula_ornek(path):
    # Model ve halka dışında hiçbir öğrenme verisine veya prototip üreticisine erişilmez.
    net=(path/'ag.b3d').read_bytes();data=(path/'olay.avb').read_bytes()
    ans=oku_dka(net,data)
    return {'ag_sha':sha(net),'dka_sha':sha(data),'cevap_sha':sha(ans.astype('i1').tobytes()),
            'cevap':len(ans),'arti':int((ans>0).sum()),'eksi':int((ans<0).sum()),
            'model_bayt':len(net),'dka_bayt':len(data)}
if __name__=='__main__':
    import json
    path=Path(sys.argv[1]) if len(sys.argv)>1 else P/'sonuclar'/'ornek'
    print(json.dumps(dogrula_ornek(path),ensure_ascii=False,indent=1))

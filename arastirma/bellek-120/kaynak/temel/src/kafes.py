"""DKA1 izlerinden seyrek 3B kafese. Dosya G/Ç yapmaz."""
from struct import Struct
from zlib import crc32
import numpy as np

_R, _D, _F, _C = 27, 56, 5, 9
_BAS = Struct("<4sBBH")
_CRC = Struct("<I")
_BAG = np.dtype([("id","u1"), ("w","<f4")], align=False)
KOLLAR = ("ag","sabit","tam","rastgele","basit","korumasiz","uyarlanir",
          "birlesik","denk_basit","denk_rastgele")


def _kaydet(v, m, w):
    import yerel117 as y
    adet = m.sum(1).astype("u1")
    e = np.empty(int(adet.sum()),dtype=_BAG)
    e["id"] = y.SRC[m]
    e["w"] = w[m]
    if not np.isfinite(e["w"]).all() or not np.isfinite(v).all():
        raise ValueError("Sonlu ağırlık gerekli")
    b = (_BAS.pack(b"KFS1",_R,_D,len(e)) + v.astype("<f4").tobytes()
         + adet.tobytes() + e.tobytes())
    return b+_CRC.pack(crc32(b))


def _ac(blob):
    if not isinstance(blob,bytes) or len(blob)<_BAS.size+_CRC.size:
        raise ValueError("Kafes kaydı eksik")
    ad,r,d,l = _BAS.unpack_from(blob)
    if (ad,r,d)!=(b"KFS1",_R,_D) or not _F*r<=l<=_C*r:
        raise ValueError("Kafes başlığı")
    p = _BAS.size+r*d*4
    if len(blob)!=p+r+l*_BAG.itemsize+_CRC.size or crc32(blob[:-4])!=_CRC.unpack_from(blob,len(blob)-4)[0]:
        raise ValueError("Kafes uzunluğu ya da CRC")
    v = np.frombuffer(blob,"<f4",r*d,_BAS.size).reshape(r,d)
    adet = np.frombuffer(blob,"u1",r,p).astype(int)
    e = np.frombuffer(blob,_BAG,l,p+r)
    if (np.any((adet<_F)|(adet>_C)) or int(adet.sum())!=l or np.any(e["id"]>=r)
        or not np.isfinite(v).all() or not np.isfinite(e["w"]).all()):
        raise ValueError("Kafes bağlantıları")
    kaynak = np.repeat(np.arange(r),adet)*r+e["id"]
    if len(np.unique(kaynak))!=l:
        raise ValueError("Yinelenen bağlantı")
    # KFS1 coğrafyası sabit. İlk beş bağlantı zorunlu, ek bağlantılar
    # tanımlı komşulardan aynı sırada seçilir. Okuyucuya eski model gerekmez.
    merkez = np.indices((3,3,3)).reshape(3,-1).T
    ofset = np.asarray([[0,0,0],[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],
                        [0,0,1],[0,0,-1],[1,0,1],[-1,0,-1]])
    olasi = ((merkez[:,None]+ofset)%3)@np.array([9,3,1])
    konum = np.full((r,r),-1,int)
    konum[np.arange(r)[:,None],olasi] = np.arange(_C)
    sira = konum[np.repeat(np.arange(r),adet),e["id"]]
    bas = np.cumsum(adet)-adet
    if (np.any(sira<0) or np.any(sira[bas[:,None]+np.arange(_F)]!=np.arange(_F))
        or np.any(np.diff(sira+np.repeat(np.arange(r)*_C,adet))<=0)):
        raise ValueError("Kaynak yakınlığı veya sırası geçersiz")
    return v,adet,e


def dogrula(blob):
    """Yapısal denetim. Kaynak kimliğini doğrulamaz."""
    v,adet,e = _ac(blob)
    return dict(surum=1,kaynak=len(v),boyut=v.shape[1],bag=len(e),ek=len(e)-_R*_F,
                buyuyen=int((adet>_F).sum()),bayt=len(blob))


def _puan(blob,x,merkez):
    v,adet,e = _ac(blob)
    x = np.asarray(x,dtype=np.float32)
    merkez = np.asarray(merkez)
    if (x.ndim!=2 or x.shape[1]!=_D or not np.isfinite(x).all()
        or merkez.shape!=(len(x),) or merkez.dtype.kind not in "iu"
        or np.any(merkez<0) or np.any(merkez>=_R)):
        raise ValueError("Girdi veya merkez geçersiz")
    if not len(x):
        return np.empty(0)
    n = adet[merkez]
    bas = np.cumsum(n)-n
    p = np.repeat((np.cumsum(adet)-adet)[merkez]-bas,n)+np.arange(n.sum())
    # Yalnız kayıtta açık olan ağırlıklar ve kaynaklar okunur.
    h = np.tanh(np.einsum("ij,ij->i",np.repeat(x.astype(float),n,axis=0),
                          v[e["id"][p]].astype(float)))
    return np.add.reduceat(h*e["w"][p],bas)


def oku(blob,x,merkez):
    """Her sorgu için bir ±1. Merkez dizisi sıfır tabanlıdır."""
    return np.where(_puan(blob,x,merkez)>=0,1,-1).astype(np.int8)


def _koru(a,w0,rapor,m,uyku):
    # Yeni kodu, açık bağlantıların eski kodlarına dikleştir.
    h = a*m[:,None,:]
    u,b = h[:,:4],h[:,4:]
    _,s,v = np.linalg.svd(u,full_matrices=False)
    v = v*(s>1e-10)[:,:,None]
    p = (b-(b@v.swapaxes(1,2))@v)*m[:,None,:]
    hata = rapor-np.einsum("bij,bj->bi",b,w0)
    katsayi = np.linalg.solve(p@p.swapaxes(1,2)+1e-4*np.eye(5),hata[:,:,None])
    w = w0+(p.swapaxes(1,2)@katsayi)[...,0]
    w[uyku] = w0[uyku]
    return (w*m).astype("<f4")


def _sirali(a,w0,rapor,uyku):
    import yerel117 as y
    # Sabit yerel sırada her ek öncekilerin üstüne gelir. Kararlar bölgeseldir.
    m = y.start(_R)
    secim = m.copy()
    en_az = np.full(_R,6)
    for art in range(5):
        etkin = (en_az>0)&~uyku
        if art and not etkin.any():
            break
        if art:
            m[etkin,_F+art-1] = True
        w = _koru(a,w0,rapor,m,uyku)
        son = y.sign(np.einsum("bij,bj->bi",a[:,4:],w))
        hata = np.sum(son!=rapor,axis=1)
        iyi = hata<en_az
        secim[iyi] = m[iyi]
        en_az[iyi] = hata[iyi]
    return secim


def _birlesik(g,model):
    """117'nin seçimini koru. Çelişkili bölgelerde kalan uçları sırayla dene."""
    import yerel117 as y
    a,t,_,_,w0,uyku = g
    rapor = t[:,4:]
    m = y.extend(g,model)
    en_iyi = m.copy()
    w = _koru(a,w0,rapor,m,uyku)
    skor = np.einsum("bij,bj->bi",a[:,4:],w)
    en_az = (y.sign(skor)!=rapor).sum(1)
    for _ in range(_C-_F):
        # Yalnız o anda eksik işareti ve boş bağlantısı bulunan merkezler.
        i,j = np.where((~m[:,_F:]) & ((en_az>0)&~uyku)[:,None])
        if not len(i):
            break
        dene = m[i].copy()
        dene[np.arange(len(i)),j+_F] = True
        w = _koru(a[i],w0[i],rapor[i],dene,uyku[i])
        skor = np.einsum("bij,bj->bi",a[i,4:],w)
        hata = (y.sign(skor)!=rapor[i]).sum(1)
        kare = ((skor-rapor[i])**2).sum(1)
        # Her bölgede hata sayısı, kare kayıp ve son olarak sabit uç sırası.
        sira = np.lexsort((j,kare,hata,i))
        ilk = sira[np.r_[True,np.diff(i[sira])!=0]]
        m[i[ilk]] = dene[ilk]
        # Bir sonraki adım her durumda denenir. Kayıt yalnız sıkı iyileşirse büyür.
        kazanc = ilk[hata[ilk]<en_az[i[ilk]]]
        en_iyi[i[kazanc]] = dene[kazanc]
        en_az[i[kazanc]] = hata[kazanc]
    return en_iyi


def egit(x,eski,rapor,model,kol,seed):
    """56 özellik, dört eski kalibrasyon ve beş gözlenen işaret. Bellekte kayıt döner."""
    import yerel117 as y
    if kol not in KOLLAR:
        raise ValueError("Bilinmeyen kol")
    x = np.asarray(x,dtype=np.float32)
    eski = np.asarray(eski,dtype=float)
    rapor = np.asarray(rapor,dtype=float)
    if (x.shape!=(_R,9,_D) or eski.shape!=(_R,4) or rapor.shape!=(_R,5)
        or not np.isfinite(x).all() or not np.isin(eski,[-1,1]).all()
        or not np.isin(rapor,[-1,1]).all()):
        raise ValueError("Girdi ya da işaret biçimi geçersiz")
    r = np.random.default_rng(seed)
    v = r.normal(size=(_R,_D)).astype("<f4")
    a = np.tanh(np.einsum("rid,rjd->rij",x.astype(float),v[y.SRC].astype(float)))
    w0 = np.zeros((_R,_C),dtype="<f4")
    w0[:,:_F] = (np.linalg.pinv(a[:,:4,:_F],rcond=1e-6)@eski[:,:,None])[...,0]
    ilkskor = np.einsum("bij,bj->bi",a,w0)
    once = y.sign(ilkskor)
    uyku = np.all(once[:,4:]==rapor,axis=1)
    # Seçime geçmiş etiketler yerine kalibre edilmiş ağın verdiği işaretler girer.
    t = np.column_stack([once[:,:4],rapor])
    lottery = r.random((_R,4))
    g = a,t,np.full((_R,4),1.75),lottery,w0,uyku
    m = y.start(_R)
    if kol=="tam":
        m[:] = True
    elif kol=="uyarlanir":
        m = _sirali(a,w0,rapor,uyku)
    elif kol!="sabit":
        ogrenilen = (_birlesik(g,model) if kol in ("birlesik","denk_basit","denk_rastgele")
                     else y.extend(g,model))
        k = ogrenilen[:,_F:].sum(1)
        if kol in ("rastgele","denk_rastgele"):
            m[:,_F:] = np.argsort(np.argsort(lottery,axis=1),axis=1)<k[:,None]
        elif kol in ("basit","denk_basit"):
            m = y.extend(g,model,match=k)
        else:
            m = ogrenilen
        if not np.array_equal(m[:,_F:].sum(1),k):
            raise ArithmeticError("Eşit bağ sayısı korunmadı")
    if kol=="korumasiz":
        w = y.fit(g,m)[1].astype("<f4")
    else:
        w = _koru(a,w0,rapor,m,uyku)
    x0 = x[:,:4].reshape(-1,_D)
    merkez = np.repeat(np.arange(_R),4)
    ilk = _puan(_kaydet(v,y.start(_R),w0),x0,merkez).reshape(_R,4)
    blob = _kaydet(v,m,w)
    son = _puan(blob,x0,merkez).reshape(_R,4)
    # Yalnız gözlenen eski kodların önceki cevabını kullan. Gerçek hedefe bakma.
    geri = np.zeros(_R,bool)
    if kol!="korumasiz":
        geri = (y.sign(ilk)!=y.sign(son)).any(1)
        if geri.any():
            w[geri] = w0[geri]
            blob = _kaydet(v,m,w)
            son = _puan(blob,x0,merkez).reshape(_R,4)
    iyi = y.sign(ilk)==eski
    ek = m[:,_F:].sum(1)
    log = dict(ek=int(ek.sum()),buyuyen=int((ek>0).sum()),eski_kayip=int((iyi&(y.sign(son)!=eski)).sum()),
               eski_once=int(iyi.sum()),bayt=len(blob),degisim=int((w!=w0).sum()),
               sayisal_geri=int(geri.sum()),uyuyan=int(uyku.sum()))
    return blob,log

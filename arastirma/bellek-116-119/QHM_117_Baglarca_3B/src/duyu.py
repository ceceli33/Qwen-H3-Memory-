"""Sentetik görsel ve işitsel olaylar, özgün DKA1 gidiş dönüşü ve duyusal yönlendirme."""
from functools import lru_cache
from pathlib import Path
import sys
import tempfile
import numpy as np

_KOK = Path(__file__).resolve().parent
if str(_KOK.parent / 'temel') not in sys.path:
    sys.path.insert(0, str(_KOK.parent / 'temel'))
import bellek

R, T, D = 27, 9, 56


@lru_cache(maxsize=1)
def _desen():
    # Yalnız duyusal desenler birbirinden ayrı olsun. Görev veya eylem etiketi yok.
    g = np.random.default_rng([177000, 41])
    def desen(n, ayrim):
        secim = []
        for _ in range(10000):
            a = g.permutation(np.r_[np.ones(n//2), -np.ones(n//2)])
            if all(np.count_nonzero(a!=b)>=ayrim for b in secim):
                secim.append(a)
                if len(secim)==R:
                    return np.stack(secim)
        raise RuntimeError('Desen sayısı')
    # Parlaklıkta her iki yönden sekiz hücre, renkte iki karşıt kanal.
    l = desen(16, 5)
    c = g.choice([-1.,1.],(R,8))
    a = desen(32, 11)
    return np.c_[.47*l, .46*c, .47*a]


def _sinyal(x, g):
    # Dört bölgedeki renk farkı ile 16 bölgedeki parlaklığın birleşimi.
    u = x[:16].reshape(4,4)
    dr,db = (48*x[16:24].reshape(2,2,2)).repeat(2,1).repeat(2,2)
    green = 127+52*u-.299*dr-.114*db
    rgb = np.stack([green+dr,green,green+db])
    img = np.clip(np.rint(rgb),0,255).astype('u1').repeat(80,1).repeat(100,2).transpose(1,2,0)
    # Beyaz gürültünün dört zaman diliminde sekiz ayrı bant kazancı.
    z = np.fft.rfft(g.normal(size=(4,2000)))
    z[:,0] = 0.
    z[:,1:] *= np.exp(1.75*x[24:].reshape(4,8)).repeat(125,1)
    pcm = np.fft.irfft(z).ravel()
    pcm = np.rint(pcm*(28000/np.max(np.abs(pcm)))).astype('<i2')
    return bellek.extract(img,pcm)


def ham(seed):
    """27×9×56 float32. Bu dizinin öğrenmeden önce akis ile saklanması gerekir."""
    g = np.random.default_rng([int(seed), 93])
    taban = _desen()
    x = np.empty((R,T,D),'f')
    for t in range(T):
        for i in range(R):
            olay = taban[i]+g.uniform(-.59,.59,D)
            x[i,t] = _sinyal(olay,g)
    return x


def _dosya(banka):
    # Yazıcıdan hiçbir çözümlenmiş özellik alınmaz.
    with tempfile.NamedTemporaryFile(suffix='.avb') as tmp:
        tmp.write(banka.dump())
        tmp.flush()
        raw = Path(tmp.name).read_bytes()
    okunan = bellek.RelativeRing.load(raw)
    if okunan.dump()!=raw:
        raise ValueError('DKA1 gidiş dönüşü')
    return okunan,raw


@lru_cache(maxsize=1)
def _prototip():
    g = np.random.default_rng([177000, 57])
    b = bellek.RelativeRing(4,126,(.65,.65))
    for i,desen in enumerate(_desen()):
        b.put(_sinyal(desen,g),i)
    b,_ = _dosya(b)
    return b.rows()[2].astype('f')


def merkezler():
    """Sabit ve 4 bitlik DKA1 dosyasından okunmuş 27×56 prototip."""
    return _prototip().copy()


def yon(x, merkez=None):
    """Son boyutu 56 olan nicelenmiş diziyi yalnız duyusal yakınlıkla yönlendir."""
    x = np.asarray(x,'f')
    if x.ndim==0 or x.shape[-1]!=D or not np.isfinite(x).all():
        raise ValueError('56 sonlu özellik gerekiyor')
    c = _prototip() if merkez is None else np.asarray(merkez,'f')
    if c.shape!=(R,D) or not np.isfinite(c).all():
        raise ValueError('27×56 sonlu prototip gerekiyor')
    skor = np.zeros(x.shape[:-1]+(R,),dtype='f')
    var = np.zeros(x.shape[:-1],dtype=bool)
    for s in (slice(0,24),slice(24,56)):
        q = x[...,s]
        mevcut = np.any(q!=0,axis=-1)
        var |= mevcut
        fark = q[...,None,:]-c[:,s]
        skor += mevcut[...,None]*np.mean(fark*fark,axis=-1)
    if not np.all(var):
        raise ValueError('İki duyu da eksik')
    return skor.argmin(axis=-1)


def akis(ham,bits=4,flags=3):
    """Bir halkada 108 + 108 + 27 yazım. Çıktılar çözümlenmiş iz dizisi ve son dosyadır."""
    x = np.asarray(ham,'f')
    if x.shape!=(R,T,D) or not np.isfinite(x).all() or bits not in (2,4,8):
        raise ValueError('27×9×56 ve 2, 4 veya 8 bit bekleniyor')
    f = np.broadcast_to(np.asarray(flags),(R,T))
    if not np.isin(f,[1,2,3]).all():
        raise ValueError('Duyu bayrağı 1, 2 veya 3 olmalı')
    f = f.T.reshape(-1).astype('u1')
    sira = x.transpose(1,0,2).reshape(-1,D)
    okuma = np.empty_like(sira)
    banka = bellek.RelativeRing(int(bits),126,(.65,.65))
    bas = 0
    for son in (108,216,243):
        for j in range(bas,son):
            banka.put(sira[j],j,int(f[j]))
        banka,raw = _dosya(banka)
        zaman,duyu,v = banka.rows()
        eski = max(0,son-126)
        if (banka.total!=son or not np.array_equal(zaman,np.arange(eski,son)) or
                not np.array_equal(duyu,f[eski:son])):
            raise ValueError('Yazım sırası veya duyu uyuşmadı')
        # Dört bitte tam sıfır yok. Eksik alanları kayıttaki bayrağa göre kapat.
        v[duyu==2,:24] = 0
        v[duyu==1,24:] = 0
        okuma[bas:son] = v[bas-eski:]
        bas = son
    if len(raw)!=bellek.file_size(126,int(bits)):
        raise ValueError('Halka boyutu')
    return okuma.reshape(T,R,D).transpose(1,0,2).copy(),raw

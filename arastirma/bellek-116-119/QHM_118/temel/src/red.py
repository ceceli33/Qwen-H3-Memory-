"""DKA1 v2 tek duyulu olay okuma, disk ve karşı örnek denetimleri."""
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
import numpy as np

_spec=spec_from_file_location("_dka_baglarca_red",Path(__file__).resolve().parents[1]/"temel"/"bellek.py")
_b=module_from_spec(_spec)
_spec.loader.exec_module(_b)
Ring=_b.RelativeRing
S=(slice(0,24),slice(24,None))
CAP=126
FIRST=117
END=243

def _kod(x):
    return np.rint((np.clip(x,-1,1)+np.float32(1))*np.float32(7.5)).astype('u1')

def _kontrol(ham,blob,bank):
    if not (len(blob)==4096 and bank.total==END and bank.b==4 and bank.step==32
            and bank.cap==CAP and bank.dump()==blob):
        raise ValueError('DKA1 v2 dosyası beklenen düzenle eşleşmedi')
    ticks=np.arange(FIRST,END)
    # Fiziksel sıralamayı ve iki dörtlük alanı rows/decode kullanmadan da aç.
    slots=np.frombuffer(blob,dtype='u1',offset=64).reshape(CAP,32)[ticks%CAP]
    meta=slots[:,:4].copy().view('<u4').ravel()
    q=np.empty((CAP,56),'u1')
    q[:,::2]=slots[:,4:]>>4
    q[:,1::2]=slots[:,4:]&15
    t,f,x=bank.rows()
    if not (np.array_equal(meta>>8,ticks) and np.all((meta&255)==3)
            and np.array_equal(t,ticks) and np.all(f==3)
            and np.array_equal(q,_kod(ham[FIRST:])) and np.array_equal(_kod(x),q)):
        raise ValueError('Zaman, duyu veya dörtlük alan uyuşmadı')
    return dict(bayt=len(blob),toplam=bank.total,kapasite=bank.cap,kalan=len(t),
                ezilen=FIRST,ilk=int(t[0]),son=int(t[-1]),eslesen_kod=int(q.size),
                bayt_ayni=True,esikler=list(bank.thresholds),
                nicemleme_en_buyuk=float(np.abs(ham[FIRST:]-x).max()))

def _bozulma(blob):
    def red(packet):
        try:
            Ring.load(packet)
        except ValueError as exc:
            return str(exc)
        return None
    bit=crc=kesik=0
    for i in range(len(blob)):
        delta=bytearray(blob)
        delta[i]^=1
        cause=red(bytes(delta))
        bit+=int(cause is not None)
        crc+=int(cause=='crc')
        kesik+=int(red(blob[:i]) is not None)
    return dict(bayt=len(blob),tek_bit_denenen=len(blob),tek_bit_ret=bit,
                crc_ret=crc,diger_yapi_ret=bit-crc,kesik_denenen=len(blob),
                kesik_ret=kesik,fazla_denenen=1,fazla_ret=int(red(blob+b'\x00') is not None))

def _sor(bank,ham,idx,i,eski=False):
    sense=('image','audio')[i]
    same=wrong=ret=yer=ozet=sahte=0
    referans=_kod(ham[FIRST:,S[i]])
    cakisan=bolge=0
    for k in idx:
        ipucu=ham[k,S[i]]
        cevap=bank.recall(ipucu,sense)
        if eski:
            cakisan+=int(np.any(np.all(referans==_kod(ipucu),axis=1)))
        if cevap is None:
            ret+=1
            continue
        tick,oz=cevap
        dogru_tick=tick==k
        dogru_oz=np.array_equal(_kod(oz),_kod(ham[k,S[1-i]]))
        yer+=int(dogru_tick)
        ozet+=int(dogru_oz)
        if eski:
            sahte+=1
            bolge+=int(tick%27==k%27)
        elif dogru_tick and dogru_oz:
            same+=1
        else:
            wrong+=1
    if eski:
        assert sahte+ret==len(idx)
        return dict(n=len(idx),ret=ret,sahte=sahte,ipucu_cakisan=cakisan,
                    teslim_ozeti_ayni=ozet,ayni_bolge=bolge)
    assert same+wrong+ret==len(idx)
    return dict(n=len(idx),dogru=same,yanlis=wrong,ret=ret,adres_dogru=yer,
                ozet_dogru=ozet,yanlis_adres=len(idx)-ret-yer,yanlis_ozet=len(idx)-ret-ozet)

def _canli(bank,ham,blob):
    # Eşikler dosyadan okunur. İlk olayda ikinci aday yoktur.
    r=Ring(4,CAP,bank.thresholds)
    rows=[dict(n=0,dogru=0,yanlis=0,ret=0) for _ in S]
    for t,x in enumerate(ham):
        r.put(x,t,3)
        for i,sense in enumerate(('image','audio')):
            h=rows[i]
            h['n']+=1
            ans=r.recall(x[S[i]],sense)
            if ans is None:
                h['ret']+=1
            elif ans[0]==t and np.array_equal(_kod(ans[1]),_kod(x[S[1-i]])):
                h['dogru']+=1
            else:
                h['yanlis']+=1
    if r.dump()!=blob:
        raise ValueError('Canlı yazımın son baytları dosyayla eşleşmedi')
    return rows

def _denge(blob,bank,ham,i):
    sense=('image','audio')[i]
    keys=range(FIRST,FIRST+27)
    ikiz=eksik=yetim=yalniz=0
    # Ayrı kontrollerde tek eksik, iki farklı hedefli ikiz ve tek geçerli satır.
    for k in keys:
        x=ham[k]
        r=Ring.load(blob)
        twin=x.copy()
        twin[S[1-i]]=np.where(x[S[1-i]]<0,1.,-1.)
        assert not np.array_equal(_kod(x[S[1-i]]),_kod(twin[S[1-i]]))
        r.put(x,END)
        r.put(twin,END+1)
        ikiz+=int(Ring.load(r.dump()).recall(x[S[i]],sense) is None)
        # İpucu mevcut, karşı özet yok. Diğer 125 çift yerinde duruyor.
        r=Ring(4,CAP,bank.thresholds)
        for t in range(FIRST,END):
            r.put(ham[t],t,flags=(1<<i) if t==k else 3)
        out=Ring.load(r.dump()).recall(x[S[i]],sense)
        if out is None:eksik+=1
        else:yetim+=int(out[0]==k)
        r=Ring(4,CAP,bank.thresholds)
        r.put(x,k)
        yalniz+=int(Ring.load(r.dump()).recall(x[S[i]],sense) is None)
    absent=[None,np.full(24+8*i,np.nan,'f'),np.full(24+8*i,np.inf,'f')]
    ret=sum(bank.recall(z,sense) is None for z in absent)
    return dict(ikiz=dict(n=len(keys),ret=ikiz,yanlis=len(keys)-ikiz),
                eksik_hedef=dict(n=len(keys),ret=eksik,yanlis=len(keys)-eksik,
                                 eksik_satir_secildi=yetim),
                tek_satir=dict(n=len(keys),ret=yalniz),
                eksik_sorgu=dict(n=len(absent),ret=ret))

def sinama(ham,blob):
    """Aynı diskin iki yönünü temiz olaylara karşı denetle, yalnız sayım döndür."""
    h=np.asarray(ham)
    if h.shape!=(27,9,56) or h.dtype!=np.float32 or not np.isfinite(h).all() or np.abs(h).max()>1:
        raise ValueError('Girdi 27 × 9 × 56 sonlu float32 özet olmalı')
    h=h.transpose(1,0,2).reshape(END,56)
    blob=bytes(blob)
    bank=Ring.load(blob)
    out=dict(kayit=_kontrol(h,blob,bank),bozulma=_bozulma(blob))
    canli=_canli(bank,h,blob)
    # Doğru CRC ile yazılmış fakat yanlış eşlenmiş ayrı kontrol.
    other=h.copy()
    other[FIRST:,24:]=np.roll(other[FIRST:,24:],1,axis=0)
    r=Ring(4,CAP,bank.thresholds)
    for t,x in enumerate(other):
        r.put(x,t,3)
    wrong=Ring.load(r.dump())
    for i,name in enumerate(('gorsel_ses','ses_gorsel')):
        out[name]=dict(canli=canli[i],temiz=_sor(bank,h,range(FIRST,END),i),
                       silinmis=_sor(bank,h,range(FIRST),i,True),
                       kaymis_es=_sor(wrong,h,range(FIRST,END),i),
                       **_denge(blob,bank,h,i))
    return out

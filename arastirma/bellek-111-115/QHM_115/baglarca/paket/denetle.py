"""DKA1 v2 aktarım denetimi. Üretici ve testler bu çalışmaya aittir."""
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import zlib

import numpy as np
from bellek import Ring, RelativeRing, extract, encode, decode

P = Path(__file__).resolve().parent
ESKI = '89334faf848c839da29647f9c139b7725b357c9498ed0f43d19be79174aa02b3'
KAYNAK = {
    'bellek.py': 'd76dc905b8aadf2f30339c6f154bd4c99f8c773814bee7a23abd5fed4e2604e5',
    'oku.c': '99e4574295ddd81a91866abb8908980086547f19489281c4678543db2c4fba2e',
    'LICENSE.md': '6b5d00344bc1ad455d710e4fb5746dd44001154bd96e24d37df9e885f7941f8f',
    'oran_4096.avb': ESKI
}
DUYU = {'image': slice(0,24), 'audio': slice(24,56)}
ILK = 115700


def tam_yukle(raw):
    """Özgün yükleyiciye dokunmadan C okurunun ek biçim denetimlerini uygula."""
    bank = RelativeRing.load(raw)
    if bank.b != 4 or any(raw[36:60]):
        raise ValueError('4 bit ve boş ayrılmış alan bekleniyor')
    dolu = min(bank.cap, bank.total)
    if any(x not in (1,2,3) for x in raw[64:64+32*dolu:32]):
        raise ValueError('duyu bayrağı')
    if any(raw[64+32*dolu:]):
        raise ValueError('kullanılmayan satır')
    return bank


def uyaran(seed):
    # Rastgele 8×10 renkli mozaiğin her parçası 40×40 piksel.
    rng = np.random.default_rng(seed)
    im = rng.integers(15,241,(8,10,3),dtype=np.uint8).repeat(40,0).repeat(40,1)
    # Beş ayrı renkli gürültü parçası. Özütleyicinin 4×8 ızgarasını kullanmaz.
    beyaz = rng.normal(size=(5,1600))
    guc = np.exp(rng.normal(0,1.1,(5,11)))
    zarflar = np.stack([np.interp(np.arange(801), np.arange(11)*80, x) for x in guc])
    a = np.fft.irfft(np.fft.rfft(beyaz)*zarflar).ravel()
    a = np.clip(np.rint(a*2400/np.std(a)),-32768,32767).astype('<i2')
    return im, a, rng


def ipuclari(seed):
    im, a, rng = uyaran(seed)
    yield 'temiz', extract(im,a)
    # Her iki bozulma da tam ham ölçüme uygulanır.
    for ad, piksel, pcm, kayma in [('gurultu', 12, 120, 0), ('kayma_gurultu', 25, 900, 24)]:
        I = np.roll(im,kayma,axis=1) + rng.normal(0,piksel,im.shape)
        A = np.roll(a,10*kayma) + rng.normal(0,pcm,a.shape)
        yield ad, extract(np.clip(np.rint(I),0,255).astype('u1'),
                          np.clip(np.rint(A),-32768,32767).astype('<i2'))


def kabuk(exe, path, duyu, q):
    r = subprocess.run([exe,path,duyu,encode(q,4).hex()], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def sor(exe, path, bank, duyu, q):
    cevap = bank.recall(q,duyu)
    hedef = 'RET' if cevap is None else str(cevap[0])+' '+encode(cevap[1],4).hex()
    assert kabuk(exe,path,duyu,q)==(0,hedef), 'C/Python karar veya karşı iz farkı'
    return cevap


def surum(exe, path):
    buf = (P/'oran_4096.avb').read_bytes()
    bank = tam_yukle(buf)
    assert bank.dump()==buf and bank.total==125 and bank.cap==126
    t,f,v = bank.rows()
    assert set(f)=={3}
    path.write_bytes(buf)
    eski = {}
    for duyu, alan in DUYU.items():
        dogru = 0
        diger = DUYU['audio' if duyu=='image' else 'image']
        for i,tick in enumerate(t):
            y = sor(exe,path,bank,duyu,v[i,alan])
            dogru += int(y is not None and y[0]==tick and np.array_equal(y[1],v[i,diger]))
        eski[duyu] = {'sorgu':len(t),'iki_okuyucu_ayni':len(t),'zaman_ve_karsi_iz_dogru':dogru}
    return bank.thresholds, eski


def yaz(esik, path):
    bank = RelativeRing(4,126,esik)
    # Doğrulama için salt beklenen bayt dizileri. Geri çağırma bunları görmez.
    beklenen = {}
    atilan = {}
    fark = []
    for i in range(150):
        im,a,_ = uyaran(ILK+i)
        assert im.nbytes + a.nbytes == 400000
        x = extract(im,a)
        bayrak = 1 if i%7==0 else (2 if i%11==0 else 3)
        bank.put(x,i,bayrak)
        if bayrak==1:
            x[24:] = 0
        elif bayrak==2:
            x[:24] = 0
        kod = encode(x,4)
        if i>=24:
            beklenen[i] = (bayrak,kod)
        else:
            atilan[i] = (bayrak,kod)
        if bayrak==3 and i>=24:
            fark.extend(abs(x-decode(kod,4)).tolist())
    path.write_bytes(bank.dump())
    del bank
    raw = path.read_bytes()
    bank = tam_yukle(raw)
    t,f,v = bank.rows()
    assert raw==bank.dump() and list(t)==list(range(24,150))
    for tick,flag,x in zip(t,f,v):
        assert (flag,encode(x,4))==beklenen[tick]
        bas = 64+32*(tick%126)
        assert raw[bas:bas+4]==struct.pack('<I',(int(tick)<<8)|int(flag))
        assert raw[bas+4:bas+32]==beklenen[tick][1]
    assert max(fark)<=1/15+1e-6
    return bank, beklenen, atilan, dict(yazilan=bank.total,kapasite=bank.cap,
        bayt=len(raw),ham_bayt_uretilen=150*400000,eski_olay_atilan=len(atilan),
        goruntu_tek=int(sum(f==1)),ses_tek=int(sum(f==2)),iki_duyu=int(sum(f==3)),
        bayt_esligi=len(t),doldur_bosalt_ayni=True,
        nicemleme_ortalama_mutlak_hata=round(float(np.mean(fark)),8),
        nicemleme_azami_mutlak_hata=round(max(fark),8),
        sha256=hashlib.sha256(raw).hexdigest())


def sorgula(exe,path,bank,beklenen,atilan):
    sayac = {}
    for i in range(200):
        tam = i in beklenen and beklenen[i][0]==3
        tip = None
        if i in atilan:
            tip = 'atilan'
        elif i not in beklenen:
            tip = 'yeni'
        elif not tam:
            tip = 'tek_duyulu_kayit'
        for ad, x in ipuclari(ILK+i):
            if not tam and ad!='temiz':
                break
            grup = ad if tam else tip
            for duyu, alan in DUYU.items():
                # Tek duyulu kayıtta yalnız saklanan taraftan ipucu ver.
                if grup=='tek_duyulu_kayit' and beklenen[i][0]!=(1 if duyu=='image' else 2):
                    continue
                s = sayac.setdefault(grup,{}).setdefault(duyu,dict(sorgu=0,dogru_es=0,yanlis_es=0,ret=0))
                y = sor(exe,path,bank,duyu,x[alan])
                s['sorgu'] += 1
                if y is None:
                    s['ret'] += 1
                    continue
                tick,iz = y
                assert tick in beklenen and beklenen[tick][0]==3
                hedef = beklenen[tick][1]
                assert encode(iz,4)==(hedef[12:] if duyu=='image' else hedef[:12])
                s['dogru_es' if tam and tick==i else 'yanlis_es'] += 1
    return sayac


def reddetti(fn,raw):
    try:
        fn(raw)
    except ValueError:
        return True
    return False


def sinir(exe, path, bank):
    raw = bank.dump()
    q = np.zeros(24,dtype=np.float32)
    def c_ret(buf):
        path.write_bytes(buf)
        assert kabuk(exe,path,'image',q)==(2,'')
    # Her konumda bir bit. Üstbilgi, CRC ve veri bölümleri dahil.
    for i in range(len(raw)):
        kop = bytearray(raw)
        kop[i] ^= 1
        assert reddetti(RelativeRing.load,kop)
        c_ret(kop)
    for buf in (raw[:-1],raw+b'\x00'):
        assert reddetti(RelativeRing.load,buf)
        c_ret(buf)
    # CRC doğru olsa bile ayrılmış konum, bayrak ve boş yuva ihlalini ölç.
    eski = (P/'oran_4096.avb').read_bytes()
    kabul = 0
    for poz,deger in ((36,1),(64,0),(64,4),(len(eski)-1,1)):
        kop = bytearray(eski)
        kop[poz] = deger
        struct.pack_into('<I',kop,60,zlib.crc32(kop[:60]+kop[64:]))
        kabul += int(not reddetti(RelativeRing.load,kop))
        assert reddetti(tam_yukle,kop)
        c_ret(kop)
    # Aynı gövde farklı sürüm karar kuralı ile yorumlanamaz.
    eski1 = Ring(4,126,bank.thresholds)
    eski1.total = bank.total
    eski1.data[:] = bank.data
    buf1 = eski1.dump()
    assert Ring.load(buf1).dump()==buf1
    assert reddetti(RelativeRing.load,buf1) and reddetti(Ring.load,raw)
    c_ret(buf1)
    # Görsel sorgu için hiç aday, tek aday, eşitlik, eşikle aynı oran.
    for kayitlar in ([],[0],[0,0],[1,2]):
        mini = RelativeRing(4,3,(.25,.25))
        for i,d in enumerate(kayitlar):
            iz = q.copy()
            iz[0] = (8+d)*2/15-1
            mini.put(np.r_[iz,np.zeros(32)],i)
        path.write_bytes(mini.dump())
        assert sor(exe,path,tam_yukle(path.read_bytes()),'image',q) is None
    return dict(tek_bit_iki_okuyucu_ret=len(raw),boy_ret=2,crc_yeniden_hesapli=4,
                ozgun_python_bicim_ihlali_kabul=kabul,c_ve_ek_python_ret=4,
                v1_kendi_geri_donusu=True,v1_v2_karsilikli_ret=True,c_v1_ret=True,
                belirsiz_sorgu_ret=4)


def olc(folder):
    for fn,digest in KAYNAK.items():
        assert hashlib.sha256((P/fn).read_bytes()).hexdigest()==digest, fn
    exe = folder/'oku'
    path = folder/'halka.avb'
    subprocess.run(['cc','-std=c99','-O2','-Wall','-Wextra','-pedantic',P/'oku.c','-o',exe],check=True)
    esik, eski = surum(exe,path)
    bank,beklenen,atilan,yeni = yaz(esik,path)
    sayac = sorgula(exe,path,bank,beklenen,atilan)
    tanilar = sinir(exe,path,bank)
    n = sum(s['sorgu'] for grup in sayac.values() for s in grup.values())
    m = sum(s['sorgu'] for s in eski.values())
    return {'BAG_0001':{'paket_sha256':KAYNAK,'python_c':eski,'tam_bayt_esligi':True},
            'tohum_araligi':[ILK,ILK+199],'ozgun_esikler':esik,
            'yeni_halka':yeni,'yeni_sorgular':sayac,'sinir':tanilar,
            'python_c_ayni_karar_ve_iz':{'eski':m,'yeni':n,'toplam':m+n,'fark':0}}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Denetimler için Python optimizasyonunu kapatın')
    with tempfile.TemporaryDirectory() as root:
        print(json.dumps(olc(Path(root)),ensure_ascii=False,indent=2,sort_keys=True))

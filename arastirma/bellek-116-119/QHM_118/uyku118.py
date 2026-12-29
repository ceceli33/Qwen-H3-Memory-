"""QHM 118 • DKA1 v2 ile geçici yazım, kaynak denetimi ve kalıcılaştırma kontrolü."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent/'temel'))
import kopru
import numpy as np
bellek = kopru.bellek
N = 24


def _anahtarlar(g):
    """Bir dünya için 48 ayrı görsel ve işitsel olay. Hedeflere erişim yok."""
    bank = bellek.RelativeRing(4, 126, (.65, .65))
    for tick in range(2*N):
        ham = kopru.duyu._sinyal(g.uniform(-.92, .92, 56), g)
        bank.put(ham, tick, 3)
    raw = bank.dump()
    assert len(raw) == 4096 and raw[:6] == b'DKA1\x02\x04'
    t, f, X = bellek.RelativeRing.load(raw).rows()
    assert np.array_equal(t, np.arange(2*N)) and np.all(f == 3)
    assert len({bellek.encode(x,4) for x in X}) == 2*N
    return X[:N].astype(float), X[N:].astype(float)


def _agriliklar(A, B, eski):
    # İlk ağırlıklar gelecekteki örnekler olmadan, yalnız eski olaylardan bulunur.
    w = np.linalg.lstsq(A, eski, rcond=None)[0]
    assert np.max(np.abs(A @ w - eski)) < 1e-8
    # Eski kodları değiştirmeyen doğrultular. B'de 24 yeni ayrı adres var.
    Q = np.linalg.qr(A.T, mode='complete')[0][:, N:]
    D = Q @ np.linalg.pinv(B @ Q)
    assert np.max(np.abs(A @ D)) < 1e-8
    assert np.max(np.abs(B @ D - np.eye(N))) < 1e-8
    return w, D


def _oylar(ilk, tanik):
    a,b,c,d = tanik
    # Bir satır düzeni bütün olaylar için ortak. Kaynaklar herhangi bir doğruluk
    # işareti taşımaz. İlk rapor bütün yöntemlere aynı anda ulaşır.
    return {
        'bagimsiz': ((0,1,2,3,4), [ilk,a,b,c,d]),
        'iki_tanik': ((0,1,2), [ilk,a,b]),
        'kopya': ((0,0,0,1,2), [ilk,ilk,ilk,a,b]),
        'gizli_kopya': ((0,1,2,3,4), [ilk,ilk,ilk,a,b]),
        'ortak_hata': ((0,1,2,3,4), [ilk,a,a,a,a]),
        'tek_tanik': ((0,1), [ilk,a]),
        'eksik': ((0,), [ilk])
    }


def _uyku(kaynak, iz):
    # Geçici izleri topluca geriye oynat. Bir kaynağın yalnız son beyanı sayılır.
    ids, sec = np.unique(kaynak[::-1], return_index=True)
    net = np.asarray(iz[::-1])[sec].sum(0)
    return np.sign(net) if len(ids) > 1 else np.zeros_like(net)


def _uyanik(kaynak, iz):
    # Aynı bildirimi alır almaz toplam oyu ve kararı güncelle.
    defter = {}
    oy = np.zeros_like(iz[0])
    for s, v in zip(kaynak, iz):
        oy = oy - defter.get(s, 0) + v
        defter[s] = v
        karar = np.sign(oy) if len(defter)>1 else np.zeros_like(oy)
    return karar


def _say(yeni, ilk, karar, cevap, kayip):
    # Gerçek hedef yalnız ölçüm aşamasında kullanılır.
    sec = karar != 0
    iyi = ilk == yeni
    dogru = cevap == yeni
    say = lambda x: int(np.sum(x))
    sonuc = dict(n=N, eski_n=N, ilk_dogru=say(iyi), ilk_yanlis=say(~iyi),
                 dogru_kalici=say(sec & dogru), yanlis_kalici=say(sec & ~dogru),
                 bekle=say(~sec), eski_kayip=int(kayip),
                 yanlis_geri=say(~iyi & sec & (karar!=ilk)),
                 dogru_geri=say(iyi & sec & (karar!=ilk)),
                 dogru_bekle=say(iyi & ~sec), yanlis_bekle=say(~iyi & ~sec),
                 kalici=say(sec), degisen=say(sec & (karar!=ilk)))
    assert sonuc['dogru_kalici']+sonuc['yanlis_kalici']+sonuc['bekle']==N
    assert sonuc['yanlis_geri']+sonuc['dogru_geri']==sonuc['degisen']
    return sonuc


def _dunya(seed, i):
    g = np.random.default_rng([int(seed),int(i),118503])
    A,B = _anahtarlar(g)
    eski = g.choice([-1,1],N)
    w,D = _agriliklar(A,B,eski)
    hedef = g.choice([-1,1],N)
    ilk = hedef * np.where(g.random(N)<.25,-1,1)
    tanik = hedef * np.where(g.random((4,N))<.10,-1,1)
    # İlk raporlar aday ağırlıklar olarak denenir. Gerçek hedef ile karşılaştırılmaz.
    bas = B @ w
    aday = D * (ilk - bas)
    gecici = w + aday.sum(axis=1)
    assert np.max(np.abs(B @ gecici - ilk)) < 1e-8
    assert np.max(np.abs(A @ gecici - eski)) < 1e-8
    cikti = {}
    for durum,(kaynak,iz) in _oylar(ilk,tanik).items():
        secim = _uyku(kaynak,iz)
        kollar = {
            'aninda': ilk,
            'oy': np.sign(np.sum(iz,axis=0)),
            'uykusuz': np.zeros_like(ilk),
            'uyku': secim,
            'uyanik': _uyanik(kaynak,iz),
            'korumasiz': secim
        }
        assert np.array_equal(kollar['uyanik'],secim)
        sonuc = {}
        for ad, karar in kollar.items():
            ayni = (karar==ilk)
            ters = (karar!=0) & ~ayni
            if ad == 'korumasiz':
                # Eşit raporlarla aynı çıkışları yalnız yeni kodlar üzerinde çöz.
                kalici = w + np.linalg.lstsq(B,(karar-bas)*(karar!=0),rcond=None)[0]
            else:
                # Onaylanan vektörler korunur, tersine dönülenler yeniden yazılır.
                kalici = w + aday[:,ayni].sum(axis=1) + D[:,ters] @ (karar-bas)[ters]
                assert np.max(np.abs(A @ kalici-eski)) < 1e-8
            # Kararsız adaylar geçici kalır. Sorguda yalnız kalıcı ağırlıkları oku.
            cevap = np.sign(B @ kalici)
            assert np.all(cevap[karar!=0]==karar[karar!=0])
            kayip = np.sum(np.sign(A @ kalici)!=eski)
            sonuc[ad] = _say(hedef,ilk,karar,cevap,kayip)
        assert sonuc['uyku']==sonuc['uyanik']
        cikti[durum] = sonuc
    assert cikti['kopya']['uyku']==cikti['iki_tanik']['uyku']
    assert cikti['gizli_kopya']['uyku']==cikti['kopya']['oy']
    assert cikti['eksik']['uyku']['bekle']==N
    assert cikti['kopya']['oy']==cikti['kopya']['aninda']
    return cikti


def evaluate(seed, n_worlds):
    """Bağımsız eşli testler, JSON'a uygun sayımlar. Kalibrasyon yapılmaz."""
    if int(n_worlds)<1 or int(seed)<0:
        raise ValueError('Pozitif dünya sayısı ve negatif olmayan tohum gerekli')
    toplam = {}
    farklar = []
    for i in range(int(n_worlds)):
        d = _dunya(seed,i)
        farklar.append(d['kopya']['uyku']['dogru_kalici']-d['kopya']['oy']['dogru_kalici'])
        for durum,kollar in d.items():
            for ad,sayim in kollar.items():
                z = toplam.setdefault(durum,{}).setdefault(ad,{})
                for k,v in sayim.items():
                    z[k] = z.get(k,0)+v
    return dict(seed=int(seed), n_worlds=int(n_worlds), eski_dunya=N, yeni_dunya=N,
                kopya_fark_dunya=farklar, kosullar=toplam)

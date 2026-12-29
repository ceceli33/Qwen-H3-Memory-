"""QHM 120 • Aynı çıktılarla CPU maliyeti ve bozuk kayıt denetimi.

İki akışta da aynı sentetik dünyanın 48 adımını kullanırız. İkincisinde
ilk dört bölgenin dışındaki bütün bildirimleri sustururuz. Bu, seyrek
yük ölçümüdür. Davranış deneyinin seyrek anı göreviyle karıştırılmamalı.

Süre dışındaki ilk yürütme, her iki yöntemi birer kez ısıtır. Her adımda
tahminlerin, ağırlıkların ve maskelerin baytlarını karşılaştırır. Ayarlar
farklı olduğundan iki yöntemin dosya başlıkları aynı olmak zorunda değildir.

Sonra her yöntem altı kez çalışır. Sıralama AB, BA, BA, AB, AB, BA.
Her ölçüm taze bir ağdan başlar. Süreye tahmin, güncelleme ve her 12
adımda belleğe kayıt ve yeniden açma girer. Ortam, ilk kurulum, disk ve
eşlik kontrolü girmez. Döngüsel çöp toplama ölçümde geçici olarak kapalıdır.
İşlemci ve geçen süreler 48 adım için milisaniyedir. Hız oranı, tam tarama
CPU ortancasının seçici CPU ortancasına bölümüdür. Bunlar bir tek dünyanın
tekrarlarıdır. Elektrik tüketimi ölçülmemiştir.
"""
import gc
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns, process_time_ns


T = 48
ARA = 12
AB = ('tam', 'tara')
SIRA = (AB, AB[::-1], AB[::-1], AB, AB, AB[::-1])


def _ortam(seed):
    from ortam import hazirla, akis
    v, c, G, w, code, _, _, y = hazirla(seed)
    _, f = akis(seed, y, 'ana', T)
    if f.shape != (T, 27, 4):
        raise ValueError('Gözlem biçimi değişmiş.')
    return (v, c, G, w, code), f


def _basla(girdi, kip):
    from ag import Ag
    return Ag(*(x.copy() for x in girdi), kip=kip)


def _esit(a, b, adim):
    import numpy as np
    for ad, x, y, sekil in [('w', a.w, b.w, (27, 9)),
                           ('m', a.m, b.m, (27, 9)),
                           ('tahmin', a.tahmin(), b.tahmin(), (27, 4))]:
        if (x.shape != sekil or y.shape != sekil or x.dtype != y.dtype
                or x.tobytes() != y.tobytes() or not np.isfinite(x).all()):
            raise AssertionError(f'{adim}. adımda {ad} eşleşmedi veya geçersiz.')


def _isit(girdi, veri):
    """Yalnız denetim ve ısınma. Zamanlanmış ölçümlere dahil edilmez."""
    from ag import Ag
    a, b = [_basla(girdi, kip) for kip in AB]
    _esit(a, b, 0)
    for t, f in enumerate(veri, 1):
        a.adim(f.copy())
        b.adim(f.copy())
        _esit(a, b, t)
        if t % ARA == 0:
            a2, b2 = Ag.ac(a.kaydet()), Ag.ac(b.kaydet())
            _esit(a, a2, t)
            _esit(b, b2, t)
            a, b = a2, b2


def _bir(girdi, kip, veri):
    from ag import Ag
    model = _basla(girdi, kip)
    raporlar = veri.copy()
    duvar = perf_counter_ns()
    cpu = process_time_ns()
    for i, f in enumerate(raporlar, 1):
        model.tahmin()
        model.adim(f)
        if i % ARA == 0:
            model = Ag.ac(model.kaydet())
    cpu = process_time_ns() - cpu
    duvar = perf_counter_ns() - duvar
    return cpu, duvar


def _yuk(girdi, veri):
    import numpy as np
    _isit(girdi, veri)
    sure = {k: [] for k in AB}
    acik = gc.isenabled()
    try:
        gc.disable()
        for sira in SIRA:
            for k in sira:
                sure[k].append(_bir(girdi, k, veri))
    finally:
        if acik:
            gc.enable()

    sonuc = dict(esit=True, adim=T, acma=T // ARA,
                  rapor=int(np.count_nonzero(veri)))
    for k in AB:
        cpu, duvar = np.asarray(sure[k]).T
        q1, orta, q3 = np.quantile(cpu / 1e6, [.25, .5, .75])
        sonuc[k] = dict(cpu_ms=round(float(orta), 6),
                        q25_ms=round(float(q1), 6), q75_ms=round(float(q3), 6),
                        duvar_ms=float(np.median(duvar) / 1e6),
                        cpu_ns=cpu.tolist(), duvar_ns=duvar.tolist())
    sonuc['hiz'] = round(sonuc['tara']['cpu_ms'] / sonuc['tam']['cpu_ms'], 5)
    return sonuc


def _olc(seed):
    # Yalnız ayrı ölçüm sürecinin işlemcisini sınırla. NumPy henüz yüklenmedi.
    if not hasattr(os, 'sched_setaffinity'):
        raise RuntimeError('Tek işlemcili ölçüm Linux üzerinde çalıştırılmalıdır.')
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    girdi, ana = _ortam(seed)
    seyrek = ana.copy()
    seyrek[:, 4:, :] = 0
    kosullar = {ad: _yuk(girdi, v) for ad, v in [('ana', ana), ('seyrek', seyrek)]}
    if len(os.sched_getaffinity(0)) != 1 or len(list(Path('/proc/self/task').iterdir())) != 1:
        raise RuntimeError('Tek işlemci ve tek iş parçacığı şartı sağlanmadı.')
    return dict(tohum=seed, adim=T, blok=len(SIRA), isinma=1, kayit_arasi=ARA,
                islemci=1, is_parcacigi=1, joule=None, kosullar=kosullar)


def olc(seed):
    """Bağımsız, tek iş parçacıklı süreçte CPU deneyi."""
    env = os.environ.copy()
    for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
              'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
        env[k] = '1'
    p = subprocess.check_output([sys.executable, '-B', str(Path(__file__).resolve()),
                                 str(int(seed))], env=env)
    return json.loads(p)


def boz(seed):
    """Dört duraklamalı devamı sınar, 6 bit değişikliği ve 3 biçim hatası dener."""
    from ag import Ag
    girdi, ana = _ortam(seed)
    a, b = [_basla(girdi, 'tam') for _ in range(2)]
    boyut = []
    for i, f in enumerate(ana, 1):
        a.tahmin()
        b.tahmin()
        a.adim(f.copy())
        b.adim(f.copy())
        if i % ARA == 0:
            data = b.kaydet()
            boyut.append(len(data))
            b = Ag.ac(data)
            if b.kaydet() != data or a.kaydet() != data:
                raise AssertionError(f'{i}. adımda kayıt baytları eşleşmedi.')
        _esit(a, b, i)

    hatalar = {'bos': b'', 'kesik': data[:-1], 'fazla': data + b'\x00'}
    for j in (0, len(data)//5, 2*len(data)//5, 3*len(data)//5, 4*len(data)//5, len(data)-1):
        hatalar[f'bit_{j}'] = data[:j] + bytes([data[j] ^ 1]) + data[j+1:]
    ret, kabul = [], []
    for ad, dosya in hatalar.items():
        try:
            Ag.ac(dosya)
        except ValueError:
            ret.append(ad)
        else:
            kabul.append(ad)
    return dict(tohum=int(seed), adim=T, acma=len(boyut), bayt=boyut,
                devam_esit=True, deneme=len(hatalar), ret=len(ret),
                reddedilen=ret, kabul=kabul)


if __name__ == '__main__':
    print(json.dumps(_olc(int(sys.argv[1])), allow_nan=False))

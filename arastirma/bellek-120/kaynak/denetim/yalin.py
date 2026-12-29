"""QHM 120 • Ana sonuçlar görüldükten sonra eklenen yalın oy kıyası.

127100–127103 tohumlarıyla ana akışın dört yeni dünyası. Her dünyada
48 adım ve adım başına aynı sırada 108 hazır adres. Ham oya ilk tahminler
tam ağdan ücretsiz aktarılır. Ham oy görüntüyü ve sesi adreslemez, eski
135 yanıtı saklamaz ve ağ üretmez. 216 bayt, yalnız iki int8 dizisidir.

Her yöntemde aynı işaret denetimi ve aynı tahmin, güncelleme çağrı sırası
kullanılır. Kurulum, ilk tahmin aktarımı, kayıt, yeniden açma ve doğruluk
ölçümü süreye dahil değildir. Isınma ve eşlik denetimi önce yapılır.
Ardından üç yöntemin altı sırası ileri ve geri uygulanır. Her blokta
her yöntem bir kez özgün ilk durumdan 48 adım çalışır. On iki tekrar
aynı dünyaya ait zaman ölçümleridir. Bu ek kıyas ana kararı değiştirmez.
"""
import os
import sys
import json
import gc
from itertools import permutations
from pathlib import Path
from time import process_time_ns

for name in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS',
             'BLIS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'
if __name__ == '__main__':
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})

import numpy as np
from ag import Ag
from ortam import hazirla, akis


T = 48
KOLLAR = ('tam', 'basit', 'ham')
SIRA = tuple(permutations(KOLLAR))
SIRA = SIRA + SIRA[::-1]


class Oy:
    def __init__(self, ilk):
        self.oy = np.zeros_like(ilk, dtype='i1')
        self.son = ilk.astype('i1', copy=True)

    def tahmin(self):
        return self.son.copy()

    def adim(self, f):
        # Aynı girdi denetimi Ag.adim içinde de çalışır.
        if f.shape != (27, 4) or not np.isin(f, (-1, 0, 1)).all():
            raise ValueError('bildirim')
        np.add(self.oy, f, out=self.oy)
        np.clip(self.oy, -3, 3, out=self.oy)
        np.sign(self.oy, out=self.son, where=self.oy != 0)


def kontrol(kur, truth, feedback):
    """Isınma. Her tahmin bildirimden önce alınır. Etiket ağa girmez."""
    iz, son, puan, oy = {}, {}, {}, {}
    for k in KOLLAR:
        ag = kur(k)
        tahmin = []
        sayac = []
        for f in feedback:
            tahmin.append(ag.tahmin().copy())
            ag.adim(f)
            sayac.append(ag.oy.copy())
        iz[k] = np.stack(tahmin)
        oy[k] = np.stack(sayac)
        son[k] = ag.tahmin()
        puan[k] = int(np.count_nonzero(iz[k] == truth))
    def fark(x):
        return {k: int(np.count_nonzero(x[k] != x['tam'])) for k in KOLLAR[1:]}
    tablo = Oy(iz['tam'][0])
    return dict(deneme=int(truth.size), dogru=puan, on_fark=fark(iz),
                oy_fark=fark(oy), son_fark=fark(son),
                ham_bayt=tablo.oy.nbytes + tablo.son.nbytes)


def dunya(seed):
    x = hazirla(seed)
    truth, feedback = akis(seed, x[-1], 'ana', T)
    feedback.flags.writeable = False
    ilk = Ag(*x[:5], kip='tam').tahmin()

    def kur(k):
        return Oy(ilk) if k == 'ham' else Ag(*x[:5], kip=k)

    sayim = kontrol(kur, truth, feedback)
    sure = {k: [] for k in KOLLAR}
    acik = gc.isenabled()
    try:
        gc.disable()
        for sira in SIRA:
            for k in sira:
                ag = kur(k)
                bas = process_time_ns()
                for f in feedback:
                    ag.tahmin()
                    ag.adim(f)
                sure[k].append(process_time_ns() - bas)
    finally:
        if acik:
            gc.enable()
    ms = {k: float(np.median(a) / 1e6) for k, a in sure.items()}
    return dict(tohum=seed, **sayim, cpu_ms=ms, cpu_ns=sure,
                tam_bolu_ham=round(ms['tam'] / ms['ham'], 5),
                basit_bolu_ham=round(ms['basit'] / ms['ham'], 5))


def calistir():
    rows = [dunya(i) for i in range(127100, 127104)]
    if len(os.sched_getaffinity(0)) != 1 or len(list(Path('/proc/self/task').iterdir())) != 1:
        raise RuntimeError('Tek çekirdek veya iş parçacığı koşulu karşılanmadı.')
    def toplam(alan):
        return {k: sum(r[alan][k] for r in rows) for k in rows[0][alan]}
    ms = toplam('cpu_ms')
    return dict(akim='ana', T=T, N=len(rows), blok=len(SIRA), islemci=1,
                is_parcacigi=1, deneme=sum(r['deneme'] for r in rows),
                dogru=toplam('dogru'), on_fark=toplam('on_fark'),
                son_fark=toplam('son_fark'), oy_fark=toplam('oy_fark'),
                ortanca_toplam_ms={k: round(v, 7) for k, v in ms.items()},
                tam_bolu_ham=round(ms['tam'] / ms['ham'], 5),
                basit_bolu_ham=round(ms['basit'] / ms['ham'], 5),
                tam_bolu_basit=round(ms['tam'] / ms['basit'], 5),
                dunyalar=rows)


if __name__ == '__main__':
    print(json.dumps(calistir(), ensure_ascii=False, sort_keys=True, indent=1,
                     allow_nan=False))

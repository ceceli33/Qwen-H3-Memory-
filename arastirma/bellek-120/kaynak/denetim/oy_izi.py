"""QHM 120 • Sonradan eklenen eşli kontrol. Ana çalışma planının dışındadır.

QHM_120 dizininden veya onu PYTHONPATH'e ekleyip çalıştırın.
python3 -B oy_izi.py > oy_izi.json
Bağların kapanmasından sonra yalnız oy izini sıfırlayan yapay bir müdahale.
"""
import json
import os
from collections import Counter
from pathlib import Path
import sys

for k in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'BLIS_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[k] = '1'
for path in (Path(__file__).resolve().parent, Path(__file__).resolve().parent.parent):
    if (path / 'ag.py').is_file() and (path / 'ortam.py').is_file():
        sys.path.insert(0, str(path))
        break

import numpy as np
from ag import Ag
from ortam import hazirla


SEEDS = list(range(127000, 127008))
NOISY_SINGLE = set(np.random.default_rng([127, 120, 4]).permutation(SEEDS)[:2].tolist())
if not __debug__:
    raise SystemExit('Denetimler açık olmalı.')


def n(a):
    return int(np.count_nonzero(a))


def old_loss(a, h, old):
    scores = (h @ a.w[..., None])[..., 0]
    assert np.isfinite(scores).all()
    return (scores * old <= 0)


def twins(saved):
    x, z = Ag.ac(saved), Ag.ac(saved)
    assert x.kaydet() == z.kaydet() == saved
    z.oy.fill(0)
    assert x.__dict__.keys() == z.__dict__.keys()
    for name, value in vars(x).items():
        other = getattr(z, name)
        if name == 'oy':
            assert n(value) == 108 and not n(other)
        elif isinstance(value, np.ndarray):
            assert (value.dtype, value.shape, value.tobytes()) == (other.dtype, other.shape, other.tobytes())
        else:
            assert value == other
    assert np.array_equal(x.tahmin(), z.tahmin())
    return (x, z)


def world(seed):
    v, c, G, w, code, h, old, y = hazirla(seed)
    a = Ag(v, c, G, w, code, 'tam')
    silent = np.zeros_like(y)
    loss = old_loss(a, h, old)
    init = n(a.tahmin() == y)
    for _ in range(12):
        a.adim(y)
        loss |= old_loss(a, h, old)
    learned = n(a.tahmin() == y)
    links = n(a.m[:, 5:])
    vote12 = a.oy.copy()
    for _ in range(40):
        a.adim(silent)
        loss |= old_loss(a, h, old)
    assert a.t == 52 and np.array_equal(vote12, a.oy) and np.array_equal(a.oy, 3 * y)
    saved = a.kaydet()
    pre = a.tahmin()
    # Tek ipucu rastgele ve etiketlere bakılmadan seçilir. 8 dünyanın ikisinde
    # bu işaret ters. 108'lik koşulda aynı işaret dahil tam 27/108 yanlış.
    g = np.random.default_rng([seed, 120, 5])
    order = g.permutation(y.size)
    single = np.zeros_like(y, dtype=bool)
    single.flat[order[0]] = True
    wrong = np.zeros_like(single)
    start = 0 if seed in NOISY_SINGLE else 1
    wrong.flat[order[start:start+27]] = True
    assert n(wrong) == 27 and n(wrong & single) == int(seed in NOISY_SINGLE)
    base = dict(baslangic=init, oniki=learned, bag12=links, bag52=n(a.m[:, 5:]),
                donus=n(pre == y), oy_dogru=n(np.sign(a.oy) == y), oy_bayt=a.oy.nbytes,
                tek_yanlis=n(wrong & single), tek_ilk_dogru=n(single & (pre == y)))
    branches = {}
    paths = [('yok', silent, silent)]
    for tag, first in [('temiz', y.copy()), ('gurultu', np.where(wrong, -y, y).astype('i1'))]:
        paths.extend([('tek_' + tag, np.where(single, first, 0).astype('i1'), silent),
                      ('tum_' + tag, first, silent), ('surekli_' + tag, first, y)])
    for name, first, later in paths:
        pair = twins(saved)
        results = {'1': {}, '4': {}}
        decisions = np.zeros_like(single)
        count = 0
        for t in range(1, 5):
            f = first if t == 1 else later
            decisions |= f != 0
            count += n(f)
            assert count == (0 if name == 'yok' else 1 if name.startswith('tek_')
                             else 108 * t if name.startswith('surekli_') else 108)
            for label, b in zip(('oylu', 'sifir'), pair):
                b.adim(f.copy())
                loss |= old_loss(b, h, old)
                pred = b.tahmin()
                if t in (1, 4):
                    ok = pred == y
                    results[str(t)][label] = dict(
                        dogru=n(ok), yanit=y.size, bag=n(b.m[:, 5:]), bildirim=count,
                        ilk_yanlis=n((first != 0) & (first != y)), bildirilen=n(decisions),
                        bildirilen_dogru=n(decisions & ok), sessiz_dogru=n(~decisions & ok),
                        duzelen=n(ok & (pre != y)), bozulan=n(~ok & (pre == y)))
            if t in (1, 4):
                results[str(t)]['fark'] = dict(
                    karar=n(pair[0].tahmin() != pair[1].tahmin()),
                    net=results[str(t)]['oylu']['dogru'] - results[str(t)]['sifir']['dogru'])
        branches[name] = results
    base['gecmis_kayip'] = n(loss)
    base['gecmis_n'] = old.size
    assert a.kaydet() == saved
    return dict(tohum=seed, temel=base, kosullar=branches)


def add(rows):
    total = Counter()
    for r in rows:
        total.update(r)
    return dict(total)


def run():
    rows = [world(seed) for seed in SEEDS]
    total = add(r['temel'] for r in rows)
    assert total['tek_yanlis'] == 2 and total['gecmis_n'] == 1080
    branches = {}
    for key in rows[0]['kosullar']:
        branches[key] = {s: {a: add(r['kosullar'][key][s][a] for r in rows)
                             for a in ('oylu', 'sifir', 'fark')} for s in ('1', '4')}
    assert branches['tum_gurultu']['1']['oylu']['ilk_yanlis'] == 216
    return dict(
        kapsam='Sonradan kontrol. Dönüşten önceki t=52 durumundan iki kopya. Yalnız ikincinin 108 bayt oy izi sıfırlanır.',
        akis='İlk 12 adım 108 doğru bildirim, ardından 40 adım hiç bildirim yok. Hedefler hep aynı.',
        donus='yok 0, tek yalnız bir, tum yalnız ilk adım 108, surekli her adım 108 bildirim. Son üç adımda verilen her bildirim doğru.',
        gurultu='İlk adımda ters işaretler tek için 2/8 ve tümü için 27/108. Aynı işarette eşli ve rastgele seçilmiş.',
        olcum='donus ilk yeni bildirimden önce. 1 ve 4 ilgili adımdan sonra. Her dünyada 108 değişebilir, 135 korunan yanıt. Bağ sayısı ek bağlarla sınırlı.',
        guvenlik='gecmis_kayip, kurulumdan itibaren herhangi bir adımda herhangi bir kolda en az bir kez bozulan benzersiz eski işaretler.',
        eslik='Her denemede iki kopyanın oy dışındaki tüm başlangıç alanları, veri türleri, değerleri ve ağ tahminleri aynı. Oy silme yapay müdahaledir.',
        oy_bayt_dunya=108, temel=total, kosullar=branches, dunyalar=rows)


if __name__ == '__main__':
    print(json.dumps(run(), indent=1, sort_keys=True, ensure_ascii=False, allow_nan=False))

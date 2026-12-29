"""QHM 120 • sentetik dünya, DKA1 doğrulaması ve önceden tanımlanmış akışlar.

Her bölgede 5 eski ve 4 güncellenebilir ipucu vardır. İlk 5 ipucu için
doğru işaret başlangıç eğitiminde verilir. Son 4 ipucunun gerçek işareti
ağın girdilerine, başlangıç ağırlıklarına ve koruma özetine girmez.
Ağ her adımda önce tahmin eder, ardından o adımın bildirimini alır.
İpuçları aynı kalır. Sınanan, bu ipuçlarının değişen ikili ilişkileridir.

Adımlar 0'dan başlar. Durgun koşulda tüm işaretler doğru bildirilir.
Kopya ve seyrek koşulları durgun ile eşlidir. Kopyada her 48 adımın
12–17 aralığında 18 yanlış işaret 6 kez tekrar edilir. Seyrekte 12–35
aralığında dört bölgede tüm raporlar kesilir. Bu ikisinde diğer işaretler
tam ve doğru kalır. Kopya, tekrarlı yanlış bildirim baskısını sınar.

Ana koşulda her 12 adımda 9 bölgenin ikişer işareti tersine döner.
Sıra temel, A ters, A ve B ters, B ters, yeniden temel. Hızlı koşulda
aynı evreler dörder adımdır. İkisinde de aynı rapor maskesi ve gürültü,
%75 gözlenme olasılığı ve her gözlemde bağımsız %10 hata kullanılır.
Uzun akış başa dönüp rastgele sayı üretimini tekrarlamaz.
"""
from dunya118 import World
from yerel import bellek, decode_recent, guard, np


def hazirla(seed):
    """Ağ için v,c,G,w,code ve yalnızca değerlendirici için h0,old,y döndür."""
    q = World(int(seed))
    order = np.argsort(q.keys, axis=1)
    keys = np.take_along_axis(q.keys, order, axis=1)
    if not np.array_equal(keys, np.arange(243).reshape(9, 27).T):
        raise ValueError("DKA1 yönlendirme sırası uyuşmadı")
    h = np.take_along_axis(q.a, order[:, :, None], axis=1)
    labels = np.take_along_axis(q.labels, order, axis=1).astype("i1")
    h0, old, y = h[:, :5].copy(), labels[:, :5].copy(), labels[:, 5:].copy()

    # 119'daki tek adımlı ağdan farklı olarak 135 başlangıç işaretinin
    # tamamını bilinen işaretlerle kuruyoruz. Tekil bölgeleri atlamıyoruz.
    w = np.zeros((27, 9), dtype="<f4")
    w[:, :5] = np.linalg.solve(h0[:, :, :5], old[:, :, None])[:, :, 0]
    scores = (h0 @ w[:, :, None])[:, :, 0]
    if not np.isfinite(scores).all() or np.any(scores * old <= 0):
        raise ArithmeticError("Başlangıçta eski işaretler korunamadı")
    G = guard(h0, w)
    if G.shape != (27, 22) or not np.isfinite(G).all() or np.any(G[:, 21] <= 0):
        raise ArithmeticError("Koruma özeti geçersiz")

    ring = bellek.RelativeRing.load(q.bank)
    ticks, flags, x = ring.rows()
    if (ring.b != 4 or ring.step != 32 or ring.cap != 126 or
            ring.dump() != q.bank or not np.array_equal(ticks[-108:], np.arange(135, 243))
            or not (flags[-108:] == 3).all()):
        raise ValueError("DKA1 v2 olay düzeni uyuşmadı")
    recent = x[-108:].reshape(4, 27, 56).transpose(1, 0, 2)
    code = np.frombuffer(bellek.encode(recent.ravel(), 4), "u1").reshape(27, 4, 28).copy()
    decoded = bellek.decode(code.tobytes(), 4).reshape(27, 4, 56)
    if not np.array_equal(decoded, q.x[keys[:, 5:]]):
        raise ValueError("28 baytlık duyusal kod eşleşmedi")
    if not np.array_equal(decode_recent(q.v, q.c, code), h[:, 5:]):
        raise ValueError("Açılan kodun ağ etkinlikleri eşleşmedi")
    return q.v, q.c, G, w, code, h0, old, y


def akis(seed, y, kosul, T=48):
    """Gizli doğrular ve bildirimler, ayrı int8 dizileri. Sıfır bildirim yok demek."""
    if kosul not in ("ana", "durgun", "kopya", "seyrek", "hizli"):
        raise ValueError(kosul)
    if not isinstance(T, (int, np.integer)) or T < 1:
        raise ValueError("En az bir adım gerekli")
    y = np.asarray(y)
    if y.shape != (27, 4) or not np.isin(y, [-1, 1]).all():
        raise ValueError("27 × 4 ikili işaret gerekiyor")
    seed = int(seed)
    gen = np.random.default_rng([seed, 120, 1])
    regions = gen.permutation(27)
    # A ve B ayrık, değişmeyen son dokuz bölge doğal kontrol.
    a = np.zeros((27, 4), dtype=bool)
    b = np.zeros_like(a)
    for i, mask in enumerate((a, b)):
        for r in regions[9*i:9*(i+1)]:
            mask[r, gen.permutation(4)[:2]] = True
    t = np.arange(T)
    truth = np.broadcast_to(y, (T, 27, 4)).astype("i1", copy=True)
    if kosul in ("ana", "hizli"):
        phase = (t // (12 if kosul == "ana" else 4)) % 4
        flip = np.stack((np.zeros_like(a), a, a | b, b))[phase]
        truth[flip] *= -1
        seen = np.random.default_rng([seed, 120, 2]).random(truth.shape) < .75
        error = np.random.default_rng([seed, 120, 3]).random(truth.shape) < .10
        feedback = truth.copy()
        feedback[error] *= -1
        feedback[~seen] = 0
    else:
        feedback = truth.copy()
        if kosul == "kopya":
            burst = (t % 48 >= 12) & (t % 48 < 18)
            feedback[burst[:, None, None] & a] *= -1
        if kosul == "seyrek":
            silent = (t % 48 >= 12) & (t % 48 < 36)
            feedback[np.ix_(silent, regions[:4])] = 0
    return truth, feedback

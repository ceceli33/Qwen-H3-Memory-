"""QHM TEST011 REV1. Kaynak okuma, donmuş özellik çıkarma, olay akışları ve dış ölçü panelleri. Öğrenci bu dosyadan yalnız m, z, x, iz ve ortak rastgeleliği alır."""
import numpy as np
import deney10 as t10

q = t10.q
KOKENLER, KOPYALAR = t10.ORIGINS, t10.COPIES
TOHUM = 111971                 # son sınama. Geliştirme 220000 ve üstünü, TEST010 110971'i kullandı.
KAL_TOHUM = 7018               # sabit ölçekleme (TEST010 ile aynı ayrı eğitim akışı)


def kontrol(k, m):
    if not k:
        raise ValueError(m)


def ag_sec(a, panel, girdi):
    """ILK: TEST005 C ağı. Diğerleri: TEST009 KAPI O2 ağı. TEST010 ile aynı doğrulanmış zincir."""
    return t10.network(a, "ILK" if panel == "ILK" else "UYUM", girdi)


def birim(h):
    return h / (1e-8 + np.linalg.norm(h, axis=1, keepdims=True))


class Okur:
    """Donmuş ağın durumundan karar farkı m, 192 beyazlatılmış özellik z ve 24 boyutlu olay anahtarı x.
    Ölçekleme yalnız ayrı eğitim önekli etiketsiz örneklerden kurulur; ortamlar parametresi N ön maruziyetini denetler."""

    def __init__(self, w, t, ortamlar="ON"):
        self.w = w
        ham, son, erken = [], [], []
        for i, e in enumerate(ortamlar):
            b = q.q6.bolum_kur(t, KAL_TOHUM, 40 + "ON".index(e), e, 256 * 2 // len(ortamlar))
            m, h, z, h4 = self.ham(b["D"], b["U"].ravel())
            ham.append(z), son.append(birim(h)), erken.append(h4)
        X = np.concatenate(ham)
        l, v = np.linalg.eigh(np.cov(X.T))
        self.mu, self.B = X.mean(0), (v * (l + .0004) ** -.5) @ v.T
        self.P4, self.P0 = self.eksen(np.concatenate(erken), 16), self.eksen(np.concatenate(son), 8)

    @staticmethod
    def eksen(X, n):
        l, v = np.linalg.eigh(np.cov(X.T))
        return X.mean(0), v[:, np.argsort(-l)[:n]]

    def ham(self, D, U):
        D = D.reshape(len(U), -1)
        gru = lambda s, u: q.q6.ileri6(self.w, q.q6.Agac(q.q5.saga_yasla(s, u), u))
        m, st = gru(D, U)
        h, z = st[6].astype(float), []
        for j in (2, 3, 4):
            e = birim(gru(D[:, :j], np.full(len(U), j))[1][6].astype(float))
            z.append(e * np.tanh(m[:, None]))
        return m, h, np.concatenate([birim(h)] + z, 1), e

    def oku(self, D, U):
        m, h, z, h4 = self.ham(D, U)
        x = np.c_[birim((h4 - self.P4[0]) @ self.P4[1]), birim((birim(h) - self.P0[0]) @ self.P0[1])]
        return np.tanh(m) * .32, h, birim((z - self.mu) @ self.B), x

    def durum(self):
        return {"ort": self.mu, "donusum": self.B, "ort4": self.P4[0], "eksen4": self.P4[1], "ort0": self.P0[0], "eksen0": self.P0[1]}


def bolum(okur, t, tohum, sira, ortam, tur, kural="", gurultu=None, ters=(), an=0):
    """Bir yaşam bölümü. kural='UYUM': N'de ikinci ipucu belirleyici olmaktan çıkar (işaretler aynı).
    gurultu=(p,q): teslim şansı 0,8/0,2 yerine. an: kural ve gürültünün başladığı devre. ters: bu devrelerde doğru yön geçici olarak tersine döner. Hiçbiri öğrenciye bildirilmez."""
    b = q.q6.bolum_kur(t, tohum, sira, ortam, tur)
    kontrol(np.isin(b["no"] // (4 ** (b["L"] - 4)), q.bolme()["egitim"]).all(), "Eğitim öneki hatası")
    if kural == "UYUM" and ortam == "N":
        b["v"][an:, ..., 1] = 0
    if gurultu:
        p, r = gurultu                                          # .2 -> r, .8 -> p, ikisinin arası doğrusal; doğru yön korunur
        b["u"][an:] = .2 + .6 * (b["u"][an:] - r) / (p - r)
    for r in ters:
        b["v"][r][..., -1] ^= 1                                 # yalnız çevrenin gizli kuralı; görülen işaretler b["D"] aynı kalır
    R = tur // 16
    m, h, z, x = okur.oku(b["D"], b["U"].ravel())
    b.update(m=m.reshape(R, 48), h=h.reshape(R, 48, -1), z=z.reshape(R, 48, -1), x=x.reshape(R, 48, -1), kaynak_id=(b["no"] // (4 ** (b["L"] - 4))))
    return b


def olcu(okur, t, d, tohum, adet=2):
    """Dış ölçü. Eğitimde hiç geçmeyen önekler; önce eski testlerin ve TEST010'un kullanmadığı devamlar. Dönen her panel: m, z, x, doğru (N kuralı, UYUM kuralı, O)."""
    kap = set()
    for a in (q.panel9(q.OLCEK9), q.q8.panel8(q.q8.OLCEK8)):
        for v in a.values():
            kap.update(v)
    kap.update(q.q6.panel6(q.q6.OLCEK)[6]), kap.update(q.q5.panel5(q.q5.OLCEK)[6])
    yasak = set(np.concatenate(list(q.panel9(q.OLCEK9).values())))
    ids = []
    for r in q.bolme()["sinama"]:
        s = np.random.default_rng([tohum, int(r)]).permutation(np.arange(16) + 16 * r)
        ids += ([a for a in s if a not in kap] + [a for a in s if a in kap and a not in yasak])[:adet]
    ids = np.array(ids)
    kontrol(not np.isin(ids // 16, q.bolme()["egitim"]).any(), "Ölçüm sızıntısı")
    o = {}
    for ad, V in (("N", q.q6.V32), ("O", q.q5.V16)):
        v = np.tile(V, (len(ids), 1))
        D = q.q6.dizi6(t, np.repeat(ids, len(V)), 6, v)
        m, _, z, x = okur.oku(D, np.full(len(D), D.shape[1]))
        o[ad] = (m, z, x, q.q6.hedef6(v, d) == 1, D)
        if ad == "N":
            v = v.copy()
            v[:, 1] = 0
            o["U"] = (m, z, x, q.q6.hedef6(v, d) == 1)
    return o


def yasat(cv, b, r, d, eylem):
    """TEST005 stok fiziği. Dönen: tek toplu sonucun işareti ve ölen yaşam sayısı. Doğru kapı dönmez."""
    cv.tur_ac(b["D"][r], b["U"][r], b["v"][r], d, b["u"][r])
    for j in range(3):
        for _ in cv.gozlemler(j):
            pass
        cv.karar(j, eylem[:, j])
    cv.bekle(0)
    fark, _, _, olen = cv.sonuc()
    return np.where(fark >= 0, 1., -1.), len(olen)


def sec(b, r, m):
    """Ortak keşif: aynı turda bütün kollar aynı rastgele sayıları görür."""
    k = b["kesif"][r]
    return np.where(k[..., 0] < q.q6.AYAR["kesif"], k[..., 1] < .5, m.reshape(16, 3) > 0).astype(int)


def puan(oku, olcu_, ad):
    m, z, x, y = olcu_[ad][:4]
    v = oku(m, z, x)
    kontrol(np.isfinite(v).all(), "Sonlu olmayan karar")
    return float(100 * np.mean((v > 0) == y))

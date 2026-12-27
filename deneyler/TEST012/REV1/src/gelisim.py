"""QHM TEST012 REV1. Serbest doğan, deneyimle olgunlaşan, kendi kanıtıyla elenen örüntü hücreleri; güven dedektörü; doğrulamalı uyku.
Bu dosyadaki hiçbir işlev doğru eylemi, kuralı, gürültü düzeyini, değişim anını, evreyi, kökeni veya ölçü puanını görmez."""
import time
import numpy as np
import oruntu as o

AYAR, kontrol = o.AYAR, o.kontrol
_saat = time.process_time


def topla3(F, e):
    """Üç kararın etkinliği, seçilen yönle toplanıp tur satırına iner."""
    return AYAR["pay"] * (e.reshape(-1, 1) * F).reshape(-1, 3, F.shape[1]).sum(1)


def ozellik(a, z, x):
    return z if not len(a.C) else np.concatenate([z, np.exp(-AYAR["genislik"] * (2 - x @ a.C.T))], 1)


def oku(a, m, z, x):
    """Ag.oku ile aynı değer; büyük dış ölçü panellerinde hücre etkinliği tek duyarlıkla hesaplanır ve ara matris kurulmaz."""
    if len(x) < 2000 or a.f is not None:
        return a.oku(m, z, x)
    v = m + z @ a.w[:a.n]
    if len(a.C):
        v = v + np.exp(np.float32(-AYAR["genislik"]) * (np.float32(2) - x.astype(np.float32) @ a.C.astype(np.float32).T)) @ a.w[a.n:].astype(np.float32)
    return v


def adim(a, X, h):
    """Ag.ogren ile aynı Bayes adımı; tur satırı X hazır verildiği için özellik ikinci kez hesaplanmaz. h: donmuş payı çıkarılmış sonuç."""
    A = X @ a.P
    S = A @ X.T + AYAR["gurultu"] * np.eye(len(h))
    K = np.linalg.solve(S, A).T
    a.w = a.w + K @ (h - X @ a.w)
    a.P = a.P - K @ A
    a.hesap += 2 * X.shape[1] ** 2 * len(h)


class Hizli:
    """Karar anında hesaplanan özelliği öğrenmede yeniden kullanır."""
    _F = None

    def ileri(self, a, m, z, x):
        F = ozellik(a, z, x)
        self._F = (a.C, x, F)
        return m + F @ a.w

    def satir(self, a, m, z, x, e, y):
        F = self._F[2] if self._F is not None and self._F[0] is a.C and self._F[1] is x else ozellik(a, z, x)
        return topla3(F, e), y - AYAR["pay"] * (m.reshape(-1, 3) * e).sum(1)


class Gecmis:
    """Yaşanmış devrelerin kaydı. Her olay bir kez bulunur. X, bugünkü etkin bağların tur satırlarıdır; bağ doğup elendikçe yalnız sütunu değişir."""

    def __init__(self, n):
        self.x, self.e, self.h, self.X, self.T, self.n = [], [], [], np.zeros((1024, n)), 0, n

    def yaz(self, x, e, h, X):
        k = len(h)
        if self.T + k > len(self.X):
            self.X = np.concatenate([self.X, np.zeros_like(self.X)])
        self.X[self.T:self.T + k, :self.n] = X
        self.x.append(x), self.e.append(e), self.h.append(h)
        self.T += k

    def satir(self):
        return self.X[:self.T, :self.n]

    def sutun(self, C):
        """Merkezlerin geçmişteki tur satırları."""
        return topla3(o.hucre(np.concatenate(self.x), C), np.concatenate(self.e))

    def artik(self):
        return np.concatenate(self.h)

    def ekle(self, G):
        k = G.shape[1]
        if self.n + k > self.X.shape[1]:
            self.X = np.concatenate([self.X, np.zeros((len(self.X), max(k, 128)))], 1)
        self.X[:self.T, self.n:self.n + k] = G
        self.n += k

    def tut(self, yer):
        self.X[:self.T, :len(yer)] = self.X[:self.T, yer]
        self.n = len(yer)

    def bellek(self):
        return int(self.T * self.n + 3 * self.T * 27)


def dogur(a, C, G=None, X=None, h=None):
    """Hücreleri ağa kat. G yoksa ağırlık sıfırdır, hiçbir karar değişmez. G verilirse YENİ hücreler geçmişten öğrenir:
    eski ağın sonsalı o olayları zaten içerir, aynı olay ikinci kanıt sayılmaz. Sonuç, bütün ağı boştan yeniden kurmakla aynıdır (blok ayrışması)."""
    n, k = len(a.w), len(C)
    if not k:
        return np.zeros(0, np.int64)
    if G is None:
        return a.ekle(C)
    s = AYAR["gurultu"]
    XG = X.T @ G / s
    D = a.P @ XG
    S = np.eye(k) / AYAR["p_hucre"] + G.T @ G / s - XG.T @ D
    Pk = np.linalg.inv(.5 * (S + S.T))
    v = Pk @ (G.T @ (h - X @ a.w) / s)
    DP = D @ Pk
    w, P = a.w - D @ v, a.P + DP @ D.T
    kid = a.ekle(C)
    a.w, a.P = np.r_[w, v], np.block([[P, -DP], [-DP.T, Pk]])
    a.hesap += len(h) * n * k + 3 * n * n * k + k ** 3
    return kid


def log_kanit(w, P):
    """Bağ varken yokluğuna göre bütün yaşanmış olaylar kaç log birim daha olası? Doğrusal Gauss modelinde kesin değer.
    İlk terim bağın büyüklüğünü kendi belirsizliğiyle ölçer, ikinci terim denenmiş her bağın ödediği bedeldir."""
    P = P.clip(1e-12)
    return .5 * w ** 2 / P + .5 * np.log(P / AYAR["p_hucre"])


def ele(a, uygun, esik=np.inf, en_cok=10 ** 9, blok=1):
    """Uygun hücreler içinden en ucuzları sırayla seç. Her çıkarmadan sonra kalanların kanıtı koşullanarak yeniden hesaplanır.
    blok: tek seferde çıkarılan sayı; 1 kesin sıradır, büyüğü aynı işi daha az hesapla yapar."""
    n = a.n
    w, P, u, yer, sec = a.w[n:].copy(), a.P[n:, n:].copy(), np.asarray(uygun, bool).copy(), np.arange(len(a.kid)), []
    while u.any() and len(sec) < en_cok:
        f = np.where(u, log_kanit(w, P.diagonal()), np.inf)
        k = min(blok, en_cok - len(sec), int(u.sum()))
        j = np.sort(np.argpartition(f, k - 1)[:k])
        j = j[f[j] < esik]
        if not len(j):
            break
        sec += yer[j].tolist()
        kal = np.setdiff1d(np.arange(len(w)), j)
        C = np.linalg.solve(P[np.ix_(j, j)], P[np.ix_(j, kal)]).T
        w, P = w[kal] - C @ w[j], P[np.ix_(kal, kal)] - C @ P[np.ix_(j, kal)]
        a.hesap += len(kal) ** 2 * len(j)
        u, yer = u[kal], yer[kal]
    return a.kid[np.sort(np.array(sec, np.int64))]


def ihtiyac(H, a, k, r, havuz=256):
    """İhtiyaca göre aday: yaşanmış olaylardan, eklenseydi bütün geçmişi en çok açıklayacak merkezler. Sonucu kullanır; bu seçim şansını elemenin bedel terimi ve sonraki deneyim sınar."""
    x = np.concatenate(H.x)
    C = x[np.sort(r.permutation(len(x))[:havuz])]
    s, X, G = AYAR["gurultu"], H.satir(), H.sutun(C)
    XG = X.T @ G / s
    K = np.eye(len(C)) / AYAR["p_hucre"] + G.T @ G / s - XG.T @ (a.P @ XG)
    b = G.T @ (H.artik() - X @ a.w) / s
    a.hesap += len(X) * len(a.w) * len(C) + len(a.w) ** 2 * len(C) + len(X) * len(C) ** 2
    sec = []
    for _ in range(min(k, len(C))):
        d = K.diagonal().clip(1e-9)
        f = .5 * b ** 2 / d - .5 * np.log(d * AYAR["p_hucre"])
        f[sec] = -np.inf
        j = int(np.argmax(f))
        if f[j] <= 0:
            break
        sec.append(j)
        c = K[:, j] / K[j, j]
        b, K = b - c * b[j], K - np.outer(c, K[j])
        K[j, j] = 1.
    a.hesap += len(sec) * len(C) ** 2
    return C[sec].copy(), G[:, sec].copy()


class Gelisen(Hizli):
    """Serbest doğum ve olgunlaşma. Hücre doğar doğmaz davranışa katılır ama kalıcı sahiplenilmez: olgunlaşınca kanıtını ödemeyen hücre arşive gider.
    uret: IHTIYAC | KAPSAMA (TEST011 üreticisi) | RASTGELE | yok. koruma: None | YAS (devre) | KULLANIM (doğumdan sonra gerçekten etkilediği tur sayısı).
    plan: dış kontrol için {devre: doğacak hücre sayısı}. tavan: etkin hücre üst sınırı. tekrar: yeni hücre geçmişten öğrenir mi."""

    def __init__(self, uret="IHTIYAC", demet=32, ara=4, bas=16, tavan=384, tekrar=True, koruma="KULLANIM", olgun=3., takvim_sinir=48, esik=0., plan=None, merkez=None, tohum=1, bekci=True):
        self.uret, self.demet, self.ara, self.bas, self.tavan, self.tekrar = uret, demet, ara, bas, tavan, tekrar
        self.koruma, self.olgun, self.sinir, self.esik, self.plan, self.bekci = koruma, olgun, takvim_sinir, esik, plan, bekci
        self.a = o.Ag(merkez=merkez)
        self.H, self.r, self.n = Gecmis(len(self.a.w)), np.random.default_rng([tohum, 11]), 0
        self.hucre = {int(k): {"dogum": 0, "erisim": 0., "ilk": None, "son": None} for k in self.a.kid}
        self.arsiv, self.olay, self.egri, self.donen, self.cpu, self.golge, self.ilk_fark, self.egitim_fark = [], [], [], 0, 0., 0, 0., []

    def oku(self, m, z, x):
        return oku(self.a, m, z, x)

    def karar(self, m, z, x, stok):
        t = _saat()
        v = self.ileri(self.a, m, z, x)
        self.cpu += _saat() - t
        return v

    def olgunlar(self):
        """Korunma sonsuz değildir: hiç etkinleşmeyen hücre takvim sınırında korumasını yitirir."""
        if self.koruma is None:
            return np.ones(len(self.a.kid), bool)
        d = [self.hucre[k] for k in self.a.kid.tolist()]
        yas = np.array([self.n - h["dogum"] for h in d])
        return yas >= self.olgun if self.koruma == "YAS" else (np.array([h["erisim"] for h in d]) >= self.olgun) | (yas >= self.sinir)

    def ogren(self, m, z, x, e, y):
        t, a = _saat(), self.a
        X, h = self.satir(a, m, z, x, e, y)
        adim(a, X, h)
        self.H.yaz(x, e, h, X)
        self.n += 1
        if len(a.kid):
            f = (X[:, a.n:] ** 2).sum(0) / AYAR["pay"] ** 2                       # doğumdan sonra gerçekten yaşanan, hücrenin karara girdiği turlar
            for k, v in zip(a.kid.tolist(), f):
                c = self.hucre[k]
                c["erisim"] += v
                if c["ilk"] is None and v > .1:
                    c["ilk"] = self.n
        if self.n >= self.bas and (self.n - self.bas) % self.ara == 0 or self.plan and self.n in self.plan:
            self.bak(m, z, x)
        self.cpu += _saat() - t
        self.egri.append(len(a.kid))

    def bak(self, m, z, x):
        a = self.a
        if self.esik is not None and len(a.kid):
            u = self.olgunlar()
            sec = ele(a, u, self.esik)
            if len(sec):
                self.sustur(sec, "elendi")
        k = self.plan.get(self.n, 0) if self.plan is not None else self.demet if self.uret else 0
        k = min(k, self.tavan - len(a.kid))
        if k <= 0:
            return
        once = a.oku(m, z, x)
        if self.uret == "IHTIYAC":
            C, G = ihtiyac(self.H, a, k, self.r)
        else:
            if self.uret == "KAPSAMA":                                           # TEST011 HEMEN üreticisi, aynı rastgelelik
                C = self.kapsama(k)
            else:
                xx = np.concatenate(self.H.x)
                C = xx[self.r.permutation(len(xx))[:k]].copy()
            G = self.H.sutun(C)
        if not len(C):
            self.olay.append({"tur": "aday_yok", "devre": self.n, "bag": 0})
            return
        b = a.kopya()
        b.ekle(C)
        self.ilk_fark = max(self.ilk_fark, float(np.abs(b.oku(m, z, x) - once).max()))      # doğum anı: eski kararlarla özdeş olmalı
        kid = dogur(a, C, *((G, self.H.satir(), self.H.artik()) if self.tekrar else ()))
        self.H.ekle(G)
        self.egitim_fark.append(float(np.abs(a.oku(m, z, x) - once).mean()))
        for q in kid.tolist():
            self.hucre[q] = {"dogum": self.n, "erisim": 0., "ilk": None, "son": None}
        self.olay.append({"tur": "dogdu", "devre": self.n, "bag": len(kid)})

    def kapsama(self, k):
        B = [(None, None, x, e, None) for x, e in zip(self.H.x, self.H.e)]
        return _kapsama(B, self.a, k, self.r, self.H.satir())

    def sustur(self, kid, tur):
        a = self.a
        yer = np.setdiff1d(np.arange(len(a.w)), a.yer(kid))
        self.arsiv.append(a.sustur(kid))
        self.H.tut(yer)
        for q in kid.tolist():
            self.hucre[q]["son"] = self.n
        self.olay.append({"tur": tur, "devre": self.n, "bag": len(kid)})

    def geri_al(self, i=-1):
        """Güvenli geri dönüş: arşivdeki grup, aradaki öğrenme silinmeden geri takılır."""
        g = self.arsiv.pop(i)
        self.a.geri_tak(g)
        n0 = self.H.n
        yeni = {int(k): j for j, k in enumerate(self.a.kid)}
        G = self.H.sutun(g["C"])
        eski = [k for k in self.a.kid.tolist() if k not in set(g["kid"].tolist())]
        Y = np.zeros((self.H.T, n0 + len(g["kid"])))
        n = self.a.n
        Y[:, :n] = self.H.satir()[:, :n]
        Y[:, [n + yeni[k] for k in eski]] = self.H.satir()[:, n:]
        Y[:, [n + yeni[int(k)] for k in g["kid"]]] = G
        self.H.ekle(G)
        self.H.X[:self.H.T, :self.H.n] = Y
        for q in g["kid"].tolist():
            self.hucre[q]["son"] = None
        self.donen += len(g["kid"])
        self.olay.append({"tur": "dondu", "devre": self.n, "bag": len(g["kid"])})

    def ozet(self):
        """Doğan = etkin + arşivde. Geri dönen hücre yeniden doğmuş sayılmaz."""
        h = list(self.hucre.values())
        yas = [((c["son"] or self.n) - c["dogum"]) for c in h]
        s = {"dogan": len(h), "etkin": len(self.a.kid), "arsivde": sum(len(g["kid"]) for g in self.arsiv), "donen": self.donen,
             "bekleyen": int((~self.olgunlar()).sum()) if len(self.a.kid) else 0, "hic_etkinlesmeyen": sum(c["ilk"] is None for c in h), "ilk_katki": float(np.mean([c["ilk"] - c["dogum"] for c in h if c["ilk"]])) if any(c["ilk"] for c in h) else None,
             "omur": float(np.mean(yas)) if yas else 0., "hucre_tur": int(16 * sum(self.egri)), "cpu": self.cpu, "hesap": self.a.hesap, "dogum_ani_fark": self.ilk_fark, "egitim_fark": float(np.mean(self.egitim_fark)) if self.egitim_fark else 0.,
             "bellek": int(self.a.P.size + len(self.a.w) + self.a.C.size), "gecmis_bellek": self.H.bellek(), "arsiv_bellek": int(sum(g["P"].size + g["A"].size + g["C"].size + len(g["w"]) for g in self.arsiv)), "olay": self.olay}
        kontrol(s["dogan"] == s["etkin"] + s["arsivde"], "Hücre muhasebesi bozuk")
        return s


def _kapsama(B, a, k, r, Z):
    """TEST011 oneri(): aynı seçim, tur satırları hazır verildiği için yeniden hesaplanmaz."""
    sira = r.permutation(sum(b[2].shape[0] for b in B))[:512]
    X = np.concatenate([b[2] for b in B])[np.sort(sira)]
    G = topla3(np.concatenate([o.hucre(b[2], X) for b in B]), np.concatenate([b[3] for b in B]))
    on = np.sqrt(np.r_[np.full(a.n, AYAR["p_dogrusal"]), np.full(len(a.w) - a.n, AYAR["p_hucre"])])
    Z = Z * on
    L = np.linalg.cholesky(Z.T @ Z + AYAR["gurultu"] * np.eye(Z.shape[1]))
    C = np.linalg.solve(L, Z.T @ G)
    K = (G.T @ G - C.T @ C) / AYAR["gurultu"]
    a.hesap += len(Z) * Z.shape[1] ** 2 + Z.shape[1] ** 3 // 3 + len(Z) * len(X) * (Z.shape[1] + len(X)) + Z.shape[1] * len(X) * (Z.shape[1] + len(X))
    sec, v, R = [], K.diagonal().copy(), np.zeros((k, len(X)))
    for i in range(min(k, len(X))):
        v[sec] = -1
        j = int(np.argmax(v))
        sec.append(j)
        R[i] = (K[j] - R[:i, j] @ R[:i]) / np.sqrt(1 + max(v[j], 0))
        v = K.diagonal() - (R[:i + 1] ** 2).sum(0)
    return X[sec].copy()


# ───────── C: güven dedektörü ─────────
class Guven:
    """İki hız. Yavaş: ağın kendi öngörüsünün sonuçtaki payı c (genel güven); gürültü artınca küçülür ama sıfıra inmez.
    Hızlı: bütün devrenin sonuçları 'öngörümün hiç payı yok' ile 'payı en az c_min' açıklamalarına göre tartılır, kanıt birikir (CUSUM).
    Yalnız gürültü payı küçültür; kural değişince doğru ve yanlış bağlamlar birbirini götürür ve pay yok olur. c_min tasarım sınırıdır: bundan küçük paylı gürültü değişimden ayırt edilemez.
    ODUL: basit karşılaştırma; son 8 devrenin ortalama sonucu sıfırın altına inerse alarm.
    Güvenli dönüş: kapı açılırken eski ağ saklanır. Açıkken iki ağ da her devreyi önce öngörür; kapanışta yeni ağın yön puanı (ölçekten bağımsız) eskiyi geçmediyse öğrenilen geri alınır."""
    c_min, esik, sure, pay = 1 / 3, 4., 8, 0.

    def __init__(self, tur="GUVEN", sure=None, donus=True):
        self.donus = donus and tur == "GUVEN"
        self.tur, self.sure, self.sol, self.S, self.c, self.p, self.n, self.son = tur, sure or self.sure, 0, 0., 1., .05, 0, []
        self.alarm, self.kayit, self.yedek, self.puan, self.geri = [], [], None, None, 0

    def acik(self):
        return self.sol > 0

    def sakla(self, a):
        if self.donus:
            self.yedek, self.puan = a, np.zeros(4)

    def karsilastir(self, m, z, x, v, e, y):
        """Açık kapıda, öğrenmeden önce: yeni ve eski ağın aynı devredeki öngörüsü."""
        if self.yedek is not None:
            for i, u in enumerate((v, self.yedek.oku(m, z, x))):
                u = (u.reshape(-1, 3) * e).sum(1)
                self.puan[2 * i] += u @ y
                self.puan[2 * i + 1] += u @ u

    def kapanis(self):
        """Kapı yeni kapandıysa ve öğrenilen daha iyi değilse eski ağ döner."""
        if self.sol or self.yedek is None:
            return None
        b, p = self.yedek, self.puan
        self.yedek = None
        if p[0] / (p[1] + 1e-9) ** .5 < p[2] / (p[3] + 1e-9) ** .5 + self.pay:
            self.geri += 1
            return b
        return None

    def gor(self, v, e, y):
        """v: güncellemeden ÖNCE kaydedilmiş karar farkları. Dönen: kapı yeni açıldı mı (etkisi sonraki devrededir)."""
        if self.tur == "ODUL":
            self.son = (self.son + [float(y.mean())])[-8:]
            calar = len(self.son) == 8 and np.mean(self.son) < 0
            self.kayit.append(float(np.mean(self.son)))
            self.son = [] if calar else self.son
        else:
            u = AYAR["pay"] * (v.reshape(-1, 3) * e).sum(1)
            c = min(1., max(self.c_min, self.c))
            self.S = max(0., self.S + float(((y - c * u) ** 2 - y ** 2).sum()) / (2 * AYAR["gurultu"]))
            self.p += .02
            k = self.p * u / (AYAR["gurultu"] + self.p * (u @ u))
            self.c, self.p = self.c + float(k @ (y - self.c * u)), self.p * (1 - float(k @ u))
            calar = self.S > self.esik
            self.kayit.append(self.S)
        yeni = False
        if calar:
            self.alarm.append(self.n)
            yeni, self.sol, self.S = self.sol == 0, self.sure, 0.
        else:
            self.sol = max(0, self.sol - 1)
        self.n += 1
        return yeni


# ───────── D: uyku ─────────
def tutarlilik(a, Q):
    """Her devre için: kalıcı ağ ve bankadaki DİĞER devreler bu devrenin sonuçlarını öngörüyor mu? Log birim; belirgin eksi, öngörünün tersine çıktığını söyler.
    Devre kendi kanıtını kendisi doğrulayamaz (biri dışarıda)."""
    X = np.concatenate([a.gozlem(b[1], b[2], b[3]) for b in Q])
    M = AYAR["pay"] * np.concatenate([(b[0].reshape(-1, 3) * b[3]).sum(1) for b in Q])
    y = np.concatenate([b[4] for b in Q])
    s, n = AYAR["gurultu"], len(Q[0][4])
    Si = np.linalg.inv(X @ a.P @ X.T + s * np.eye(len(y)))
    r = y - M - X @ a.w
    al = Si @ r
    a.hesap += len(X) * X.shape[1] ** 2 + len(X) ** 2 * X.shape[1] + len(X) ** 3
    L = []
    for i in range(len(Q)):
        I = slice(n * i, n * i + n)
        u = y[I] - np.linalg.solve(Si[I, I], al[I])                                # bu devre bilinmeseydi öngörülecek sonuç
        L.append(float(u @ y[I] - .5 * u @ u) / s)
    return L


class Uyuyan(Hizli):
    """Uyanıkken kalıcı ağ k değişmez; geçici ağ c kalıcının üstüne son uykudan beri yaşananları öğrenir ve davranır. Uykuda çevre sonucu yoktur: bankadaki devreler yeniden işlenir, seçilenler kalıcıya yazılır, geçici silinir.
    SECILMIS: tutarsız devreler kuşkulu bekler. Kuşkulular üst üste birkaç uykuda çoğunluksa bu artık bozulma değil yeni kuraldır, hepsi yazılır. Bu kural gizli değişim etiketine bakmaz.
    RASTGELE / SON_HATA / ODUL_ESIT: her uykuda aynı sayıda devre; rastgele, en tutarsızlar önce, ya da ortalama sonucu en yüksekler. ODUL: tek başına çalışan basit kural. CEVRIMICI: uyku yok, her devrede bir eski kayıt yeniden. TEKRARSIZ: her sonuç anında kalıcıya. KAPALI: hiç aktarım yok."""
    her, esik, sabir, banka = 8, -3., 3, 16

    def __init__(self, kip, tohum=1, plan=None, hucre=64, dogum=(16, 24), budama=None, odul_esik=-.2):
        self.kip, self.plan, self.hucre, self.dogum, self.budama, self.odul_esik = kip, plan, hucre, dogum, budama, odul_esik
        self.k = o.Ag()
        self.c, self.Q, self.kus, self.n, self.ust = self.k.kopya(), [], [], 0, 0
        self.r, self.r2 = np.random.default_rng([tohum, 3]), np.random.default_rng([tohum, 4])
        self.say, self.kayit, self.atilan, self.cpu, self.uyku_cpu, self.egri, self.arsiv, self.son8 = [], [], 0, 0., 0., [], [], []

    def oku(self, m, z, x):
        return oku(self.c, m, z, x)

    def kalici(self, m, z, x):
        return oku(self.k, m, z, x)

    def karar(self, m, z, x, stok):
        t = _saat()
        v = self.ileri(self.c, m, z, x)
        self.cpu += _saat() - t
        return v

    def ogren(self, m, z, x, e, y):
        t, b = _saat(), (m, z, x, e, y)
        if self.kip in ("TEKRARSIZ", "CEVRIMICI"):
            adim(self.k, *self.satir(self.k, *b))
            if self.kip == "CEVRIMICI":                                          # aynı kayıtlar, eş güncelleme sayısı; yinelenen kanıtın zararını da gösterir
                self.son8 = (self.son8 + [b])[-self.her:]
                self.k.ogren(*self.son8[self.r.integers(len(self.son8))])
            self.c = self.k                                                      # geçici ağ yok
        else:
            adim(self.c, *self.satir(self.c, *b))
        self.Q.append(b)
        self.n += 1
        self.cpu += _saat() - t
        if self.n % self.her == 0:
            t = _saat()
            self.uyu()
            self.cpu += _saat() - t
            self.uyku_cpu += _saat() - t
        self.egri.append(len(self.k.kid))

    def uyu(self):
        yeni, self.Q = self.Q, []
        if self.kip not in ("TEKRARSIZ", "CEVRIMICI", "KAPALI"):
            hep = self.kus + yeni
            if self.kip in ("SECILMIS", "ODUL"):
                L = tutarlilik(self.k, hep) if self.kip == "SECILMIS" else [float(b[4].mean()) for b in hep]
                kotu = [v < (self.esik if self.kip == "SECILMIS" else self.odul_esik) for v in L]
                self.ust = self.ust + 1 if np.mean(kotu[-len(yeni):]) >= .5 else 0
                if self.ust >= self.sabir:
                    sec, kal, self.ust = hep, [], 0
                else:
                    sec, kal = [b for b, f in zip(hep, kotu) if not f], [b for b, f in zip(hep, kotu) if f]
                self.kayit.append([round(v, 2) for v in L])
            elif self.kip == "TAM":
                sec, kal = hep, []
            else:
                k = min(len(hep), self.plan[len(self.say)])
                i = self.r.permutation(len(hep)) if self.kip == "RASTGELE" else np.argsort(tutarlilik(self.k, hep) if self.kip == "SON_HATA" else [-float(b[4].mean()) for b in hep], kind="stable")
                i = set(i[:k].tolist())
                sec, kal = [b for j, b in enumerate(hep) if j in i], [b for j, b in enumerate(hep) if j not in i]
            self.atilan += max(0, len(kal) - self.banka)
            self.kus = kal[-self.banka:]
            self.say.append(len(sec))
            if sec:
                self.k.geri_oynat(sec)
        if self.hucre and self.n in self.dogum:                                   # bütün kollarda aynı merkezler, sıfır ağırlık
            x = np.concatenate([b[2] for b in yeni])
            self.k.ekle(x[self.r2.permutation(len(x))[:self.hucre]].copy())
        if self.budama and self.n in self.budama and len(self.k.kid) > self.budama[self.n]:
            self.arsiv.append(self.k.sustur(ele(self.k, np.ones(len(self.k.kid), bool), en_cok=len(self.k.kid) - self.budama[self.n], blok=8)))
        self.c = self.k if self.kip in ("TEKRARSIZ", "CEVRIMICI") else self.k.kopya()

    def bellek(self):
        """Kalıcıda gerekenler: ağırlık, belirsizlik, hücre merkezleri. Geçicide: ikinci ağ ve banka."""
        n = len(self.k.w)
        return {"kalici": int(n * n + n + self.k.C.size), "gecici": int(n * n + n), "banka": int((len(self.kus) + self.her) * 48 * 220), "arsiv": int(sum(g["P"].size + g["A"].size + g["C"].size + len(g["w"]) for g in self.arsiv))}

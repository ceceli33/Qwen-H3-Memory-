"""QHM TEST011 REV1. Örüntü ağı: donmuş GRU izlerini okuyan sabit bağlar, deneyimden doğan örüntü hücreleri, belirsizliğiyle öğrenen sinapslar.
Öğrenci yalnız gözlemden türeyen özellikleri, kendi eylemini, gecikme izini, üç kararın tek sonucunu ve kendi stokunu görür."""
import numpy as np
import deney10 as t10

q = t10.q
AYAR = {
    "genislik": 4.0,          # hücre benzerliği: exp(-g (2 - x.c)); x iki birim boylu anahtarın birleşimidir
    "p_dogrusal": .5, "p_hucre": 1.0, "gurultu": .9, "pay": .3,        # ön belirsizlik, sonuç gürültüsü, karar farkının sonuca payı (TEST005'ten)
    "zarar_z": -1.,
}


def kontrol(k, m):
    if not k:
        raise ValueError(m)


_ONBELLEK = []


def hucre(x, C):
    """Örüntü hücresi etkinliği. Büyük (dış ölçü) panellerde son sonuçlar saklanır; anahtar aynı dizi nesneleridir, sayı değişmez."""
    h = lambda: np.exp(-AYAR["genislik"] * (2 - x @ C.T))
    if len(x) < 2000:
        return h()
    for a, b, c in _ONBELLEK:
        if a is x and b is C:
            return c
    c = h()
    _ONBELLEK.append((x, C, c))
    del _ONBELLEK[:-3]
    return c


class Ag:
    """Karar farkı = donmuş fark + z.w + hücreler.v. Ağırlıkların ortalaması w, ortak belirsizliği P'dir.
    Öğrenme: y = pay * sum_j e_j * karar_farkı_j + gürültü modelinde Bayes güncellemesi (Kalman). Yalnız gerçekten seçilen eylem ve gerçekten gelen toplu sonuç girer."""

    def __init__(self, n=192, merkez=None):
        self.n = n
        self.C, self.kid = np.zeros((0, 24)), np.zeros(0, np.int64)
        self.w, self.P = np.zeros(n), np.eye(n) * AYAR["p_dogrusal"]
        self.f = None                                        # hızlı iz; yalnız iz kollarında
        self.son_kid, self.hesap = 0, 0
        if merkez is not None:
            self.ekle(merkez)

    def ozellik(self, z, x):
        return z if not len(self.C) else np.concatenate([z, hucre(x, self.C)], 1)

    def oku(self, m, z, x, kalici=False):
        F = self.ozellik(z, x)
        return m + F @ (self.w if kalici or self.f is None else self.w + self.f)

    def ekle(self, C, w=None, P=None, kid=None):
        """Yeni bağ: ağırlık sıfır, belirsizlik ön değer. Eklenen bağ o an hiçbir kararı değiştirmez."""
        k, n = len(C), len(self.w)
        if kid is None:
            kid = np.arange(self.son_kid, self.son_kid + k)
            self.son_kid += k
        kontrol(not np.isin(kid, self.kid).any() and len(set(kid.tolist())) == k, "Bağ kimliği iki kez eklenemez")
        self.C, self.kid = np.r_[self.C, C], np.r_[self.kid, kid].astype(np.int64)
        self.w = np.r_[self.w, np.zeros(k) if w is None else w]
        Q = np.zeros((n + k, n + k))
        Q[:n, :n], Q[n:, n:] = self.P, np.eye(k) * AYAR["p_hucre"] if P is None else P
        self.P = Q
        if self.f is not None:
            self.f = np.r_[self.f, np.zeros(k)]
        return kid

    def yer(self, kid):
        """Bağ kimliklerinin etkin ağdaki yerleri."""
        kid = np.asarray(kid, np.int64)
        d = {int(k): i for i, k in enumerate(self.kid)}
        kontrol(len(set(kid.tolist())) == len(kid) and all(int(k) in d for k in kid), "Etkin olmayan veya yinelenen bağ")
        return np.array([self.n + d[int(k)] for k in kid], np.int64)

    def sustur(self, kid):
        """Bağları etkin ağdan alır. Kalan bağlar, susturulanın değeri sıfır olsaydı ne olurdu sorusunun Bayes yanıtına kayar (koşullama). Dönen arşiv, geri takmak için gereken her şeydir."""
        S = self.yer(kid)
        R = np.setdiff1d(np.arange(len(self.w)), S)
        P, h = self.P, S - self.n
        A = np.linalg.solve(P[np.ix_(S, S)], P[np.ix_(S, R)]).T if len(S) else np.zeros((len(R), 0))
        ars = {"kid": self.kid[h].copy(), "C": self.C[h].copy(), "w": self.w[S].copy(), "P": P[np.ix_(S, S)].copy(), "A": A, "kalan": np.r_[np.arange(self.n) - self.n, self.kid[R[self.n:] - self.n]], "sira": self.kid.copy()}
        self.w = self.w[R] - A @ ars["w"]
        self.P = P[np.ix_(R, R)] - A @ P[np.ix_(S, R)]
        self.C, self.kid = self.C[R[self.n:] - self.n], self.kid[R[self.n:] - self.n]
        self.hesap += len(S) * len(R) ** 2 + len(S) ** 3
        return ars

    def geri_tak(self, ars):
        """Arşivdeki bağları, aradaki öğrenmeyi silmeden yeniden bağlar. Arada öğrenme yoksa ağ sayısal olarak susturma öncesine döner."""
        kontrol(not np.isin(ars["kid"], self.kid).any(), "Bağ kimliği iki kez etkinleştirilemez")
        k = len(ars["kid"])
        if not k:
            return
        kim = np.r_[np.arange(self.n) - self.n, self.kid]
        d = {int(a): i for i, a in enumerate(ars["kalan"])}
        A = np.stack([ars["A"][d[int(a)]] if int(a) in d else np.zeros(k) for a in kim])      # sonradan doğan bağla çapraz bilgi yoktur
        PA = A @ ars["P"]
        w, P = np.r_[self.w + A @ ars["w"], ars["w"]], np.block([[self.P + PA @ A.T, PA], [PA.T, ars["P"]]])
        kid = np.r_[kim, ars["kid"]]
        yer = {int(a): i for i, a in enumerate(ars["sira"])}
        s = np.r_[np.arange(self.n), self.n + np.argsort([yer.get(int(a), len(yer) + i) for i, a in enumerate(kid[self.n:])], kind="stable")]
        C = np.r_[self.C, ars["C"]]
        self.w, self.P, self.kid, self.C = w[s], P[np.ix_(s, s)], kid[s][self.n:].astype(np.int64), C[s[self.n:] - self.n]
        self.hesap += k * len(kim) ** 2

    def gozlem(self, z, x, e):
        """Tur başına tek satır: üç kararın özelliği, seçilen yönle toplanmış."""
        F = self.ozellik(z, x)
        return AYAR["pay"] * (e.reshape(-1, 1) * F).reshape(-1, 3, F.shape[1]).sum(1)

    def ongoru(self, m, z, x, e, y):
        """Önce tahmin: bu devrenin sonuçlarının, onları görmeden önceki log olasılığı."""
        X = self.gozlem(z, x, e)
        S = X @ self.P @ X.T + AYAR["gurultu"] * np.eye(len(y))
        h = y - X @ self.w - AYAR["pay"] * (m.reshape(-1, 3) * e).sum(1)
        self.hesap += X.shape[1] ** 2 * len(y)
        return float(-.5 * (h @ np.linalg.solve(S, h) + np.linalg.slogdet(S)[1]))

    def adim(self, m, z, x, e, y):
        """Bayes adımı. Dönen: ağırlık değişimi."""
        X = self.gozlem(z, x, e)
        A = X @ self.P
        S = A @ X.T + AYAR["gurultu"] * np.eye(len(y))
        th = self.w if self.f is None else self.w + self.f
        h = y - X @ th - AYAR["pay"] * (m.reshape(-1, 3) * e).sum(1)
        K = np.linalg.solve(S, A).T
        self.P = self.P - K @ A
        self.hesap += 2 * X.shape[1] ** 2 * len(y)
        return K @ h

    def geri_oynat(self, B):
        """Yaşanmış devrelerin (m, z, x, e, y) tek seferde işlenmesi. Bayes doğrusal modelde devre devre öğrenmeyle aynı sonucu verir; yalnız gerçek eylem ve gerçek sonuç içerir."""
        X = np.concatenate([self.gozlem(b[1], b[2], b[3]) for b in B])
        h = np.concatenate([b[4] - AYAR["pay"] * (b[0].reshape(-1, 3) * b[3]).sum(1) for b in B]) - X @ self.w
        A = X @ self.P
        L = np.linalg.cholesky(A @ X.T + AYAR["gurultu"] * np.eye(len(h)))
        A, h = np.linalg.solve(L, A), np.linalg.solve(L, h)
        self.w, self.P = self.w + A.T @ h, self.P - A.T @ A
        self.hesap += X.shape[1] * len(h) * (X.shape[1] + len(h))

    def ogren(self, m, z, x, e, y):
        self.w = self.w + self.adim(m, z, x, e, y)

    def kopya(self):
        a = object.__new__(type(self))
        a.__dict__.update({k: v.copy() if isinstance(v, np.ndarray) and k not in ("C", "kid") else v for k, v in self.__dict__.items()})        # C ve kid yerinde değiştirilmez, yenisiyle değiştirilir
        return a

    def durum(self):
        return {"C": self.C, "kid": self.kid, "w": self.w, "P": self.P, **({"f": self.f} if self.f is not None else {})}

    def kur(self, B):
        """Boş ön bilgiden bütün geçmişle yeniden kurulum (bilgi biçimi). geri_oynat ile aynı sonuç, hücre sayısı satırdan azsa ucuz."""
        n = len(self.w)
        on = np.r_[np.full(self.n, 1 / AYAR["p_dogrusal"]), np.full(n - self.n, 1 / AYAR["p_hucre"])]
        X = np.concatenate([self.gozlem(b[1], b[2], b[3]) for b in B])
        h = np.concatenate([b[4] - AYAR["pay"] * (b[0].reshape(-1, 3) * b[3]).sum(1) for b in B])
        self.P = np.linalg.inv(np.diag(on) + X.T @ X / AYAR["gurultu"])
        self.P = .5 * (self.P + self.P.T)
        self.w = self.P @ (X.T @ h) / AYAR["gurultu"]
        self.hesap += n * n * (len(h) + n)
        return self


def oneri(B, a, k, r):
    """Aday merkezler yalnız öğrencinin kendi yaşadığı olaylardan. Ödüle bakmadan, bugünkü ağın ve seçilmiş adayların açıklayamadığı yaşantıyı en çok kapsayan k olay
    (tur düzeyinde koşullu varyansı en büyük hücre). Seçim ödül kullanmadığından seçim şansı doğrulama puanına sızmaz."""
    sira = r.permutation(sum(b[2].shape[0] for b in B))[:512]
    X = np.concatenate([b[2] for b in B])[np.sort(sira)]
    g, pay = AYAR["genislik"], AYAR["pay"]
    F = np.concatenate([np.exp(-g * (2 - b[2] @ X.T)) for b in B])
    e = np.concatenate([b[3] for b in B])
    G = pay * (e.reshape(-1, 1) * F).reshape(-1, 3, len(X)).sum(1)
    Z = np.concatenate([a.gozlem(b[1], b[2], b[3]) for b in B])
    on = np.sqrt(np.r_[np.full(a.n, AYAR["p_dogrusal"]), np.full(len(a.w) - a.n, AYAR["p_hucre"])])
    Z = Z * on
    L = np.linalg.cholesky(Z.T @ Z + AYAR["gurultu"] * np.eye(Z.shape[1]))
    C = np.linalg.solve(L, Z.T @ G)
    K = (G.T @ G - C.T @ C) / AYAR["gurultu"]                 # adayların ağ koşullu çapraz bilgi matrisi
    sec, v = [], K.diagonal().copy()
    R = np.zeros((k, len(X)))
    for i in range(min(k, len(X))):                          # 1 + K üzerinde pivotlu ayrışma
        v[sec] = -1
        j = int(np.argmax(v))
        sec.append(j)
        R[i] = (K[j] - R[:i, j] @ R[:i]) / np.sqrt(1 + max(v[j], 0))
        v = K.diagonal() - (R[:i + 1] ** 2).sum(0)
    return X[sec].copy()


def budama_sec(a, k, olcut, r, etkinlik=None):
    """Susturulacak k hücre. kanit: sırayla en ucuz bağ; her seçimden sonra kalanların kanıtı yeniden hesaplanır."""
    n, m = a.n, len(a.kid)
    k = min(k, m)
    if olcut == "RASTGELE":
        return a.kid[np.sort(r.permutation(m)[:k])]
    if olcut == "KUCUK":
        return a.kid[np.sort(np.argsort(np.abs(a.w[n:]), kind="stable")[:k])]
    if olcut == "KULLANIM":
        return a.kid[np.sort(np.argsort(etkinlik, kind="stable")[:k])]
    w, P, sec = a.w[n:].copy(), a.P[n:, n:].copy(), []
    for _ in range(k):
        s = w ** 2 / P.diagonal().clip(1e-12)
        s[sec] = np.inf
        j = int(np.argmin(s))
        sec.append(j)
        g = P[:, j] / P[j, j]
        w, P = w - g * w[j], P - np.outer(g, P[j])
        P[j, j] = 1.
    a.hesap += k * m * m
    return a.kid[np.sort(np.array(sec, np.int64))]


def rastgele_merkez(B, k, r):
    X = np.concatenate([b[2] for b in B])
    return X[r.permutation(len(X))[:k]].copy()


class Buyur:
    """Deneme bağlarıyla büyüyen ağ. Pencereler ayrıdır: öneri ve eğitim yalnız geçmiş devreler (geri oynatma), doğrulama yalnız sonraki yeni devreler.
    onay: aday ağ ile bugünkü ağ her yeni devreyi önce tahmin eder; log olabilirlik farkı birikir. A sınırını aşarsa kabul, -B altına inerse veya süre dolarsa ret.
    Aynı pencerede yaşamların rastgele yarısı aday politikayla yaşar; stokları önceden eşlenmiştir; gerçek ödül farkı veto eder."""

    def __init__(self, kip, demet=64, en_cok=4, A=2., geri=1.5, sure=24, bas=16, ara=4, merkez=None, zaman=(), tohum=1, tekrar=True, son_buyume=10 ** 9, bakim=None, plan=None):
        self.kip, self.demet, self.en_cok, self.A, self.geri, self.sure, self.bas, self.ara, self.zaman, self.tekrar = kip, demet, en_cok, A, geri, sure, bas, ara, set(zaman), tekrar
        self.a, self.B, self.d, self.n = Ag(merkez=merkez), [], None, 0
        self.r = np.random.default_rng([tohum, 11])
        self.dogan, self.olay, self.sonraki = 0, [], bas
        # Bakım (budama): büyüme penceresi bittikten sonra. bakim: None | ONERI | RASTGELE | KUCUK | KULLANIM. Dış kontroller ONERI kolunun susturma planını (devre: sayı) kullanır.
        self.son_buyume, self.bakim, self.plan, self.arsiv, self.etkin = son_buyume, bakim, plan or {}, [], None
        self.grup, self.bakim_sure, self.en_az, self.yokla, self.son_yok = 48, 5, 64, 8, 0
        self.golge = 0                                         # gölge ağların bağ x devre toplamı

    def oku(self, m, z, x):
        return self.a.oku(m, z, x)

    def karar(self, m, z, x, stok):
        v = self.a.oku(m, z, x)
        if self.d is None:
            return v
        s = np.lexsort((self.r.random(16), stok.sum(1), stok.min(1)))      # atama öncesi stok eşleme
        g = np.zeros(16, bool)
        g[s[np.arange(0, 16, 2) + self.r.integers(0, 2, 8)]] = True
        self.d["grup"] = g
        return np.where(np.repeat(g, 3), self.d["a"].oku(m, z, x), v)

    def aday(self, C):
        t = self.a.kopya()
        if self.tekrar:
            t = Ag(self.a.n)
            t.ekle(np.r_[self.a.C, C], kid=np.r_[self.a.kid, np.arange(self.a.son_kid, self.a.son_kid + len(C))])
            t.son_kid, t.hesap = self.a.son_kid + len(C), self.a.hesap
            t.kur(self.B)
        else:
            t.ekle(C)
        self.dogan += len(C)
        return t

    def ogren(self, m, z, x, e, y):
        d = self.d
        if d:
            d["L"] += d["a"].ongoru(m, z, x, e, y) - self.a.ongoru(m, z, x, e, y)
            d["D"].append(float(y[d["grup"]].mean() - y[~d["grup"]].mean()))
            d["a"].ogren(m, z, x, e, y)
        self.a.ogren(m, z, x, e, y)
        self.B.append((m, z, x, e, y))
        self.n += 1
        if d:
            self.golge += len(d["a"].w)
            D = np.array(d["D"])
            zz = float(D.mean() / (D.std(ddof=1) / len(D) ** .5 + 1e-9)) if len(D) >= 4 else 0.
            if d["tur"] == "bag":
                no = 1 + sum(o["tur"] in ("ret", "kabul") for o in self.olay)
                kabul = len(D) >= 4 and d["L"] >= self.A + np.log(no) and zz > AYAR["zarar_z"]
                bitti = kabul or d["L"] <= -self.geri or len(D) >= self.sure
            elif d["tur"] == "sus":                              # susturma: yeni devrelerde belirgin zarar yoksa kabul
                bitti = len(D) >= self.bakim_sure or d["L"] < -1.5
                kabul = bitti and d["L"] >= -1. and zz > AYAR["zarar_z"]
            else:                                                # geri: arşivdeki grup yeni devreleri belirgin daha iyi öngörüyorsa
                kabul = len(D) >= 2 and d["L"] >= 1.5 and zz > AYAR["zarar_z"]
                bitti = kabul or d["L"] <= -1. or len(D) >= self.bakim_sure
            if bitti:
                ad = {"bag": ("kabul", "ret"), "sus": ("sustu", "sus_ret"), "geri": ("dondu", "don_ret")}[d["tur"]][not kabul]
                self.olay.append({"tur": ad, "devre": self.n, "bag": d["bag"], "kanit": float(d["L"]), "odul_z": zz, "sure": len(D)})
                ana, yan = (d["a"], self.a) if kabul else (self.a, d["a"])
                ana.hesap += yan.hesap - d["h0"]
                ana.son_kid = max(ana.son_kid, yan.son_kid)     # reddedilen kimlik yeniden kullanılmaz
                self.a = ana
                if kabul and d["tur"] == "sus":
                    self.arsiv.append(d["ars"])
                if kabul and d["tur"] == "geri":
                    self.arsiv.pop(d["no"])
                self.d, self.sonraki = None, self.n + (self.ara if d["tur"] == "bag" else 1)
        if self.n > self.son_buyume:
            if self.d is None:
                self.B = []                                    # büyüme bitti, olay kaydı bırakılır
            if self.bakim:
                self.bak(z, x)
            return
        dolu = len(self.a.C) + self.demet > self.demet * self.en_cok
        if self.kip == "RAST" and self.n in self.zaman or self.kip == "HEMEN" and not dolu and self.n >= self.sonraki:
            self.a = self.aday(rastgele_merkez(self.B, self.demet, self.r) if self.kip == "RAST" else oneri(self.B, self.a, self.demet, self.r))
            self.olay.append({"tur": "kabul", "devre": self.n, "bag": self.demet})
            self.sonraki = self.n + self.ara
        elif self.kip == "ONAY" and self.d is None and not dolu and self.n >= self.sonraki:
            t = self.aday(oneri(self.B, self.a, self.demet, self.r))
            self.d = {"tur": "bag", "a": t, "L": 0., "D": [], "h0": self.a.hesap, "bag": self.demet}

    def bak(self, z, x):
        """Budama bakımı. Dış kontroller aynı devrede aynı sayıda bağı sınamadan susturur."""
        a = self.a
        F = np.abs(a.ozellik(z, x)[:, a.n:] * a.w[a.n:]).mean(0)
        yeni = dict(zip(a.kid.tolist(), F.tolist()))
        self.etkin = {k: .8 * (self.etkin or {}).get(k, v) + .2 * v for k, v in yeni.items()}
        if self.bakim != "ONERI":
            k = self.plan.get(self.n, 0)
            if k:
                kid = budama_sec(a, k, self.bakim, self.r, np.array([self.etkin[c] for c in a.kid.tolist()]))
                self.arsiv.append(a.sustur(kid))
                self.olay.append({"tur": "sustu", "devre": self.n, "bag": len(kid)})
            return
        if self.d is not None or self.n < self.sonraki:
            return
        if self.arsiv and self.n - self.son_yok >= self.yokla:
            self.son_yok = self.n
            no = sum(o["tur"] in ("dondu", "don_ret") for o in self.olay) % len(self.arsiv)
            t = a.kopya()
            t.geri_tak(self.arsiv[no])
            self.d = {"tur": "geri", "a": t, "L": 0., "D": [], "h0": a.hesap, "bag": len(self.arsiv[no]["kid"]), "no": no}
        elif len(a.kid) - self.grup >= self.en_az:
            t = a.kopya()
            ars = t.sustur(budama_sec(t, self.grup, "KANIT", self.r))
            self.d = {"tur": "sus", "a": t, "L": 0., "D": [], "h0": a.hesap, "bag": self.grup, "ars": ars}


class Aktaran:
    """Hızlı iz f ve kalıcı bellek w. Canlı okuma w + f. Belirsizlik P canlı toplamındır.
    ONERI: her yeni devre önce iki okumayla tahmin edilir: izli ve izsiz. İz yeni ve başka olayları daha iyi öngörüyorsa kanıt E artar ve izin YALNIZ bu olaylarda sınanan bileşeni kalıcıya geçer;
    kötü öngörüyorsa aynı bileşen geri çekilir. Ancak bundan sonra devreden öğrenilir. Devir sırasında w + f değişmez."""
    k, esik, ro, geri, lam = 1., 3., .9, .5, .05

    def __init__(self, kip, okunur=True, plan=None):
        self.kip, self.okunur, self.plan = kip, okunur, plan
        self.a = Ag()
        self.a.f = np.zeros(self.a.n)
        self.E, self.borc, self.devir, self.kanit, self.ozdes = 0., 0., [], [], 0.

    def karar(self, m, z, x, stok):
        return self.a.oku(m, z, x, kalici=not self.okunur)

    def oku(self, m, z, x):
        return self.a.oku(m, z, x)

    def kalici(self, m, z, x):
        return self.a.oku(m, z, x, kalici=True)

    def devret(self, t):
        a, once = self.a, self.a.w + self.a.f
        a.w, a.f = a.w + t, a.f - t
        self.ozdes = max(self.ozdes, float(np.abs(a.w + a.f - once).max()))
        self.devir.append(float(np.linalg.norm(t)))

    def ogren(self, m, z, x, e, y):
        a = self.a
        if self.kip in ("DOGRUDAN", "DOGRUDAN_IZ"):             # her sonuç anında kalıcıya; ikinci kolda ek geçici iz de okunur
            iz, a.f = a.f, np.zeros(a.n)
            t = a.adim(m, z, x, e, y)
            a.w = a.w + t
            a.f = .65 * iz + .65 * t if self.kip == "DOGRUDAN_IZ" else a.f
            self.devir.append(float(np.linalg.norm(t)))
            return
        X = a.gozlem(z, x, e)
        h = y - AYAR["pay"] * (m.reshape(-1, 3) * e).sum(1)
        izsiz, izli = h - X @ a.w, h - X @ (a.w + a.f)
        self.E = self.ro * self.E + float((izsiz ** 2 - izli ** 2).sum()) / (2 * AYAR["gurultu"])
        self.kanit.append(self.E)
        if self.kip == "ONERI":
            Pi = X.T @ np.linalg.solve(X @ X.T + self.lam * np.eye(len(y)), X)
            if self.E < 0:
                a.f = a.f - self.geri * min(1., -self.E / self.esik) * (Pi @ a.f)
            self.devret(self.k * min(1., max(0., self.E) / self.esik) * (Pi @ a.f))
        elif self.kip == "SECIMSIZ":                            # ONERI kolunun devir büyüklüğü, kanıta bakılmadan
            self.borc += self.plan[len(self.devir)]
            n = float(np.linalg.norm(a.f))
            t = a.f * min(1., self.borc / (n + 1e-12))
            self.borc -= float(np.linalg.norm(t))
            self.devret(t)
        else:                                                   # KAPALI
            self.devret(0 * a.f)
        a.f = a.f + a.adim(m, z, x, e, y)


class Dedektor:
    """Kapının açılma kararı. Öğrenci içi bilgi kullanır: kendi eylemi, izi, tek toplu sonuç, donmuş iç durum. Değişim anı veya gürültü etiketi verilmez.
    SABIT / UYAR: TEST010 kapısı bayt bayt aynı kanıt. HATA: başarısızlık sıklığı. YON: aynı deneyimi yeniden öğrenen gölge ağ, yeni devreleri kapalı ağdan sürekli daha iyi tahmin ediyor mu (CUSUM)?"""

    def __init__(self, tur, sure, esik=None, pay=.5, plan=(), olcek=True):
        self.tur, self.sure, self.plan = tur, sure, set(plan)
        self.kapi = t10.Gate(tur == "UYAR") if tur in ("SABIT", "UYAR") else None
        self.esik = esik if esik is not None else {"HATA": .2, "YON": 4.}.get(tur, 0.)
        self.pay, self.sol, self.S, self.golge, self.son, self.yavas, self.n = pay, 0, 0., None, [], None, 0
        self.alarm, self.kayit, self.kazanc, self.olcek = [], [], [1., .05], olcek

    def acik(self):
        return self.tur == "SUREKLI" or self.sol > 0

    def gor(self, a, m, h, z, x, iz, e, y, ort):
        """Devre bittikten sonra çağrılır; kararı bir sonraki devreyi etkiler."""
        calar = False
        if self.kapi:
            self.kapi.left = 0
            self.kapi.see((y - ort)[:, None] * e * iz, h, a.oku(m, z, x))
            calar = self.kapi.left == 48
            self.kayit.append(self.kapi.stats[-1][0])
        elif self.tur == "HATA":
            self.son = (self.son + [float((y < 0).mean())])[-8:]
            k = float(np.mean(self.son))
            self.yavas = k if self.yavas is None else self.yavas
            calar = len(self.son) == 8 and k - self.yavas > self.esik
            self.yavas += .03 * (k - self.yavas)
            self.kayit.append(k)
        elif self.tur == "YON":
            v = a.oku(m, z, x)
            u = AYAR["pay"] * (v.reshape(-1, 3) * e).sum(1)
            c = self.kazanc[0] if self.olcek else 1.
            if self.golge is None:
                g = self.golge = a.kopya()
                g.w, g.f = np.zeros_like(g.w), None
                g.P = g.P + self.pay * np.diag(np.r_[np.full(a.n, AYAR["p_dogrusal"]), np.full(len(a.w) - a.n, AYAR["p_hucre"])])
            sabit = float(-.5 * ((y - c * u) ** 2).sum() / AYAR["gurultu"] - .5 * len(y) * np.log(AYAR["gurultu"]))
            self.S += self.golge.ongoru(c * v, z, x, e, y) - sabit
            if self.S <= 0:                                   # kanıt sıfırlandı: gölge boş düzeltmeden yeniden başlar
                self.S, self.golge = 0., None
            else:
                self.golge.ogren(c * v, z, x, e, y)
            c, p = self.kazanc
            p += .02                                          # genel güven ölçeği: rastgelelik artarsa bütün öngörüler birlikte küçülür
            k = p * u / (AYAR["gurultu"] + p * (u @ u))
            self.kazanc = [c + float(k @ (y - c * u)), p * (1 - float(k @ u))]
            calar = self.S > self.esik
            self.kayit.append(self.S)
        elif self.tur == "PLAN":
            calar = self.n in self.plan
        if calar:
            self.alarm.append(self.n)
            yeni = self.sol == 0
            self.sol, self.S, self.golge = self.sure, 0., None
        else:
            yeni, self.sol = False, max(0, self.sol - 1)
        self.n += 1
        return yeni

"""QHM TEST013. Yaşamaya devam eden tek öğrenci: yön kapısı (A), geri alınabilir bağlantı değişimi (B), uykuda kalıcılaşma (C).
Girdisi yalnız karar anındaki m, z, x, kendi eylemi ve zamanı gelince tek toplu sonuçtur. Kural, doğru eylem, seçilmeyen eylemin getirisi, gürültü, değişim anı, evre, köken, dünya, tohum ve ölçü puanı bu dosyaya hiçbir yoldan girmez."""
import json
import numpy as np
from orgu import GURULTU, PAY, Orgu, kontrol, topla3

SEMA = "QHM13-OGRENCI-1"
TIPLER = tuple((a, b) for a in (1., 4., 16., 48.) for b in (1., 4., 12.))      # hücre türleri: erken ve geç anahtarda keskinlik
GECMIS = 4096                                                                  # saklanan yaşantı üst sınırı (tur)


def psi(x):
    return np.c_[np.ones(len(x)), x[:, :16]]


def bolge(M0, M1, M2):
    """Kapının öğrenildiği bağlam dağılımı: ortalama ve ters ortak değişinti."""
    mo = M1 / M0
    S = M2 / M0 - np.outer(mo, mo)
    return mo, np.linalg.inv(S + .1 * np.trace(S) / 16 * np.eye(16))


def yerel(x, mo, iS):
    """1: bu bağlam kapının yaşadığı dağılımda. 0: hiç yaşamadığı bağlam, kapı susar."""
    f = x[:, :16] - mo
    return 1 / (1 + np.exp(np.clip((((f @ iS) * f).sum(1) / 16 - Kapi.kes) * 8, -30, 30)))


class Kapi:
    """A. Eski bilgiyi silmeden yönünü bağlama göre çeviren küçük çarpan: y ~ 0,3 sum e v g(x), g(x) = g0 + g.x16.
    H0: tek pay c (gürültü c'yi küçültür, kural değişmemiştir). H1..H3: üç ön genişlikte bağlamsal kapı. Her devre önce öngörülür, sonra öğrenilir; olasılıklar sabit paylaşımla güncellenir.
    İki açıklama da olasıyken karar ağırlıklı ortalamadır: kesin geri alma yoktur, yeni kanıt önceki hükmü değiştirebilir. İkinci bir ağ taşınmaz."""
    uz, ret, al, al_uyku, kes, sonum, c_taban = ((.3, .5), (.5, 1.), (.7, 2.)), .01, .1, .02, 1.1, .97, .05
    zayif, esik, ara = 1 / 3, 1.5, 8                             # eski bilgi hiç işe yaramıyor kuşkusu: en zayıf anlamlı pay, birikimli kanıt eşiği, iki indirim arası en az devre

    def __init__(self):
        n = len(self.uz)
        self.pi, self.c, self.cp = np.r_[.5, np.full(n, .5 / n)], 1., .25
        self.ph = np.r_[.94, np.full(n, .06 / n)]                    # uykudaki geriye bakışın süzgeci: değişim daha seyrek beklenir
        self.G0 = np.stack([np.diag(np.r_[a * a, np.full(16, b * b)]) for a, b in self.uz])
        self.mu = np.r_[1., np.zeros(16)]
        self.g, self.G = np.tile(self.mu, (n, 1)), self.G0.copy()
        self.M0, self.M1, self.M2, self.b = 0., np.zeros(16), np.zeros((16, 16)), None
        self.kanit, self.no, self.son = [], 0, 0                     # kesintisiz değişim kanıtı, bağlam kimliği, son yaşandığı devre
        self.S, self.bas, self.acilan = [0., 0.], 0, -10 ** 6              # 'eski bilgi boşuna' kanıtı (düz ve ters okumaya karşı ayrı), birikmeye başladığı devre, son indirim

    def uzak(self, x):
        """Bu devrenin olayları, kapının yaşadığı bağlama ortalama ne kadar uzak?"""
        f = x[:, :16] - self.b[0]
        return float(((f @ self.b[1]) * f).sum(1).mean() / 16)

    def carpan(self, x):
        c = max(self.c, self.c_taban)
        if self.b is None:
            return np.full(len(x), c)
        l = yerel(x, *self.b)
        return l * (self.pi[0] * c + (psi(x) @ self.g.T) @ self.pi[1:]) + (1 - l) * c

    def gor(self, v0, x, e, y):
        """v0: öğrenmeden önceki karar farkı (kalıcı kapı dahil). Dönen: dört açıklamanın bu devreyi, görmeden önce, ne kadar beklediği (log)."""
        X, I, s = x[:, :16], np.eye(len(y)), self.sonum
        self.M0, self.M1, self.M2 = s * self.M0 + len(x), s * self.M1 + X.sum(0), s * self.M2 + X.T @ X
        self.b = bolge(self.M0, self.M1, self.M2)
        u, L = PAY * (e * v0.reshape(-1, 3)).sum(1), []
        self.cp = min(.25, self.cp + .01)
        S, r = self.cp * np.outer(u, u) + GURULTU * I, y - self.c * u
        L.append(-.5 * (r @ np.linalg.solve(S, r) + np.linalg.slogdet(S)[1]))
        K = self.cp * np.linalg.solve(S, u)
        self.c, self.cp = float(np.clip(self.c + K @ r, self.c_taban, 1.5)), float(self.cp * (1 - K @ u))      # pay eksi olamaz: terslenme gürültü değildir
        A, t = topla3(v0[:, None] * psi(x), e), self.ret
        for i in range(len(self.g)):
            g, G = self.g[i] + t * (self.mu - self.g[i]), (1 - t) ** 2 * self.G[i] + (1 - (1 - t) ** 2) * self.G0[i]
            B = A @ G
            S, r = B @ A.T + GURULTU * I, y - A @ g
            L.append(-.5 * (r @ np.linalg.solve(S, r) + np.linalg.slogdet(S)[1]))
            K = np.linalg.solve(S, B).T
            self.g[i], self.G[i] = g + K @ r, G - K @ B
        L = np.array(L)
        # Yön hiçbir açıklamayla okunamıyorsa (ne en zayıf pay ne kapı karışımı, hiç bilgi yokmuş gibi davranmaktan iyi değilse) kanıt birikir.
        yok = -.5 * (y @ y / GURULTU + len(y) * np.log(GURULTU))
        zay = [-.5 * (z @ z / GURULTU + len(y) * np.log(GURULTU)) for z in (y - self.zayif * u, y + self.zayif * u)]      # ters yön de bilgidir: terslenme silme gerekçesi olamaz
        self.S = [max(0., a + yok - b) for a, b in zip(self.S, zay)]
        if min(self.S) == 0:
            self.bas = self.son + 1
        self.pi, self.ph = self.ilerle(self.pi, L, self.al), self.ilerle(self.ph, L, self.al_uyku)
        return L

    @staticmethod
    def ilerle(pi, L, al):
        p = pi * np.exp(L - L.max())
        return (1 - al) * p / p.sum() + al / len(p)

    def sifirla(self):
        """Kapı kalıcıya geçti: yeni taban odur, geçici kapı boştan başlar."""
        M = {k: getattr(self, k) for k in ("M0", "M1", "M2", "b", "c", "cp", "no", "son", "S", "bas", "acilan")}
        self.__init__()
        self.__dict__.update(M)

    def bosuna(self):
        return min(self.S) > self.esik and self.son - self.acilan >= self.ara

    def durum(self):
        return {"pi": self.pi, "ph": self.ph, "g": self.g, "G": self.G, "M1": self.M1, "M2": self.M2, "tek": np.array([self.c, self.cp, self.M0, self.no, self.son, *self.S, self.bas, self.acilan], float), "kanit": np.array(self.kanit, float)}

    @classmethod
    def durumdan(cls, d):
        a = cls()
        for k in ("pi", "ph", "g", "G", "M1", "M2"):
            kontrol(d[k].shape == getattr(a, k).shape and np.isfinite(d[k]).all(), "Kapı durumu geçersiz " + k)
            setattr(a, k, np.array(d[k]))
        a.c, a.cp, a.M0 = (float(v) for v in d["tek"][:3])
        kontrol(d["tek"].shape == (9,), "Kapı durumu geçersiz tek")
        a.no, a.son, a.S, a.bas, a.acilan, a.kanit = int(d["tek"][3]), int(d["tek"][4]), d["tek"][5:7].tolist(), int(d["tek"][7]), int(d["tek"][8]), d["kanit"].tolist()
        a.b = bolge(a.M0, a.M1, a.M2) if a.M0 > 0 else None
        return a


class Kapilar:
    """Her tanınan bağlamın kendi kapısı. Bağlam değişimi öğrenciye bildirilmez; öğrenci yalnız olay anahtarlarının dağılımına bakar. Başka bağlam yaşanırken kapı donar, kanıtı da silinmez."""
    SINIR, ESIK = 4, 1.5

    def __init__(self):
        self.L, self.et, self.sayac = [Kapi()], 0, 1

    @property
    def etkin(self):
        return self.L[self.et]

    def sec(self, x, n):
        """Devrenin bağlamı. Karar verilmeden önce, yalnız görülen işaretlerle."""
        d = [k.uzak(x) if k.b is not None else 0. for k in self.L]
        i = int(np.argmin(d))
        if d[i] > self.ESIK:
            c = self.etkin.c
            if len(self.L) >= self.SINIR:                            # en uzun süredir yaşanmayan bağlamın kapısı bırakılır
                self.L.pop(int(np.argmin([k.son for k in self.L])))
            self.L.append(Kapi())
            i = len(self.L) - 1
            self.L[i].no, self.L[i].c, self.sayac = self.sayac, max(c, 1 / 3), self.sayac + 1
        self.et, self.L[i].son = i, n

    def carpan(self, x):
        """Olay hangi bağlama yakınsa onun kapısı; hiçbirine yakın değilse kapı susar."""
        D = [k for k in self.L if k.b is not None]
        if not D:
            return np.full(len(x), max(self.etkin.c, Kapi.c_taban))
        i = np.argmax(np.stack([yerel(x, *k.b) for k in D]), 0)
        return np.stack([k.carpan(x) for k in D])[i, np.arange(len(x))]

    def durum(self):
        return {"sayi": np.array([len(self.L), self.et, self.sayac]), **{f"{i}/{a}": v for i, k in enumerate(self.L) for a, v in k.durum().items()}}

    @classmethod
    def durumdan(cls, d):
        a = cls()
        kontrol("sayi" in d, "Öğrenci durumunda eksik alan kapi/sayi")
        n, a.et, a.sayac = (int(v) for v in d["sayi"])
        a.L = []
        for i in range(n):
            e = {}
            for k in ("pi", "ph", "g", "G", "M1", "M2", "tek", "kanit"):
                kontrol(f"{i}/{k}" in d, f"Öğrenci durumunda eksik alan kapi/{i}/{k}")
                e[k] = d[f"{i}/{k}"]
            a.L.append(Kapi.durumdan(e))
        return a


def secim(a, H, k, r, kural="KANIT", tipler=TIPLER, havuz=384):
    """B. Yaşanmış olaylardan aday hücreler; merkez ve tür birlikte seçilir. KANIT: hücre eklenseydi bütün geçmiş ne kadar daha olası olurdu (bedeli düşülmüş); tek tük hata bu bedeli ödeyemez, yinelenen hata öder. RASTGELE: aynı havuzun ilk k adayı."""
    x, e, h, X = H
    T = np.array(tipler, float)
    i = r.integers(0, len(x), havuz)
    C, G = x[i], T[r.permutation(np.arange(havuz) % len(T))]
    if kural == "TUR_ESIT":
        # Dış kontrol: bu uykunun aynı türleri, aynı sırada, rastgele merkezlerde.
        kontrol(T.shape == (k, 2), "Aynı tür denetiminde doğum sayısı farklı")
        return C[:k], T.copy(), topla3(Orgu.etkinlik(x, C[:k], T), e)
    if kural == "RASTGELE":
        return C[:k], G[:k], topla3(Orgu.etkinlik(x, C[:k], G[:k]), e)
    F = topla3(Orgu.etkinlik(x, C, G), e)
    XF = X.T @ F / GURULTU
    U = a.P @ XF
    d, b = 1 + (F * F).sum(0) / GURULTU - (XF * U).sum(0), F.T @ (h - X @ a.w) / GURULTU
    a.hesap += len(X) * len(a.w) * havuz + len(a.w) ** 2 * havuz
    sec, R = [], np.zeros((k, havuz))
    for q in range(k):
        f = .5 * b ** 2 / d.clip(1e-9) - .5 * np.log(d.clip(1e-9))
        f[sec] = -np.inf
        j = int(np.argmax(f))
        if f[j] <= 0:
            break
        kontrol(np.isfinite(f[j]), "Aday kanıtı sonlu değil")
        dj = max(d[j], 1e-9)
        c = F.T @ F[:, j] / GURULTU - XF.T @ U[:, j] - R[:q].T @ R[:q, j]
        l = c / dj ** .5
        R[q], b, d = l, b - l * (b[j] / dj ** .5), d - l * l
        sec.append(j)
    return C[sec], G[sec], F[:, sec]


class Ogrenci:
    """Kalıcı ağ k + kalıcı kapılar; geçici ağ c + geçici kapı. Her 8 devrede uyku: yeni sonuç gelmez, bekleyen yaşantılar yazılır, bekletilir veya silinir.
    kapi: A açık mı. yapi: None | KANIT | RASTGELE | KUCUK | TUR_ESIT (B). uyku: DOGRUDAN | GERIYE (C adayı) | SECILMIS | ODUL | RASTGELE | ODUL_ESIT | KAPALI.
    plan_*: yalnız dış kontroller; başka bir kolun uyku başına yazım ya da doğum sayısı."""
    HER, GRUP, EN_AZ, SABIR, YAS, KAPI_SINIR, KANIT_ESIK, BEKLE = 8, 32, 4, 8, 3, 6, 3., (.5, .9)
    AYAR = {"kapi": True, "yapi": "KANIT", "uyku": "GERIYE", "tavan": 256, "tipler": "HEPSI", "dogrula": True, "tekrar": True, "plan_uyku": None, "plan_yapi": None, "kalici_kapi": True, "indirim": True}
    TANIK_KABUL, TANIK_SURE = 5., 32                                 # tanık ağın kabul eşiği ve en uzun ömrü (devre)
    INDIRIM = .03                                                    # boşa çıkan bağlamda eski yaşantının kalan ağırlığı

    def __init__(self, a, H, tohum=1, **ayar):
        kontrol(set(ayar) <= set(self.AYAR), "Bilinmeyen ayar")
        self.ayar = {**self.AYAR, **ayar}
        kontrol(self.ayar["tekrar"] or not self.ayar["kapi"], "Geçmişle eğitilmeyen denetim kolu kapıyla birlikte kullanılamaz")
        self.ilk_kimlik = a.son_kid                                    # bundan sonraki kimlikler bu yaşamda doğmuştur
        self.k, self.H, self.r = a, H, np.random.default_rng([tohum, 13])
        self.Hno = np.full(len(H[2]), -1, np.int64)                  # geçmiş turunun yaşandığı devre; -1 önceki yaşam
        self.c, self.kapi, self.kk = a.kopya(), Kapilar(), []
        self.Q, self.n, self.ust, self.bekleyen, self.deneme, self.tanik = [], 0, 0, None, None, None
        self.say = {k: 0 for k in ("yazilan", "bekletilen", "silinen", "deneme", "geri", "dogan", "aday_yok", "kapi_kalici", "uyku", "ters_yazilan", "indirim", "tanik_red")}
        self.olay = []

    # ── okuma ──
    def kalici_carpan(self, x):
        """Kalıcılaşmış kapıların zinciri; her biri yalnız öğrenildiği bağlamda etkilidir."""
        s = np.ones(len(x))
        for g, mo, iS in self.kk:
            l = yerel(x, mo, iS)
            s = s * (l * np.clip(psi(x) @ g, -2, 2) + 1 - l)
        return s

    def oku(self, m, z, x):
        v = self.c.oku(m, z, x) * self.kalici_carpan(x)
        return v * self.kapi.carpan(x) if self.ayar["kapi"] else v

    def kalici(self, m, z, x):
        """İzsiz okuma: geçici ağ, geçici kapı ve bekleyen yaşantı yoktur."""
        return self.k.oku(m, z, x) * self.kalici_carpan(x)

    # ── yaşam ──
    def karar(self, m, z, x):
        kontrol(self.bekleyen is None, "Önceki kararın sonucu gelmeden yeni karar verilemez")
        F = self.c.ozellik(z, x)
        v0 = (m + F @ self.c.w) * self.kalici_carpan(x)
        self.bekleyen = {"m": m, "z": z, "x": x, "v0": v0, "F": F}
        if self.ayar["kapi"]:
            self.kapi.sec(x, self.n)
        return v0 * self.kapi.carpan(x) if self.ayar["kapi"] else v0

    def sonuc(self, e, y, izin=True):
        """e: kendi eylemleri (±1). y: 16 yaşamın tek toplu sonucu (±1). izin=False yalnız dış denetimdeki sabit çizelgede kullanılır: devre yaşanır, öğrenilmez."""
        b = self.bekleyen
        kontrol(b is not None, "Karar olmadan sonuç işlenemez")
        kontrol(y.shape == (16,) and np.isfinite(y).all() and e.shape == (16, 3), "Eksik veya geçersiz sonuç")      # geçersiz sonuç hiçbir şey değiştirmez, karar beklemede kalır
        self.bekleyen = None
        if not izin:
            return
        m, z, x = b["m"], b["z"], b["x"]
        s0 = self.kalici_carpan(x)
        s, L = s0, np.zeros(4)
        if self.ayar["kapi"]:
            s = s0 * self.kapi.carpan(x)
            pi = self.kapi.etkin.pi
        es = e * s.reshape(-1, 3)
        X, h = topla3(b["F"], es), y - PAY * (m.reshape(-1, 3) * es).sum(1)
        # Her iki kalıcı sürümü aynı eylem ve sonuçla, kapı ve ağ öğrenmeden önce sına.
        # Bekleme alanından uykuda çıkan eski bir kayıt, yeni bir kanıt sayılmaz.
        LL = 0.
        if self.deneme:
            d = self.deneme
            Y = topla3(d["a"].ozellik(z, x), es)
            LL = self.k.ongoru(X, h) - d["a"].ongoru(Y, h)
            d["L"] += LL
            d["t"] += 1
        if self.ayar["kapi"]:
            L = self.kapi.etkin.gor(b["v0"], x, e, y)
        self.c.ogren(X, h)
        self.Q.append({"X": X, "h": h, "LL": LL, "m": m, "z": z, "x": x, "e": e, "y": y, "s": s, "L": L, "g": self.kapi.etkin.g.copy(), "ph": self.kapi.etkin.ph.copy(), "c": self.kapi.etkin.c, "yas": 0, "no": self.n, "bag": self.kapi.etkin.no})
        if self.ayar["kapi"] and self.ayar["indirim"]:
            self.tanikla(b, e, y, s0, L, pi)
        self.n += 1
        if self.n % self.HER == 0:
            self.uyu()

    def tanikla(self, b, e, y, s0, L, pi):
        """Kuşku doğunca eski kanıtı indirilmiş bir TANIK ağ yanda öğrenmeye başlar; karar vermez. Asıl ağ (bütün kapı açıklamalarıyla) sonraki sonuçları tanıktan kötü öngörürse indirim asıl ağa uygulanır.
        Kural değişmemişse, gürültü artmışsa veya terslenme geçiciyse tanık öne geçemez ve silinir: eski bilgi hiç bozulmaz."""
        K, t = self.kapi.etkin, self.tanik
        if t and t["bag"] not in {k.no for k in self.kapi.L}:         # tanığın bağlamı bırakıldı
            t = self.tanik = None
        if t and t["bag"] == K.no:
            es = e * s0.reshape(-1, 3)
            X, h = topla3(t["a"].ozellik(b["z"], b["x"]), es), y - PAY * (b["m"].reshape(-1, 3) * es).sum(1)
            t["L"] = max(0., t["L"] + t["a"].ongoru(X, h) - float(np.log(pi @ np.exp(L - L.max())) + L.max()))
            t["a"].ogren(X, h)
            t["t"] += 1
            if t["L"] > self.TANIK_KABUL:
                self.indir(K, t["bas"])
                self.tanik = None
            elif t["t"] >= self.TANIK_SURE:
                self.say["tanik_red"] += 1
                self.tanik, K.acilan, K.S = None, K.son, [0., 0.]
        elif not t and K.bosuna():
            a = self.k.kopya()
            a.hafiflet(self.H[3], self.H[2], self.agirlik(K, K.bas))
            for q in self.Q:
                a.ogren(*self.satir(a, {**q, "s": self.kalici_carpan(q["x"])}))
            self.tanik = {"a": a, "L": 0., "t": 0, "bas": K.bas, "bag": K.no}

    def agirlik(self, K, bas):
        l = yerel(self.H[0], *K.b).reshape(-1, 3).mean(1) * (self.Hno < bas)
        return np.sqrt(1 - (1 - self.INDIRIM) * l)

    def indir(self, K, bas):
        """Tanık haklı çıktı, bu bağlamdaki eski bilgi hiçbir yönde işe yaramıyor: o bağlamda, kuşku başlamadan önce yaşanmış turların kanıt ağırlığı INDIRIM'e iner (kuvvetli önsel).
        Ağ, o turlar baştan bu ağırlıkla öğrenilmiş gibi kesin olarak düzeltilir; başka bağlamların yaşantısı, dolayısıyla eski görev, ağırlığını korur. Geçmiş, ağ ve hücre kanıtı tutarlı kalır."""
        k = self.agirlik(K, bas)
        self.k.hafiflet(self.H[3], self.H[2], k)
        if self.deneme:
            self.deneme["a"].hafiflet(self.deneme["X"], self.H[2], k)
        Z = self.H[3][:, :self.k.n] * k[:, None]
        self.H = [self.H[0], self.H[1] * k[:, None], self.H[2] * k, None]
        self.H[3] = self.sutunlar(self.k, Z)                         # kayıttan açılışla aynı işlev: devam bit düzeyinde aynı kalır
        if self.deneme:
            self.deneme["X"] = self.sutunlar(self.deneme["a"], Z)
        self.c = self.k.kopya()
        for b in self.Q:                                             # uykudan beri yaşananlar geçici ağda tam ağırlıkla durur
            self.c.ogren(*((b["X"], b["h"]) if b["X"] is not None else self.satir(self.c, b)))
        c = K.c
        K.sifirla()
        K.c, K.S, K.acilan, K.bas = max(c, K.zayif), [0., 0.], K.son, K.son + 1
        self.say["indirim"] += 1
        self.olay.append(["indirim", self.n, 1])

    @staticmethod
    def satir(a, b):
        """Bir devrenin, yön düzeltmesi b['s'] ile bu ağdaki tur satırları ve artığı."""
        es = b["e"] * b["s"].reshape(-1, 3)
        return topla3(a.ozellik(b["z"], b["x"]), es), b["y"] - PAY * (b["m"].reshape(-1, 3) * es).sum(1)

    # ── uyku ──
    def uyu(self):
        self.say["uyku"] += 1
        yaz, bekle = self.ayir()
        # Bütün yeni devreler olduğu gibi yazılacaksa geçici ağ zaten 'kalıcı + bu devreler'dir: aynı hesap ikinci kez yapılmaz.
        self.hazir = not bekle and len(yaz) == self.HER and all(b.get("X") is not None and b["no"] >= self.n - self.HER for b in yaz)
        if self.ayar["yapi"]:
            self.yapi(yaz)
        else:
            self.yaz(yaz)
            self.sinirla()
        taze = {b["bag"] for b in self.Q if b["no"] >= self.n - self.HER}
        for b in bekle:                                              # bekleme süresi, ancak o bağlam yeniden yaşanıp yeni kanıt geldikçe işler
            b["yas"] += int(b["bag"] in taze or self.ayar["uyku"] != "GERIYE")
        self.say["silinen"] += sum(b["yas"] > self.YAS for b in bekle)
        self.Q = [{**b, "X": None, "h": None} for b in bekle if b["yas"] <= self.YAS]
        self.say["bekletilen"] += len(self.Q)
        self.c = self.k.kopya()
        if self.ayar["uyku"] == "GERIYE":
            for b in self.Q:                                         # bekleyenler geçici ağda yaşamayı sürdürür
                self.c.ogren(*self.satir(self.c, b))

    def ayir(self):
        """C. Yaz / beklet / sil. Hiçbir kural çevreden yeni sonuç, etiket veya evre bilgisi almaz."""
        Q, u = self.Q, self.ayar["uyku"]
        if u == "DOGRUDAN":
            return Q, []
        if u == "KAPALI":                                            # dış denetim: aktarım yok
            return [], []
        if u == "GERIYE":
            return self.geriye(Q)
        if u in ("SECILMIS", "ODUL"):
            p = self.tutarlilik(Q) if u == "SECILMIS" else [float(b["y"].mean()) for b in Q]
            kotu = [v < (-3. if u == "SECILMIS" else -.2) for v in p]
            self.ust = self.ust + 1 if np.mean(kotu[-self.HER:]) >= .5 else 0
            if self.ust >= 3:                                        # TEST012: üç uyku üst üste kuşkulu çoğunluk yeni kuraldır
                self.ust = 0
                return Q, []
            return [b for b, f in zip(Q, kotu) if not f], [b for b, f in zip(Q, kotu) if f]
        k = min(len(Q), self.ayar["plan_uyku"][self.say["uyku"] - 1] if self.say["uyku"] <= len(self.ayar["plan_uyku"]) else len(Q))      # dış kontrol: yazım sayısı başka koldan
        i = self.r.permutation(len(Q)) if u == "RASTGELE" else np.argsort([-float(b["y"].mean()) for b in Q], kind="stable")
        i = set(i[:k].tolist())
        return [b for j, b in enumerate(Q) if j in i], [b for j, b in enumerate(Q) if j not in i]

    def geriye(self, Q):
        """Geriye bakış: her devrenin 'kural aynı' / 'yön değişmiş' olasılığı, o devreden SONRA yaşananlarla yeniden tartılır (ileri-geri yumuşatma).
        Belirsizse bekler. Yön değişmişse, o dönemin sonunda öğrenilmiş kapıyla düzeltilerek yazılır: geçici terslenme bilgi olarak kullanılır ama ağırlığı bozmaz. Değişim sürer ve sonraki devrelerce doğrulanırsa kapının kendisi kalıcı olur."""
        yaz, bekle = [], []
        for K in list(self.kapi.L):                                  # her bağlam kendi zamanında
            y, b = self.geriye_bag([q for q in Q if q["bag"] == K.no], K)
            yaz, bekle = yaz + y, bekle + b
        var = {K.no for K in self.kapi.L}
        yaz += [{**q, "X": None, "s": self.kalici_carpan(q["x"]) * max(q["c"], Kapi.c_taban)} for q in Q if q["bag"] not in var]
        return sorted(yaz, key=lambda b: b["no"]), sorted(bekle, key=lambda b: b["no"])

    def geriye_bag(self, Q, K):
        if not Q:
            return [], []
        n = len(Q)
        ile = [b["ph"] for b in Q]                                   # devre işlendikten sonraki süzülmüş olasılık (paylaşım dahil)
        geri = np.ones(4)
        P = np.zeros((n, 4))
        for i in range(n - 1, -1, -1):
            p = ile[i] * geri
            P[i] = p / p.sum()
            L = Q[i]["L"]
            v = np.exp(L - L.max()) * geri                           # bir önceki devreye: paylaşım sonra değil önce uygulanır
            geri = (1 - K.al_uyku) * v + K.al_uyku * v.mean()
            geri /= geri.max()
        p1 = 1 - P[:, 0]
        yaz, bekle, i = [], [], 0
        while i < n:
            if self.BEKLE[0] <= p1[i] <= self.BEKLE[1]:
                bekle.append(Q[i])
                i += 1
                continue
            if p1[i] < self.BEKLE[0]:
                b = Q[i]
                yaz.append({**b, "X": None, "s": self.kalici_carpan(b["x"]) * max(b["c"], K.c_taban)})
                i += 1
                continue
            j = i
            while j < n and p1[j] > self.BEKLE[1]:
                j += 1
            g = P[j - 1, 1:] @ Q[j - 1]["g"] / max(P[j - 1, 1:].sum(), 1e-9)
            for b in Q[i:j]:
                yaz.append({**b, "X": None, "s": self.kalici_carpan(b["x"]) * np.clip(psi(b["x"]) @ g, -2, 2)})
                self.say["ters_yazilan"] += 1
            i = j
        self.kalicilas(Q, p1, K)
        return yaz, bekle

    def kalicilas(self, Q, p1, K):
        """Kapının kalıcılaşması. 'Yön değişmiş' lehine kesintisiz birikimli kanıt en az SABIR devre sürmeli ve bu sürenin ikinci yarısı, yani kapı öğrenildikten SONRA gelen olaylar, kapıyı tek başına desteklemelidir."""
        for b in Q:
            if b["no"] >= self.n - self.HER:                         # her devre bir kez sayılır
                K.kanit.append(float(np.log(np.mean(np.exp(b["L"][1:] - b["L"].max()))) - (b["L"][0] - b["L"].max())))
                if sum(K.kanit) <= 0:
                    K.kanit = []
        if not self.ayar["kalici_kapi"] or len(K.kanit) < self.SABIR or len(self.kk) >= self.KAPI_SINIR or sum(K.kanit[len(K.kanit) // 2:]) <= self.KANIT_ESIK or p1[-1] < .8:
            return
        g = K.pi[1:] @ K.g / K.pi[1:].sum()
        self.kk.append((g, K.b[0].copy(), K.b[1].copy()))
        K.sifirla()
        K.kanit = []
        self.say["kapi_kalici"] += 1
        self.olay.append(["kapi", self.n, 1])

    def tutarlilik(self, Q):
        """TEST012 SECILMIS: devre, kalıcı ağ ve bankadaki DİĞER devrelerce öngörülür."""
        X = np.concatenate([self.satir(self.k, b)[0] for b in Q])
        r = np.concatenate([b["y"] - PAY * (b["m"].reshape(-1, 3) * b["e"] * b["s"].reshape(-1, 3)).sum(1) for b in Q]) - X @ self.k.w
        Si, y = np.linalg.inv(X @ self.k.P @ X.T + GURULTU * np.eye(len(X))), np.concatenate([b["y"] for b in Q])
        al, L = Si @ r, []
        for i in range(len(Q)):
            I = slice(16 * i, 16 * i + 16)
            u = y[I] - np.linalg.solve(Si[I, I], al[I])
            L.append(float(u @ y[I] - .5 * u @ u) / GURULTU)
        return L

    def yaz(self, B):
        """Seçilen yaşantıları kalıcı ağa bir kez işle, geçmişe ekle. Sınama yalnız sonuç anındadır."""
        if not B:
            return 0.
        if self.hazir:
            S, self.k = [(b["X"], b["h"]) for b in B], self.c.kopya()
        else:
            S = []
            for b in B:
                X, h = self.satir(self.k, b)
                self.k.ogren(X, h)
                S.append((X, h))
        x, e, h, X = self.H
        self.H = [np.concatenate([x] + [b["x"] for b in B]), np.concatenate([e] + [b["e"] * b["s"].reshape(-1, 3) for b in B]), np.concatenate([h] + [v[1] for v in S]), np.concatenate([X] + [v[0] for v in S])]
        self.Hno = np.r_[self.Hno, np.repeat([b["no"] for b in B], 16)].astype(np.int64)
        self.say["yazilan"] += len(B)

    def sinirla(self):
        """Saklanan yaşantı sınırlıdır; en eski turlar bırakılır (ağın öğrendiği kalır)."""
        f = len(self.H[2]) - GECMIS
        if f > 0:
            self.H, self.Hno = [self.H[0][3 * f:], self.H[1][f:], self.H[2][f:], self.H[3][f:]], self.Hno[f:]
            if self.deneme:
                self.deneme["X"] = self.deneme["X"][f:]

    # ── yapı ──
    def yapi(self, yaz):
        """B. Uykuda: önceki değişimi, öneriden sonra yaşanan ve ona hiç gösterilmemiş devrelerle sına; daha iyi öngörmediyse eski ağa dön (aradaki öğrenme eski ağa da işlenir, kaybolmaz). Sonra yeni değişim öner."""
        d = self.deneme
        if d:
            a, E = d["a"], []
            self.yaz(yaz)
            for b in yaz:                                            # yedek aynı kayıtları öğrenir, yeniden puanlamaz
                Y, h = self.satir(a, b)
                a.ogren(Y, h)
                E.append(Y)
            d["X"] = np.concatenate([d["X"]] + E)
            self.sinirla()
            if d["t"] < self.EN_AZ:
                return
            if self.ayar["dogrula"] and d["L"] < 0:
                a.hesap += self.k.hesap - d["h0"]
                a.son_kid = self.k.son_kid                           # reddedilen kimlik yeniden kullanılmaz
                self.k, self.H[3] = a, d["X"]
                self.say["geri"] += 1
                self.olay.append(["geri", self.n, d["bag"]])
            else:
                self.olay.append(["kaldi", self.n, d["bag"]])
            self.deneme = None
        else:
            self.yaz(yaz)
            self.sinirla()
        k = self.GRUP if self.ayar["plan_yapi"] is None else self.ayar["plan_yapi"].get(str(self.n), 0)
        if not k or not len(self.H[2]):
            return
        kural = self.ayar["yapi"]
        k = min(k, self.ayar["tavan"])
        a, X, cikar = self.k.kopya(), self.H[3], max(0, len(self.k.kid) + k - self.ayar["tavan"])
        if cikar:
            kid = np.sort(self.r.permutation(a.kid)[:cikar]) if kural == "RASTGELE" else np.sort(a.kid[np.argsort(np.abs(a.w[a.n:]), kind="stable")[:cikar]]) if kural == "KUCUK" else a.ucuz(cikar)
            X = X[:, a.sustur(kid)]
        sa, sX = a, X
        if not self.ayar["tekrar"]:                                  # denetim kolu: geçmişle eğitilmemiş hücreler dışarıda tutulur; yoksa ağın belirsizliği geçmişle tutarsız kalır ve kanıt formülü geçersizleşir
            sa = a.kopya()
            sX = X[:, sa.sustur(sa.kid[sa.kid >= self.ilk_kimlik])]
        tur = self.ayar["tipler"]
        tipler = TIPLER if tur == "HEPSI" else ((4., 4.),) if tur == "ESKI" else tuple(map(tuple, tur))
        C, G, F = secim(sa, [*self.H[:3], sX], k, self.r, "RASTGELE" if kural == "KUCUK" else kural, tipler)
        self.say["deneme"] += 1
        if not len(C):
            self.say["aday_yok"] += 1
            self.olay.append(["aday_yok", self.n, 0])
            return
        # Ön seçim k kadar yer varsaydı. Daha az aday geçerse yalnız gerekli
        # sayıda hücreyi sil, ilk ağın kalan hücrelerini ve geçmişini aynen koru.
        gerekli = max(0, len(self.k.kid) + len(C) - self.ayar["tavan"])
        if gerekli < cikar:
            maliyet = a.hesap
            a, X = self.k.kopya(), self.H[3]
            a.hesap = maliyet
            if gerekli:
                X = X[:, a.sustur(a.ucuz(gerekli))]
        a.dogur(C, G, *((X, F, self.H[2]) if self.ayar["tekrar"] else ()))
        kontrol(len(a.kid) == min(len(self.k.kid) + len(C), self.ayar["tavan"]), "Hücre bütçesi bozuldu")
        self.deneme = {"a": self.k, "X": self.H[3], "L": 0., "t": 0, "bag": len(C), "h0": a.hesap}
        self.k, self.H[3] = a, np.c_[X, F]
        self.say["dogan"] += len(C)
        self.olay.append(["dogdu", self.n, len(C)])

    # ── tam durum ──
    Q_ALAN = ("m", "z", "x", "e", "y", "s", "L", "g", "ph")

    def durum(self):
        """Öğrenmeyi etkileyen her şey. Gizli çevre bilgisi ve ölçü verisi burada yoktur."""
        d = {"k/" + a: v for a, v in self.k.durum().items()}
        d.update({"c/" + a: v for a, v in self.c.durum().items()}, **{"kapi/" + a: v for a, v in self.kapi.durum().items()})
        d.update({"H/" + a: v for a, v in zip("xeh", self.H)}, **{"H/Z": self.H[3][:, :self.k.n], "H/no": self.Hno})      # hücre sütunları x, e ve merkezlerden aynen yeniden kurulur
        for i, (g, mo, iS) in enumerate(self.kk):
            d.update({f"kk/{i}/g": g, f"kk/{i}/mo": mo, f"kk/{i}/iS": iS})
        for a in self.Q_ALAN if self.Q else ():
            d["Q/" + a] = np.stack([b[a] for b in self.Q])
        if self.bekleyen:
            d.update({"bekleyen/" + a: v for a, v in self.bekleyen.items()})
        if self.deneme:
            d.update({"deneme/a/" + a: v for a, v in self.deneme["a"].durum().items()})
        if self.tanik:
            d.update({"tanik/a/" + a: v for a, v in self.tanik["a"].durum().items()})
        d["ust"] = np.frombuffer(json.dumps({"sema": SEMA, "ayar": self.ayar, "n": self.n, "ilk_kimlik": self.ilk_kimlik, "ust": self.ust, "say": self.say, "olay": self.olay, "kk": len(self.kk),
            "rastgele": self.r.bit_generator.state, "Q": [[b["c"], b["yas"], b["no"], b["bag"], b["LL"]] for b in self.Q], "bekleyen": self.bekleyen is not None,
            "deneme": {a: self.deneme[a] for a in ("L", "t", "bag", "h0")} if self.deneme else None, "tanik": {a: self.tanik[a] for a in ("L", "t", "bas", "bag")} if self.tanik else None}, sort_keys=True).encode(), np.uint8).copy()
        return d

    @classmethod
    def durumdan(cls, d):
        """Eksik alan varsayılanla doldurulmaz; uyuşmazlıkta durur."""
        def al(k):
            kontrol(k in d, "Öğrenci durumunda eksik alan " + k)
            return np.array(d[k])
        def alt(on, alanlar):
            return {a: al(on + a) for a in alanlar}
        u = json.loads(al("ust").tobytes())
        kontrol(u["sema"] == SEMA, "Bilinmeyen durum şeması")
        for k in ("ayar", "n", "ilk_kimlik", "ust", "say", "olay", "kk", "rastgele", "Q", "bekleyen", "deneme", "tanik"):
            kontrol(k in u, "Öğrenci durumunda eksik alan ust/" + k)
        a = object.__new__(cls)
        ag = Orgu.ALAN + ("sayac",)
        a.ayar, a.k, a.c = u["ayar"], Orgu.durumdan(alt("k/", ag)), Orgu.durumdan(alt("c/", ag))
        kontrol(set(a.ayar) == set(cls.AYAR), "Ayar alanları farklı")
        a.kapi, a.H = Kapilar.durumdan({k[5:]: v for k, v in d.items() if k.startswith("kapi/")}), [al("H/" + k) for k in ("x", "e", "h", "Z")]
        T, Z = len(a.H[2]), a.H[3]
        kontrol(Z.shape == (T, a.k.n) and a.H[0].shape == (3 * T, 24) and a.H[1].shape == (T, 3) and all(np.isfinite(v).all() for v in a.H), "Geçmiş geçersiz")
        a.Hno = al("H/no")
        kontrol(a.Hno.shape == (T,), "Geçmiş geçersiz")
        a.H[3] = a.sutunlar(a.k, Z)
        kontrol(a.H[0].shape == (3 * T, 24) and a.H[1].shape == (T, 3) and a.H[3].shape == (T, len(a.k.w)), "Geçmiş ile ağ uyuşmuyor")
        a.kk = [tuple(al(f"kk/{i}/{k}") for k in ("g", "mo", "iS")) for i in range(u["kk"])]
        a.r = np.random.default_rng()
        a.r.bit_generator.state = u["rastgele"]
        a.ilk_kimlik = u["ilk_kimlik"]
        a.n, a.ust, a.say, a.olay = u["n"], u["ust"], u["say"], u["olay"]
        q = alt("Q/", cls.Q_ALAN) if u["Q"] else {}
        a.Q = [{**{k: q[k][i] for k in cls.Q_ALAN}, "c": c, "yas": y, "no": n, "bag": g_, "LL": l, "X": None, "h": None} for i, (c, y, n, g_, l) in enumerate(u["Q"])]
        for b in a.Q:                                                # son uykudan beri yaşananların tur satırları aynı işlevle yeniden kurulur
            if b["no"] >= a.n - a.n % cls.HER:
                b["X"], b["h"] = cls.satir(a.c, b)
        a.bekleyen = alt("bekleyen/", ("m", "z", "x", "v0", "F")) if u["bekleyen"] else None
        a.deneme = {"a": Orgu.durumdan(alt("deneme/a/", ag)), "X": None, **u["deneme"]} if u["deneme"] else None
        a.tanik = {"a": Orgu.durumdan(alt("tanik/a/", ag)), **u["tanik"]} if u["tanik"] else None
        if a.deneme:
            a.deneme["X"] = a.sutunlar(a.deneme["a"], Z)
        return a

    def sutunlar(self, a, Z):
        """Ağın hücrelerinin geçmişteki tur satırları."""
        return np.c_[Z, topla3(Orgu.etkinlik(self.H[0], a.C, a.G), self.H[1])] if len(a.kid) else Z.copy()


def t12den(a, H, tohum, **ayar):
    """TEST012 öğrencisinin (o.Ag ve Gecmis) kayıpsız taşınması: aynı w, P, merkez, kimlik ve geçmiş; hücre alanı (4, 4)."""
    b = Orgu(a.n)
    b.w, b.P, b.C, b.kid, b.son_kid, b.hesap, b.G = a.w.copy(), a.P.copy(), a.C.copy(), a.kid.copy(), int(a.son_kid), int(a.hesap), np.full((len(a.C), 2), 4.)
    return Ogrenci(b, [np.concatenate(H.x), np.concatenate(H.e), np.concatenate(H.h), H.satir().copy()], tohum, **ayar)

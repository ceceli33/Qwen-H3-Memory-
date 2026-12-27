"""QHM TEST013. Örgü: donmuş izleri okuyan sabit bağlar ve her biri kendi alıcı alanını taşıyan hücreler. Öğrenme kesin Bayes güncellemesidir.
Bu dosyadaki hiçbir işlev kuralı, doğru eylemi, gürültüyü, değişim anını, evreyi, kökeni, tohumu veya ölçü puanını görmez."""
import numpy as np

PAY, GURULTU, P_Z, P_H = .3, .9, .5, 1.          # karar farkının sonuca payı, sonuç gürültüsü, sabit bağ ve hücre ön belirsizliği (TEST011/012 ile aynı)
GENIS = (4., 4.)                                 # TEST012 hücresinin alanı: olay anahtarının 16 erken ve 8 geç boyutunda keskinlik


def kontrol(k, m):
    if not k:
        raise ValueError(m)


def topla3(F, e):
    """Üç kararın etkinliği, seçilen yönle toplanıp tur satırına iner."""
    return PAY * (e.reshape(-1, 1) * F).reshape(-1, 3, F.shape[1]).sum(1)


class Orgu:
    """v = m + z.w_s + sum_k w_k exp(-a_k (1 - x16.c16) - b_k (1 - x8.c8)). Ortalama w, ortak belirsizlik P."""
    ALAN = ("w", "P", "C", "G", "kid")

    def __init__(self, n=192):
        self.n, self.w, self.P = n, np.zeros(n), np.eye(n) * P_Z
        self.C, self.G, self.kid, self.son_kid, self.hesap = np.zeros((0, 24)), np.zeros((0, 2)), np.zeros(0, np.int64), 0, 0

    @staticmethod
    def etkinlik(x, C, G):
        if np.all(G == 4.):                                          # TEST012 ile aynı işlem sırası
            return np.exp(-4. * (2 - x @ C.T))
        s = np.c_[np.repeat(G[:, :1], 16, 1), np.repeat(G[:, 1:], 8, 1)]
        return np.exp(x @ (C * s).T - G.sum(1))

    def ozellik(self, z, x):
        return z if not len(self.C) else np.concatenate([z, self.etkinlik(x, self.C, self.G)], 1)

    def oku(self, m, z, x):
        if len(x) < 2000:
            return m + self.ozellik(z, x) @ self.w
        v = m + z @ self.w[:self.n]                                  # büyük dış ölçü panelleri: hücre etkinliği tek duyarlıkla
        if len(self.C):
            s = np.c_[np.repeat(self.G[:, :1], 16, 1), np.repeat(self.G[:, 1:], 8, 1)]
            v = v + np.exp(np.maximum(x.astype(np.float32) @ (self.C * s).astype(np.float32).T - self.G.sum(1).astype(np.float32), np.float32(-80))) @ self.w[self.n:].astype(np.float32)
        return v

    def ogren(self, X, h, r=GURULTU):
        """X: tur satırları. h: donmuş payı çıkarılmış sonuç."""
        A = X @ self.P
        S = A @ X.T + r * np.eye(len(h))
        K = np.linalg.solve(S, A).T
        self.w = self.w + K @ (h - X @ self.w)
        self.P = self.P - K @ A
        self.hesap += 2 * X.shape[1] ** 2 * len(h)

    def hafiflet(self, X, h, k):
        """Öğrenilmiş turların kanıt ağırlığını 1'den k*k'ye indir (k: tur başına kök ağırlık). O turlar baştan bu ağırlıkla öğrenilseydi oluşacak ağ, kesin."""
        g = np.sqrt((1 - k * k).clip(0))[:, None]
        i = np.flatnonzero(g[:, 0] > 0)
        Y, A = X[i] * g[i], np.linalg.inv(self.P)
        b = A @ self.w - Y.T @ (h[i] * g[i, 0]) / GURULTU
        A = A - Y.T @ Y / GURULTU
        A = .5 * (A + A.T)
        kontrol(np.linalg.eigvalsh(A)[0] > 0, "Hafifletilen turlar bu ağın yaşantısı değil")
        P = np.linalg.inv(A)
        self.P = .5 * (P + P.T)
        self.w = self.P @ b
        self.hesap += X.shape[1] ** 2 * len(i) + 3 * X.shape[1] ** 3

    def ongoru(self, X, h, r=GURULTU):
        """Sonuçların, görülmeden önceki log olasılığı."""
        S = X @ self.P @ X.T + r * np.eye(len(h))
        d = h - X @ self.w
        self.hesap += X.shape[1] ** 2 * len(h)
        return float(-.5 * (d @ np.linalg.solve(S, d) + np.linalg.slogdet(S)[1]))

    def kopya(self):
        a = object.__new__(Orgu)
        a.__dict__.update({k: v.copy() if isinstance(v, np.ndarray) else v for k, v in self.__dict__.items()})
        return a

    def durum(self):
        return {**{k: getattr(self, k) for k in self.ALAN}, "sayac": np.array([self.n, self.son_kid, self.hesap], np.int64)}

    @classmethod
    def durumdan(cls, d):
        a = object.__new__(cls)
        for k in cls.ALAN:
            kontrol(k in d, "Ağ durumunda eksik alan " + k)
            setattr(a, k, np.array(d[k]))
        a.n, a.son_kid, a.hesap = (int(v) for v in d["sayac"])
        N = a.n + len(a.kid)
        kontrol(a.w.shape == (N,) and a.P.shape == (N, N) and a.C.shape == (len(a.kid), 24) and a.G.shape == (len(a.kid), 2) and len(set(a.kid.tolist())) == len(a.kid), "Ağ durumu tutarsız")
        kontrol(all(np.isfinite(getattr(a, k)).all() for k in ("w", "P", "C", "G")) and (len(a.kid) == 0 or a.kid.max() < a.son_kid), "Ağ durumu geçersiz")
        return a

    # ── yapı ──
    def dogur(self, C, G, X=None, F=None, h=None):
        """Hücre kat. F yoksa ağırlık sıfırdır, hiçbir karar değişmez. F (hücrelerin geçmiş tur satırları) verilirse yalnız yeni blok geçmişten öğrenir; eski kanıt ikinci kez sayılmaz."""
        n, k = len(self.w), len(C)
        kid = np.arange(self.son_kid, self.son_kid + k)
        if F is None:
            P = np.zeros((n + k, n + k))
            P[:n, :n], P[n:, n:] = self.P, np.eye(k) * P_H
            self.w, self.P = np.r_[self.w, np.zeros(k)], P
        elif k:
            XF = X.T @ F / GURULTU
            D = self.P @ XF
            S = np.eye(k) / P_H + F.T @ F / GURULTU - XF.T @ D
            Pk = np.linalg.inv(.5 * (S + S.T))
            v, DP = Pk @ (F.T @ (h - X @ self.w) / GURULTU), D @ Pk
            self.w, self.P = np.r_[self.w - D @ v, v], np.block([[self.P + DP @ D.T, -DP], [-DP.T, Pk]])
            self.hesap += len(h) * n * k + 3 * n * n * k + k ** 3
        self.C, self.G, self.kid, self.son_kid = np.r_[self.C, C], np.r_[self.G, G], np.r_[self.kid, kid].astype(np.int64), self.son_kid + k
        return kid

    def yer(self, kid):
        d = {int(k): i for i, k in enumerate(self.kid)}
        kontrol(all(int(k) in d for k in kid) and len(set(map(int, kid))) == len(kid), "Etkin olmayan veya yinelenen hücre")
        return np.array([self.n + d[int(k)] for k in kid], np.int64)

    def sustur(self, kid):
        """Hücreyi koşullayarak çıkar: o hücre hiç olmasaydı öğrenilecek ağ kalır."""
        S = self.yer(kid)
        R = np.setdiff1d(np.arange(len(self.w)), S)
        A = np.linalg.solve(self.P[np.ix_(S, S)], self.P[np.ix_(S, R)]).T if len(S) else np.zeros((len(R), 0))
        self.w, self.P = self.w[R] - A @ self.w[S], self.P[np.ix_(R, R)] - A @ self.P[np.ix_(S, R)]
        t = R[self.n:] - self.n
        self.C, self.G, self.kid = self.C[t], self.G[t], self.kid[t]
        self.hesap += len(S) * len(R) ** 2 + len(S) ** 3
        return R

    def kanit(self):
        """Hücre varken yokluğuna göre bütün yaşananlar kaç log birim daha olası (Savage-Dickey)."""
        P = self.P.diagonal()[self.n:].clip(1e-12)
        return .5 * self.w[self.n:] ** 2 / P + .5 * np.log(P / P_H)

    def ucuz(self, k, blok=8):
        """Kanıtı en düşük k hücre; her blokta kalanların kanıtı koşullanarak yenilenir."""
        n = self.n
        w, P, yer, sec = self.w[n:].copy(), self.P[n:, n:].copy(), np.arange(len(self.kid)), []
        while len(sec) < min(k, len(self.kid)):
            d = P.diagonal().clip(1e-12)
            b = min(blok, k - len(sec), len(w))
            j = np.sort(np.argsort(.5 * w ** 2 / d + .5 * np.log(d / P_H), kind="stable")[:b])
            sec += yer[j].tolist()
            kal = np.setdiff1d(np.arange(len(w)), j)
            A = np.linalg.solve(P[np.ix_(j, j)], P[np.ix_(j, kal)]).T
            w, P, yer = w[kal] - A @ w[j], P[np.ix_(kal, kal)] - A @ P[np.ix_(j, kal)], yer[kal]
            self.hesap += len(kal) ** 2 * len(j)
        return self.kid[np.sort(np.array(sec, np.int64))]

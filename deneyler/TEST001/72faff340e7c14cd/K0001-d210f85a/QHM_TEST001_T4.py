# -*- coding: utf-8 -*-
"""QHM TEST001 REV2 | Qwen-H3-Memory- | Proje sahibi: Mustafa Akbaş

Yeni örüntü ağı sıfırdan başlar ve yalnız NumPy kullanır. Qwen yalnız yaşanmış
sonuç olayına sekiz sayılık bir iç tepki verir; tepki yalnız hangi anının
pekiştirileceğini etkileyebilir. Qwen ağın gözlemine, kararına ve hedefine bağlanmaz.

Kullanım (Colab dışında):
  python QHM_TEST001_T4.py --kip PROVA_CPU
  python QHM_TEST001_T4.py --kip GERCEK_T4 --drive H --github H
"""
import os
for _d in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_d, "1")
import argparse, base64, datetime, hashlib, itertools, json, platform, re, secrets, shutil
import socket, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
import numpy as np

# ───────────────────────── 1. SABİT DENEY AYARI ─────────────────────────
SURUM = "TEST001-REV2"
SEMA = 1
MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
REVIZYON = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
PINLER = {"transformers": "4.57.6", "tokenizers": "0.22.2",
          "huggingface-hub": "0.36.2", "safetensors": "0.7.0"}
KOLLAR = ("YENI_AG", "Q_TEPKI", "Q_KARISIK", "BASIT_SONUC", "KIMLIK")
KOL_ADI = {"YENI_AG": "YENİ_AĞ", "Q_TEPKI": "Q_TEPKİ", "Q_KARISIK": "Q_KARIŞIK",
           "BASIT_SONUC": "BASİT_SONUÇ", "KIMLIK": "KİMLİK"}
DUNYALAR = ("A", "B")
KILITLI_TOHUMLAR = (431, 719, 1013)
PROVA_TOHUMLARI = (9001, 9002, 9003)      # prova kilitli tohumları açmaz
TASARIM_TOHUMLARI = (11, 23, 37, 53, 71, 83, 97, 103)
AYAR = {
    "gomme": 16, "durum": 48, "blok": 8, "blok_olay": 40,
    "kapasite": 56, "notr_varyant": 2,
    "cevrimici_parti": 8, "cevrimici_hiz": 5e-4, "yardimci_kayip": 0.05,
    "deneme_sayisi": 64, "deneme_olay": 10, "deneme_adim": 10, "deneme_hiz": 5e-3,
    "tepki_boyutu": 8, "kapi_ozellik": 32, "kapi_ridge": 10.0, "kapi_sicaklik": 0.15,
    "pekistirme_adim": 300, "pekistirme_parti": 16, "pekistirme_hiz": 2e-3,
    "gradyan_kirpma": 1.0, "okuma_sicaklik": 0.1, "okuma_agirlik": 2.0,
    "baslangic_kaynak": 5, "donuk_ridge": 1e-2,
}
ESIK = {"persistent_pair": 48, "sifirlama_en_fazla": 0.5, "cevirme_en_az": 0.75, "qwen_fark": 4}
DEPO_AD = "ceceli33/Qwen-H3-Memory-"
DEPO_URL = "https://github.com/ceceli33/Qwen-H3-Memory-"
API = "https://api.github.com/repos/ceceli33/Qwen-H3-Memory-"
DAL = "main"
ANAHTAR_ADI = "QHM_GITHUB_TOKEN"
DRIVE_KOK = "/content/drive/MyDrive/Qwen-H3-Memory-/TEST001"
YEREL_KOK = "/content/Qwen-H3-Memory-/TEST001"
DOSYA_PY, DOSYA_NB = "QHM_TEST001_T4.py", "QHM_TEST001_T4.ipynb"
DOSYA_TEST, DOSYA_REQ = "test_qhm_001.py", "requirements.txt"
DOSYA_OKU, DOSYA_PLAN = "README_TEST001.md", "DENEY_PLANI.md"


class Durdur(RuntimeError):
    """Kullanıcıya açık Türkçe iletiyle duran denetimli hata."""


def sha(b):
    return hashlib.sha256(b).hexdigest()


def kanonik(o):
    return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def guzel(o):
    return (json.dumps(o, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode()


def rng(*anahtar):
    return np.random.default_rng(list(anahtar))


# ───────────────────────── 2. ÇEVRE: İŞARETLİ KORİDOR ─────────────────────────
# Beş hücreli koridor. Her hücrede tek işaret görünür. Sonda iki kapı vardır (0/1).
# Kapıdan geçince kaynak artar, azalır ya da sabit kalır. Kural yalnız burada yaşar.
_KAYNAK = ("su", "tahıl", "odun", "ışık")
_KALIP = (("Depodaki {} miktarı ", ("arttı", "azaldı", "değişmedi")),
          ("Biraz sonra {} seviyesi ", ("yükseldi", "düştü", "aynı kaldı")),
          ("Avlunun köşesinde {} ", ("çoğaldı", "eksildi", "sabit kaldı")),
          ("Rüzgâr esti ve {} stoku ", ("büyüdü", "küçüldü", "olduğu gibi kaldı")))


def olay_sozlugu():
    """48 kısa fiziksel betim. Sıra: 0-15 artış, 16-31 azalış, 32-47 sabit."""
    return [k.format(s) + f[c] + "." for c in range(3) for k, f in _KALIP for s in _KAYNAK]


def panel(tohum):
    """64 ara üçlü ve 256 dizi; 40/8/16 üçlü bölünmesi. Varyant sırası XX, XY, YX, YY."""
    r = rng(1, tohum)
    ucluler = np.array(list(itertools.product(range(4), repeat=3)))[r.permutation(64)]
    s = r.permutation(6)
    X, Y, ara = int(s[0]), int(s[1]), s[2:]
    dizi = np.array([[f, *ara[u], l] for u in ucluler for f, l in ((X, X), (X, Y), (Y, X), (Y, Y))])
    farkli = np.tile([0, 1, 1, 0], 64)
    dilim = {"egitim": slice(0, 160), "gelisim": slice(160, 192), "sinama": slice(192, 256)}
    return {k: dizi[v].astype(np.int64) for k, v in dilim.items()}, \
           {k: farkli[v].astype(np.int64) for k, v in dilim.items()}, (X, Y)


def dogru_kapi(farkli, dunya):
    return farkli if dunya == "A" else 1 - farkli


class Koridor:
    """40 koşut koridor. Önce gözlem, sonra karar, en son sonuç. Sıra bozulursa durur."""

    def __init__(self, diziler, kazanan, notr, metin_rng):
        self._d, self._k, self._n, self._r = diziler, kazanan, notr, metin_rng
        self.t, self.karar_verildi = 0, False

    def gozle(self):
        if self.karar_verildi or self.t >= 5:
            raise Durdur("Koridorda gözlenecek işaret kalmadı.")
        g = self._d[:, self.t].copy()
        self.t += 1
        return g

    def karar(self, eylem):
        if self.t != 5 or self.karar_verildi:
            raise Durdur("Karar yalnız beşinci işaretten sonra ve bir kez verilebilir.")
        self.karar_verildi = True
        getiri = np.where(np.asarray(eylem) == self._k, 1.0, -1.0)
        getiri[self._n] = 0.0
        tur = np.where(getiri > 0, 0, np.where(getiri < 0, 1, 2))
        metin = np.zeros(len(tur), np.int64)
        for c in range(3):
            y = np.where(tur == c)[0]
            metin[y] = c * 16 + np.concatenate([self._r.permutation(16) for _ in range(3)])[:len(y)]
        return getiri, metin


def yasam_plani(tohum):
    """Sekiz blok. 1-4 ilk karşılaşma, 5-8 aynı dizilerin öteki eylemle ikinci karşılaşması.
    Komşu bloklarda ortak ara üçlü yoktur. Her üçlünün bir eşit bir farklı dizisi nötrdür."""
    r = rng(3, tohum)
    notr = np.zeros((40, 4), bool)
    for u in range(40):
        notr[u, r.choice([0, 3])] = True
        notr[u, r.choice([1, 2])] = True
    bloklar = [r.permutation(40) + 40 * b for _ in range(2) for b in range(4)]
    return notr.reshape(-1), bloklar


# ───────────────────────── 3. YENİ ÖRÜNTÜ AĞI ─────────────────────────
AG_ANAHTAR = ("E", "Wz", "Uz", "bz", "Wr", "Ur", "br", "Wh", "Uh", "bh", "Vs", "bs", "Va", "ba")
TEMIZ_ANAHTAR = tuple(k for k in AG_ANAHTAR if k not in ("Vs", "bs"))
BAS_ANAHTAR = ("Va", "ba")


def ag_baslat(tohum):
    """Rastgele başlangıç. Dünya ve kol tohuma karışmaz; hepsi aynı ağırlıkla doğar."""
    E, H, r = AYAR["gomme"], AYAR["durum"], rng(2, tohum)
    p = {"E": r.normal(size=(6, E))}
    for k in "zrh":
        p["W" + k] = r.normal(size=(E, H)) / np.sqrt(E)
        p["U" + k] = np.linalg.qr(r.normal(size=(H, H)))[0]
        p["b" + k] = np.zeros(H)
    p["Vs"], p["bs"] = r.normal(size=(H, 6)) * .1, np.zeros(6)
    p["Va"], p["ba"] = r.normal(size=(H, 2)) * .1, np.zeros(2)
    return p


def kopya(p):
    return {k: v.copy() for k, v in p.items()}


def ag_ozeti(p):
    h = hashlib.sha256()
    for k in sorted(p):
        h.update(k.encode() + str(p[k].shape).encode() + p[k].astype("<f8").tobytes())
    return h.hexdigest()


def _s(x):
    return 1.0 / (1.0 + np.exp(-x))


def ag_adim(p, h, isaret):
    """Tek zaman adımı: yalnız o anki işaret ve ağın kendi durumu."""
    x = p["E"][isaret]
    z = _s(x @ p["Wz"] + h @ p["Uz"] + p["bz"])
    r = _s(x @ p["Wr"] + h @ p["Ur"] + p["br"])
    c = np.tanh(x @ p["Wh"] + (r * h) @ p["Uh"] + p["bh"])
    return (1 - z) * h + z * c, (x, h, z, r, c)


def ag_ileri(p, diziler, sifirla=False):
    h, iz, durumlar = np.zeros((len(diziler), p["bz"].size)), [], []
    for t in range(diziler.shape[1]):
        if sifirla:
            h = np.zeros_like(h)
        h, i = ag_adim(p, h, diziler[:, t])
        iz.append(i)
        durumlar.append(h)
    return h @ p["Va"] + p["ba"], durumlar, iz


def fark(puan):
    return puan[:, 1] - puan[:, 0]


def sonuc_kaybi(puan, eylem, getiri):
    """Yapılan eylemin sonucunu tahmin kaybı. Sonuç vermeyen olay (getiri 0) katkı vermez."""
    m = fark(puan) * np.where(eylem == 1, 1.0, -1.0) * getiri
    return float((np.logaddexp(0, -m) * np.abs(getiri)).mean())


def ag_turev(p, diziler, eylem, getiri, yardimci):
    n, T = diziler.shape
    puan, D, iz = ag_ileri(p, diziler)
    g, i = {k: np.zeros_like(v) for k, v in p.items()}, np.arange(n)
    yon = np.where(eylem == 1, 1.0, -1.0) * getiri
    m = fark(puan) * yon
    d = -_s(-m) * yon / n
    dq = np.stack([-d, d], 1)
    kayip = float((np.logaddexp(0, -m) * np.abs(getiri)).mean())
    g["Va"], g["ba"] = D[-1].T @ dq, dq.sum(0)
    dh = dq @ p["Va"].T
    for t in range(T - 1, -1, -1):
        x, hp, z, r, c = iz[t]
        if t < T - 1 and yardimci > 0:                       # sonraki işareti tahmin
            o = D[t] @ p["Vs"] + p["bs"]
            P = np.exp(o - o.max(1, keepdims=True))
            P /= P.sum(1, keepdims=True)
            hedef = diziler[:, t + 1]
            kayip += yardimci * float(-np.log(P[i, hedef]).mean()) / (T - 1)
            P[i, hedef] -= 1
            P *= yardimci / (n * (T - 1))
            g["Vs"] += D[t].T @ P
            g["bs"] += P.sum(0)
            dh = dh + P @ p["Vs"].T
        dz, dc = dh * (c - hp) * z * (1 - z), dh * z * (1 - c * c)
        dr = (dc @ p["Uh"].T) * hp * r * (1 - r)
        for ad, dd, giren in (("z", dz, hp), ("r", dr, hp), ("h", dc, r * hp)):
            g["W" + ad] += x.T @ dd
            g["U" + ad] += giren.T @ dd
            g["b" + ad] += dd.sum(0)
        np.add.at(g["E"], diziler[:, t], dz @ p["Wz"].T + dr @ p["Wr"].T + dc @ p["Wh"].T)
        dh = dh * (1 - z) + dz @ p["Uz"].T + dr @ p["Ur"].T + (dc @ p["Uh"].T) * r
    return kayip, g


class Adam:
    def __init__(self, p, hiz):
        self.hiz, self.t = hiz, 0
        self.m = {k: np.zeros_like(v) for k, v in p.items()}
        self.v = {k: np.zeros_like(v) for k, v in p.items()}

    def adim(self, p, g, yalniz=None):
        self.t += 1
        n = np.sqrt(sum(float((x * x).sum()) for x in g.values()))
        c = min(1.0, AYAR["gradyan_kirpma"] / (n + 1e-9))
        for k in (yalniz or p):
            q = g[k] * c
            self.m[k] = .9 * self.m[k] + .1 * q
            self.v[k] = .999 * self.v[k] + .001 * q * q
            p[k] -= self.hiz * (self.m[k] / (1 - .9 ** self.t)) / \
                (np.sqrt(self.v[k] / (1 - .999 ** self.t)) + 1e-8)


# ───────────────────────── 4. YAŞAM VE FAYDA ÖLÇÜMÜ ─────────────────────────
def fayda_olc(p, onceki, sonraki, r):
    """Biten bloktaki her olayın, bir SONRAKİ bloktaki tahmin hatasına etkisi.
    Dondurulmuş kopyada küçük olay altkümeleri oynatılır; olayın bulunduğu ve bulunmadığı
    denemelerin sonraki kaybı karşılaştırılır. Özgün ağ ve optimizer değişmez."""
    (d, a, R), (d2, a2, R2) = onceki, sonraki
    n, k, M = len(a), AYAR["deneme_olay"], AYAR["deneme_sayisi"]
    icinde, kayip = np.zeros((M, n), bool), np.zeros(M)
    for i in range(M):
        if i % (n // k) == 0:
            sira = r.permutation(n).reshape(-1, k)
        e = sira[i % (n // k)]
        icinde[i, e] = True
        q = kopya(p)
        opt = Adam(q, AYAR["deneme_hiz"])
        for _ in range(AYAR["deneme_adim"]):
            opt.adim(q, ag_turev(q, d[e], a[e], R[e], 0.0)[1])
        kayip[i] = sonuc_kaybi(ag_ileri(q, d2)[0], a2, R2)
    u = np.array([kayip[~icinde[:, j]].mean() - kayip[icinde[:, j]].mean() for j in range(n)])
    return (u - u.mean()) / (u.std() + 1e-12)


def yasa(tohum, dunya):
    """Çevrimiçi yaşam. Bellek kararı bu evreyi etkilemez; bütün kollar aynı yaşamı paylaşır."""
    dz, fk, _ = panel(tohum)
    egitim, kazanan = dz["egitim"], dogru_kapi(fk["egitim"], dunya)
    notr, bloklar = yasam_plani(tohum)
    p, r, mr = ag_baslat(tohum), rng(4, tohum), rng(5, tohum)
    opt, ilk_eylem, defter, fayda, onceki, sira = Adam(p, AYAR["cevrimici_hiz"]), {}, [], [], None, []
    for b, s in enumerate(bloklar):
        dunya_ = Koridor(egitim[s], kazanan[s], notr[s], mr)
        h, gorulen = np.zeros((len(s), AYAR["durum"])), []
        for _ in range(5):                                   # adım adım gözlem
            g = dunya_.gozle()
            gorulen.append(g)
            h, _iz = ag_adim(p, h, g)
        kendi = np.argmax(h @ p["Va"] + p["ba"], 1)          # ağın kendi kararı
        if b < 4:
            eylem = kendi
            ilk_eylem.update(zip(s.tolist(), eylem.tolist()))
        else:                                                # kontrollü keşif: öteki kapı
            eylem = np.array([1 - ilk_eylem[x] for x in s.tolist()])
        sira.append(("karar", b, sha(eylem.astype("<i8").tobytes())))
        getiri, metin = dunya_.karar(eylem)                  # sonuç ancak şimdi açıklanır
        sira.append(("sonuc", b, sha(metin.astype("<i8").tobytes())))
        g5 = np.stack(gorulen, 1)
        if onceki is not None:                               # geçen bloğun faydası şimdi bilinir
            fayda.append(fayda_olc(onceki[0], onceki[1], (g5, eylem, getiri), r))
        for m in r.permutation(len(s)).reshape(-1, AYAR["cevrimici_parti"]):
            opt.adim(p, ag_turev(p, g5[m], eylem[m], getiri[m], AYAR["yardimci_kayip"])[1])
        defter.append((s, g5, eylem, getiri, metin, kendi))
        onceki = (kopya(p), (g5, eylem, getiri))
    ad = ("sira", "gozlem", "eylem", "getiri", "metin", "kendi")
    y = {a: np.stack([d[i] for d in defter]) for i, a in enumerate(ad)}
    y["fayda"] = np.stack(fayda)
    return p, y, sira


# ───────────────────────── 5. TEPKİ KAPISI VE GEÇİCİ BANKA ─────────────────────────
def olcekle(T):
    """Etiket görmeyen, bütün kodlara aynı uygulanan sabit kural."""
    T = np.asarray(T, float) - np.mean(T, 0)
    s = T.std(0)
    return T / np.where(s > 1e-9, s, 1.0)


def tepki_tablosu(kol, qwen8):
    """Tablonun tek anahtarı sonuç olayıdır (0-47)."""
    k = AYAR["tepki_boyutu"]
    if kol in ("Q_TEPKI", "Q_KARISIK"):
        if qwen8 is None or np.shape(qwen8) != (48, k) or not np.isfinite(qwen8).all():
            raise Durdur("Tepki tablosu eksik veya geçersiz.")
        return olcekle(qwen8)
    if kol == "BASIT_SONUC":
        T = np.zeros((48, k))
        T[:, 0] = np.repeat([1.0, -1.0, 0.0], 16)
        return olcekle(T)
    if kol == "KIMLIK":
        return olcekle(rng(6).normal(size=(48, k)))
    return np.zeros((48, k))


def yanlis_esleme(tohum, blok, n):
    r = rng(8, tohum, blok)
    while True:
        s = r.permutation(n)
        if not (s == np.arange(n)).any():
            return s


class YazmaKapisi:
    """v(x) = tanh(xW+b)·w. W ve b sabit rastgele, w yaşamdan öğrenilir.
    w, tepki ile ölçülmüş fayda arasındaki ridge çözümüdür: w = (λI+ΣΦᵀΦ)⁻¹ΣΦᵀu."""

    def __init__(self):
        k, n, r = AYAR["tepki_boyutu"], AYAR["kapi_ozellik"], rng(9)
        self.W, self.b = r.normal(size=(k, n)) * 1.5 / np.sqrt(k), r.uniform(-1.5, 1.5, n)
        self.A, self.c = np.eye(n) * AYAR["kapi_ridge"], np.zeros(n)

    def _f(self, x):
        return np.tanh(x @ self.W + self.b)

    def ogren(self, x, fayda):
        F = self._f(x)
        self.A += F.T @ F
        self.c += F.T @ fayda

    def oncelik(self, x):
        return self._f(x) @ np.linalg.solve(self.A, self.c)


def banka_sec(yasam, kol, tohum, qwen8):
    """Blok bittikten sonra seçim. Blok b için yalnız b-1 ve öncesinin faydası kullanılır.
    Seçim gürültüsü bütün kollarda aynıdır; YENI_AG girdisi sıfır olduğundan rastgele seçer."""
    T, kapi, adet = tepki_tablosu(kol, qwen8), YazmaKapisi(), AYAR["kapasite"] // AYAR["blok"]
    gurultu, secim, onceki = rng(7, tohum).gumbel(size=yasam["metin"].shape), [], None
    for b in range(AYAR["blok"]):
        x = T[yasam["metin"][b]]
        if kol == "Q_KARISIK":
            x = x[yanlis_esleme(tohum, b, len(x))]
        if onceki is not None:
            kapi.ogren(onceki, yasam["fayda"][b - 1])
        v = kapi.oncelik(x)
        puan = (v - v.mean()) / AYAR["kapi_sicaklik"] + gurultu[b]
        secim += [(b, int(j)) for j in np.argsort(-puan, kind="stable")[:adet]]
        onceki = x
    b, j = np.array(secim).T
    return {"blok": b, "yer": j, "gozlem": yasam["gozlem"][b, j], "eylem": yasam["eylem"][b, j],
            "getiri": yasam["getiri"][b, j], "metin": yasam["metin"][b, j]}


def pekistir(p, banka, tohum, yalniz=None):
    """Geçici anıları ağın kendi duyusal, zamansal ve eylem bağlantılarına işler."""
    q, r = kopya(p), rng(10, tohum)
    opt, n = Adam(q, AYAR["pekistirme_hiz"]), len(banka["eylem"])
    for _ in range(AYAR["pekistirme_adim"]):
        m = r.integers(0, n, AYAR["pekistirme_parti"])
        opt.adim(q, ag_turev(q, banka["gozlem"][m], banka["eylem"][m], banka["getiri"][m],
                             AYAR["yardimci_kayip"])[1], yalniz)
    return q


def donuk_govde(tohum, yasam, banka):
    """Karşı açıklama: gövde rastgele kalır, aynı akış ve bütçeyle yalnız çıkış eğitilir."""
    p, r = ag_baslat(tohum), rng(11, tohum)
    opt = Adam(p, AYAR["cevrimici_hiz"])
    for b in range(AYAR["blok"]):
        for m in r.permutation(AYAR["blok_olay"]).reshape(-1, AYAR["cevrimici_parti"]):
            opt.adim(p, ag_turev(p, yasam["gozlem"][b][m], yasam["eylem"][b][m],
                                 yasam["getiri"][b][m], 0.0)[1], BAS_ANAHTAR)
    return pekistir(p, banka, tohum, BAS_ANAHTAR)


def donuk_guclu(tohum, banka, diziler):
    """Güçlü karşı açıklama: hiç eğitilmemiş gövde, aynı anılar, çıkış için kapalı biçimli en iyi doğrusal çözüm.
    Adım sayısıyla sınırlı değildir; rastgele gövdenin zaten taşıdığı bilgiyi ölçer."""
    p, m = ag_baslat(tohum), banka["getiri"] != 0
    y = (np.where(banka["eylem"] == 1, 1.0, -1.0) * banka["getiri"])[m]
    A, B = ag_ileri(p, banka["gozlem"][m])[1][-1], ag_ileri(p, diziler)[1][-1]
    A, B = np.c_[A, np.ones(len(A))], np.c_[B, np.ones(len(B))]
    return B @ np.linalg.solve(A.T @ A + AYAR["donuk_ridge"] * np.eye(A.shape[1]), A.T @ y)


def bankali_fark(p, diziler, banka):
    """Geçici bellek açıkken karar: ağın kendi durum benzerliğiyle anı sonuçlarını okur."""
    puan, D, _ = ag_ileri(p, diziler)
    f = fark(puan)
    if len(banka["eylem"]) == 0:
        return f
    B = ag_ileri(p, banka["gozlem"])[1][-1]
    orta = B.mean(0)
    a, b = D[-1] - orta, B - orta
    a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-12
    b /= np.linalg.norm(b, axis=1, keepdims=True) + 1e-12
    w = np.exp((a @ b.T) / AYAR["okuma_sicaklik"])
    w /= w.sum(1, keepdims=True)
    return f + AYAR["okuma_agirlik"] * (w @ (banka["getiri"] * np.where(banka["eylem"] == 1, 1., -1.)))


PLAN_METNI = r"""# QHM TEST001 deney planı

Bu belge kilitli tohumlar (431, 719, 1013) açılmadan önce sabitlendi. Metni kodun içindedir ve deney kimliğine girer.

## Soru

1. Sıfırdan başlayan küçük bir ağ, zaman içindeki iki olay arasındaki bağı kendi ağırlıklarında öğrenip yeni dizilerde kullanabiliyor mu? Geçici anılar ve Qwen kaldırılınca davranış kalıyor mu?
2. Qwen'in yalnız yaşanmış sonuç olayına verdiği sekiz sayılık tepki, aynı bütçede hangi anıların pekiştirileceğini daha iyi öğrenmeye yardım ediyor mu?

## Çevre: işaretli koridor

Dibekgoz bir oyunda yaşayarak öğreniyor. Burada da ağ bir oyunda yaşar: beş hücreli koridor, her hücrede altı nötr işaretten biri, sonda iki kapı. Kapıdan sonra kaynak artar, azalır ya da sabit kalır. A dünyasında ilk ve son işaret aynıysa kapı 0, farklıysa kapı 1 kazandırır. B dünyasında tersidir. Kural yalnız çevrededir.

Craftax seçilmedi. Orada başarı görme, hareket, refleks ve belleğin karışımıdır; ilk mekanizma testinde hangisinin işe yaradığı ayrılamaz. Koridor aynı kapalı döngüyü tek nedene indirir.

Panel: 64 ara üçlü, 256 dizi. Her tohumda 40 eğitim, 8 gelişim, 16 kilitli sınama üçlüsü. Bir üçlünün dört varyantı hep aynı kümededir. Yalnız son işarete bakmak tam olarak %50 verir.

Yaşam: 160 eğitim dizisi iki kez yaşanır, toplam 320 deneyim. İlk karşılaşmada ağ kendi kararını verir, ikincide öteki kapı denenir. Yaşam 40 olaylık 8 bloktur. Komşu bloklarda ortak ara üçlü yoktur.

## Yeni ağ

16 boyutlu kendi gömmesi, 48 birimli GRU, sonraki işaret tahmini ve iki eylem puanı. Yalnız NumPy, float64, elle yazılmış ve sayısal türevle denetlenmiş geri yayılım. A ve B aynı ilk ağırlıklarla başlar. Durum her dizide sıfırlanır.

Kayıp, yapılan eylemin sonucunu tahmin hatasıdır: L = |r| · log(1 + exp(−r · y · (s1 − s0))), eylem 1 için y = +1, eylem 0 için y = −1. Sonuç vermeyen olayda r = 0 olduğundan kayıp ve öğrenme de sıfırdır. Sonraki işaret kaybı 0,05 ağırlıkla eklenir.

Çevrimiçi yaşam: Adam, hız 0,0005, parti 8, olay başına bir geçiş. Pekiştirme: yeni Adam, hız 0,002, parti 16, 300 güncelleme. Gradyan normu 1 ile kırpılır.

## Geçici banka ve yazma kapısı

Kapasite 320 deneyimden 56, blok başına 7. Blok bitmeden seçim yapılmaz. Eski blokların seçimi değişmez.

Fayda: b bloğu bitince ağ kopyalanır. 64 denemede 10'ar olay, kopyada 10 küçük adım (Adam, hız 0,005) oynatılır ve b+1 bloğundaki tahmin kaybı ölçülür. Olayın faydası, bulunmadığı ve bulunduğu denemelerin ortalama kayıp farkıdır; blok içinde standartlaştırılır. Özgün ağ ve optimizer değişmez.

Gecikme: b bloğunun faydası ancak b+1 yaşandıktan sonra bilinir ve yalnız b+1 ile sonrasının seçimini etkiler. İlk blok bütün kollarda rastgeledir.

Kapı: v(x) = tanh(xW + b) · w. W ve b sabit rastgele (32 birim), w öğrenilir: w = (10·I + ΣΦᵀΦ)⁻¹ ΣΦᵀu. Seçim puanı (v − ort v) / 0,15 + Gumbel gürültüsü; en yüksek 7 olay yazılır. Gürültü bütün kollarda aynıdır.

Kapıya giren kodların hepsine aynı etiketsiz kural uygulanır: 48 olay üzerinden boyut başına ortalama çıkar, standart sapmaya böl.

Anı okuma yolu: pekiştirme öncesi ölçümde ağ, kendi son durumunun benzerliğiyle (kosinüs, sıcaklık 0,1, ağırlık 2) bankadaki sonuçları okuyabilir. Bu okuma eğitime ve kalıcı ölçüme girmez.

## Qwen

Qwen/Qwen2.5-1.5B-Instruct, sabit revizyon, FP16, T4, dondurulmuş. Yalnız 48 kısa olay metnini, her birini tek başına ve boş cache ile işler. Son token konumunda blok 3 çıkışı (1.536) ve blok 0-3 anahtar-değerleri (2.048) alınır; ayrı ayrı ve birlikte L2 normalize edilir; tohumu sabit ortonormal izdüşümle 8 sayıya iner. Bu sekiz sayı yalnız yazma kapısına gider.

Tablo bir kez başta kodlanır, anahtarı yalnız olay metnidir. Banka seçimi, olay yaşandıktan ve blok bittikten sonra tabloya bakar. Yaşam ve karar işlevleri tabloyu parametre olarak bile almaz.

## Kollar

YENİ_AĞ rastgele kayıt (kapı girdisi sıfır). Q_TEPKİ gerçek tepki. Q_KARIŞIK aynı tepkiler, blok içinde önceden sabit ve hiçbir olayı kendine eşlemeyen permütasyonla. BASİT_SONUÇ yalnız getiri ve sıfır dolgu. KİMLİK etiketsiz sabit rastgele kod.

TAM KAYIT ek bir referanstır: 320 deneyimin hepsi, aynı 300 güncelleme. Kapasitesi eşit olmadığı için Qwen karşılaştırmasına girmez. Birinci soruyu anı kıtlığından ayırır.

## Ölçümler ve hükümler

persistent_pair: A ve B ağlarının ikisinin de doğru bildiği aynı sınama dizisi sayısı (64 üzerinden). Kalıcı ağırlıklar yalıtılmış yeni Python sürecinde, yalnız ağ dosyası ve ham işaretlerle açılır; puanlama dışarıdadır.

Hüküm 1, kol başına: her tohumda persistent_pair en az 48, iki dünyada da durum sıfırlanınca doğruluk en fazla %50, ilk işaret çevrildiğinde iki kararı da doğru çiftler en az %75, temiz açılış birebir.

Hüküm 2: üç tohumun her birinde Q_TEPKİ her kontrolden en az 4 fazla. Birincil fark Q_TEPKİ eksi Q_KARIŞIK.

Karşı açıklamalar: durum sıfırlama, gövdeyi başa döndürüp çıkışı koruma, aynı bütçeyle yalnız çıkışı eğitme, aynı anılarla hiç eğitilmemiş gövdeye en iyi doğrusal çıkışı çözme (ridge 0,01), ağırlıkları başa alıp geri takma, ilk işaret ve ilk-son ilişkisi için doğrusal okuyucu.

## Görevdeki örnek değerlerden ayrılan yerler ve nedeni

Ayarlar kilitli tohumlar açılmadan, ayrı tasarım tohumlarında (11, 23, 37, 53, 71, 83, 97, 103, 107, 109, 113, 127) seçildi. Tepki yerine uydurma sekiz sayı kullanıldı. Bu sayılar TEST001 sonucu değildir.

- 80 kayıt ve dörtte bir sonuçsuz olay: rastgele kayıt da altı tohumun altısında 64/64 yaptı. Hiçbir kol 4 fark atamazdı. 56 kayıt ve yarı yarıya sonuçsuz olayda rastgele kayıt ortalama 53, uydurma ama bilgi taşıyan tepki 63 verdi.
- Tek olay, tek adım fayda ölçümü: sonuçsuz olayları en faydalı gösterdi, çünkü tek örneğe atılan adım öteki örnekleri bozar. Altküme denemesinde sonuçsuz olayların ortalama faydası her blokta en düşük çıktı (dört yaşam ortalaması).
- TAM KAYIT on iki tasarım tohumunun hepsinde 64/64 yaptı.
- Eşit bütçeyle yalnız çıkışı eğitmek %52 verdi, ama bu zayıf bir kontroldür. Rastgele gövde ilk-son ilişkisini zaten kısmen taşır: en iyi doğrusal çıkışla TAM KAYIT'ta %84 (ortalama 54/64), YENİ_AĞ kaydıyla %65 verdi. Öğrenen gövde aynı kayıtlarla %100 ve %86 verdi. Bu yüzden güçlü kontrol eklendi ve "yeni iç temsil" ifadesi, öğrenen gövdenin her tohumda iki donuk kontrolü de geçmesine bağlandı.

## Önceden bilinen sınır

Olay metni getirinin yönünden başka işe yarar bilgi taşımaz. BASİT_SONUÇ bu bilgiyi doğrudan alır. Tasarım tohumlarında bilgi taşıyan uydurma tepki, on iki tohumun yalnız ikisinde BASİT_SONUÇ'u 4 geçti; YENİ_AĞ ve Q_KARIŞIK'ı birlikte sekizinde geçti. Bu yüzden Hüküm 2'nin tam olarak geçmesi beklenmez. Asıl bilgi Q_TEPKİ ile Q_KARIŞIK farkındadır: gerçek Qwen tepkisi olayın türünü kapıya taşıyabiliyor mu?

YENİ_AĞ on iki tasarım tohumunun altısında bütün ölçütleri geçti (uydurma tepkiyle Q_TEPKİ on ikisinde). Üç kilitli tohumda birden geçmemesi şaşırtıcı olmaz; bu durumda TAM KAYIT satırına bakılır ve iki sonuç ayrı yazılır.

Ölçüme göre tohum, öğrenme hızı veya eşik değiştirilmez.
"""


# ───────────────────────── 6. TEMİZ DEĞERLENDİRİCİ (ayrı süreç) ─────────────────────────
# Bu metin tek başına çalışır. Yalnız iki dosya görür: ağın temiz ağırlıkları ve ham işaretler.
TEMIZ_KOD = r"""import sys, json, zipfile
import numpy as np
acilan = []
def _k(olay, a):
    if olay == "open" and isinstance(a[0], (str, bytes)):
        y = a[0] if isinstance(a[0], str) else a[0].decode("utf-8", "replace")
        if not y.endswith((".py", ".pyc", ".so")):
            acilan.append(y)
sys.addaudithook(_k)
ag_yolu, girdi_yolu, cikti_yolu = sys.argv[1:4]
with np.load(ag_yolu, allow_pickle=False) as z:
    p = {k: z[k] for k in z.files}
with open(girdi_yolu, encoding="utf-8") as f:
    girdi = json.load(f)
S = np.array(girdi["isaretler"], dtype=np.int64)
s = lambda x: 1.0 / (1.0 + np.exp(-x))
def kos(sifirla):
    h = np.zeros((len(S), p["bz"].size))
    for t in range(S.shape[1]):
        if sifirla:
            h = np.zeros_like(h)
        x = p["E"][S[:, t]]
        z = s(x @ p["Wz"] + h @ p["Uz"] + p["bz"])
        r = s(x @ p["Wr"] + h @ p["Ur"] + p["br"])
        c = np.tanh(x @ p["Wh"] + (r * h) @ p["Uh"] + p["bh"])
        h = (1 - z) * h + z * c
    q = h @ p["Va"] + p["ba"]
    return (q[:, 1] - q[:, 0]).tolist()
sonuc = {"fark": kos(False), "fark_sifir": kos(True), "anahtarlar": sorted(p),
         "yasak_modul": sorted(m for m in ("torch", "transformers", "tokenizers", "safetensors", "huggingface_hub") if m in sys.modules)}
sonuc["acilan"] = sorted(set(acilan))
with open(cikti_yolu, "w", encoding="utf-8") as f:
    json.dump(sonuc, f)
"""


def npz_bayt(d):
    import io
    b = io.BytesIO()
    np.savez(b, **{k: d[k] for k in sorted(d)})
    return b.getvalue()


def npz_oku(b):
    import io
    with np.load(io.BytesIO(b), allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def temiz_paket_denetle(ag_bayt, girdi_bayt=None):
    """Temiz pakette yalnız duyusal, tekrarlayan ve eylem ağırlıkları bulunabilir."""
    E, H = AYAR["gomme"], AYAR["durum"]
    bicim = {"E": (6, E), "Va": (H, 2), "ba": (2,)}
    for k in "zrh":
        bicim.update({"W" + k: (E, H), "U" + k: (H, H), "b" + k: (H,)})
    p = npz_oku(ag_bayt)
    if set(p) != set(bicim):
        raise Durdur("Temiz ağ paketinde izinsiz veya eksik alan: %s" % sorted(set(p) ^ set(bicim)))
    for k, v in p.items():
        if v.shape != bicim[k] or v.dtype != np.float64 or not np.isfinite(v).all():
            raise Durdur("Temiz ağ alanı geçersiz: " + k)
    if girdi_bayt is not None:
        g = json.loads(girdi_bayt)
        if set(g) != {"isaretler"}:
            raise Durdur("Temiz girdide yalnız ham işaretler bulunabilir.")
        a = np.array(g["isaretler"])
        if a.ndim != 2 or a.shape[1] != 5 or a.min() < 0 or a.max() > 5:
            raise Durdur("Temiz girdideki işaret biçimi geçersiz.")
    return p


def temiz_kos(ag_bayt, diziler, karistir):
    """Ağı boş bir klasörde, yalıtılmış yeni Python sürecinde açar. Puanlamayı çağıran yapar."""
    girdi = json.dumps({"isaretler": diziler[karistir].tolist()}).encode()
    temiz_paket_denetle(ag_bayt, girdi)
    with tempfile.TemporaryDirectory(prefix="qhm_temiz_") as d:
        y = [os.path.join(d, a) for a in ("degerlendir.py", "ag.npz", "girdi.json", "cikti.json")]
        for yol, icerik in zip(y, (TEMIZ_KOD.encode(), ag_bayt, girdi)):
            Path(yol).write_bytes(icerik)
        ortam = {k: v for k, v in os.environ.items() if k in ("PATH", "SYSTEMROOT", "LD_LIBRARY_PATH")}
        ortam.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
        s = subprocess.run([sys.executable, "-I", y[0], *y[1:]], cwd=d, env=ortam, capture_output=True, text=True)
        if s.returncode:
            raise Durdur("Temiz değerlendirici açılamadı: " + s.stderr[-400:])
        c = json.loads(Path(y[3]).read_text("utf-8"))
        if set(c["acilan"]) - set(y[1:]) or c["yasak_modul"]:
            raise Durdur("Temiz değerlendirici izinsiz kaynağa dokundu.")
    ters = np.argsort(karistir)
    return np.array(c["fark"])[ters], np.array(c["fark_sifir"])[ters]


# ───────────────────────── 7. KOL ÖLÇÜMÜ ─────────────────────────
def _oran(x):
    return round(float(np.mean(x)), 6)


def cevirme_orani(dogru):
    """İlk işaret ters, diğer dört işaret aynı: XX-YX ve XY-YY çiftlerinde iki karar da doğru mu?"""
    d = np.asarray(dogru).reshape(-1, 4)
    return _oran(np.concatenate([d[:, 0] & d[:, 2], d[:, 1] & d[:, 3]]))


def ilk_isaret_sondasi(p, egitim, sinama, X):
    """Doğrusal okuyucu ilk işareti durumdan okur. Yalnız eğitim dizilerinde öğrenir, karar vermez."""
    y, ys, cikti = np.where(egitim[:, 0] == X, 1.0, -1.0), sinama[:, 0] == X, []
    for A, B in zip(ag_ileri(p, egitim)[1], ag_ileri(p, sinama)[1]):
        A, B = np.c_[A, np.ones(len(A))], np.c_[B, np.ones(len(B))]
        w = np.linalg.solve(A.T @ A + 1e-2 * np.eye(A.shape[1]), A.T @ y)
        cikti.append(_oran((B @ w > 0) == ys))
    return cikti


def iliski_sondasi(p, egitim, f_egitim, sinama, f_sinama):
    """Son durumda ilk-son ilişkisi doğrusal okunabiliyor mu? İlk işareti taşımak yetmez; bağ burada görünür."""
    A, B = ag_ileri(p, egitim)[1][-1], ag_ileri(p, sinama)[1][-1]
    A, B = np.c_[A, np.ones(len(A))], np.c_[B, np.ones(len(B))]
    w = np.linalg.solve(A.T @ A + 1e-2 * np.eye(A.shape[1]), A.T @ np.where(f_egitim == 1, 1.0, -1.0))
    return _oran((B @ w > 0) == (f_sinama == 1))


def koridor_yasami(dogru, tohum):
    """Kapalı kaynak döngüsü (yalnız betimsel): her kapı kaynağı ±1 değiştirir, sıfırda yaşam biter."""
    k, gecilen = AYAR["baslangic_kaynak"], 0
    for i in rng(13, tohum).permutation(len(dogru)):
        k += 1 if dogru[i] else -1
        gecilen += 1
        if k == 0:
            break
    return {"gecilen": gecilen, "son_kaynak": int(k)}


def tam_banka(y):
    return {a: y[a].reshape(-1, *y[a].shape[2:]) for a in ("gozlem", "eylem", "getiri", "metin")}


def kol_olc(tohum, dunya, kol, p_yasam, yasam, qwen8):
    """Seç, pekiştir, temiz süreçte aç, puanla ve karşı açıklamaları ölç."""
    t0 = time.time()
    dz, fk, (X, _Y) = panel(tohum)
    sin, k = dz["sinama"], dogru_kapi(fk["sinama"], dunya)
    p0 = ag_baslat(tohum)
    banka = tam_banka(yasam) if kol == "TAM_KAYIT" else banka_sec(yasam, kol, tohum, qwen8)
    once = ag_ozeti(p_yasam)
    q = pekistir(p_yasam, banka, tohum)
    if ag_ozeti(p_yasam) != once:
        raise Durdur("Pekiştirme özgün ağı değiştirdi.")
    temiz = npz_bayt({a: q[a] for a in TEMIZ_ANAHTAR})
    ilk = npz_bayt({a: p0[a] for a in TEMIZ_ANAHTAR})
    kr = rng(12, tohum).permutation(len(sin))
    f_ic = fark(ag_ileri(q, sin)[0])
    f, f_sifir = temiz_kos(temiz, sin, kr)
    f_ilk, _ = temiz_kos(ilk, sin, kr)
    f_geri, _ = temiz_kos(temiz, sin, kr)
    dogru, d_once = (f > 0) == k, (fark(ag_ileri(p_yasam, sin)[0]) > 0) == k
    govde = {**p0, "Va": q["Va"], "ba": q["ba"]}
    donuk = donuk_govde(tohum, yasam, banka)
    d_donuk = (fark(ag_ileri(donuk, sin)[0]) > 0) == k
    d_guclu = (donuk_guclu(tohum, banka, sin) > 0) == k
    yon = np.where(banka["eylem"] == 1, 1.0, -1.0) * banka["getiri"]
    gel = (fark(ag_ileri(q, dz["gelisim"])[0]) > 0) == dogru_kapi(fk["gelisim"], dunya)
    o = {
        "dogruluk": _oran(dogru), "once_dogruluk": _oran(d_once),
        "once_banka_acik": _oran((bankali_fark(p_yasam, sin, banka) > 0) == k),
        "gelisim_dogruluk": _oran(gel), "sinama_kaybi": round(float(np.logaddexp(0, -f * np.where(k == 1, 1, -1)).mean()), 6),
        "sifirlama": _oran((f_sifir > 0) == k), "cevirme": cevirme_orani(dogru),
        "temiz_eslesme": bool(((f > 0) == (f_ic > 0)).all() and np.allclose(f, f_ic, atol=1e-8)),
        "baslangica_donus": _oran((f_ilk > 0) == k), "geri_takma": bool((f_geri == f).all()),
        "govde_geri": _oran((fark(ag_ileri(govde, sin)[0]) > 0) == k), "donuk_govde": _oran(d_donuk), "donuk_guclu": _oran(d_guclu),
        "sonda_ogrenilmis": ilk_isaret_sondasi(q, dz["egitim"], sin, X),
        "sonda_baslangic": ilk_isaret_sondasi(p0, dz["egitim"], sin, X),
        "iliski_ogrenilmis": iliski_sondasi(q, dz["egitim"], fk["egitim"], sin, fk["sinama"]),
        "iliski_baslangic": iliski_sondasi(p0, dz["egitim"], fk["egitim"], sin, fk["sinama"]),
        "kayit_arti": int((banka["getiri"] > 0).sum()), "kayit_eksi": int((banka["getiri"] < 0).sum()),
        "kayit_notr": int((banka["getiri"] == 0).sum()),
        "yanlis_pekistirme": int(((fark(ag_ileri(q, banka["gozlem"])[0]) * yon) < 0).sum()),
        "koridor": koridor_yasami(dogru, tohum), "koridor_once": koridor_yasami(d_once, tohum),
        "baslangic_ozeti": ag_ozeti(p0), "yasam_ozeti": once, "ag_ozeti": sha(temiz),
        "kapasite": int(len(banka["eylem"])), "guncelleme": AYAR["pekistirme_adim"],
        "sure_s": round(time.time() - t0, 2),
    }
    return o, {"dogru": dogru, "once": d_once, "donuk": d_donuk, "guclu": d_guclu}, temiz, banka


def ortak_sayi(a, b):
    """persistent_pair: iki dünyada da doğru cevaplanan aynı sınama dizisi sayısı."""
    return int((np.asarray(a) & np.asarray(b)).sum())


# ───────────────────────── 8. HÜKÜM ─────────────────────────
def hukum1(kol_verisi, tohumlar):
    """kol_verisi[tohum] = {"persistent_pair", "pp_donuk", "pp_guclu", "A": {...}, "B": {...}}"""
    satir, gecti = {}, True
    for t in tohumlar:
        v = kol_verisi[str(t)]
        ok = {
            "ortak": v["persistent_pair"] >= ESIK["persistent_pair"],
            "sifirlama": max(v[d]["sifirlama"] for d in DUNYALAR) <= ESIK["sifirlama_en_fazla"],
            "cevirme": min(v[d]["cevirme"] for d in DUNYALAR) >= ESIK["cevirme_en_az"],
            "temiz": all(v[d]["temiz_eslesme"] and v[d]["geri_takma"] for d in DUNYALAR)}
        satir[str(t)] = ok
        gecti &= all(ok.values())
    # Yeni iç temsil ancak öğrenen gövde, her tohumda iki donuk gövde kontrolünü de geçerse gösterilmiş sayılır.
    ic = all(kol_verisi[str(t)]["persistent_pair"] > max(kol_verisi[str(t)]["pp_donuk"], kol_verisi[str(t)]["pp_guclu"]) for t in tohumlar)
    return {"hukum": "OLUMLU" if gecti else "ESIK_ALTI", "olcutler": satir, "ic_temsil_gerekli": bool(ic)}


def hukum2(kollar, tohumlar):
    farklar, gecti, tavan = {}, True, []
    for c in KOLLAR:
        if c == "Q_TEPKI":
            continue
        farklar[c] = {}
        for t in tohumlar:
            q, k = kollar["Q_TEPKI"][str(t)]["persistent_pair"], kollar[c][str(t)]["persistent_pair"]
            farklar[c][str(t)] = q - k
            gecti &= q - k >= ESIK["qwen_fark"]
            if k > 64 - ESIK["qwen_fark"]:
                tavan.append("%s/%s" % (c, t))
    basit = all(farklar["BASIT_SONUC"][str(t)] <= 0 for t in tohumlar)
    return {"hukum": "PILOT_OLCUTU_GECTI" if gecti else "EK_YARAR_GOSTERILMEDI", "farklar": farklar,
            "tavan": tavan, "basit_sonuc_en_az_esit": basit}


def butunluk(sonuc, tohumlar):
    """Geçersizlik nedenlerini toplar. Boş liste: karşılaştırma teknik olarak geçerli."""
    n = []
    for t in tohumlar:
        dz = panel(t)[0]
        kume = {k: {tuple(x[1:4]) for x in v.tolist()} for k, v in dz.items()}
        if kume["egitim"] & kume["sinama"] or kume["egitim"] & kume["gelisim"] or kume["gelisim"] & kume["sinama"]:
            n.append("Tohum %s: eğitim ve sınama kesişiyor" % t)
        for d in DUNYALAR:
            v = [sonuc[k][str(t)][d] for k in KOLLAR]
            if len({(x["baslangic_ozeti"], x["yasam_ozeti"], x["kapasite"], x["guncelleme"]) for x in v}) != 1:
                n.append("Tohum %s dünya %s: kollar eşit başlangıç veya bütçe almadı" % (t, d))
            if not all(x["temiz_eslesme"] and x["geri_takma"] for x in v):
                n.append("Tohum %s dünya %s: temiz yeniden açma eşleşmedi" % (t, d))
    return n


# ───────────────────────── 9. QWEN: YALNIZ SONUÇ OLAYINA TEPKİ ─────────────────────────
def izdusum():
    """Sonuç etiketi görmeden önceden sabitlenmiş 3584→8 ortonormal izdüşüm."""
    Q, R = np.linalg.qr(rng(14).normal(size=(3584, AYAR["tepki_boyutu"])))
    return Q * np.sign(np.diag(R))


def sekiz_deger(h3, kv):
    h3, kv = np.asarray(h3, np.float64), np.asarray(kv, np.float64)
    if h3.shape != (48, 1536) or kv.shape != (48, 2048):
        raise Durdur("H3/KV boyutu beklenenden farklı: %s %s" % (h3.shape, kv.shape))
    if not (np.isfinite(h3).all() and np.isfinite(kv).all()):
        raise Durdur("H3/KV içinde NaN veya sonsuz değer var.")
    nh, nk = np.linalg.norm(h3, axis=1, keepdims=True), np.linalg.norm(kv, axis=1, keepdims=True)
    if nh.min() <= 0 or nk.min() <= 0:
        raise Durdur("H3/KV normu sıfır.")
    x = np.concatenate([h3 / nh, kv / nk], 1)
    return (x / np.linalg.norm(x, axis=1, keepdims=True)) @ izdusum()


def sahte_sekiz_deger():
    """YALNIZ PROVA. Gerçek Qwen değildir; yazılım yolunu sınamak için uydurulmuş kod."""
    tur = rng(77).normal(size=(3, 8))[np.repeat([0, 1, 2], 16)]
    return .7 * tur + rng(78).normal(size=(48, 8))


def qwen_alt_surec(istek_yolu, cikti_dizini):
    """Ayrı süreç. Girdisi yalnız kısa olay metinleridir. Metin üretmez."""
    import torch
    import transformers, tokenizers, safetensors, huggingface_hub
    from transformers import AutoModel, AutoTokenizer
    istek = json.loads(Path(istek_yolu).read_text("utf-8"))
    metinler, cikti = istek["metinler"], Path(cikti_dizini)
    surum = {"transformers": transformers.__version__, "tokenizers": tokenizers.__version__,
             "huggingface-hub": huggingface_hub.__version__, "safetensors": safetensors.__version__}
    if surum != PINLER:
        raise Durdur("Kütüphane sürümü sabitlenenden farklı: %s" % surum)
    if not torch.cuda.is_available() or "T4" not in torch.cuda.get_device_name(0):
        raise Durdur("Tesla T4 bulunamadı.")
    if set(istek) != {"metinler"} or len(metinler) != 48 or len(set(metinler)) != 48:
        raise Durdur("Qwen isteği yalnız 48 benzersiz olay metni içerebilir.")
    torch.manual_seed(0)
    tk = AutoTokenizer.from_pretrained(MODEL, revision=REVIZYON, trust_remote_code=False, token=False)
    tk.padding_side = "right"
    print("  Qwen indiriliyor ve yükleniyor (yaklaşık 3 GB)…", flush=True)
    m = AutoModel.from_pretrained(MODEL, revision=REVIZYON, trust_remote_code=False, token=False,
                                  use_safetensors=True, dtype=torch.float16)
    m = m.to("cuda").eval().requires_grad_(False)
    c = m.config
    yapi = (c.num_hidden_layers, c.hidden_size, c.num_attention_heads, c.num_key_value_heads,
            c.hidden_size // c.num_attention_heads)
    if yapi != (28, 1536, 12, 2, 128) or len(m.layers) != 28:
        raise Durdur("Model yapısı beklenenden farklı: %s" % (yapi,))
    from huggingface_hub import hf_hub_download
    ayar_yolu = hf_hub_download(MODEL, "config.json", revision=REVIZYON, token=False)
    if REVIZYON not in str(ayar_yolu) or getattr(c, "_commit_hash", None) not in (None, REVIZYON):
        raise Durdur("Model revizyonu doğrulanamadı.")
    if {p.dtype for p in m.parameters()} != {torch.float16} or m.training:
        raise Durdur("Model FP16 ve eval durumunda değil.")
    adet = sum(p.numel() for p in m.parameters())
    if adet != 1543714304:
        raise Durdur("Parametre sayısı beklenenden farklı: %d" % adet)

    def param_ozeti():
        h = hashlib.sha256()
        for ad, p in sorted(m.named_parameters()):
            h.update(("%s|%s|%s|" % (ad, p.dtype, tuple(p.shape))).encode())
            d = p.detach().reshape(-1)
            for i in range(0, d.numel(), 1 << 23):
                h.update(d[i:i + (1 << 23)].cpu().numpy().tobytes())
        return h.hexdigest()

    ozet1, yakala = param_ozeti(), {}
    kanca = m.layers[3].register_forward_hook(
        lambda _m, _g, c_: yakala.__setitem__("h3", c_[0] if isinstance(c_, tuple) else c_))

    def kv_al(cache, i):
        if hasattr(cache, "layers"):
            return cache.layers[i].keys, cache.layers[i].values
        if hasattr(cache, "key_cache"):
            return cache.key_cache[i], cache.value_cache[i]
        raise Durdur("Bu Transformers sürümünün cache yapısı tanınmadı.")

    def gecis(yazilar, gizli=False):
        g = tk(yazilar, return_tensors="pt", padding=True, add_special_tokens=False).to("cuda")
        son = g["attention_mask"].sum(1) - 1
        with torch.inference_mode():                     # her çağrı kendi boş cache'i ile başlar
            o = m(**g, use_cache=True, output_hidden_states=gizli)
        n, T, s = len(yazilar), g["input_ids"].shape[1], torch.arange(len(yazilar), device="cuda")
        if yakala["h3"].shape != (n, T, 1536):
            raise Durdur("H3 biçimi beklenenden farklı.")
        parcalar = []
        for i in range(4):
            for x in kv_al(o.past_key_values, i):
                if tuple(x.shape) != (n, 2, T, 128):
                    raise Durdur("KV biçimi beklenenden farklı: %s" % (tuple(x.shape),))
                parcalar.append(x[s, :, son, :].reshape(n, -1).float())
        return (yakala["h3"][s, son].float().cpu().numpy(), torch.cat(parcalar, 1).cpu().numpy(),
                g["input_ids"][s, son].tolist(), o, g)

    # sınır denetimi: kanca = hidden_states[4], bir önceki sınır değil
    h, k, _, o, g = gecis(metinler[:3], True)
    sinir = bool(torch.equal(yakala["h3"], o.hidden_states[4])) and not torch.equal(yakala["h3"], o.hidden_states[3])
    # cache'teki K, RoPE uygulanmış anahtardır: ham izdüşümle normu aynı, değeri farklı olmalı
    kat = m.layers[1]
    with torch.inference_mode():
        ham = kat.self_attn.k_proj(kat.input_layernorm(o.hidden_states[1])).view(3, -1, 2, 128).transpose(1, 2).float()
    ck = kv_al(o.past_key_values, 1)[0].float()
    son0 = int(g["attention_mask"][0].sum()) - 1
    a, b = ham[0, :, son0], ck[0, :, son0]
    rope = bool(abs(float(a.norm() / b.norm()) - 1) < .02 and float((a - b).norm() / a.norm()) > .01)
    H, K, sonlar = [], [], []
    for y in metinler:                                   # asıl tablo: her olay tek başına
        h, k, s, _, _ = gecis([y])
        H.append(h[0]); K.append(k[0]); sonlar += s
    H, K = np.stack(H), np.stack(K)
    tekrar = gecis([metinler[0]])
    ayni = bool(np.array_equal(tekrar[0][0], H[0]) and np.array_equal(tekrar[1][0], K[0]))
    th, tk_, _, _, _ = gecis(metinler[:8] + metinler[-8:])
    X, Y = np.c_[np.r_[H[:8], H[-8:]], np.r_[K[:8], K[-8:]]], np.c_[th, tk_]
    cos = float(((X * Y).sum(1) / np.linalg.norm(X, axis=1) / np.linalg.norm(Y, axis=1)).min())
    kanca.remove()
    ozet2 = param_ozeti()
    denetim = {"h3_sinir": sinir, "kv_rope": rope, "ortak_son_token": len(set(sonlar)) == 1,
               "tekil_tekrar_ayni": ayni, "tekil_toplu_uyum": cos > .999, "parametre_degismedi": ozet1 == ozet2,
               "sonlu": bool(np.isfinite(H).all() and np.isfinite(K).all())}
    tj = Path(hf_hub_download(MODEL, "tokenizer.json", revision=REVIZYON, token=False)).read_bytes()
    kimlik = {"model": MODEL, "revizyon": REVIZYON, "doku": "float16", "parametre_sayisi": adet,
              "parametre_sha256_once": ozet1, "parametre_sha256_sonra": ozet2, "tokenizer_sha256": sha(tj),
              "tokenizer_dolgu": "right", "tekil_toplu_en_dusuk_kosinus": round(cos, 6),
              "surumler": {**surum, "torch": torch.__version__, "cuda": str(torch.version.cuda)},
              "gpu": torch.cuda.get_device_name(0), "ileri_gecis": 51,
              "vram_tepe_mb": round(torch.cuda.max_memory_allocated() / 2 ** 20), "denetim": denetim}
    (cikti / "ozellik.npz").write_bytes(npz_bayt({"h3": H, "kv": K}))
    (cikti / "kimlik.json").write_bytes(guzel(kimlik))
    if not all(denetim.values()):
        raise Durdur("Gerçek çekirdek denetimi geçmedi: %s" % [k for k, v in denetim.items() if not v])


def gpu_denetle():
    """Gerçek kipte ilk iş: T4 yoksa açıklamayla dur, sessizce CPU'ya geçme."""
    try:
        s = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.free", "--format=csv,noheader"],
                           capture_output=True, text=True, timeout=30)
        cikti = s.stdout.strip() if s.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        cikti = ""
    if "T4" not in cikti:
        raise Durdur("Tesla T4 bulunamadı (görülen: %s). Colab'da Çalışma zamanı > Çalışma zamanı türünü "
                     "değiştir > T4 GPU seçip hücreyi yeniden çalıştırın. Deney CPU'ya geçirilmedi." % (cikti or "GPU yok"))
    return cikti.splitlines()[0]


def kitaplik_kur():
    """Sabit sürümler ayrı klasöre kurulur; Colab'ın kendi paketleri ve PyTorch değişmez."""
    kok = Path("/content") if Path("/content").is_dir() else Path(tempfile.gettempdir())
    hedef = kok / ("qhm_kutuphane_" + sha(kanonik(PINLER))[:8])
    tamam = hedef / "KURULDU"
    if not tamam.exists():
        shutil.rmtree(hedef, ignore_errors=True)
        s = subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
                            "--no-deps", "--target", str(hedef)] + ["%s==%s" % x for x in PINLER.items()],
                           capture_output=True, text=True)
        if s.returncode:
            raise Durdur("Kütüphane kurulamadı: " + s.stderr[-500:])
        import importlib.util as iu                      # yalnız Colab'da hiç bulunmayan yardımcılar eklenir
        eksik = [p for m, p in (("regex", "regex"), ("requests", "requests"), ("yaml", "pyyaml"), ("tqdm", "tqdm"),
                                ("filelock", "filelock"), ("packaging", "packaging"), ("fsspec", "fsspec"),
                                ("typing_extensions", "typing_extensions")) if iu.find_spec(m) is None]
        if eksik and subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--target", str(hedef)] + eksik,
                                    capture_output=True).returncode:
            raise Durdur("Yardımcı kütüphaneler kurulamadı: " + ", ".join(eksik))
        tamam.write_text("tamam")
    return hedef


def qwen_tablosu(metinler):
    """Modeli bir kez ayrı süreçte açar; süreç bitince GPU belleği boşalır."""
    hedef = kitaplik_kur()
    with tempfile.TemporaryDirectory(prefix="qhm_qwen_") as d:
        (Path(d) / "istek.json").write_bytes(guzel({"metinler": metinler}))
        ortam = {k: v for k, v in os.environ.items() if "TOKEN" not in k.upper()}
        ortam.update(PYTHONPATH=str(hedef), HF_HUB_DISABLE_IMPLICIT_TOKEN="1", HF_HUB_DISABLE_TELEMETRY="1",
                     HF_HUB_DISABLE_XET="1", HF_HUB_DISABLE_PROGRESS_BARS="1", TOKENIZERS_PARALLELISM="false",
                     TRANSFORMERS_VERBOSITY="error", USE_TF="0", USE_FLAX="0", PYTHONUNBUFFERED="1")
        ortam.pop("HF_HUB_ENABLE_HF_TRANSFER", None)
        s = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--alt-qwen", d + "/istek.json", d],
                             env=ortam, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        kuyruk = []
        for satir in s.stdout:
            kuyruk = (kuyruk + [satir])[-25:]
            if satir.startswith("  "):
                print(satir, end="", flush=True)
        if s.wait():
            raise Durdur("Qwen aşaması tamamlanamadı; sahte sonuç üretilmedi.\n" + "".join(kuyruk))
        return npz_oku((Path(d) / "ozellik.npz").read_bytes()), json.loads((Path(d) / "kimlik.json").read_text("utf-8"))


# ───────────────────────── 10. KAYIT ─────────────────────────
def simdi():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def guvenli_yaz(yol, icerik, degisir=False):
    """Geçiciye yaz, kapat, geri oku, son adına geçir, yeniden doğrula. Farklı içeriği ezmez."""
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    if yol.exists():
        eski = yol.read_bytes()
        if eski == icerik:
            return sha(icerik)
        if not degisir:
            raise Durdur("Farklı içerikli dosyanın üzerine yazılmadı: " + yol.name)
    gecici = yol.with_name(yol.name + ".gecici-" + secrets.token_hex(4))
    with open(gecici, "wb") as f:
        f.write(icerik)
        f.flush()
        os.fsync(f.fileno())
    if gecici.read_bytes() != icerik:
        gecici.unlink()
        raise Durdur("Geçici kayıt geri okunamadı: " + yol.name)
    os.replace(gecici, yol)
    if yol.read_bytes() != icerik:
        raise Durdur("Kayıt doğrulanamadı: " + yol.name)
    return sha(icerik)


class Kilit:
    """Aynı kökte tek yazıcı. Ölü süreç kilidi devralınır; yaşayan kilit reddedilir."""
    OMUR = 900

    def __init__(self, kok):
        self.yol, self.im = Path(kok) / "kilit.json", secrets.token_hex(8)
        self.yol.parent.mkdir(parents=True, exist_ok=True)

    def _icerik(self):
        return guzel({"im": self.im, "makine": sha(socket.gethostname().encode())[:12], "pid": os.getpid(),
                      "zaman": time.time()})

    def _canli(self, k):
        if k.get("makine") == sha(socket.gethostname().encode())[:12]:
            if k.get("pid") == os.getpid():
                return k.get("im") in Kilit.acik
            try:
                os.kill(int(k["pid"]), 0)
            except (OSError, ValueError, KeyError):
                return False
        return time.time() - float(k.get("zaman", 0)) < self.OMUR

    acik = set()

    def al(self):
        for _ in range(2):
            try:
                fd = os.open(self.yol, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                with os.fdopen(fd, "wb") as f:
                    f.write(self._icerik())
                if json.loads(self.yol.read_text("utf-8"))["im"] != self.im:
                    raise Durdur("Aynı anda ikinci bir yazıcı başladı.")
                Kilit.acik.add(self.im)
                return self
            except FileExistsError:
                try:
                    k = json.loads(self.yol.read_text("utf-8"))
                except (ValueError, OSError):
                    k = {"zaman": self.yol.stat().st_mtime if self.yol.exists() else 0}
                if self._canli(k):
                    raise Durdur("Bu deney klasörünü başka bir oturum kullanıyor. O oturum kapandıysa en çok "
                                 "15 dakika sonra yeniden çalıştırın.")
                self.yol.unlink(missing_ok=True)
        raise Durdur("Kilit alınamadı.")

    def yenile(self):
        try:
            sahip = json.loads(self.yol.read_text("utf-8"))["im"] == self.im
        except (OSError, ValueError, KeyError):
            sahip = False
        if not sahip:
            raise Durdur("Kayıt kilidi başka bir oturuma geçti; yazma durduruldu.")
        self.yol.write_bytes(self._icerik())

    def birak(self):
        Kilit.acik.discard(self.im)
        try:
            if json.loads(self.yol.read_text("utf-8"))["im"] == self.im:
                self.yol.unlink()
        except (OSError, ValueError, KeyError):
            pass


def ortam_ozeti():
    return {"python": "%d.%d" % sys.version_info[:2], "numpy": np.__version__, "makine": platform.machine()}


def deney_kimligi(kip, tohumlar):
    """E/H seçenekleri, yayın tekrarı ve saat kimliğe girmez."""
    return sha(kanonik({"kod": sha(Path(__file__).read_bytes()), "plan": sha(PLAN_METNI.encode()), "model": MODEL,
                        "revizyon": REVIZYON, "tokenizer": REVIZYON, "olaylar": olay_sozlugu(), "kip": kip,
                        "tohumlar": list(tohumlar), "ayar": AYAR, "esik": ESIK, "sema": SEMA}))[:16]


DEGISMEZ_DISI = {"gunluk.txt", "durum.json", "durum.onceki.json", "oturum.json", "TAMAM.json"}


class Kosu:
    """Tek koşunun özel klasörü. Parça tamamlanınca özeti durum.json dosyasına işlenir."""

    def __init__(self, dizin, kilit):
        self.d, self.kilit = Path(dizin), kilit
        self.durum = {"parcalar": {}, "asama": "BASLADI"}

    @property
    def kimlik(self):
        return self.d.name

    def durum_oku(self):
        for ad in ("durum.json", "durum.onceki.json"):
            try:
                k = json.loads((self.d / ad).read_text("utf-8"))
                if k["ozet"] == sha(kanonik(k["durum"])):
                    self.durum = k["durum"]
                    return True
            except (OSError, ValueError, KeyError, TypeError):
                continue
        return False

    def durum_yaz(self, **ek):
        self.durum.update(ek)
        self.kilit.yenile()
        y = self.d / "durum.json"
        if y.exists():
            try:
                k = json.loads(y.read_text("utf-8"))
                if k["ozet"] == sha(kanonik(k["durum"])):
                    guvenli_yaz(self.d / "durum.onceki.json", y.read_bytes(), True)
            except (ValueError, KeyError, TypeError):
                pass
        guvenli_yaz(y, guzel({"ozet": sha(kanonik(self.durum)), "durum": self.durum}), True)

    def gunluk(self, m):
        with open(self.d / "gunluk.txt", "a", encoding="utf-8") as f:
            f.write(simdi() + " " + m + "\n")

    def oku(self, ad):
        return (self.d / ad).read_bytes()

    def parca_saglam(self, ad):
        """Kayıtlı parçayı doğrular. Bozuk dosya silinmez, kenara alınır."""
        p = self.durum["parcalar"].get(ad)
        if not p:
            return False
        ok = True
        for dosya, o in p.items():
            y = self.d / dosya
            if not y.exists() or y.stat().st_size != o["boyut"] or sha(y.read_bytes()) != o["sha256"]:
                ok = False
                if y.exists():
                    os.replace(y, y.with_name(y.name + ".bozuk-" + secrets.token_hex(3)))
        if not ok:
            self.gunluk("bozuk parça yeniden yapılacak: " + ad)
        return ok

    def parca_yaz(self, ad, dosyalar):
        self.kilit.yenile()
        for dosya, icerik in dosyalar.items():
            y = self.d / dosya
            if y.exists() and y.read_bytes() != icerik:      # yarım kalmış, kaydı işlenmemiş dosya
                os.replace(y, y.with_name(y.name + ".bozuk-" + secrets.token_hex(3)))
            guvenli_yaz(y, icerik)
        self.durum["parcalar"][ad] = {k: {"boyut": len(v), "sha256": sha(v)} for k, v in dosyalar.items()}
        self.durum_yaz(asama=ad, son_parca=len(self.durum["parcalar"]))
        self.gunluk("tamam: " + ad)

    def degismezler(self):
        return {str(y.relative_to(self.d)).replace(os.sep, "/"): y for y in sorted(self.d.rglob("*"))
                if y.is_file() and y.name not in DEGISMEZ_DISI and ".bozuk-" not in y.name
                and ".gecici-" not in y.name and "yayin" not in y.relative_to(self.d).parts[:1]}

    def tamamla(self, ozet):
        d = {a: sha(y.read_bytes()) for a, y in self.degismezler().items() if a != "SHA256SUMS.txt"}
        toplam = "".join("%s  %s\n" % (v, k) for k, v in sorted(d.items())).encode()
        guvenli_yaz(self.d / "SHA256SUMS.txt", toplam)
        d["SHA256SUMS.txt"] = sha(toplam)
        self.durum_yaz(asama="TAMAM")
        guvenli_yaz(self.d / "TAMAM.json", guzel({**ozet, "dosyalar": d}))

    def bitmis(self):
        """TAMAM.json yoksa None; varsa bütün dosyaları doğrular. Eksik rapor veriden yeniden üretilir."""
        y = self.d / "TAMAM.json"
        if not y.exists():
            return None
        t = json.loads(y.read_text("utf-8"))
        r, s = self.d / "rapor.md", self.d / "TEST001.json"
        if not r.exists() and s.exists() and sha(s.read_bytes()) == t["dosyalar"]["TEST001.json"]:
            guvenli_yaz(r, rapor_metni(json.loads(s.read_text("utf-8"))).encode())
        for ad, o in t["dosyalar"].items():
            f = self.d / ad
            if not f.exists() or sha(f.read_bytes()) != o:
                raise Durdur("Bitmiş kayıtta bozuk veya eksik dosya var: %s. Kayda dokunulmadı; "
                             "YENI_DENEY = E ile ayrı koşu açabilirsiniz." % ad)
        return t


# ───────────────────────── 11. RAPOR ─────────────────────────
def hucre(kol_verisi, t):
    v = kol_verisi[str(t)]
    return "%d" % v["persistent_pair"]


def tablolar(s):
    T = s["tohumlar"]
    kollar = ["TAM_KAYIT"] + list(KOLLAR)
    ad = {**KOL_ADI, "TAM_KAYIT": "TAM KAYIT (referans)"}
    o = lambda k, a: "%.0f" % (100 * np.mean([s["kollar"][k][str(t)][d][a] for t in T for d in DUNYALAR]))
    t1 = ("Kalıcı öğrenme: iki dünyada da doğru dizi (64 üzerinden)", ["Kol"] + ["T%s" % t for t in T],
          [[ad[k]] + [hucre(s["kollar"][k], t) for t in T] for k in kollar])
    t2 = ("Pekiştirme öncesi ve sonrası doğruluk % (3 tohum, 2 dünya ortalaması)",
          ["Kol", "Önce", "Önce, anı açık", "Kalıcı", "Temiz açılış aynı"],
          [[ad[k], o(k, "once_dogruluk"), o(k, "once_banka_acik"), o(k, "dogruluk"),
            "evet" if all(s["kollar"][k][str(t)][d]["temiz_eslesme"] for t in T for d in DUNYALAR) else "HAYIR"] for k in kollar])
    t3 = ("Karşı açıklamalar, doğruluk %", ["Kol", "Durum sıfır", "Gövde geri", "Donuk gövde", "Donuk gövde, güçlü", "Başa dönüş", "İlk işaret çevirme"],
          [[ad[k]] + [o(k, a) for a in ("sifirlama", "govde_geri", "donuk_govde", "donuk_guclu", "baslangica_donus", "cevirme")] for k in kollar])
    t4 = ("Dünya bazında kalıcı doğruluk %", ["Kol"] + ["T%s %s" % (t, d) for t in T for d in DUNYALAR],
          [[ad[k]] + ["%.0f" % (100 * s["kollar"][k][str(t)][d]["dogruluk"]) for t in T for d in DUNYALAR] for k in kollar])
    b = lambda k, a: "%.1f" % np.mean([s["kollar"][k][str(t)][d][a] for t in T for d in DUNYALAR])
    t5 = ("Seçilen anılar (kol başına ortalama adet)", ["Kol", "Artış", "Azalış", "Sonuçsuz", "Yanlış pekişen", "Sınama kaybı"],
          [[ad[k]] + [b(k, a) for a in ("kayit_arti", "kayit_eksi", "kayit_notr", "yanlis_pekistirme")] +
           ["%.3f" % np.mean([s["kollar"][k][str(t)][d]["sinama_kaybi"] for t in T for d in DUNYALAR])] for k in kollar])
    f = s["hukum2"]["farklar"]
    t6 = ("Q_TEPKİ eksi kontrol (persistent_pair farkı, eşik +4)", ["Kontrol"] + ["T%s" % t for t in T],
          [[ad[k]] + ["%+d" % f[k][str(t)] for t in T] for k in KOLLAR if k != "Q_TEPKI"])
    m = lambda k, a: [s["kollar"][k][str(t)][d][a] for t in T for d in DUNYALAR]
    y = lambda k, a: "%.0f" % (100 * np.mean(m(k, a)))
    t7 = ("Durumda ne okunuyor? Doğrusal okuyucu % (ilk işareti taşımak tek başına öğrenme değildir)",
          ["Ağ"] + ["İlk işaret %d. adım" % (i + 1) for i in range(5)] + ["İlk-son ilişkisi"],
          [["Rastgele başlangıç"] + ["%.0f" % (100 * x) for x in np.mean(m("YENI_AG", "sonda_baslangic"), 0)] + [y("YENI_AG", "iliski_baslangic")]] +
          [[ad[k]] + ["%.0f" % (100 * x) for x in np.mean(m(k, "sonda_ogrenilmis"), 0)] + [y(k, "iliski_ogrenilmis")] for k in ("TAM_KAYIT", "YENI_AG")])
    g = lambda k, a, b: "%.1f" % np.mean([v[b] for v in m(k, a)])
    t8 = ("Koridor yaşamı (betimsel, hükme girmez): 5 kaynakla başlar, 64 koridor", ["Kol", "Önce geçilen", "Sonra geçilen", "Sonra kaynak"],
          [[ad[k], g(k, "koridor_once", "gecilen"), g(k, "koridor", "gecilen"), g(k, "koridor", "son_kaynak")] for k in kollar])
    return t1, t2, t3, t4, t5, t6, t7, t8


def hukum_metni(s):
    """İki bağımsız başlık. Biyolojik yorum içermez."""
    prova = s["kip"] != "GERCEK_T4"
    a, b = [], []
    if prova:
        a.append("Bu bir yazılım provasıdır; tohumlar kilitli tohumlar değildir ve gerçek TEST001 sonucu sayılmaz.")
        b.append("Prova: Q kolları uydurma tepkiyle çalıştı. Qwen hakkında hüküm verilemez.")
    if s["gecersizlik"]:
        a.append("TEKNİK GEÇERSİZ: " + "; ".join(s["gecersizlik"]))
        b.append("Teknik geçersizlik nedeniyle karşılaştırma yapılmadı.")
        return a, b
    for k in ["TAM_KAYIT"] + list(KOLLAR):
        h = s["hukum1"][k]
        m = "%s: %s." % ({**KOL_ADI, "TAM_KAYIT": "TAM KAYIT (referans)"}[k],
                         "örüntü öğrenimi pilotu OLUMLU" if h["hukum"] == "OLUMLU" else "eşik altı")
        kalan = sorted({o for v in h["olcutler"].values() for o, ok in v.items() if not ok})
        if kalan:
            m += " Geçmeyen ölçüt: " + ", ".join({"ortak": "ortak doğru sayısı", "sifirlama": "durum sıfırlama",
                                                "cevirme": "ilk işareti çevirme", "temiz": "temiz açılış"}[x] for x in kalan) + "."
        if not h["ic_temsil_gerekli"]:
            m += " Donuk gövde kontrolü en az bir tohumda aynı başarıyı verdi; yeni iç temsilin gerekli olduğu gösterilmedi."
        a.append(m)
    for k, ad in (("TAM_KAYIT", "TAM KAYIT"), ("YENI_AG", "YENİ_AĞ")):
        v = s["kollar"][k].values()
        a.append("%s, öğrenen gövde ve güçlü donuk gövde (64 üzerinden): %s." % (ad, ", ".join("%d/%d" % (x["persistent_pair"], x["pp_guclu"]) for x in v)))
    if any(x["pp_guclu"] >= ESIK["persistent_pair"] for x in s["kollar"]["TAM_KAYIT"].values()):
        a.append("Tam kayıtla, hiç eğitilmemiş gövde ve en iyi doğrusal çıkış da en az bir tohumda 48 eşiğini geçti. "
                 "Bu yüzden eşiği geçmek tek başına yeni temsil kanıtı değildir; iki gövde arasındaki farka bakılmalıdır.")
    a.append("TAM KAYIT, ağın bu örüntüyü anı kısıtı olmadan öğrenip öğrenemediğini gösterir. YENİ_AĞ aynı ağın, yarısı sonuçsuz "
             "olaylar arasından rastgele seçilmiş %d anıyla geldiği yerdir; öteki dört kolla eşit bütçededir." % AYAR["kapasite"])
    if not prova:
        h = s["hukum2"]
        b.append("Q_TEPKİ önerilen pilot ölçütünü geçti." if h["hukum"] == "PILOT_OLCUTU_GECTI"
                 else "Ek yarar gösterilmedi (her tohumda her kontrolden en az 4 fazla koşulu sağlanmadı).")
        if h["basit_sonuc_en_az_esit"]:
            b.append("Basit sonuç işareti en az aynı başarıyı verdi; sonraki mimariye Qwen zorunlu taşınmamalı.")
        if h["tavan"]:
            b.append("Tavan etkisi: şu kontrollerde +4 fark aritmetik olarak mümkün değildi: " + ", ".join(h["tavan"]) + ".")
    return a, b


SINIRLAR = (
    "Eşikler işletimsel pilot eşikleridir; üç tohum ve 64 dizilik küçük panel istatistiksel kesinlik vermez.",
    "Aynı 64 sınama dizisi bütün kollarda kullanılır; tek kol seçip en iyi sonuç diye sunulamaz.",
    "Olay metni getirinin yönünden başka işe yarar bilgi taşımaz. Bu yüzden BASİT_SONUÇ kolunu +4 geçmek bu çevrede beklenmez.",
    "İki eylemin de denenmesi kontrollü keşiftir; özerk keşif veya irade kanıtı değildir.",
    "Koridor yaşamı betimseldir ve hükme girmez.",
    "Amigdala yalnız işlevsel benzetmedir; hiçbir sonuç biyolojik bir yapı oluştuğunu göstermez.")


def rapor_metni(s):
    y = ["# QHM TEST001 sonuç raporu", ""]
    if s["kip"] != "GERCEK_T4":
        y += ["**PROVA. Gerçek Qwen/T4 koşusu değildir.**", ""]
    y += ["Deney `%s` · Koşu `%s` · Başlangıç %s · Bitiş %s" % (s["deney_kimligi"], s["kosu_kimligi"], s["baslangic"], s["bitis"]), ""]
    if s["model"]:
        m = s["model"]
        y += ["Model: %s @ `%s` · %s · %s · %d parametre" % (m["model"], m["revizyon"], m["doku"], m["gpu"], m["parametre_sayisi"]), "",
              "Parametre özeti önce ve sonra aynı: `%s`" % m["parametre_sha256_sonra"], ""]
    a, b = hukum_metni(s)
    y += ["## 1. Yeni ağ hangi örüntüyü kendi ağırlıklarında öğrendi?", ""] + ["- " + x for x in a]
    y += ["", "## 2. Qwen'in sınırlı olay tepkisi ölçülebilir katkı sağladı mı?", ""] + ["- " + x for x in b]
    y += ["", "## Ölçümler", ""]
    for bas, k, satir in tablolar(s):
        y += ["**%s**" % bas, "", "| " + " | ".join(k) + " |", "|" + "---|" * len(k)]
        y += ["| " + " | ".join(r) + " |" for r in satir] + [""]
    y += ["## Maliyet", "", "Küçük ağ süresi: %.0f sn. Qwen aşaması: %s." % (
        s["maliyet"]["kucuk_ag_s"], "%.0f sn, tepe VRAM %d MB" % (s["maliyet"]["qwen_s"], s["model"]["vram_tepe_mb"]) if s["model"] else "çalışmadı"), "",
        "## Sınırlar", ""] + ["- " + x for x in SINIRLAR]
    return "\n".join(y) + "\n"


def yolculuk(kosu, s):
    """Kilitli sınamadan aynı ara işaretli dört karşıt koridor ve temiz ağın kararı."""
    t, sekil = s["tohumlar"][0], "●▲■◆★✚"
    dz, fk, _ = panel(t)
    y = []
    for d in DUNYALAR:
        p = npz_oku(kosu.oku("temiz_ag/%s_%s_YENI_AG.npz" % (t, d)))
        f, k = fark(ag_ileri(p, dz["sinama"][:4])[0]), dogru_kapi(fk["sinama"][:4], d)
        y += [[d, " ".join(sekil[x] for x in dz["sinama"][i]), "sağ" if f[i] > 0 else "sol",
               "kaynak +1" if (f[i] > 0) == k[i] else "kaynak -1"] for i in range(4)]
    return "Örnek yolculuk: YENİ_AĞ, tohum %s, daha önce görmediği koridor" % t, ["Dünya", "İşaretler", "Kapı", "Sonuç"], y


def goster(s, kosu):
    import html
    a, b = hukum_metni(s)
    bas = ("PROVA (gerçek Qwen değil)" if s["kip"] != "GERCEK_T4" else "Gerçek T4 koşusu")
    try:
        from IPython import get_ipython
        from IPython.display import HTML, display
        if get_ipython() is None:
            raise ImportError
        e = html.escape
        h = ["<h3>QHM TEST001 · %s</h3>" % bas]
        if s["model"]:
            h.append("<p>%s · %s · bütünlük denetimleri geçti</p>" % (e(s["model"]["model"]), e(s["model"]["gpu"])))
        for t, k, satir in tablolar(s) + (yolculuk(kosu, s),):
            h.append("<h4>%s</h4><div style='overflow-x:auto'><table><tr>%s</tr>%s</table></div>" % (
                e(t), "".join("<th>%s</th>" % e(x) for x in k),
                "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % e(x) for x in r) for r in satir)))
        for t, l in (("1. Yeni ağ ne öğrendi?", a), ("2. Qwen tepkisi katkı sağladı mı?", b)):
            h.append("<h4>%s</h4><ul>%s</ul>" % (t, "".join("<li>%s</li>" % e(x) for x in l)))
        display(HTML("".join(h)))
    except ImportError:
        print("\n=== QHM TEST001 · %s ===" % bas)
        for t, k, satir in tablolar(s) + (yolculuk(kosu, s),):
            g = [max(len(str(r[i])) for r in [k] + satir) for i in range(len(k))]
            print("\n" + t)
            for r in [k] + satir:
                print("  " + "  ".join(str(x).ljust(g[i]) for i, x in enumerate(r)))
        for t, l in (("1. Yeni ağ ne öğrendi?", a), ("2. Qwen tepkisi katkı sağladı mı?", b)):
            print("\n" + t)
            for x in l:
                print("  - " + x)


# ───────────────────────── 12. AÇIK YAYIN ─────────────────────────
_G = "gh"                                   # desenler kendi kaynağında eşleşmesin diye parçalı
GIZLI_DESEN = [re.compile(x) for x in (
    _G + r"[pousr]_[A-Za-z0-9]{20,}", "github" + r"_pat_[A-Za-z0-9_]{20,}", "h" + r"f_[A-Za-z0-9]{25,}",
    "AK" + r"IA[0-9A-Z]{16}", "ya" + r"29\.[A-Za-z0-9_\-]{20,}", "-----BEG" + r"IN [A-Z ]*PRIVATE KEY",
    r"(?i)bearer\s+[A-Za-z0-9_\-\.]{20,}")]
KISISEL_DESEN = [re.compile(x) for x in (
    "/ho" + r"me/[A-Za-z0-9_\-]+", "/Us" + r"ers/[A-Za-z0-9_\-]+", r"[A-Za-z]:\\+Us" + r"ers",
    "drive\\.goo" + r"gle\.com", r"[A-Za-z0-9_.+\-]+@[A-Za-z0-9\-]+\.[A-Za-z]{2,}")]
KAYNAK_ACIK = (DOSYA_PY, DOSYA_NB, DOSYA_TEST, DOSYA_REQ, DOSYA_OKU, DOSYA_PLAN)
IZINLI_AD = re.compile(r"^(%s|SONUC\.md|sonuc\.json|SHA256SUMS\.txt|temiz_ag/(BICIM\.md|SHA256SUMS\.txt|"
                       r"(431|719|1013)_[AB]_(TAM_KAYIT|%s)\.npz))$" % ("|".join(map(re.escape, KAYNAK_ACIK)), "|".join(KOLLAR)))
DUNYA_ALAN = ("dogruluk", "once_dogruluk", "once_banka_acik", "gelisim_dogruluk", "sinama_kaybi", "sifirlama", "cevirme",
              "temiz_eslesme", "baslangica_donus", "geri_takma", "govde_geri", "donuk_govde", "donuk_guclu", "sonda_ogrenilmis",
              "sonda_baslangic", "iliski_ogrenilmis", "iliski_baslangic", "kayit_arti", "kayit_eksi", "kayit_notr", "yanlis_pekistirme", "kapasite", "guncelleme", "sure_s",
              "baslangic_ozeti", "ag_ozeti")
MODEL_ALAN = ("model", "revizyon", "doku", "parametre_sayisi", "parametre_sha256_once", "parametre_sha256_sonra",
              "tokenizer_sha256", "gpu", "vram_tepe_mb", "tekil_toplu_en_dusuk_kosinus", "ileri_gecis")


def acik_sonuc(s):
    """Açık JSON alan alan sıfırdan kurulur; özel JSON kopyalanmaz."""
    if s["kip"] != "GERCEK_T4" or not s["model"] or s["gecersizlik"]:
        raise Durdur("Prova, eksik veya teknik geçersiz koşu yayımlanamaz.")
    if not all(s["model"]["denetim"].values()):
        raise Durdur("Gerçek model doğrulaması eksik; yayın durdu.")
    t = [str(x) for x in s["tohumlar"]]
    sade = lambda v: v if isinstance(v, (bool, int, float)) else [float(x) for x in v] if isinstance(v, list) else str(v)
    return {
        "sema": SEMA, "surum": SURUM, "kip": "GERCEK_T4", "deney_kimligi": str(s["deney_kimligi"]),
        "kosu_kimligi": str(s["kosu_kimligi"]), "baslangic": str(s["baslangic"]), "bitis": str(s["bitis"]),
        "tohumlar": [int(x) for x in s["tohumlar"]], "esik": dict(ESIK), "ayar": dict(AYAR),
        "ortam": {k: str(s["ortam"][k]) for k in ("python", "numpy", "makine")},
        "model": {**{k: sade(s["model"][k]) for k in MODEL_ALAN},
                  "surumler": {k: str(s["model"]["surumler"][k]) for k in ("transformers", "tokenizers", "huggingface-hub", "safetensors", "torch", "cuda")},
                  "denetim": {str(k): bool(v) for k, v in s["model"]["denetim"].items()}},
        "kollar": {k: {x: {"persistent_pair": int(s["kollar"][k][x]["persistent_pair"]),
                           "pp_once": int(s["kollar"][k][x]["pp_once"]), "pp_donuk": int(s["kollar"][k][x]["pp_donuk"]),
                           "pp_guclu": int(s["kollar"][k][x]["pp_guclu"]),
                           **{d: {a: sade(s["kollar"][k][x][d][a]) for a in DUNYA_ALAN} for d in DUNYALAR}} for x in t}
                   for k in KOL_SIRASI},
        "hukum1": {k: {"hukum": str(s["hukum1"][k]["hukum"]), "ic_temsil_gerekli": bool(s["hukum1"][k]["ic_temsil_gerekli"])} for k in KOL_SIRASI},
        "hukum2": {"hukum": str(s["hukum2"]["hukum"]), "tavan": [str(x) for x in s["hukum2"]["tavan"]],
                   "basit_sonuc_en_az_esit": bool(s["hukum2"]["basit_sonuc_en_az_esit"]),
                   "farklar": {c: {x: int(v) for x, v in f.items()} for c, f in s["hukum2"]["farklar"].items()}},
        "maliyet": {k: float(s["maliyet"][k]) for k in ("kucuk_ag_s", "qwen_s")}}


def tarama(ad, icerik):
    """Dosya adı, tür, gizli anahtar ve kişisel yol denetimi. Şüphede yayın durur."""
    if not IZINLI_AD.match(ad):
        raise Durdur("Yayın izin listesinde olmayan dosya: " + ad)
    if ad.endswith(".npz"):
        temiz_paket_denetle(icerik)
        return
    try:
        m = icerik.decode("utf-8")
    except UnicodeDecodeError:
        raise Durdur("Metin dosyası çözülemedi: " + ad)
    if any(d.search(m) for d in GIZLI_DESEN):
        raise Durdur("Yayın dosyasında gizli anahtara benzeyen dizi bulundu: " + ad)
    if any(d.search(m) for d in KISISEL_DESEN):
        raise Durdur("Yayın dosyasında kişisel yol veya adres bulundu: " + ad)
    if ad in ("sonuc.json", "SONUC.md") and "/content/" in m:
        raise Durdur("Sonuç dosyasında oturum yolu bulundu: " + ad)
    if ad.endswith(".ipynb"):
        for h in json.loads(m)["cells"]:
            if h.get("outputs") or h.get("execution_count"):
                raise Durdur("Defterde temizlenmemiş çıktı var.")


def yayin_paketi(kosu, temiz_ag, hedef):
    """İzinli dosyaları boş dizinde sıfırdan üretir, geri okur ve {yol: içerik} döndürür."""
    s = json.loads(kosu.oku("TEST001.json"))
    acik, hedef = acik_sonuc(s), Path(hedef)
    d = {}
    for ad in KAYNAK_ACIK:
        y = kosu.d / "kod" / ad
        if not y.exists():
            raise Durdur("Yayın için gerekli kaynak eksik: " + ad)
        d[ad] = y.read_bytes()
    d["sonuc.json"], d["SONUC.md"] = guzel(acik), rapor_metni(s).encode()
    d["SHA256SUMS.txt"] = "".join("%s  %s\n" % (sha(v), k) for k, v in sorted(d.items())).encode()
    if temiz_ag:
        a = {"temiz_ag/%s_%s_%s.npz" % (t, w, k): kosu.oku("temiz_ag/%s_%s_%s.npz" % (t, w, k))
             for t in s["tohumlar"] for w in DUNYALAR for k in KOL_SIRASI}
        a["temiz_ag/BICIM.md"] = (
            "# Temiz ağ biçimi\n\nAd: tohum_dünya_kol.npz. Alanlar: E gömme (6x16); Wz, Uz, bz, Wr, Ur, br, Wh, Uh, bh "
            "tekrarlayan devre (48 birim); Va, ba iki eylem puanı.\nHepsi TEST001 panelinden sıfırdan eğitildi. Qwen verisi, "
            "banka veya optimizer içermez. Dosyaların hiçbiri seçilmiş ana birey değildir.\n").encode()
        a["temiz_ag/SHA256SUMS.txt"] = "".join("%s  %s\n" % (sha(v), k.split("/")[1]) for k, v in sorted(a.items())).encode()
        d.update(a)
    for ad, v in d.items():
        guvenli_yaz(hedef / ad, v)
    return paket_oku(hedef)


def paket_oku(hedef):
    d = {}
    for y in sorted(Path(hedef).rglob("*")):
        ad = str(y.relative_to(hedef)).replace(os.sep, "/")
        if y.is_symlink():
            raise Durdur("Yayın dizininde sembolik bağ var: " + ad)
        if y.is_dir():
            continue
        d[ad] = y.read_bytes()
        tarama(ad, d[ad])
    return d


BAS, SON = "<!-- QHM:TEST001:BASLA -->", "<!-- QHM:TEST001:BITIR -->"


def readme_guncelle(eski, s, yol):
    """Kullanıcının başlığı ve metni korunur; yalnız işaretli bölüm değişir. Eski koşu satırları kalır."""
    eski = eski if eski is not None else "# Qwen-H3-Memory-\n"
    if (eski.count(BAS), eski.count(SON)) not in ((0, 0), (1, 1)) or (BAS in eski and eski.index(BAS) > eski.index(SON)):
        raise Durdur("Uzak README içindeki TEST001 işaretleri bozuk; üzerine yazılmadı.")
    a, b = hukum_metni(s)
    y = s["kollar"]["YENI_AG"]
    satir = "| %s | [`%s`](%s) | %s | %s | %s |" % (
        s["bitis"][:10], s["kosu_kimligi"], yol, ", ".join(str(y[str(t)]["persistent_pair"]) for t in s["tohumlar"]),
        {"OLUMLU": "olumlu", "ESIK_ALTI": "eşik altı"}[s["hukum1"]["YENI_AG"]["hukum"]],
        {"PILOT_OLCUTU_GECTI": "ölçütü geçti", "EK_YARAR_GOSTERILMEDI": "ek yarar gösterilmedi"}[s["hukum2"]["hukum"]])
    onceki = []
    if BAS in eski:
        ic = eski[eski.index(BAS):eski.index(SON)]
        onceki = [x for x in ic.splitlines() if x.startswith("| 2") and "deneyler/TEST001/" in x and yol not in x]
    bolum = "\n".join([BAS, "## TEST001", "",
        "Görev: sıfırdan başlayan küçük bir ağ, ilk ve son işaret arasındaki bağı kendi ağırlıklarında öğrenebiliyor mu? "
        "Qwen'in yalnız sonuç olayına verdiği kısa tepki buna katkı sağlıyor mu?", "",
        "Durum: tamamlandı · %s" % s["bitis"][:10], "", "**Yeni ağ**", ""] + ["- " + x for x in a] +
        ["", "**Qwen'in sınırlı rolü**", ""] + ["- " + x for x in b] +
        ["", "| Tarih | Koşu | YENİ_AĞ ortak doğru (64) | Yeni ağ | Qwen rolü |", "|---|---|---|---|---|"] + onceki + [satir] +
        ["", "Kod: [%s](%s/%s) · Sonuç: [SONUC.md](%s/SONUC.md) · Sayılar: [sonuc.json](%s/sonuc.json)" % (DOSYA_PY, yol, DOSYA_PY, yol, yol),
         "", "Kısıtlar: küçük sentetik panel, üç tohum, işletimsel eşikler. Biyolojik iddia yoktur.", SON])
    if BAS in eski:
        return eski[:eski.index(BAS)] + bolum + eski[eski.index(SON) + len(SON):]
    return eski.rstrip("\n") + "\n\n" + bolum + "\n"


class Cakisma(Durdur):
    pass


class BaglantiKoptu(Durdur):
    pass


class _YonlendirmeYok(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):              # yetki başlığı başka sunucuya gitmesin
        return None


class GitHub:
    """Yalnız tek depoya konuşur. Adres değiştirilemez; force push yoktur."""

    def __init__(self, anahtar, tasiyici=None):
        self._a, self._t, self.bekle = anahtar, tasiyici or self._http, time.sleep

    def __repr__(self):
        return "GitHub(%s)" % DEPO_AD

    def _http(self, yontem, adres, govde):
        i = urllib.request.Request(adres, method=yontem, data=None if govde is None else json.dumps(govde).encode(), headers={
            "Authorization": "Bearer " + self._a, "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "QHM-TEST001", "Content-Type": "application/json"})
        try:
            with urllib.request.build_opener(_YonlendirmeYok).open(i, timeout=60) as c:
                return c.status, json.loads(c.read() or b"{}")
        except urllib.error.HTTPError as h:
            try:
                return h.code, json.loads(h.read() or b"{}")
            except ValueError:
                return h.code, {}
        except (OSError, ValueError):
            raise BaglantiKoptu("GitHub bağlantısı kesildi.") from None

    def istek(self, yontem, yol, govde=None, kabul=()):
        if not (yol == "" or yol.startswith("/")) or ".." in yol:
            raise Durdur("Geçersiz GitHub yolu.")
        for deneme in range(4):
            try:
                kod, c = self._t(yontem, API + yol, govde)
            except BaglantiKoptu:
                if yontem != "GET" or deneme == 3:
                    raise
                self.bekle(2 ** deneme)
                continue
            if yontem == "GET" and (kod == 429 or kod >= 500) and deneme < 3:
                self.bekle(2 ** deneme)
                continue
            break
        if kod < 300 or kod in kabul:
            return kod, c
        ileti = {401: "anahtar geçersiz veya süresi dolmuş", 403: "yetki veya kota yetersiz", 404: "depo bulunamadı ya da anahtar bu depoyu görmüyor",
                 409: "çakışma", 422: "istek reddedildi", 429: "istek sınırı doldu"}.get(kod, "beklenmeyen yanıt")
        raise (Cakisma if kod == 409 else Durdur)("GitHub %s: %s." % (kod, ileti))

    def uc(self):
        kod, c = self.istek("GET", "/git/ref/heads/" + DAL, kabul=(404, 409))
        return None if kod in (404, 409) else c["object"]["sha"]

    def agac(self, commit):
        c = self.istek("GET", "/git/trees/%s?recursive=1" % commit)[1]
        if c.get("truncated"):
            raise Durdur("Uzak dosya listesi eksik geldi; yayın durdu.")
        return {x["path"]: x["sha"] for x in c["tree"] if x["type"] == "blob"}

    def blob(self, kimlik):
        return base64.b64decode(self.istek("GET", "/git/blobs/" + kimlik)[1]["content"])

    def yayimla(self, dosyalar, s, yol):
        """Tek ağaç, tek ileri yönlü commit. Sonunda her dosya commit üzerinden geri okunur."""
        d = self.istek("GET", "")[1]
        if d.get("full_name") != DEPO_AD:
            raise Durdur("Hedef depo beklenen depo değil; yayın durdu.")
        if d.get("private"):
            raise Durdur("Hedef depo açık değil; yayın durdu.")
        uc = self.uc()
        if uc is None:                                   # boş depo: önce yalnız başlık
            if d.get("size", 0) and d.get("default_branch") != DAL:
                raise Durdur("Depoda %s dalı yok; yayın durdu." % DAL)
            self.istek("PUT", "/contents/README.md", {"message": "Başlangıç", "branch": DAL,
                       "content": base64.b64encode(b"# Qwen-H3-Memory-\n").decode()})
            uc = self.uc()
        uzak = self.agac(uc)
        eski = self.blob(uzak["README.md"]).decode("utf-8") if "README.md" in uzak else None
        tam = {yol + "/" + k: v for k, v in dosyalar.items()}
        for k, v in tam.items():
            if k in uzak and uzak[k] != git_kimligi(v):
                raise Cakisma("Uzakta aynı yolda farklı içerik var: " + k)
        tam["README.md"] = readme_guncelle(eski, s, yol).encode()
        yeni = {k: v for k, v in tam.items() if uzak.get(k) != git_kimligi(v)}
        commit, durum = uc, "ZATEN_YAYINDA"
        if yeni:
            parcalar = []
            for k, v in sorted(yeni.items()):
                b = self.istek("POST", "/git/blobs", {"content": base64.b64encode(v).decode(), "encoding": "base64"})[1]["sha"]
                if b != git_kimligi(v):
                    raise Durdur("Gönderilen dosya özeti uyuşmadı: " + k)
                parcalar.append({"path": k, "mode": "100644", "type": "blob", "sha": b})
            taban = self.istek("GET", "/git/commits/" + uc)[1]["tree"]["sha"]
            a = self.istek("POST", "/git/trees", {"base_tree": taban, "tree": parcalar})[1]["sha"]
            commit = self.istek("POST", "/git/commits", {"message": "TEST001 sonucu: " + s["kosu_kimligi"], "tree": a, "parents": [uc]})[1]["sha"]
            if self.uc() != uc:
                raise Cakisma("Uzak dal bu sırada değişti; üzerine yazılmadı. Hücreyi yeniden çalıştırabilirsiniz.")
            try:
                kod, _ = self.istek("PATCH", "/git/refs/heads/" + DAL, {"sha": commit, "force": False}, kabul=(422,))
            except BaglantiKoptu:                         # yanıt kayboldu: uzaktaki duruma bak
                kod = 200
            if self.uc() != commit:
                raise Cakisma("Uzak dal ilerledi ya da güncelleme ulaşmadı; üzerine yazılmadı.") if kod == 422 else \
                    BaglantiKoptu("Dal güncellemesi doğrulanamadı.")
            durum = "YAYIMLANDI"
        son = self.agac(commit)
        for k, v in tam.items():
            if son.get(k) != git_kimligi(v) or self.blob(son[k]) != v:
                raise Durdur("Yayımlanan dosya geri okumada uyuşmadı: " + k)
        return {"durum": durum, "commit": commit, "commit_url": DEPO_URL + "/commit/" + commit,
                "url": "%s/tree/%s/%s" % (DEPO_URL, commit, yol), "dosyalar": {k: sha(v) for k, v in sorted(tam.items())}}


def git_kimligi(v):
    return hashlib.sha1(b"blob %d\0" % len(v) + v).hexdigest()


def github_bagla():
    """Yalnız Colab Secrets içindeki proje anahtarı. Başka kaynak veya ad denenmez."""
    try:
        from google.colab import userdata
        a = userdata.get(ANAHTAR_ADI)
    except Exception:
        return None
    return GitHub(a.strip()) if a and a.strip() else None


def yayinla(kosu, temiz_ag, sec, baglayici=github_bagla):
    """Eğitim kaydını değiştirmez. Hata olursa açık paket ZIP olarak kalır."""
    if not (kosu.d / "TAMAM.json").exists() or kosu.bitmis() is None:
        raise Durdur("Yayın için bitmiş ve doğrulanmış koşu gerekir.")
    s = json.loads(kosu.oku("TEST001.json"))
    yol = "deneyler/TEST001/%s/%s" % (s["deney_kimligi"], s["kosu_kimligi"])
    if not re.fullmatch(r"deneyler/TEST001/[0-9a-f]{16}/K\d{4}-[0-9a-f]{8}", yol):
        raise Durdur("Yayın yolu güvenli değil.")
    with tempfile.TemporaryDirectory(prefix="qhm_yayin_") as g:
        d = yayin_paketi(kosu, temiz_ag, g)
    paket = kosu.d / "yayin" / ("QHM_TEST001_acik%s.zip" % ("_temiz_ag" if temiz_ag else ""))
    guvenli_yaz(paket, zip_bayt(d), True)
    print("\nGitHub hedefi: %s (herkese açık, dal %s)" % (DEPO_URL, DAL))
    for k, v in sorted(d.items()):
        print("  %s/%s  (%d bayt)" % (yol, k, len(v)))
    print("  README.md  (yalnız TEST001 bölümü)")
    makbuz = {"durum": "KAPALI", "zaman": simdi()}
    if sec == "SOR":
        sec = sor("Bu dosyalar yukarıdaki açık depoya yayımlansın mı? (E/H) ")
    if sec == "E":
        try:
            git = baglayici()
            if git is None:
                makbuz["durum"] = "GITHUB_BEKLIYOR"
                print("GITHUB_BEKLIYOR: Colab Secrets içinde %s yok. Ekleyip aynı hücreyi yeniden çalıştırın." % ANAHTAR_ADI)
            else:
                makbuz.update(git.yayimla(d, s, yol))
        except Durdur as h:
            makbuz.update(durum="CAKISMA" if isinstance(h, Cakisma) else "GITHUB_HATA", neden=str(h))
            print("Yayın tamamlanmadı: %s Deney kaydı sağlam." % h)
    y = kosu.d / "yayin" / "github_TEST001.json"
    if makbuz["durum"] not in ("YAYIMLANDI", "ZATEN_YAYINDA") and y.exists() and \
            json.loads(y.read_text("utf-8")).get("durum") in ("YAYIMLANDI", "ZATEN_YAYINDA"):
        return makbuz                                     # eski doğrulanmış makbuzu ezme
    guvenli_yaz(y, guzel(makbuz), True)
    return makbuz


def zip_bayt(d):
    import io, zipfile
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for k in sorted(d):
            i = zipfile.ZipInfo(k, (1980, 1, 1, 0, 0, 0))
            i.compress_type, i.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(i, d[k])
    return b.getvalue()


# ───────────────────────── 13. AKIŞ ─────────────────────────
KOL_SIRASI = ("TAM_KAYIT",) + KOLLAR


def etkilesimli():
    try:
        from IPython import get_ipython
        if get_ipython() is not None and "IPKernelApp" in get_ipython().config:
            return True
    except Exception:
        pass
    return bool(sys.stdin and sys.stdin.isatty())


def sor(m):
    if not etkilesimli():
        return "H"
    try:
        return "E" if input(m).strip().upper()[:1] == "E" else "H"
    except (EOFError, RuntimeError):
        return "H"


def kok_sec(drive):
    if drive == "SOR":
        drive = sor("Kayıt Google Drive'a yapılsın mı? (E/H) ")
    if drive != "E":
        y = Path(YEREL_KOK) if Path("/content").is_dir() else Path.cwd() / "Qwen-H3-Memory-" / "TEST001"
        return y, "YEREL"
    try:
        from google.colab import drive as surucu
        surucu.mount("/content/drive")
    except Exception:
        raise Durdur("Google Drive bağlanamadı. Yerel kayda sessizce geçilmedi; DRIVE = H seçebilirsiniz.") from None
    y = Path(DRIVE_KOK)
    if not Path("/content/drive/MyDrive").is_dir():
        raise Durdur("Drive bağlı görünüyor ama Drive'ım klasörü açılamadı.")
    paylasim_denetle(y)
    print("Drive bağlı. Klasörün paylaşım listesi bu koddan denetlenemiyor; özel olduğundan emin olmak için "
          "Drive'da Qwen-H3-Memory- klasörünün paylaşımını bir kez kontrol edin.")
    return y, "DRIVE"


def paylasim_denetle(y):
    g = os.path.realpath(y)
    if ".shortcut-targets-by-id" in g or "Shareddrives" in g or ".Encrypted" in g:
        raise Durdur("Hedef klasör paylaşılan bir konuma gidiyor; yazma durduruldu.")


def kosu_bul(kok, kilit, devam, yeni):
    """(koşu, bitmiş mi) döndürür. Aynı deney kimliğinin son koşusuna bakar."""
    kok.mkdir(parents=True, exist_ok=True)
    eski = sorted(x for x in kok.iterdir() if x.is_dir() and re.fullmatch(r"K\d{4}-[0-9a-f]{8}", x.name))
    if eski and not yeni:
        k = Kosu(eski[-1], kilit)
        if k.bitmis() is not None:
            k.durum_oku()
            return k, True
        if devam:
            k.durum_oku()
            print("Yarım koşu bulundu (%s): %d parça sağlamsa korunacak." % (k.kimlik, len(k.durum["parcalar"])))
            return k, False
    n = int(eski[-1].name[1:5]) + 1 if eski else 1
    k = Kosu(kok / ("K%04d-%s" % (n, secrets.token_hex(4))), kilit)
    return k, False


def deneyi_yap(kosu, kip, tohumlar, kimlik, tepki_kaynagi=None):
    """Yalnız eksik parçaları çalıştırır."""
    burasi = Path(__file__).resolve().parent
    if not kosu.parca_saglam("baslangic"):
        d = {"yapilandirma.json": guzel({"surum": SURUM, "kip": kip, "deney_kimligi": kimlik, "kosu_kimligi": kosu.kimlik,
                                         "tohumlar": list(tohumlar), "ayar": AYAR, "esik": ESIK, "model": MODEL, "revizyon": REVIZYON}),
             "ortam.json": guzel(ortam_ozeti()), "karar_belgesi.md": PLAN_METNI.encode(),
             "baslangic.json": guzel({"zaman": simdi()})}
        for ad in KAYNAK_ACIK:
            if (burasi / ad).exists():
                d["kod/" + ad] = (burasi / ad).read_bytes()
        kosu.parca_yaz("baslangic", d)
    ortam = json.loads(kosu.oku("ortam.json"))
    if ortam != ortam_ozeti():
        raise Durdur("Yarım koşu farklı bir ortamda başlamış (%s, şimdi %s). Parçalar karıştırılmadı; "
                     "YENI_DENEY = E ile ayrı koşu açın." % (ortam, ortam_ozeti()))
    metinler = olay_sozlugu()
    if not kosu.parca_saglam("tepki"):
        t0 = time.time()
        if kip == "GERCEK_T4":
            print("GPU: %s MiB boş" % gpu_denetle().replace(" MiB", ""))
            print("Qwen yalnız 48 kısa sonuç olayını işleyecek…")
            oz, model = (tepki_kaynagi or qwen_tablosu)(metinler)
            t8 = sekiz_deger(oz["h3"], oz["kv"])
        else:
            print("PROVA: Qwen çalışmıyor; Q kolları uydurma tepkiyle yalnız yazılım yolunu sınar.")
            oz, model, t8 = {}, None, sahte_sekiz_deger()
        kosu.parca_yaz("tepki", {"ozel/tepki.npz": npz_bayt({**oz, "t8": t8}), "ozel/olaylar.json": guzel(metinler),
                                 "model.json": guzel({"model": model, "sure_s": round(time.time() - t0, 1)})})
    t8 = npz_oku(kosu.oku("ozel/tepki.npz"))["t8"]
    model = json.loads(kosu.oku("model.json"))
    for t in tohumlar:
        yasamlar = {}
        for d in DUNYALAR:
            ad, dosya = "yasam_%s_%s" % (t, d), "ozel/yasam_%s_%s.npz" % (t, d)
            if not kosu.parca_saglam(ad):
                t0 = time.time()
                p, y, sira = yasa(t, d)
                kosu.parca_yaz(ad, {dosya: npz_bayt({**{"p_" + k: v for k, v in p.items()}, **y}),
                                    "ozel/%s.json" % ad: guzel({"sira": sira, "sure_s": round(time.time() - t0, 2)})})
            z = npz_oku(kosu.oku(dosya))
            yasamlar[d] = ({k[2:]: v for k, v in z.items() if k.startswith("p_")}, {k: v for k, v in z.items() if not k.startswith("p_")})
        print("Tohum %s: yaşam tamam (A ve B)" % t, end="", flush=True)
        for kol in KOL_SIRASI:
            ad = "kol_%s_%s" % (t, kol)
            if kosu.parca_saglam(ad):
                continue
            o, dg, dosyalar = {}, {}, {}
            for d in DUNYALAR:
                o[d], dg[d], temiz, banka = kol_olc(t, d, kol, *yasamlar[d], t8)
                dosyalar["temiz_ag/%s_%s_%s.npz" % (t, d, kol)] = temiz
                dosyalar["ozel/banka_%s_%s_%s.npz" % (t, d, kol)] = npz_bayt(banka)
                dosyalar["ozel/karar_%s_%s_%s.npz" % (t, d, kol)] = npz_bayt(dg[d])
            o["persistent_pair"] = ortak_sayi(dg["A"]["dogru"], dg["B"]["dogru"])
            o["pp_once"] = ortak_sayi(dg["A"]["once"], dg["B"]["once"])
            o["pp_donuk"] = ortak_sayi(dg["A"]["donuk"], dg["B"]["donuk"])
            o["pp_guclu"] = ortak_sayi(dg["A"]["guclu"], dg["B"]["guclu"])
            dosyalar["kollar/%s_%s.json" % (t, kol)] = guzel(o)
            kosu.parca_yaz(ad, dosyalar)
            print(" ·", {**KOL_ADI, "TAM_KAYIT": "TAM KAYIT"}[kol], end="", flush=True)
        print()
    if not kosu.parca_saglam("bitis"):
        kosu.parca_yaz("bitis", {"bitis.json": guzel({"zaman": simdi()})})
    kollar = {k: {str(t): json.loads(kosu.oku("kollar/%s_%s.json" % (t, k))) for t in tohumlar} for k in KOL_SIRASI}
    sure = sum(kollar[k][str(t)][d]["sure_s"] for k in KOL_SIRASI for t in tohumlar for d in DUNYALAR) + \
        sum(json.loads(kosu.oku("ozel/yasam_%s_%s.json" % (t, d)))["sure_s"] for t in tohumlar for d in DUNYALAR)
    s = {"sema": SEMA, "surum": SURUM, "kip": kip, "deney_kimligi": kimlik, "kosu_kimligi": kosu.kimlik,
         "baslangic": json.loads(kosu.oku("baslangic.json"))["zaman"], "bitis": json.loads(kosu.oku("bitis.json"))["zaman"],
         "tohumlar": list(tohumlar), "ortam": ortam, "model": model["model"], "kollar": kollar,
         "hukum1": {k: hukum1(kollar[k], tohumlar) for k in KOL_SIRASI}, "hukum2": hukum2(kollar, tohumlar),
         "gecersizlik": butunluk(kollar, tohumlar), "maliyet": {"kucuk_ag_s": round(sure, 1), "qwen_s": model["sure_s"]}}
    if kip != "GERCEK_T4":
        s["hukum2"]["hukum"] = "DEGERLENDIRILMEDI_PROVA"
    kosu.parca_yaz("sonuc", {"TEST001.json": guzel(s), "rapor.md": rapor_metni(s).encode()})
    kosu.tamamla({"deney_kimligi": kimlik, "kosu_kimligi": kosu.kimlik, "kip": kip, "teknik_gecerli": not s["gecersizlik"]})
    return s


def indir(kosu):
    d = {k: y.read_bytes() for k, y in kosu.degismezler().items()}
    d["TAMAM.json"] = kosu.oku("TAMAM.json")
    y = kosu.d.parent / ("QHM_TEST001_kayit_%s.zip" % kosu.kimlik)
    guvenli_yaz(y, zip_bayt(d), True)
    try:
        from google.colab import files
        files.download(str(y))
    except Exception:
        pass
    print("Tam kayıt ZIP: %s" % y)


def ana(KIP="GERCEK_T4", DRIVE="SOR", GITHUB_YAYIN="SOR", SADECE_GITHUB="H", DEVAM="E", YENI_DENEY="H",
        TEMIZ_AG_YAYIN="H", kok=None, tohumlar=None, tepki_kaynagi=None, baglayici=github_bagla):
    if KIP not in ("GERCEK_T4", "PROVA_CPU"):
        raise Durdur("KIP yalnız GERCEK_T4 veya PROVA_CPU olabilir.")
    for ad, v, ok in (("DRIVE", DRIVE, "SOR E H"), ("GITHUB_YAYIN", GITHUB_YAYIN, "SOR E H"), ("SADECE_GITHUB", SADECE_GITHUB, "E H"),
                      ("DEVAM", DEVAM, "E H"), ("YENI_DENEY", YENI_DENEY, "E H"), ("TEMIZ_AG_YAYIN", TEMIZ_AG_YAYIN, "E H")):
        if v not in ok.split():
            raise Durdur("%s ayarı şunlardan biri olmalı: %s" % (ad, ok))
    gercek = KIP == "GERCEK_T4"
    tohumlar = tuple(tohumlar or (KILITLI_TOHUMLAR if gercek else PROVA_TOHUMLARI))
    if gercek and tohumlar != KILITLI_TOHUMLAR or not gercek and set(tohumlar) & set(KILITLI_TOHUMLAR):
        raise Durdur("Kilitli tohumlar yalnız gerçek koşuda ve eksiksiz kullanılabilir.")
    if SADECE_GITHUB == "E" and not gercek:
        raise Durdur("Prova yayımlanamaz.")
    kok, yer = (Path(kok), "YEREL") if kok else kok_sec(DRIVE)
    kimlik = deney_kimligi(KIP, tohumlar)
    kilit = Kilit(kok).al()
    try:
        dizin = kok / ("gercek" if gercek else "prova") / kimlik
        if SADECE_GITHUB == "E" and not any(dizin.glob("K*/TAMAM.json")):
            raise Durdur("Yayımlanacak bitmiş koşu bulunamadı. Bu seçenek yeni deney başlatmaz.")
        kosu, bitti = kosu_bul(dizin, kilit, DEVAM == "E", YENI_DENEY == "E" and SADECE_GITHUB != "E")
        if SADECE_GITHUB == "E" and not bitti:            # son koşu yarımsa en son bitmiş olanı al
            kosu = Kosu(sorted(dizin.glob("K*/TAMAM.json"))[-1].parent, kilit)
            kosu.bitmis()
            bitti = True
        if gercek and not bitti and tepki_kaynagi is None and "tepki" not in kosu.durum["parcalar"]:
            gpu_denetle()                                 # klasör açılmadan önce
        oturum = kosu.d / "oturum.json"
        gecmis = json.loads(oturum.read_text("utf-8")) if oturum.exists() else []
        guvenli_yaz(oturum, guzel(gecmis + [{"zaman": simdi(), "pid": os.getpid(), "bitmis": bitti}]), True)
        if bitti:
            print("Bitmiş koşu bulundu ve doğrulandı (%s). Model indirilmedi, eğitim tekrarlanmadı." % kosu.kimlik)
            s = json.loads(kosu.oku("TEST001.json"))
        else:
            s = deneyi_yap(kosu, KIP, tohumlar, kimlik, tepki_kaynagi)
        if SADECE_GITHUB != "E":
            goster(s, kosu)
        makbuz = {"durum": "YAYIN_YOK (prova)" if not gercek else "YAYIN_YOK (teknik geçersiz)"}
        if gercek and not s["gecersizlik"]:
            try:
                makbuz = yayinla(kosu, TEMIZ_AG_YAYIN == "E", "E" if SADECE_GITHUB == "E" else GITHUB_YAYIN, baglayici)
            except Durdur as h:
                makbuz = {"durum": "PAKET_HATASI"}
                print("Açık paket hazırlanamadı: %s Deney kaydı sağlam." % h)
        h1 = [s["hukum1"][k]["hukum"] for k in ("TAM_KAYIT", "YENI_AG")]
        print("\nTest hükmü : yeni ağ tam kayıtla %s, kısıtlı rastgele kayıtla %s · Qwen rolü %s" % (*h1, s["hukum2"]["hukum"]) if not s["gecersizlik"] else "\nTest hükmü : TEKNİK GEÇERSİZ")
        print("Kayıt      : %s · %s" % ("Drive" if yer == "DRIVE" else "yerel", kosu.d))
        print("GitHub     : %s" % makbuz["durum"] + (" · " + makbuz["url"] if makbuz.get("url") else ""))
        if yer == "YEREL" and SADECE_GITHUB != "E":
            indir(kosu)
        return {"sonuc": s, "makbuz": makbuz, "dizin": str(kosu.d)}
    finally:
        kilit.birak()


# ───────────────────────── 14. DEFTER ÜRETİMİ ─────────────────────────
def defter_uret(dosyalar):
    """Defteri tek kanonik kaynaktan üretir. Kod düz metin olarak gömülür ve özeti denetlenir."""
    P = "#" + "@param "
    ayar = [("KIP", "GERCEK_T4", ["GERCEK_T4", "PROVA_CPU"]), ("DRIVE", "SOR", ["SOR", "E", "H"]),
            ("GITHUB_YAYIN", "SOR", ["SOR", "E", "H"]), ("SADECE_GITHUB", "H", ["H", "E"]), ("DEVAM", "E", ["E", "H"]),
            ("YENI_DENEY", "H", ["H", "E"]), ("TEMIZ_AG_YAYIN", "H", ["H", "E"])]
    k = ["#" + "@title QHM TEST001 | T4 seçin, bu hücreyi çalıştırın"]
    k += ['%s = "%s" %s%s' % (a, v, P, json.dumps(s)) for a, v, s in ayar]
    k += ["", "# Aşağısı deneyin tam kaynağıdır; elle değiştirmeyin.", "_D = {}"]
    for ad in (DOSYA_PY, DOSYA_TEST, DOSYA_REQ, DOSYA_OKU):
        m = dosyalar[ad]
        if "'" * 3 in m or not m.endswith("\n"):
            raise Durdur("Kaynak deftere gömülemedi: " + ad)
        k.append("_D[%r] = r%s" % (ad, "'" * 3 + m + "'" * 3))
    k += ["_OZET = " + json.dumps({ad: sha(dosyalar[ad].encode()) for ad in (DOSYA_PY, DOSYA_TEST, DOSYA_REQ, DOSYA_OKU)}),
          "import hashlib, importlib.util, pathlib",
          "for _a, _m in _D.items():",
          "    assert hashlib.sha256(_m.encode()).hexdigest() == _OZET[_a], 'Gömülü kaynak değişmiş: ' + _a",
          "_y = pathlib.Path('/content' if pathlib.Path('/content').is_dir() else '.').resolve() / ('qhm_kod_' + _OZET['%s'][:12])" % DOSYA_PY,
          "_y.mkdir(exist_ok=True)",
          "for _a, _m in _D.items():",
          "    (_y / _a).write_bytes(_m.encode())",
          "_s = importlib.util.spec_from_file_location('qhm_test001', _y / '%s')" % DOSYA_PY,
          "qhm = importlib.util.module_from_spec(_s); _s.loader.exec_module(qhm)",
          "(_y / qhm.DOSYA_PLAN).write_bytes(qhm.PLAN_METNI.encode())",
          "(_y / qhm.DOSYA_NB).write_bytes(qhm.defter_uret(_D).encode())",
          "try:",
          "    _r = qhm.ana(KIP, DRIVE, GITHUB_YAYIN, SADECE_GITHUB, DEVAM, YENI_DENEY, TEMIZ_AG_YAYIN)",
          "except qhm.Durdur as _h:",
          "    print('\\nDURDU:', _h)"]
    satirla = lambda m: m.splitlines(True)
    defter = {"cells": [
        {"cell_type": "markdown", "id": "aciklama", "metadata": {}, "source": satirla(
            "# QHM TEST001\n\nSıfırdan başlayan küçük bir ağ, zaman içindeki bağı kendi ağırlıklarında öğrenebiliyor mu? "
            "Qwen'in yalnız sonuç olayına verdiği tepki buna yardım ediyor mu?\n\n"
            "Çalışma zamanı > Çalışma zamanı türünü değiştir > **T4 GPU**, sonra tek hücreyi çalıştırın.")},
        {"cell_type": "code", "execution_count": None, "id": "test001", "metadata": {"cellView": "form"}, "outputs": [],
         "source": satirla("\n".join(k))}],
        "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4", "provenance": []},
                     "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
        "nbformat": 4, "nbformat_minor": 5}
    return json.dumps(defter, ensure_ascii=False, indent=1) + "\n"


def komut():
    if len(sys.argv) == 4 and sys.argv[1] == "--alt-qwen":
        return qwen_alt_surec(sys.argv[2], sys.argv[3])
    a = argparse.ArgumentParser(description="QHM TEST001")
    a.add_argument("--kip", default="GERCEK_T4", choices=["GERCEK_T4", "PROVA_CPU"])
    for ad, v in (("drive", "SOR"), ("github", "SOR"), ("sadece-github", "H"), ("devam", "E"), ("yeni-deney", "H"), ("temiz-ag-yayin", "H")):
        a.add_argument("--" + ad, default=v)
    a.add_argument("--kok", default=None, help="kayıt kökü (isteğe bağlı)")
    o = a.parse_args()
    ana(o.kip, o.drive, o.github, o.sadece_github, o.devam, o.yeni_deney, o.temiz_ag_yayin, kok=o.kok)


if __name__ == "__main__":
    try:
        komut()
    except Durdur as _h:
        print("\nDURDU: %s" % _h)
        sys.exit(2)

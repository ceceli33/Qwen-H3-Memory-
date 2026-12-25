# -*- coding: utf-8 -*-
"""QHM TEST003 REV1 | Qwen-H3-Memory- | Proje sahibi: Mustafa Akbaş

TEST002'deki uzun gecikme kaybını açıklayan mekanizma deneyi. Yeni eğitim, yeni öğrenci ve Qwen yoktur.
Altı donuk YENI_AG ağı, doğrulanmış TEST002 arşivinden salt okunur açılır; yalnız CPU ve NumPy kullanılır.
Özgün TEST001 ve TEST002 kodu arşivin kod/ klasöründen, özeti doğrulanarak geçici bir kopyadan yüklenir.
"""
import os
for _d in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_d, "1")
import csv, hashlib, importlib.util, io, json, platform, re, shutil, sys, tempfile, time, zipfile
from pathlib import Path
import numpy as np

# ───────────────────────── 1. SABİTLER ─────────────────────────
SURUM, SEMA = "TEST003-REV1", 3
KOK_ADI = "Qwen-H3-Memory-"
T2_DENEY, T2_KOSU = "58edbad9bb9584b1", "K0001-e50fe246"
T2_TAMAM_SHA = "34a31a9b5751f34e2647089fb34cde61ed67e61c2e548d5e8872ed1f81f6290b"
T2_KOD_SHA = "a34bcbaed26771539b3dc64962d6a85b5e848f9a3d1b9a40d8bf64e7fceab409"
TOHUMLAR, DUNYALAR, ONCELIK = (431, 719, 1013), ("A", "B"), "1013_B"
UZUNLUKLAR = (2, 3, 4, 5, 6)
BLOK, KAT, SONDA_GENISLIK, LAMLAR = 4096, 5, 128, (1e-6, 1e-4, 1e-2)
GURULTU, KAZANC, PUAN_TOL, AGIRLIK_TOL = (0.05, 0.2), (2, 4, 8), 1e-9, 1e-6
KURAL = {"kayip": 5, "sonda_kontrol": 60, "daralma": 0.5, "mudahale": 20, "sonda_basarili": 80, "tasima_farki": 15, "karar_zayif": 60,
         "son_duyarli": 90, "erken_etkisiz": 10, "icerik": 20, "sira": 10, "uzunluk": 10, "gerileme": 5}
HIPOTEZ = ("bilgi_zayiflamasi", "kodlama_degisimi", "son_guncelleme_veya_cikis", "son_isarete_bagimlilik", "icerik_ve_uzunluk", "pekistirme_etkisi")
HIPOTEZ_ADI = dict(zip(HIPOTEZ, ("Geçişler boyunca bilgi zayıflaması", "Kodlama değişimi (bilgi duruyor, biçimi değişiyor)", "Son güncelleme veya çıkış ağırlıkları",
                                 "Son işarete bağımlılık (davranış betimi)", "Devamın içeriği ve uzunluk", "Pekiştirme sırasında kısa eğitime uyum")))
HUKUM_ADI = {"DESTEKLENDI": "desteklendi", "KISMI": "kısmi", "OLASI": "olası", "DESTEKLENMEDI": "desteklenmedi", "KAYIP_YOK": "uygulanmaz, belirgin kayıp yok",
             "CIKIS_AGIRLIKLARI": "çıkış ağırlıkları incelenmeli", "SON_GUNCELLEME": "son güncelleme incelenmeli", "BELIRSIZ": "BELİRSİZ", "GOZLENDI": "gözlendi",
             "GOZLENMEDI": "gözlenmedi", "IKISI_BIRLIKTE": "içerik ve uzunluk birlikte", "ICERIK": "içerik", "UZUNLUK": "uzunluk",
             "KISA_EGITIME_UYUM_OLASI": "kısa eğitime uyum olası", "DOGRULANAMADI": "doğrulanamadı"}
# TEST002 raporu ve bağımsız ön kontrol: ortak doğru sayıları ve iki basamaklı yüzdeler
BEKLENEN = {"uzun_ortak": {431: 491, 719: 481, 1013: 364}, "eski": 384,
            "ortak4": {431: 100.0, 719: 99.66, 1013: 93.26}, "ortak6": {431: 91.19, 719: 86.69, 1013: 47.63},
            "oncelik": {"dogru6": 50.13, "ihtiyac6": 0.27, "ilk6": 0.27, "son6": 99.73, "ihtiyac4": 86.52, "ilk4": 86.52, "son4": 93.55}}
SORU = "Drive’a kaydedilsin mi? (E/H) "


class Durdur(RuntimeError):
    """Kullanıcıya açık Türkçe iletiyle duran denetimli hata."""


def sha(b):
    return hashlib.sha256(b).hexdigest()


def guzel(o):
    return (json.dumps(o, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode()


def rng3(*k):
    return np.random.default_rng([2003] + [int(x) for x in k])


PLAN_METNI = r"""# QHM TEST003 deney planı

Mekanizma ölçümleri gerçek ağlarda yapılmadan önce kilitlendi. Metin kodun içindedir ve deney kimliğine girer. Koşu, planı ve kuralları ilk ölçümden önce diske yazar.

## Soru

TEST002'de YENI_AG, nötr işaret sayısı dörtten altıya çıkınca doğruluk kaybediyor. En ağır kayıp 1013-B'de. Kaybolan bilgi mi, bilginin biçimi mi, son karar mı? Amaç yüzdeyi yükseltmek değil, kaybın basamağını bulmaktır. 1013-B başarısızlığı görüldükten sonra seçildi; bu yüzden sonuç keşifseldir.

Kaynak: TEST002 `58edbad9bb9584b1/K0001-e50fe246`, salt okunur. Yeni eğitim, yeni öğrenci, Qwen ve GPU yoktur.

## Tanımlar

n ihtiyaç, i ilk X/Y, s son X/Y. A'da doğru kapı n XOR i XOR s, B'de tersi. Son işaretten önce gereken en küçük bilgi p = n XOR i. Bu formül yalnız değerlendirme ve eşlemede kullanılır; ağın girdisine girmez.

Evren: 2, 3, 4, 5 ve 6 nötr işaretli bütün ara diziler ve sekiz birleşim. 7 ve 8 işaret için uzunluk başına sabit tohumlu 256 farklı ara dizi x 8 (keşif). Eşlenmiş çiftler (ara dizi, n, i, s) anahtarıyla bulunur.

## Başlangıç denetimi

Eski görev 384/384; uzun panel ortak doğru 491, 481, 364; dört ve altı ara tam taraması ile 1013-B çevirme oranları görev belgesindeki iki basamaklı değerlerle aynı olmalı. Tarama, özgün ileri geçişle 1e-9 içinde aynı puanı vermeli. Uyuşmazsa tani.json yazılır ve mekanizma hükmü verilmez.

## Ölçümler

**Önek.** 256 dört işaretlik önek x 16 devam. Kararın dört, beş ve altı işarette ne zaman döndüğü; son iki işaretin kimliği, sırası ve tekrarı; aynı işaret sayılarıyla farklı sıra.

**A. Bilgi.** Durum uzaklıkları her adımda. n, i ve p için ridge sonda; p için sabit rastgele 128 tanh özellikli eğrisel sonda. Beş sabit kat; grup, dört ve üstü uzunlukta ortak dört işaretlik önek, kısalarda ara dizinin tamamı. Ölçekleme eğitim katında, düzenlileştirme (1e-6, 1e-4, 1e-2) eğitim katı içindeki üçlü gruplu bölmede seçilir. Sıfır nötr işarette tek grup olduğundan sonda kurulmaz. Dört aradan taşınan dondurulmuş okuyucu, altıda yeniden öğrenilenle karşılaştırılır. Denetimler: rastgele etiket, eklenmiş bilinen sinyal, durum ölçeğinin 0,05 ve 0,2 katı gürültü. Son işaretten sonra doğru kapının okunabilirliği ayrıca ölçülür.

**B. Geçişler.** Altı aralı aynı girdide: normal, yalnız 5'i, yalnız 6'yı, ikisini atla, dört ara sonrası durumu geri yerleştir, kendine nakil, erken sıfırlama. Tam evrende yalnız 5'i ve yalnız 6'yı atlamak aynı beş aralı kümeyi verir; toplamların eşit çıkması bulgu sayılmaz. İki atlama ile geri yerleştirme aynı işlemdir.

**B, ek denetim.** Kodlama kaymasını sınamak için p etiketi kullanmadan, yalnız öteki öneklerden: ortalama kaymayı düzeltme, eş normlu rastgele kayma, altıncı ara durumunu dördüncü ara durumuna çeviren doğrusal eşleme. Eşleme, dördüncü ara durumundan öğrendiği için p'yi dolaylı taşır.

**C. Son işaret.** Aynı durumdan X ve Y sonları. Karşı p (yalnız ihtiyaç çevrili) ve aynı p (ihtiyaç ve ilk birlikte çevrili) vericilerle tam durum nakli. Yalnız eğitim katından iki p yönü: sonda ağırlığı ve sınıf farkı. Bu yöndeki izdüşümün nakli; denetimler eş normlu dik rastgele yön, aynı p vericisi, sıfır müdahale. Ek olarak ağın kendi p bileşeni 2, 4 ve 8 kat büyütülür; doğru etiket kullanılmaz. Kurtarılan yanlışlar ve bozulan doğrular ayrı sayılır.

**D. Pekiştirme.** Altı ağın hepsinde özgün kodla T1, banka ve 300 güncelleme kopyada yeniden kurulur. T1 özeti, yaşam kayıtları, banka, öğrenme eğrisi ve son ağ kayıtla eşleşmeli (ağırlık farkı en çok 1e-6). Eşleşmezse o ağ için D doğrulanamadı yazılır. 0, 25, 75, 150 ve 300. adımda doğruluk, p sondası, ihtiyaç çiftleri ve eski beceri ölçülür. Hiçbir ara adım yeni öğrenci sayılmaz.

## Hüküm kuralları

Bütün eşikler yüzde puandır. Dört aradan altı araya kayıp 5 puandan azsa hüküm verilmez.

| Hipotez | Kural |
|---|---|
| Bilgi zayıflaması | altıda iki sonda da en çok %60, ihtiyaç çifti uzaklığı 4'ten 6'ya en çok 0,5 katı, iki atlama en az 20 puan kazandırıyor: desteklendi. Sonda veya uzaklık koşullarından yalnız biri: kısmi |
| Kodlama değişimi | altıda yeniden öğrenilen en az %80 ve taşınandan en az 15 puan iyi; ayrıca doğrusal geri çevirme en az 20 puan kazandırıyor: desteklendi. Biri: olası |
| Son güncelleme veya çıkış | önce p en az %80, karar en çok %60. Sonra doğru kapı doğrusal en az %80 okunuyorsa çıkış; iki sonda da %80 altındaysa son güncelleme; yoksa belirsiz |
| Son işarete bağımlılık | altıda son işaret çiftlerinin en az %90'ında, ihtiyaç çiftlerinin en çok %10'unda karar değişiyor. Yalnız betimdir |
| İçerik ve uzunluk | içerik: 16 devamın aralığı en az 20 veya sıra farkı en az 10 puan. Uzunluk: en iyi devam bile dört aradan en az 10 puan düşük |
| Pekiştirme | 0'dan 300'e altı arada en az 5 puan gerileme ve üç arada en az 5 puan artış: kısa eğitime uyum olası. Yalnız gerileme: belirsiz |

Birincil karşılaştırma 1013-B'de dört ve altı ara arasında p okunabilirliği, ihtiyaç çiftlerinde doğru karar ve geçiş müdahalesidir. Öteki beş ağ aynı kurallarla yanında verilir. Bir açıklama ötekini dışlamak zorunda değildir.

Tam evren sayımlarına örnekleme hatası eklenmez. 7-8 işarette ara dizi grupları 2.000 kez yeniden örneklenir. Üç köken ayrı gösterilir.

## Kurallar nasıl hazırlandı

Kod ve eşikler TEST002'nin prova ağlarında (9001, 9002, 9003) geliştirildi. Kilitli ağlarda kilitten önce yalnız başlangıç denetimi yapıldı; bu sayılar görev belgesinde zaten vardı. Prova ağlarında p altı arada tam okunuyordu; bunu görmek eşikleri kolaylaştırmak için kullanılmadı. Aynı küme sonucunu verdiği görülen "her adımı tek tek atla" ölçümü çıkarıldı; kodlama kayması denetimleri ve p büyütme eklendi.
"""


# ───────────────────────── 2. EVREN: BÜTÜN ARA DİZİLER, ANAHTARLI ─────────────────────────
# Bir örneğin anahtarı (uzunluk L, ara dizi no, n, i, s). Ara dizi no, dört nötr işaretin dörtlük tabandaki sırasıdır;
# bu yüzden no // 4^(L-4), dizinin dört işaretlik önekidir. n, i, s ve p yalnız değerlendirmede kullanılır; ağ görmez.
def hedef(n, i, s, dunya):
    """Değerlendirici tanımı: doğru kapı. p = n^i son işaretten önce gereken en küçük bilgidir."""
    k = np.asarray(n) ^ np.asarray(i) ^ np.asarray(s)
    return k if dunya == "A" else 1 - k


def ara_rakamlari(no, L):
    no = np.asarray(no)
    return np.stack([(no // 4 ** (L - 1 - j)) % 4 for j in range(L)], -1)


class Ag:
    """Donuk temiz ağ ve o kökenin işaret eşlemesi. Yalnız gözlemle ilerler."""

    def __init__(self, t2, p, tohum):
        self.p, self.adim_ = {k: np.asarray(v, np.float64) for k, v in p.items()}, t2.t1.ag_adim
        self.X, self.Y, self.ara = t2.isaretler(tohum)
        self.ihtiyac = t2.IHTIYAC_ISARETI

    def adim(self, h, isaret):
        cikti = np.empty_like(h)
        for b in range(0, len(h), BLOK):                     # küçük bloklar
            cikti[b:b + BLOK] = self.adim_(self.p, h[b:b + BLOK], isaret[b:b + BLOK])[0]
        return cikti

    def marj(self, h):
        q = h @ self.p["Va"] + self.p["ba"]
        return q[:, 1] - q[:, 0]

    def son(self, h, s):
        """Son X (s=0) veya Y (s=1) sonrası durum."""
        return self.adim(h, np.where(np.broadcast_to(s, len(h)) == 0, self.X, self.Y))

    def bas(self):
        """(n, i) sonrası dört durum. Sıra: n*2 + i."""
        n, i = np.array([0, 0, 1, 1]), np.array([0, 1, 0, 1])
        h = self.adim(np.zeros((4, self.p["bz"].size)), np.where(n == 0, *self.ihtiyac))
        return self.adim(h, np.where(i == 0, self.X, self.Y))

    def agac(self, L):
        """S[k]: k nötr adım sonrası bütün durumlar; satır = ara_no*4 + n*2 + i."""
        S = [self.bas()]
        for k in range(L):
            h = S[-1].reshape(4 ** k, 4, -1)
            h = np.repeat(h, 4, 0).reshape(-1, h.shape[-1])
            S.append(self.adim(h, self.ara[np.repeat(np.tile(np.arange(4), 4 ** k), 4)]))
        return S

    def oynat(self, no, L, n, i, s, durum=False):
        """Tek tek diziler; 7-8 gibi örneklenen uzunluklar için."""
        r = ara_rakamlari(no, L)
        h = self.bas()[np.asarray(n) * 2 + np.asarray(i)]
        for j in range(L):
            h = self.adim(h, self.ara[r[:, j]])
        c = self.marj(self.son(h, s))
        return (c, h) if durum else c


def tablo_kur(ag, S, L):
    """Uzunluk L evreninin anahtarlı tablosu: ara_no, n, i, s, marj."""
    h, m = S[L], len(S[L])
    f = np.stack([ag.marj(ag.son(h, s)) for s in (0, 1)], 1).reshape(-1)
    j = np.repeat(np.arange(m), 2)
    return {"ara": j // 4, "n": (j % 4) // 2, "i": j % 2, "s": np.tile([0, 1], m), "marj": f}


def es_bul(T, eksen):
    """Eşlenmiş çift: eksendeki bitleri çevrilmiş satırın yeri. Anahtarla bulunur; satır sırası önemsizdir."""
    kod = lambda a: T["ara"] * 8 + (T["n"] ^ ("n" in a)) * 4 + (T["i"] ^ ("i" in a)) * 2 + (T["s"] ^ ("s" in a))
    k, e = kod(""), kod(eksen)
    sira = np.argsort(k, kind="stable")
    yer = sira[np.minimum(np.searchsorted(k[sira], e), len(k) - 1)]
    if len(np.unique(k)) != len(k) or not (k[yer] == e).all():
        raise Durdur("Eşlenmiş çiftler eksik veya yinelenmiş.")
    return yer


def pay(v):
    v = np.asarray(v, bool)
    return [int(v.sum()), int(v.size)]


def yuzde(p):
    return 100.0 * p[0] / p[1] if p[1] else float("nan")


def olcumler(T, dunya):
    """Bir ağ, bir uzunluk. Bütün oranlar [pay, payda]."""
    y, karar = hedef(T["n"], T["i"], T["s"], dunya), (T["marj"] > 0).astype(int)
    d, z = karar == y, np.where(y == 1, 1.0, -1.0)
    o = {"dogru": pay(d), "dengeli_yuzde": round(50.0 * (d[y == 0].mean() + d[y == 1].mean()), 4),
         "marj_dogru_yon": round(float((T["marj"] * z).mean()), 6), "log_kaybi": round(float(np.logaddexp(0, -T["marj"] * z).mean()), 6),
         "son_kopyalama": pay(karar == T["s"]), "son_tersleme": pay(karar != T["s"])}
    for ad, eks in (("ihtiyac", "n"), ("ilk", "i"), ("son", "s"), ("ihtiyac_ve_ilk", "ni")):
        e = es_bul(T, eks)
        tek = np.arange(len(e)) < e                          # her çift bir kez
        o["cift_" + ad] = {"karar_degisen": pay((karar != karar[e])[tek]), "ikisi_de_dogru": pay((d & d[e])[tek]),
                           "marj_farki": round(float(np.abs(T["marj"] - T["marj"][e])[tek].mean()), 6)}
    return o


# ───────────────────────── 3. ORTAK ÖNEK 4 → 5 → 6 ─────────────────────────
def onek_analizi(D, dunya):
    """D[L]: [ara_no, n*2+i, s] doğruluk dizisi. Aynı önek, aynı n, i, s; yalnız devam değişir."""
    d4 = np.broadcast_to(D[4][:, None, None], (256, 4, 4, 4, 2))
    d5 = np.broadcast_to(D[5].reshape(256, 4, 1, 4, 2), (256, 4, 4, 4, 2))
    d6 = D[6].reshape(256, 4, 4, 4, 2)
    o = {"gecis": {"%d%d%d" % (a, b, c): int(((d4 == a) & (d5 == b) & (d6 == c)).sum()) for a in (0, 1) for b in (0, 1) for c in (0, 1)}}
    o["devam_dogru"] = [[pay(d6[:, a, b]) for b in range(4)] for a in range(4)]
    o["devam5_dogru"] = [pay(D[5].reshape(256, 4, 4, 2)[:, a]) for a in range(4)]
    y = np.array([[yuzde(x) for x in s] for s in o["devam_dogru"]])
    o["devam_araligi"] = round(float(y.max() - y.min()), 4)
    o["en_dusuk_dususu"] = round(float(yuzde(pay(D[4])) - y.max()), 4)      # en iyi devam bile dört aradan ne kadar düşük
    a, b = np.triu_indices(4, 1)
    o["sira_farki_en_buyuk"] = round(float(np.abs(y[a, b] - y[b, a]).max()), 4)
    o["sira_karari_degisen"] = pay(np.concatenate([(d6[:, j, k] != d6[:, k, j]).ravel() for j, k in zip(a, b)]))
    o["ayni_iki_isaret"], o["farkli_iki_isaret"] = pay(np.stack([d6[:, j, j] for j in range(4)])), \
        pay(np.stack([d6[:, j, k] for j in range(4) for k in range(4) if j != k]))
    # aynı işaret sayıları, farklı sıra: bütün altılı ara diziler
    r = ara_rakamlari(np.arange(4096), 6)
    sayi = np.stack([(r == k).sum(1) for k in range(4)], 1) @ np.array([343, 49, 7, 1])
    g = D[6].mean((1, 2)) * 100
    ic = np.array([[g[sayi == u].min(), g[sayi == u].max(), (sayi == u).sum()] for u in np.unique(sayi)])
    cok = ic[:, 2] > 1
    ort = np.array([g[sayi == u].mean() for u in np.unique(sayi)])[np.searchsorted(np.unique(sayi), sayi)]
    o["ayni_sayim"] = {"kume": int(cok.sum()), "ortalama_acikik": round(float((ic[cok, 1] - ic[cok, 0]).mean()), 4),
                       "sira_payi": round(float(((g - ort) ** 2).mean() / max(g.var(), 1e-12)), 6)}
    return o


# ───────────────────────── 4. DURUM MESAFESİ VE SONDALAR (A) ─────────────────────────
def mesafeler(ag, S, sonra):
    """Aynı ara dizi ve tek değişen erken işaret: iki durumun uzaklığı, her nötr adımda."""
    o = {"ihtiyac": [], "ilk": [], "ihtiyac_ve_ilk": [], "genel": []}
    for h in S + [sonra]:
        x = h.reshape(-1, 4, h.shape[-1])
        for ad, c in (("ihtiyac", ((0, 2), (1, 3))), ("ilk", ((0, 1), (2, 3))), ("ihtiyac_ve_ilk", ((0, 3), (1, 2)))):
            o[ad].append(round(float(np.mean([np.median(np.linalg.norm(x[:, a] - x[:, b], axis=1)) for a, b in c])), 6))
        o["genel"].append(round(float(np.sqrt(((h - h.mean(0)) ** 2).sum(1).mean())), 6))
    # işarete göre tek adım daralması: |Δh sonra| / |Δh önce|, dördüncü adımdan sonra
    a, b = S[4].reshape(256, 4, -1), S[5].reshape(256, 4, 4, -1)
    once = np.linalg.norm(a[:, (0, 1)] - a[:, (2, 3)], axis=-1)
    son = np.linalg.norm(b[:, :, (0, 1)] - b[:, :, (2, 3)], axis=-1)
    o["isaret_daralma"] = [round(float(np.median(son[:, k] / np.maximum(once, 1e-300))), 6) for k in range(4)]
    return o


def kat_no(ara, L):
    """Sabit grup katı. L >= 4: ortak dört işaretlik önek. L < 4: ara dizinin tamamı."""
    g = ara // 4 ** (L - 4) if L >= 4 else ara
    m = 4 ** min(L, 4)
    return rng3(1, min(L, 4)).permutation(m)[g] % KAT, g


def ozellik(X, egt, dogrusal):
    mu, sd = X[egt].mean(0), X[egt].std(0)
    sd = np.where(sd > 1e-12, sd, 1.0)
    if dogrusal:
        return lambda Z: np.c_[(Z - mu) / sd, np.ones(len(Z))]
    r = rng3(2)
    W, b = r.normal(size=(X.shape[1], SONDA_GENISLIK)) / np.sqrt(X.shape[1]), r.uniform(-1, 1, SONDA_GENISLIK)
    return lambda Z: np.c_[np.tanh((Z - mu) / sd @ W + b), np.ones(len(Z))]


def ridge(F, y, lam):
    A = F.T @ F
    return np.linalg.solve(A + lam * len(F) * np.eye(len(A)), F.T @ y)


def lam_sec(F, y, g, r_no):
    """Düzenlileştirme yalnız eğitim katı içindeki gruplu iç bölmede seçilir."""
    u = np.unique(g)
    ic = dict(zip(u.tolist(), (rng3(3, r_no).permutation(len(u)) % 3).tolist()))
    c = np.array([ic[x] for x in g.tolist()])
    if len(u) < 3:
        return LAMLAR[1]
    puan = [sum(float(((F[c == k] @ ridge(F[c != k], y[c != k], l) > 0) == (y[c == k] > 0)).sum()) for k in range(3)) for l in LAMLAR]
    return LAMLAR[int(np.argmax(puan))]


def sonda(X, y01, kat, grup, dogrusal=True, tasi=()):
    """Gruplu çapraz tahmin. tasi: [(X2, y2, kat2)] dondurulmuş okuyucunun başka uzunlukta denenmesi."""
    y, dogru = np.where(np.asarray(y01) == 1, 1.0, -1.0), np.zeros(len(X), bool)
    diger = [np.zeros(len(t[0]), bool) for t in tasi]
    for k in np.unique(kat):
        e = kat != k
        f = ozellik(X, e, dogrusal)
        F = f(X[e])
        w = ridge(F, y[e], lam_sec(F, y[e], grup[e], int(k)))
        dogru[~e] = (f(X[~e]) @ w > 0) == (y[~e] > 0)
        for d, (X2, y2, k2) in zip(diger, tasi):
            j = k2 == k
            d[j] = (f(X2[j]) @ w > 0) == (np.asarray(y2)[j] == 1)
    return (pay(dogru), [pay(d) for d in diger]) if tasi else pay(dogru)


def etiketler(L):
    j = np.arange(4 ** L * 4)
    n, i = (j % 4) // 2, j % 2
    return j // 4, n, i, n ^ i


def sondalar(ag, S, dunya, tablolar):
    o = {"durum": {}, "sonra": {}}
    for L in range(1, 7):                                    # L=0'da tek grup vardır; gruplu sınama kurulamaz
        ara, n, i, p = etiketler(L)
        kat, g = kat_no(ara, L)
        X, v = S[L], {}
        v["n"], v["i"] = sonda(X, n, kat, g), sonda(X, i, kat, g)
        v["p"], v["p_egrisel"] = sonda(X, p, kat, g), sonda(X, p, kat, g, False)
        sd = float(X.std(0).mean())
        for a in GURULTU:
            v["p_gurultu_%g" % a] = sonda(X + rng3(4, L, int(a * 1000)).normal(size=X.shape) * a * sd, p, kat, g)
        ry = rng3(5, L).integers(0, 2, len(X))
        yon = rng3(6).normal(size=X.shape[1])
        v["karisik_etiket"], v["karisik_etiket_egrisel"] = sonda(X, ry, kat, g), sonda(X, ry, kat, g, False)
        v["sentetik"] = sonda(X + np.outer(np.where(ry == 1, 1, -1), yon / np.linalg.norm(yon)) * sd * 7, ry, kat, g)
        o["durum"][str(L)] = v
    P = {L: (S[L], etiketler(L)[3], kat_no(etiketler(L)[0], L)[0]) for L in (4, 5, 6)}
    ara, _, _, p4 = etiketler(4)
    k4, g4 = kat_no(ara, 4)
    for ad, dog in (("dogrusal", True), ("egrisel", False)):
        o["tasima_4ten_" + ad] = dict(zip(("5", "6"), sonda(S[4], p4, k4, g4, dog, (P[5], P[6]))[1]))
    for L in (4, 5, 6):                                      # son işaretten sonra doğru kapı durumda okunuyor mu?
        ara, n, i, _ = etiketler(L)
        kat, g = kat_no(ara, L)
        H = np.concatenate([ag.son(S[L], s) for s in (0, 1)])
        y = np.concatenate([hedef(n, i, s, dunya) for s in (0, 1)])
        K, G = np.tile(kat, 2), np.tile(g, 2)
        o["sonra"][str(L)] = {"dogrusal": sonda(H, y, K, G), "egrisel": sonda(H, y, K, G, False), "agin_karari": tablolar[L]["dogru"]}
    return o


# ───────────────────────── 5. GEÇİŞ MÜDAHALELERİ (B) ─────────────────────────
def gecis_mudahaleleri(ag, S, dunya):
    """Altı aralı bütün diziler. Atlanan adımda durum aynen taşınır; bu, diziyi o kadar kısaltmakla aynıdır.
    Tam evrende yalnız 5'i ve yalnız 6'yı atlamak aynı beş aralı kümeyi verir; toplam doğrulukları eşit olmak zorundadır."""
    ara, n, i, _ = etiketler(6)
    r, baz = ara_rakamlari(ara, 6), S[4][(ara // 16) * 4 + n * 2 + i]

    def yurut(h, *isaret):
        for k in isaret:
            h = ag.adim(h, ag.ara[r[:, k]])
        return h
    kosul = {"normal": yurut(baz, 4, 5), "yalniz_5_atla": yurut(baz, 5), "yalniz_6_atla": yurut(baz, 4), "ikisini_atla": baz.copy()}
    h = yurut(baz, 4, 5)
    kendi, geri = h.copy(), h.copy()
    kendi[:] = h                                             # aynı durumun kendisine nakli
    geri[:] = baz                                            # son işaretten hemen önce dört ara sonrası durum
    kosul.update(kendine_nakil=kendi, geri_yerlestir=geri, erken_sifirla=yurut(np.zeros_like(h), 0, 1, 2, 3, 4, 5))
    # Kodlama kayması (ek denetim): etiket kullanmadan, yalnız öteki öneklerden öğrenilen düzeltme
    kat, D = kat_no(ara, 6)[0], rng3(8).normal(size=h.shape)
    kay, cev = np.zeros_like(h), np.zeros_like(h)
    for k in range(KAT):
        e, t = kat != k, kat == k
        kay[t] = baz[e].mean(0) - h[e].mean(0)
        f = ozellik(h, e, True)
        cev[t] = f(h[t]) @ ridge(f(h[e]), baz[e], LAMLAR[1])
    kosul.update(ortalama_kayma=h + kay, ortalama_kayma_rastgele=h + D * np.linalg.norm(kay, axis=1, keepdims=True) / np.linalg.norm(D, axis=1, keepdims=True),
                 dogrusal_geri_cevirme=cev)
    F = {k: np.stack([ag.marj(ag.son(v, s)) for s in (0, 1)], 1) for k, v in kosul.items()}
    y = np.stack([hedef(n, i, s, dunya) for s in (0, 1)], 1)
    d = {k: (v > 0) == (y == 1) for k, v in F.items()}
    m = d["normal"]
    esit = {"kendine_nakil_birebir": bool(np.array_equal(F["kendine_nakil"], F["normal"])),
            "geri_yerlestirme_esittir_iki_atlama": bool(np.array_equal(F["geri_yerlestir"], F["ikisini_atla"])),
            "agacla_ayni": bool(np.abs(h - S[6]).max() <= PUAN_TOL)}
    ihtiyac = lambda v: pay(np.concatenate([(v.reshape(4096, 4, 2)[:, a] & v.reshape(4096, 4, 2)[:, b]).ravel() for a, b in ((0, 2), (1, 3))]))
    return {"denetim": esit, "kosul": {k: {"dogru": pay(v), "ihtiyac_cifti_dogru": ihtiyac(v), "kurtarilan": pay(v[~m]), "bozulan": pay(~v[m])} for k, v in d.items()}}


# ───────────────────────── 6. SON İŞARET VE p YÖNÜ (C) ─────────────────────────
def p_yonleri(X, p, egt):
    """Yalnız eğitim katından iki birim yön: sonda ağırlığı ve eşlenmiş sınıf farkının ortalaması; ayrıca orta nokta."""
    mu, sd = X[egt].mean(0), X[egt].std(0)
    sd = np.where(sd > 1e-12, sd, 1.0)
    F = np.c_[(X[egt] - mu) / sd, np.ones(int(egt.sum()))]
    w = ridge(F, np.where(p[egt] == 1, 1.0, -1.0), LAMLAR[1])[:-1] / sd
    a, b = X[egt & (p == 1)].mean(0), X[egt & (p == 0)].mean(0)
    birim = lambda v: v / max(np.linalg.norm(v), 1e-300)
    return {"sonda": birim(w), "sinif_farki": birim(a - b)}, (a + b) / 2


def son_isaret_ve_yon(ag, S, dunya, L):
    ara, n, i, p = etiketler(L)
    kat, _ = kat_no(ara, L)
    X, m = S[L], len(S[L])
    mar = lambda h: np.stack([ag.marj(ag.son(h, s)) for s in (0, 1)], 1)
    F = mar(X)
    y = np.stack([hedef(n, i, s, dunya) for s in (0, 1)], 1)
    dogru = (F > 0) == (y == 1)
    j = np.arange(m)
    T = {"ara": ara, "n": n, "i": i}
    es = lambda e: (T["ara"] * 4 + (n ^ ("n" in e)) * 2 + (i ^ ("i" in e)))
    karsi, ayni = es("n"), es("ni")                          # karşı p: yalnız ihtiyaç çevrili; aynı p: ikisi de çevrili
    if not ((p[karsi] != p).all() and (p[ayni] == p).all() and (ara[karsi] == ara).all()):
        raise Durdur("Verici eşlemesi bozuk.")
    o = {"dogal": {"dogru": pay(dogru), "marj_buyuklugu": round(float(np.abs(F).mean()), 6), "iki_son_da_dogru": pay(dogru.all(1)),
                   "karar_yalniz_son": pay((F[:, 0] > 0) != (F[:, 1] > 0)),
                   "yon_p0": pay((F[p == 0, 1] > 0) & (F[p == 0, 0] <= 0)), "yon_p1": pay((F[p == 1, 1] > 0) & (F[p == 1, 0] <= 0))}}
    o["tam_nakil"] = {"karsi_verici_kararini_uretir": bool(np.array_equal(mar(X[karsi]), F[karsi])),
                      "karsi_p_karar_degisen": pay((F[karsi] > 0) != (F > 0)), "ayni_p_karar_degisen": pay((F[ayni] > 0) != (F > 0))}
    U, M = {k: np.zeros_like(X) for k in ("sonda", "sinif_farki")}, np.zeros_like(X)
    for k in range(KAT):
        u, orta = p_yonleri(X, p, kat != k)
        for a in U:
            U[a][kat == k] = u[a]
        M[kat == k] = orta
    R = rng3(7, L).normal(size=X.shape)
    beklenen = 1 - y                                         # karşı p taşınırsa iki son için de karar terslenmeli

    def yaz(h, ref):
        G = mar(h)
        c = (G > 0) == (y == 1)
        return {"beklenen_yonde": pay((G > 0) == (ref == 1)), "karar_degisen": pay((G > 0) != (F > 0)), "dogru": pay(c),
                "kurtarilan": pay(c[~dogru]), "bozulan": pay(~c[dogru]), "marj_degisimi": round(float(np.abs(G - F).mean()), 6),
                "norm": round(float(np.linalg.norm(h - X, axis=1).mean()), 6)}
    nakil = {"sifir": yaz(X + 0.0 * U["sonda"], beklenen)}
    for a, V in U.items():
        for ad, ver in (("karsi_p", karsi), ("ayni_p", ayni)):
            c = ((X[ver] - X) * V).sum(1, keepdims=True)
            nakil["%s_%s" % (a, ad)] = yaz(X + c * V, beklenen)
            if ad == "karsi_p":
                D = R - (R * V).sum(1, keepdims=True) * V
                nakil["%s_rastgele_yon" % a] = yaz(X + np.abs(c) * D / np.linalg.norm(D, axis=1, keepdims=True), beklenen)
    guc = {}
    for a, V in U.items():                                   # ağın kendi p bileşenini büyüt; doğru etiket kullanılmaz
        c = ((X - M) * V).sum(1, keepdims=True)
        for g in KAZANC:
            guc["%s_x%d" % (a, g)] = yaz(X + (g - 1) * c * V, y)
            D = R - (R * V).sum(1, keepdims=True) * V
            guc["%s_x%d_rastgele" % (a, g)] = yaz(X + (g - 1) * np.abs(c) * D / np.linalg.norm(D, axis=1, keepdims=True), y)
    o["p_yonu_nakli"], o["p_buyutme"] = nakil, guc
    return o


# ───────────────────────── 7. YEDİ VE SEKİZ ARA (KEŞİF) ─────────────────────────
def uzak_kesif(ag, tohum, dunya):
    """Uzunluk başına sabit tohumlu 256 farklı ara dizi x 8. Belirsizlik ara dizi grubundan yeniden örneklenir."""
    o = {}
    for L in (7, 8):
        no = np.sort(rng3(9, tohum, L).choice(4 ** L, 256, replace=False))
        T = {"ara": np.repeat(no, 8), "n": np.tile([0, 0, 0, 0, 1, 1, 1, 1], 256), "i": np.tile([0, 0, 1, 1], 512), "s": np.tile([0, 1], 1024)}
        T["marj"] = ag.oynat(T["ara"], L, T["n"], T["i"], T["s"])
        m = olcumler(T, dunya)
        g = ((T["marj"] > 0) == (hedef(T["n"], T["i"], T["s"], dunya) == 1)).reshape(256, 8).mean(1)
        b = g[rng3(10, tohum, L).integers(0, 256, (2000, 256))].mean(1) * 100
        m["aralik95"] = [round(float(x), 3) for x in np.quantile(b, [.025, .975])]
        o[str(L)] = (m, T)
    return o


# ───────────────────────── 8. PEKİŞTİRMEYİ YENİDEN KURMA (D) ─────────────────────────
def en_buyuk_fark(a, b):
    return float(max(np.abs(np.asarray(a[k]) - np.asarray(b[k])).max() for k in b))


def pekistirme_izi(t2, kaynak, t, d):
    """Özgün kodla T1, banka ve 300 güncelleme. Uyuşmazsa DOGRULANAMADI döner; başka ağ konmaz."""
    ebeveyn, eski_y = t2.npz_oku(kaynak.oku("ozel/ebeveyn_%s_%s.npz" % (t, d))), t2.npz_oku(kaynak.oku("ozel/eski_yasam_%s_%s.npz" % (t, d)))
    z, banka_k = t2.npz_oku(kaynak.oku("ozel/yasam_%s_%s.npz" % (t, d))), t2.npz_oku(kaynak.oku("ozel/banka_%s_%s_YENI_AG.npz" % (t, d)))
    son, kol = t2.npz_oku(kaynak.oku("temiz_ag/%s_%s_YENI_AG.npz" % (t, d))), json.loads(kaynak.oku("kollar/%s_YENI_AG.json" % t))[d]
    T1 = {k[2:]: v for k, v in z.items() if k.startswith("p_")}
    olay = {k: v for k, v in z.items() if k[:2] not in ("p_", "k_")}
    p0 = t2.genislet(ebeveyn, t)
    T1y, olay_y, _ = t2.yasa2(p0, t, d)
    tam = [k for k in olay if k != "fayda"]
    banka, eski = t2.banka2(olay, "YENI_AG", t, None), t2.eski_banka(eski_y, t)
    n = {"T1_ozeti": t2.t1.ag_ozeti(T1) == kol["T1_ozeti"], "ebeveyn_ozeti": t2.t1.ag_ozeti({k: p0[k] for k in t2.t1.TEMIZ_ANAHTAR}) == kol["ebeveyn_ozeti"],
         "yasam_kayitlari_ayni": all(np.array_equal(olay_y[k], olay[k]) for k in tam), "T1_yeniden_kuruldu": en_buyuk_fark(T1y, T1) <= AGIRLIK_TOL,
         "banka_ayni": set(banka) == set(banka_k) and all(np.array_equal(banka[k], banka_k[k]) for k in banka)}
    kopya, P = {}, t2.paneller(t)
    q = t2.pekistir2(T1, t2.al(banka, slice(None)), eski, t, True, izle=lambda u, x: kopya.__setitem__(u, t2.t1.kopya(x)))
    uz, es = P["uzun"], P["eski"]
    dog = lambda p, a: (t2.marj(p, P[a]["dizi"], P[a]["uzunluk"]) > 0) == t2.dogru_vektor(P, a, d)
    n["son_ag_ayni"] = en_buyuk_fark(q, son) <= AGIRLIK_TOL and bool(np.abs(t2.marj(q, uz["dizi"], uz["uzunluk"]) - t2.marj(son, uz["dizi"], uz["uzunluk"])).max() <= 1e-6)
    n["ogrenme_egrisi_ayni"] = [round(float(dog(kopya[u], "uzun").mean()), 6) for u in kol["egri"]["adim"]] == kol["egri"]["dogru"]
    o = {"denetim": n, "fark": {"T1": en_buyuk_fark(T1y, T1), "son_ag": en_buyuk_fark(q, son)}, "durum": "DOGRULANDI" if all(n.values()) else "DOGRULANAMADI", "adimlar": {}}
    if o["durum"] != "DOGRULANDI":
        return o
    ara, _, _, p4 = etiketler(4)
    k4, g4 = kat_no(ara, 4)
    a6, _, _, p6 = etiketler(6)
    k6, g6 = kat_no(a6, 6)
    for u, p in kopya.items():
        ag = Ag(t2, p, t)
        S = ag.agac(6)
        v = {"uzun_panel": pay(dog(p, "uzun")), "eski_beceri": pay(dog(p, "eski"))}
        for L in (2, 3, 4, 5, 6):
            m = olcumler(tablo_kur(ag, S, L), d)
            v[str(L)] = {"dogru": m["dogru"], "ihtiyac_cifti_dogru": m["cift_ihtiyac"]["ikisi_de_dogru"], "ihtiyac_karar_degisen": m["cift_ihtiyac"]["karar_degisen"],
                         "son_karar_degisen": m["cift_son"]["karar_degisen"]}
        s4, t46 = sonda(S[4], p4, k4, g4, True, ((S[6], p6, k6),))
        v["p_sonda"] = {"4": s4, "6": sonda(S[6], p6, k6, g6), "4ten_6ya": t46[0]}
        o["adimlar"][str(u)] = v
    return o


# ───────────────────────── 9. TEK AĞIN BÜTÜN ÖLÇÜMÜ ─────────────────────────
def ag_olc(t2, p, t, d):
    once = t2.t1.ag_ozeti(p)
    ag = Ag(t2, p, t)
    S = ag.agac(6)
    T = {L: tablo_kur(ag, S, L) for L in UZUNLUKLAR}
    o = {"olcum": {str(L): olcumler(T[L], d) for L in T}}
    D = {L: ((T[L]["marj"] > 0) == (hedef(T[L]["n"], T[L]["i"], T[L]["s"], d) == 1)).reshape(-1, 4, 2) for L in (4, 5, 6)}
    o["onek"] = onek_analizi(D, d)
    o["mesafe"] = mesafeler(ag, S, np.concatenate([ag.son(S[6], s).reshape(-1, 4, S[6].shape[1]) for s in (0, 1)]).reshape(-1, S[6].shape[1]))
    o["mesafe4_son"] = mesafeler(ag, S[:6], np.concatenate([ag.son(S[4], s).reshape(-1, 4, S[4].shape[1]) for s in (0, 1)]).reshape(-1, S[4].shape[1]))["ihtiyac"][-1]
    o["sonda"] = sondalar(ag, S, d, {L: o["olcum"][str(L)] for L in T})
    o["gecis"] = gecis_mudahaleleri(ag, S, d)
    o["son_isaret"] = {str(L): son_isaret_ve_yon(ag, S, d, L) for L in (4, 6)}
    satir = {"marj_%d" % L: T[L]["marj"] for L in T}
    for L, (m, x) in uzak_kesif(ag, t, d).items():
        o["olcum"][L] = m
        satir["marj_" + L], satir["ara_" + L] = x["marj"], x["ara"]
    if t2.t1.ag_ozeti(p) != once:
        raise Durdur("Ölçüm ana ağı değiştirdi.")
    return o, satir


# ───────────────────────── 10. ÖNCEDEN SABİT HÜKÜM KURALLARI ─────────────────────────
def hukumler(v, pek):
    """v: ag_olc çıktısı (JSON), pek: pekistirme_izi çıktısı. Kurallar DENEY_PLANI.md ile aynıdır."""
    y, m, s, E = yuzde, v["olcum"], v["sonda"], KURAL
    d4, d6 = y(m["4"]["dogru"]), y(m["6"]["dogru"])
    kayip = d4 - d6
    p = {k: (y(s["durum"][k]["p"]), y(s["durum"][k]["p_egrisel"])) for k in ("4", "5", "6")}
    gurultu = {k: y(s["durum"][k]["p_gurultu_0.2"]) for k in ("4", "6")}
    tasi = {k: (y(s["tasima_4ten_dogrusal"][k]), y(s["tasima_4ten_egrisel"][k])) for k in ("5", "6")}
    sonra = {k: (y(s["sonra"][k]["dogrusal"]), y(s["sonra"][k]["egrisel"])) for k in ("4", "6")}
    dar = v["mesafe"]["ihtiyac"][6] / max(v["mesafe"]["ihtiyac"][4], 1e-300)
    g = {k: y(x["dogru"]) for k, x in v["gecis"]["kosul"].items()}
    c, o = v["son_isaret"]["6"], v["onek"]
    F = lambda x: ("%.1f" % x).replace(".", ",")
    H = {}

    def yaz(ad, hukum, destek, ters, acik):
        H[ad] = {"hukum": hukum, "destekleyen": destek, "ters": ters, "belirsiz": acik}
    if kayip < E["kayip"]:
        kisa = "Dört aradan altı araya kayıp %s puan; kuralın %d puanlık sınırının altında." % (F(kayip), E["kayip"])
        for ad in HIPOTEZ:
            yaz(ad, "KAYIP_YOK", [], [kisa], [])
        return H
    # 1. bilgi zayıflaması
    dusuk, daral = max(p["6"]) <= E["sonda_kontrol"], dar <= E["daralma"]
    kurtar = g["ikisini_atla"] - g["normal"] >= E["mudahale"]
    des = ["İhtiyaç çevrilince durum uzaklığı 4. aradan 6. araya %s katına indi." % F(dar)] if daral else []
    ters = [] if daral else ["Durum uzaklığı 4. aradan 6. araya %s katında kaldı." % F(dar)]
    (des if dusuk else ters).append("6. arada yeniden öğrenilen p sondası: doğrusal %%%s, eğrisel %%%s." % tuple(map(F, p["6"])))
    if kurtar:
        des.append("Son iki geçiş atlanınca doğruluk: %%%s > %%%s." % (F(g["normal"]), F(g["ikisini_atla"])))
    yaz("bilgi_zayiflamasi", "DESTEKLENDI" if dusuk and daral and kurtar else "KISMI" if dusuk or daral else "DESTEKLENMEDI", des, ters,
        ["Geçiş atlamak diziyi kısaltmaktır; tek başına bilgi kaybını kodlama değişiminden ayırmaz.",
         "Durumlar gürültüsüzdür; sonda çok küçük ayrımı da okur. Ölçeğin beşte biri gürültüyle p: 4 arada %%%s, 6 arada %%%s." % (F(gurultu["4"]), F(gurultu["6"]))])
    # 2. kodlama değişimi
    yeni, eski = p["6"][0], tasi["6"][0]
    ok = yeni >= E["sonda_basarili"] and yeni - eski >= E["tasima_farki"]
    geri = g["dogrusal_geri_cevirme"] - g["normal"]
    orta = g["ortalama_kayma"] - g["normal"]
    des = ["6. arada yeniden öğrenilen okuyucu %%%s, dört arada öğrenilip dondurulan okuyucu %%%s." % (F(yeni), F(eski))] if ok else []
    ters = [] if ok else ["Yeniden öğrenilen ve taşınan okuyucu: %%%s ve %%%s." % (F(yeni), F(eski))]
    (des if geri >= E["mudahale"] else ters).append("Etiketsiz öğrenilen doğrusal geri çevirme (6. ara durumu > 4. ara durumu) doğruluğu %s puan değiştirdi." % F(geri))
    yaz("kodlama_degisimi", "DESTEKLENDI" if ok and geri >= E["mudahale"] else "OLASI" if ok or geri >= E["mudahale"] else "DESTEKLENMEDI", des, ters,
        ["Geri çevirme p etiketini kullanmaz, ama 4. ara durumlarından öğrenildiği için p'yi dolaylı taşır; bilginin orada ve başka biçimde olduğunu gösterir, ağın onu neden okuyamadığını tek başına göstermez.",
         "Yalnız ortalama kaymayı düzeltmenin etkisi %s puan; eş normlu rastgele kaymanın %s puan." % (F(orta), F(g["ortalama_kayma_rastgele"] - g["normal"]))])
    # 3. son güncelleme veya çıkış
    once_ok, sonra_ok, zayif = p["6"][0] >= E["sonda_basarili"], sonra["6"][0] >= E["sonda_basarili"], d6 <= E["karar_zayif"]
    h = "CIKIS_AGIRLIKLARI" if once_ok and sonra_ok and zayif else "SON_GUNCELLEME" if once_ok and zayif and max(sonra["6"]) < E["sonda_basarili"] else "BELIRSIZ"
    yaz("son_guncelleme_veya_cikis", h, ["Son işaretten önce p %%%s; sonra doğru kapı doğrusal %%%s, eğrisel %%%s okunuyor; ağın kararı %%%s." % (
        F(p["6"][0]), F(sonra["6"][0]), F(sonra["6"][1]), F(d6))] if h != "BELIRSIZ" else [],
        [] if h != "BELIRSIZ" else ["Önce p %%%s, sonra doğru kapı %%%s, karar %%%s; kuralın üç koşulu birlikte sağlanmadı." % (F(p["6"][0]), F(sonra["6"][0]), F(d6))],
        ["Çıkış, durum dört aradaki yerinde olsaydı doğru okuyabilirdi; bu yüzden çıkışın yetersizliği ile durumun yer değiştirmesi aynı olayın iki yüzü olabilir."])
    # 4. son işarete bağımlılık (betimleme)
    son, ih = y(m["6"]["cift_son"]["karar_degisen"]), y(m["6"]["cift_ihtiyac"]["karar_degisen"])
    yaz("son_isarete_bagimlilik", "GOZLENDI" if son >= E["son_duyarli"] and ih <= E["erken_etkisiz"] else "GOZLENMEDI",
        ["Karar son işaretle %%%s, ihtiyaçla %%%s değişiyor. Son Y'de kapı 1, son X'te kapı 0: p=0 için %%%s, p=1 için %%%s." % (
            F(son), F(ih), F(y(c["dogal"]["yon_p0"])), F(y(c["dogal"]["yon_p1"])))], [], ["Bu bir davranış betimidir; iç nedeni açıklamaz."])
    # 5. içerik ve uzunluk
    icerik, uzun = o["devam_araligi"] >= E["icerik"] or o["sira_farki_en_buyuk"] >= E["sira"], o["en_dusuk_dususu"] >= E["uzunluk"]
    yaz("icerik_ve_uzunluk", {(1, 1): "IKISI_BIRLIKTE", (1, 0): "ICERIK", (0, 1): "UZUNLUK", (0, 0): "BELIRSIZ"}[int(icerik), int(uzun)],
        ["On altı devamın doğruluk aralığı %s puan; en iyi devam bile dört aradan %s puan düşük." % (F(o["devam_araligi"]), F(o["en_dusuk_dususu"])),
         "Aynı iki işaretin sırası değişince en büyük fark %s puan; aynı sayımlı altılılarda sıranın payı %%%s." % (F(o["sira_farki_en_buyuk"]), F(100 * o["ayni_sayim"]["sira_payi"]))], [], [])
    # 6. pekiştirme
    if pek["durum"] != "DOGRULANDI":
        yaz("pekistirme_etkisi", "DOGRULANAMADI", [], [], ["Yeniden kurma kayıtla uyuşmadı: " + ", ".join(k for k, x in pek["denetim"].items() if not x)])
    else:
        a = {u: {L: y(pek["adimlar"][u][L]["dogru"]) for L in ("3", "4", "6")} for u in pek["adimlar"]}
        f = {L: a["300"][L] - a["0"][L] for L in ("3", "4", "6")}
        r = f["6"] <= -E["gerileme"] and f["3"] >= E["gerileme"]
        yaz("pekistirme_etkisi", "KISA_EGITIME_UYUM_OLASI" if r else "BELIRSIZ" if f["6"] <= -E["gerileme"] else "DESTEKLENMEDI",
            [("0 > 300 güncelleme: 3 ara %+.1f, 4 ara %+.1f, 6 ara %+.1f puan" % (f["3"], f["4"], f["6"])).replace(".", ",") + "."] if r else [],
            [] if r else [("0 > 300 güncelleme: 3 ara %+.1f, 4 ara %+.1f, 6 ara %+.1f puan" % (f["3"], f["4"], f["6"])).replace(".", ",") + "."],
            ["Eğri tek eğitimden gelir. Hangi örneğin veya bağlantının gerilettiği ayrılmadı."])
    return H


# ───────────────────────── 11. SALT OKUNUR KAYNAK ─────────────────────────
class Kaynak:
    """TEST002 gerçek koşusu. Yalnız okur; her dosya TAMAM.json özetiyle doğrulanır."""

    def __init__(self, klasor):
        self.d = Path(klasor)
        y = self.d / "TAMAM.json"
        if not y.is_file():
            raise Durdur("TEST002 gerçek koşusu bulunamadı: %s/%s. Başka koşu veya ağ kullanılmadı." % (T2_DENEY, T2_KOSU))
        b = y.read_bytes()
        if sha(b) != T2_TAMAM_SHA:
            raise Durdur("TEST002 TAMAM.json özeti beklenenden farklı; kaynak kullanılmadı.")
        self.ozet, self.okunan = json.loads(b)["dosyalar"], {}

    def oku(self, ad):
        y = self.d / ad
        if ad not in self.ozet or not y.is_file():
            raise Durdur("Kaynak dosya eksik: " + ad)
        b = y.read_bytes()
        if sha(b) != self.ozet[ad]:
            raise Durdur("Kaynak dosyanın özeti uyuşmuyor: " + ad)
        self.okunan[ad] = self.ozet[ad]
        return b

    def yeniden_denetle(self):
        if sha((self.d / "TAMAM.json").read_bytes()) != T2_TAMAM_SHA or any(sha((self.d / a).read_bytes()) != o for a, o in self.okunan.items()):
            raise Durdur("Kaynak dosyalar koşu sırasında değişmiş; sonuç mühürlenmedi.")


def arsiv_yolu(kok):
    return Path(kok) / "TEST002" / "gercek" / T2_DENEY / T2_KOSU


def ozgun_kod(kaynak, gecici):
    """Arşivdeki özgün kodu geçici kopyadan yükler; arşive önbellek dosyası bile yazılmaz."""
    b = kaynak.oku("kod/QHM_TEST002_T4.py")
    if sha(b) != T2_KOD_SHA:
        raise Durdur("TEST002 kodunun özeti beklenenden farklı.")
    g = Path(gecici)
    (g / "QHM_TEST002_T4.py").write_bytes(b)
    (g / "QHM_TEST001_T4.py").write_bytes(kaynak.oku("kod/QHM_TEST001_T4.py"))
    s = importlib.util.spec_from_file_location("qhm_test002_ozgun", g / "QHM_TEST002_T4.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def baslangic_denetimi(t2, kaynak):
    """TEST002 panelleri ve tam tarama. Kayıtlı sayılarla uyuşmazsa mekanizma hükmü verilmez."""
    n, o, eski = [], {"uzun_ortak": {}, "ortak4": {}, "ortak6": {}, "dunya": {}}, 0
    for t in TOHUMLAR:
        P, k = t2.paneller(t), {}
        for d in DUNYALAR:
            p = t2.npz_oku(kaynak.oku("temiz_ag/%s_%s_YENI_AG.npz" % (t, d)))
            t2.temiz_denetle2(kaynak.oku("temiz_ag/%s_%s_YENI_AG.npz" % (t, d)))
            dog = lambda a: (t2.marj(p, P[a]["dizi"], P[a]["uzunluk"]) > 0) == t2.dogru_vektor(P, a, d)
            ag = Ag(t2, p, t)
            S = ag.agac(6)
            T = {L: tablo_kur(ag, S, L) for L in (4, 6)}
            eski += int(dog("eski").sum())
            k[d] = {"uzun": dog("uzun"), **{L: (T[L]["marj"] > 0) == (hedef(T[L]["n"], T[L]["i"], T[L]["s"], d) == 1) for L in T}}
            m = {L: olcumler(T[L], d) for L in T}
            o["dunya"]["%s_%s" % (t, d)] = {"dogru%d" % L: m[L]["dogru"] for L in m} | {"%s%d" % (a, L): m[L]["cift_" + a]["karar_degisen"] for L in m for a in ("ihtiyac", "ilk", "son")}
            # ağaç taraması, özgün ileri işleviyle aynı puanı vermeli (panel dizileri evrenin alt kümesidir)
            u = P["uzun"]
            r = {int(x): j for j, x in enumerate(ag.ara)}
            for L in (4, 6):
                j = np.where(u["uzunluk"] == L + 3)[0]
                no = np.array([sum(r[int(x)] * 4 ** (L - 1 - q) for q, x in enumerate(u["dizi"][z, 2:2 + L])) for z in j])
                v = u["varyant"][j]
                f = T[L]["marj"][no * 8 + v[:, 0] * 4 + v[:, 1] * 2 + v[:, 2]]
                if np.abs(f - t2.marj(p, u["dizi"][j], u["uzunluk"][j])).max() > PUAN_TOL:
                    n.append("%s_%s: tarama ile özgün ileri geçiş farklı" % (t, d))
        o["uzun_ortak"][str(t)] = pay(k["A"]["uzun"] & k["B"]["uzun"])
        o["ortak4"][str(t)], o["ortak6"][str(t)] = pay(k["A"][4] & k["B"][4]), pay(k["A"][6] & k["B"][6])
        if o["uzun_ortak"][str(t)][0] != BEKLENEN["uzun_ortak"][t]:
            n.append("%s: uzun panel ortak doğru %d, beklenen %d" % (t, o["uzun_ortak"][str(t)][0], BEKLENEN["uzun_ortak"][t]))
        for L in ("ortak4", "ortak6"):
            if abs(yuzde(o[L][str(t)]) - BEKLENEN[L][t]) > 0.0051:
                n.append("%s: %s %.2f, beklenen %.2f" % (t, L, yuzde(o[L][str(t)]), BEKLENEN[L][t]))
    o["eski"] = [eski, 128 * len(TOHUMLAR)]
    if eski != BEKLENEN["eski"]:
        n.append("eski görev %d, beklenen %d" % (eski, BEKLENEN["eski"]))
    for a, b in BEKLENEN["oncelik"].items():
        if abs(yuzde(o["dunya"][ONCELIK][a]) - b) > 0.0051:
            n.append("%s %s: %.2f, beklenen %.2f" % (ONCELIK, a, yuzde(o["dunya"][ONCELIK][a]), b))
    o["uyusmazlik"] = n
    return o


# ───────────────────────── 12. KAYIT ─────────────────────────
def kosu_sinifi(t1):
    class Kosu3(t1.Kosu):
        """TEST001'in doğrulayarak yazan kayıt sınıfı; yalnız bitiş denetimi TEST003 dosyalarına bakar."""

        def bitmis(self):
            y = self.d / "TAMAM.json"
            if not y.exists():
                return None
            t = json.loads(y.read_text("utf-8"))
            for ad, o in t["dosyalar"].items():
                f = self.d / ad
                if not f.exists() or sha(f.read_bytes()) != o:
                    raise Durdur("Bitmiş kayıtta bozuk veya eksik dosya var: %s. Kayda dokunulmadı." % ad)
            return t
    return Kosu3


def kimlikler(ortam):
    """Deney kimliği kod, plan ve kaynaktan; koşu kimliği ayrıca ortamdan türer. Saat girmez."""
    d = sha(guzel({"kod": sha(Path(__file__).read_bytes()), "plan": sha(PLAN_METNI.encode()), "kaynak": T2_TAMAM_SHA, "kaynak_kod": T2_KOD_SHA,
                   "tohumlar": list(TOHUMLAR), "kural": KURAL, "sema": SEMA}))[:16]
    return d, "K0001-" + sha(guzel({"deney": d, **ortam}))[:8]


def csv_bayt(baslik, satirlar):
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(baslik)
    w.writerows(satirlar)
    return ("\ufeff" + b.getvalue()).encode("utf-8")


def tablolar3(s):
    """Eşleştirilmiş ölçüm tabloları. Her oran pay ve payda ile verilir."""
    A, y = s["aglar"], lambda p: round(yuzde(p), 4) if p[1] else ""
    d, c, so, g, p, pk, dv = [], [], [], [], [], [], []
    for k, v in A.items():
        for L, m in v["olcum"].items():
            d.append([k, L, *m["dogru"], y(m["dogru"]), m["dengeli_yuzde"], m["marj_dogru_yon"], m["log_kaybi"], y(m["son_kopyalama"]), y(m["son_tersleme"]), *(m.get("aralik95") or ["", ""])])
            for e in ("ihtiyac", "ilk", "son", "ihtiyac_ve_ilk"):
                x = m["cift_" + e]
                c.append([k, L, e, *x["karar_degisen"], y(x["karar_degisen"]), *x["ikisi_de_dogru"], y(x["ikisi_de_dogru"]), x["marj_farki"]])
        for L, x in v["sonda"]["durum"].items():
            so += [[k, "son işaretten önce", L, a, *z, y(z)] for a, z in x.items()]
        so += [[k, "son işaretten sonra", L, a, *z, y(z)] for L, x in v["sonda"]["sonra"].items() for a, z in x.items()]
        so += [[k, "4 aradan taşınan okuyucu", L, "p_" + a, *z, y(z)] for a in ("dogrusal", "egrisel") for L, z in v["sonda"]["tasima_4ten_" + a].items()]
        for a, x in v["gecis"]["kosul"].items():
            g.append([k, a, *x["dogru"], y(x["dogru"]), y(x["ihtiyac_cifti_dogru"]), *x["kurtarilan"], *x["bozulan"]])
        for L, x in v["son_isaret"].items():
            for b in ("p_yonu_nakli", "p_buyutme"):
                p += [[k, L, b, a, *z["beklenen_yonde"], *z["karar_degisen"], *z["kurtarilan"], *z["bozulan"], z["marj_degisimi"], z["norm"]] for a, z in x[b].items()]
        for u, x in s["pekistirme"][k]["adimlar"].items():
            for L in map(str, UZUNLUKLAR):
                pk.append([k, u, L, *x[L]["dogru"], y(x[L]["dogru"]), *x[L]["ihtiyac_cifti_dogru"], y(x[L]["ihtiyac_karar_degisen"]), y(x["p_sonda"].get(L, [0, 0])), *x["eski_beceri"]])
        dv += [[k, a + 1, b + 1, *z, y(z)] for a, r in enumerate(v["onek"]["devam_dogru"]) for b, z in enumerate(r)]
    return {
        "dogruluk.csv": csv_bayt(["ag", "ara", "dogru", "toplam", "yuzde", "dengeli_yuzde", "dogru_yonlu_marj", "log_kaybi", "son_isareti_kopyalama", "son_isareti_tersleme", "alt95", "ust95"], d),
        "ciftler.csv": csv_bayt(["ag", "ara", "cevrilen", "karar_degisen", "cift", "yuzde", "ikisi_de_dogru", "cift2", "yuzde2", "marj_farki"], c),
        "sondalar.csv": csv_bayt(["ag", "yer", "ara", "okunan", "dogru", "toplam", "yuzde"], so),
        "gecis_mudahaleleri.csv": csv_bayt(["ag", "kosul", "dogru", "toplam", "yuzde", "ihtiyac_cifti_dogru_yuzde", "kurtarilan", "yanlis_toplam", "bozulan", "dogru_toplam"], g),
        "p_yonu.csv": csv_bayt(["ag", "ara", "tur", "kosul", "beklenen_yonde", "toplam", "karar_degisen", "toplam2", "kurtarilan", "yanlis_toplam", "bozulan", "dogru_toplam", "marj_degisimi", "norm"], p),
        "pekistirme.csv": csv_bayt(["ag", "guncelleme", "ara", "dogru", "toplam", "yuzde", "ihtiyac_cifti_dogru", "cift", "ihtiyac_karar_degisen_yuzde", "p_sonda_yuzde", "eski_dogru", "eski_toplam"], pk),
        "devamlar.csv": csv_bayt(["ag", "besinci_isaret", "altinci_isaret", "dogru", "toplam", "yuzde"], dv)}


# ───────────────────────── 13. RAPOR ─────────────────────────
def tr(x, n=1):
    return ("%.*f" % (n, x)).replace(".", ",")


def pp(p, n=1):
    return "%%%s (%d/%d)" % (tr(yuzde(p), n), *p) if p[1] else "yok (0/0)"


def ilk_uc_soru(s):
    v, h = s["aglar"][ONCELIK], s["hukumler"][ONCELIK]
    m, so, g = v["olcum"], v["sonda"], v["gecis"]["kosul"]
    d = {L: yuzde(m[str(L)]["dogru"]) for L in UZUNLUKLAR}
    adim = max(UZUNLUKLAR[1:], key=lambda L: d[L - 1] - d[L])
    a = ["En büyük doğruluk düşüşü %d. nötr işarette: %s > %s." % (adim, pp(m[str(adim - 1)]["dogru"]), pp(m[str(adim)]["dogru"])),
         "p (ihtiyaç ile ilk işaretin birleşimi) son işaretten önce doğrusal sondayla 4 arada %s, 6 arada %s okunuyor." % (pp(so["durum"]["4"]["p"]), pp(so["durum"]["6"]["p"])),
         "4 arada öğrenilip dondurulan okuyucu 6 arada %s." % pp(so["tasima_4ten_dogrusal"]["6"]),
         "İhtiyaç çevrilince iki kararı da doğru çiftler: 4 arada %s, 6 arada %s." % (pp(m["4"]["cift_ihtiyac"]["ikisi_de_dogru"]), pp(m["6"]["cift_ihtiyac"]["ikisi_de_dogru"]))]
    ad = (("ikisini_atla", "Son iki geçişi atlamak (diziyi dört araya kısaltmaktır)"), ("yalniz_6_atla", "Tek geçiş atlamak"),
          ("dogrusal_geri_cevirme", "6. ara durumunu öteki öneklerden öğrenilen doğrusal eşlemeyle 4. ara biçimine çevirmek"),
          ("ortalama_kayma", "Yalnız ortalama kaymayı düzeltmek"), ("ortalama_kayma_rastgele", "Aynı büyüklükte rastgele kayma (kontrol)"), ("erken_sifirla", "Erken durumu sıfırlamak (negatif kontrol)"))
    b = ["%s: doğruluk %s > %s; yanlışlardan kurtulan %s, doğrulardan bozulan %s." % (
        x, tr(yuzde(g["normal"]["dogru"])), tr(yuzde(g[k]["dogru"])), pp(g[k]["kurtarilan"]), pp(g[k]["bozulan"])) for k, x in ad]
    for L in ("4", "6"):
        q = v["son_isaret"][L]["p_yonu_nakli"]
        b.append("%s arada yalnız p yönündeki bileşeni karşı p taşıyan eşten aktarmak: kararların %s değişti; aynı büyüklükte rastgele yön %s, aynı p taşıyan eş %s." % (
            L, *(pp(q[z]["karar_degisen"]) for z in ("sinif_farki_karsi_p", "sinif_farki_rastgele_yon", "sinif_farki_ayni_p"))))
    q = v["son_isaret"]["6"]["p_buyutme"]
    b.append("6 arada ağın kendi p bileşenini iki kat büyütmek: kurtarılan %s, bozulan %s; rastgele yönde kurtarılan %s, bozulan %s." % tuple(
        pp(q[z][w]) for z in ("sinif_farki_x2", "sinif_farki_x2_rastgele") for w in ("kurtarilan", "bozulan")))
    acik = ("KISMI", "OLASI", "BELIRSIZ", "DOGRULANAMADI", "CIKIS_AGIRLIKLARI", "SON_GUNCELLEME", "KISA_EGITIME_UYUM_OLASI")
    c = ["%s: %s." % (HIPOTEZ_ADI[k], HUKUM_ADI[h[k]["hukum"]]) for k in sorted(HIPOTEZ, key=lambda z: h[z]["hukum"] not in acik)]
    n = sum(h[k]["hukum"] in acik for k in HIPOTEZ)
    c = ["Açık: " + x for x in c[:n]] + ["Bu kurallarla yanıtlandı: " + x for x in c[n:]]
    return adim, a, b, c


SINIRLAR = (
    "1013-B, başarısızlığı görüldükten sonra seçildi; bulgular keşifseldir.",
    "Üç köken üç ayrı eğitimdir. Binlerce dizi bağımsız eğitim tekrarı değildir. 2-6 ara tam evrendir, örnekleme hatası yoktur; 7-8 ara örneklemdir.",
    "Tam evrende 5. veya 6. geçişi tek başına atlamak aynı beş aralı kümeyi verir; toplamlarının eşit çıkması bulgu değildir.",
    "Durumu önceki zamana döndürmek diziyi kısaltır. Tam durum nakli vericinin kararını tanım gereği üretir.",
    "p yönü nakli, büyütme ve kayma düzeltmesi ağın hiç üretmediği durumlar oluşturabilir.",
    "Sondanın okuyabilmesi ağın o bilgiyi kullandığını, okuyamaması bilginin olmadığını kanıtlamaz.",
    "Qwen yüklenmedi, hiçbir ağ eğitilip terfi ettirilmedi. Pekiştirme yalnız kayıtlı eğitimi kopyada yeniden kurmak için çalıştı.")


def rapor_metni3(s):
    adim, a, b, c = ilk_uc_soru(s)
    li = lambda x: ["- " + z for z in x]
    y = ["# QHM TEST003 raporu", "", "Deney `%s` · Koşu `%s` · Kaynak TEST002 `%s/%s`" % (s["deney_kimligi"], s["kosu_kimligi"], T2_DENEY, T2_KOSU), "",
         "Öncelikli ağ: %s. Bütün sayılar yüzde (pay/payda)." % ONCELIK.replace("_", "-"), "", "## Hangi adımda ne kayboldu?", ""] + li(a)
    y += ["", "## Hangi müdahale neyi geri getirdi?", ""] + li(b) + ["", "## Hangi açıklama hâlâ açık?", ""] + li(c) + [""]
    for k in HIPOTEZ:
        h = s["hukumler"][ONCELIK][k]
        y += ["**%s: %s**" % (HIPOTEZ_ADI[k], HUKUM_ADI[h["hukum"]]), ""]
        y += li(["Destekleyen: " + z for z in h["destekleyen"]] + ["Ters: " + z for z in h["ters"]] + ["Belirsiz: " + z for z in h["belirsiz"]]) + [""]
    T = lambda bas, k, r: ["**%s**" % bas, "", "| " + " | ".join(k) + " |", "|" + "---|" * len(k)] + ["| " + " | ".join(map(str, x)) + " |" for x in r] + [""]
    A, L = s["aglar"], [str(x) for x in UZUNLUKLAR] + ["7", "8"]
    y += ["## Altı ağ yan yana", ""]
    y += T("Doğruluk %, nötr işaret sayısına göre (7-8 örneklem)", ["Ağ"] + L, [[k.replace("_", "-")] + [tr(yuzde(v["olcum"][x]["dogru"])) for x in L] for k, v in A.items()])
    y += T("İki dünyada birlikte doğru", ["Köken"] + L[:5], [[t] + [pp(z[x], 2) for x in L[:5]] for t, z in s["ortak"].items()])
    y += T("p okunabilirliği ve ağın kararı %", ["Ağ", "p, 4 ara", "p, 6 ara", "eğrisel, 6", "4'ten taşınan, 6", "doğru kapı son işaretten sonra, 6", "ağın kararı, 6", "karışık etiket", "sentetik"],
           [[k.replace("_", "-")] + [tr(yuzde(z)) for z in (v["sonda"]["durum"]["4"]["p"], v["sonda"]["durum"]["6"]["p"], v["sonda"]["durum"]["6"]["p_egrisel"], v["sonda"]["tasima_4ten_dogrusal"]["6"],
             v["sonda"]["sonra"]["6"]["dogrusal"], v["olcum"]["6"]["dogru"], v["sonda"]["durum"]["6"]["karisik_etiket"], v["sonda"]["durum"]["6"]["sentetik"])] for k, v in A.items()])
    y += T("İhtiyaç çevrilince iki durumun uzaklığı (ortanca)", ["Ağ"] + ["%d ara" % i for i in range(7)] + ["son işaret"], [[k.replace("_", "-")] + [tr(z, 2) for z in v["mesafe"]["ihtiyac"]] for k, v in A.items()])
    y += T("6 arada p yönüyle müdahale: değişen karar %", ["Ağ", "karşı p, sonda yönü", "rastgele", "karşı p, sınıf farkı", "rastgele", "aynı p, sınıf farkı", "sıfır"],
           [[k.replace("_", "-")] + [tr(yuzde(v["son_isaret"]["6"]["p_yonu_nakli"][z]["karar_degisen"])) for z in
             ("sonda_karsi_p", "sonda_rastgele_yon", "sinif_farki_karsi_p", "sinif_farki_rastgele_yon", "sinif_farki_ayni_p", "sifir")] for k, v in A.items()])
    y += T("Pekiştirme boyunca doğruluk %: 4 ara / 6 ara (eski beceri)", ["Ağ", "0", "25", "75", "150", "300"],
           [[k.replace("_", "-")] + (["%s / %s (%d)" % (tr(yuzde(x["4"]["dogru"])), tr(yuzde(x["6"]["dogru"])), x["eski_beceri"][0]) for x in (v["adimlar"][u] for u in ("0", "25", "75", "150", "300"))]
             if v["durum"] == "DOGRULANDI" else ["doğrulanamadı"] * 5) for k, v in s["pekistirme"].items()])
    y += T("Hükümler, bütün ağlar", ["Ağ"] + ["Zayıflama", "Kodlama", "Son/çıkış", "Son işaret", "İçerik/uzunluk", "Pekiştirme"],
           [[k.replace("_", "-")] + [HUKUM_ADI[h[x]["hukum"]] for x in HIPOTEZ] for k, h in s["hukumler"].items()])
    y += ["## Sınırlar", ""] + li(SINIRLAR) + ["", "Süre: %s sn, yalnız CPU." % tr(s["sure_s"], 0)]
    return "\n".join(y) + "\n"


def ozet_goster(s, yer, dizin, hazir):
    adim, a, _, _ = ilk_uc_soru(s)
    g, h = s["aglar"][ONCELIK]["gecis"]["kosul"], s["hukumler"][ONCELIK]
    print("\nDurum      : " + ("bitmiş koşu doğrulandı, yeniden çalıştırılmadı" if hazir else "tamamlandı ve doğrulandı"))
    print("Kayıp adımı: %s" % a[0])
    print("Okunabilir : " + a[1])
    print("Müdahale   : son iki geçiş atlanınca %%%s > %%%s; durum 4. ara biçimine çevrilince %%%s; rastgele kayma %%%s" % tuple(
        tr(yuzde(g[k]["dogru"])) for k in ("normal", "ikisini_atla", "dogrusal_geri_cevirme", "ortalama_kayma_rastgele")))
    for k in HIPOTEZ:
        print("  - %s: %s" % (HIPOTEZ_ADI[k], HUKUM_ADI[h[k]["hukum"]]))
    print("Eski beceri: %d/%d" % tuple(s["baslangic"]["eski"]))
    print("Maliyet    : %s sn CPU, GPU yok, Qwen yüklenmedi" % tr(s["sure_s"], 0))
    print("Kayıt      : %s · %s" % (yer, dizin))
    print("Ayrıntı    : rapor.md, TEST003.json, tablolar/")


# ───────────────────────── 14. AKIŞ ─────────────────────────
def drive_bagla(yalniz_oku):
    try:
        from google.colab import drive
        if yalniz_oku:
            try:
                drive.mount("/content/drive", readonly=True)
            except TypeError:
                drive.mount("/content/drive")
        else:
            drive.mount("/content/drive")
    except Exception:
        raise Durdur("Google Drive bağlanamadı veya izin verilmedi. Hiçbir sonuç yazılmadı.") from None
    y = Path("/content/drive/MyDrive")
    if not y.is_dir():
        raise Durdur("Drive bağlı görünüyor ama Drive'ım açılamadı.")
    return y / KOK_ADI


def yerel_kaynak(gecici, icerik=Path("/content")):
    """H yolu: önce /content altındaki paket veya kayıt ZIP'i, sonra zaten bağlı Drive."""
    if (arsiv_yolu(icerik / KOK_ADI) / "TAMAM.json").is_file():
        return arsiv_yolu(icerik / KOK_ADI)
    z = icerik / ("QHM_TEST002_kayit_%s.zip" % T2_KOSU)
    if z.is_file():
        h = Path(gecici) / "kaynak"
        with zipfile.ZipFile(z) as a:
            if any(n.startswith("/") or ".." in n.split("/") for n in a.namelist()):
                raise Durdur("Kaynak ZIP güvenli değil.")
            a.extractall(h)
        return h
    if (arsiv_yolu(icerik / "drive/MyDrive" / KOK_ADI) / "TAMAM.json").is_file():
        return arsiv_yolu(icerik / "drive/MyDrive" / KOK_ADI)
    return None


def deneyi_yap3(kosu, t2, kaynak, deney):
    burasi, t0 = Path(__file__).resolve().parent, time.time()
    if not kosu.parca_saglam("baslangic"):                   # plan ve kurallar her ölçümden önce mühürlenir
        d = {"karar_belgesi.md": PLAN_METNI.encode(), "ortam.json": guzel(t2.t1.ortam_ozeti()), "yapilandirma.json": guzel({
            "surum": SURUM, "sema": SEMA, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik, "plan_sha256": sha(PLAN_METNI.encode()), "kural": KURAL,
            "tohumlar": list(TOHUMLAR), "oncelik": ONCELIK, "uzunluklar": list(UZUNLUKLAR), "kat": KAT, "lamlar": LAMLAR, "gurultu": GURULTU, "kazanc": KAZANC,
            "sonda_genislik": SONDA_GENISLIK, "rng": "default_rng([2003, ...])"}), "kod/QHM_TEST003_CPU.py": Path(__file__).read_bytes()}
        for ad in ("test_qhm_003.py", "requirements.txt"):
            if (burasi / ad).exists():
                d["kod/" + ad] = (burasi / ad).read_bytes()
        kosu.parca_yaz("baslangic", d)
    if not kosu.parca_saglam("kaynak"):
        b = baslangic_denetimi(t2, kaynak)
        if b["uyusmazlik"]:
            t2.t1.guvenli_yaz(kosu.d / "tani.json", guzel(b), True)
            raise Durdur("Başlangıç denetimi TEST002 ile uyuşmadı: %s. Mekanizma hükmü verilmedi; tani.json yazıldı." % "; ".join(b["uyusmazlik"][:4]))
        kosu.parca_yaz("kaynak", {"baslangic_denetimi.json": guzel(b)})
        print("Kaynak doğrulandı: eski görev %d/%d, TEST002 sayıları birebir." % tuple(b["eski"]))
    aglar, pek = {}, {}
    for t in TOHUMLAR:
        for d in DUNYALAR:
            k = "%s_%s" % (t, d)
            if not kosu.parca_saglam("ag_" + k):
                o, sat = ag_olc(t2, t2.npz_oku(kaynak.oku("temiz_ag/%s_YENI_AG.npz" % k)), t, d)
                kosu.parca_yaz("ag_" + k, {"aglar/%s.json" % k: guzel(o), "ozel/marj_%s.npz" % k: t2.npz_bayt(sat)})
            if not kosu.parca_saglam("pek_" + k):
                kosu.parca_yaz("pek_" + k, {"aglar/%s_pekistirme.json" % k: guzel(pekistirme_izi(t2, kaynak, t, d))})
            aglar[k], pek[k] = (json.loads(kosu.oku("aglar/%s%s.json" % (k, a))) for a in ("", "_pekistirme"))
            print("Ağ %s ölçüldü%s" % (k.replace("_", "-"), "" if pek[k]["durum"] == "DOGRULANDI" else " (pekiştirme doğrulanamadı)"), flush=True)
    kaynak.yeniden_denetle()
    if not kosu.parca_saglam("zincir"):
        for t in TOHUMLAR:                                   # yarım koşudan devam edilse de zincir bütün girdileri saysın
            for d in DUNYALAR:
                for a in ("temiz_ag/%s_%s_YENI_AG.npz", "ozel/ebeveyn_%s_%s.npz", "ozel/eski_yasam_%s_%s.npz", "ozel/yasam_%s_%s.npz", "ozel/banka_%s_%s_YENI_AG.npz"):
                    kaynak.oku(a % (t, d))
            kaynak.oku("kollar/%s_YENI_AG.json" % t)
        kosu.parca_yaz("zincir", {"kaynak_zinciri.json": guzel({"test002": {"deney": T2_DENEY, "kosu": T2_KOSU, "tamam_sha256": T2_TAMAM_SHA}, "okunan": kaynak.okunan, "once_sonra_ayni": True}),
                                  "sure.json": guzel({"sure_s": round(time.time() - t0, 1), "bitis": t2.simdi()})})
    ortak = {}
    for t in TOHUMLAR:
        M = {d: t2.npz_oku(kosu.oku("ozel/marj_%s_%s.npz" % (t, d))) for d in DUNYALAR}
        ortak[str(t)] = {}
        for L in UZUNLUKLAR:
            v = np.arange(4 ** L * 8) % 8
            dog = [(M[d]["marj_%d" % L] > 0) == (hedef(v // 4, (v // 2) % 2, v % 2, d) == 1) for d in DUNYALAR]
            ortak[str(t)][str(L)] = pay(dog[0] & dog[1])
    s = {"surum": SURUM, "sema": SEMA, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik, "baslangic": json.loads(kosu.oku("baslangic_denetimi.json")), "aglar": aglar,
         "pekistirme": pek, "ortak": ortak, "hukumler": {k: hukumler(aglar[k], pek[k]) for k in aglar}, **json.loads(kosu.oku("sure.json"))}
    s = json.loads(guzel(s))
    kosu.parca_yaz("sonuc", {"TEST003.json": guzel(s), "rapor.md": rapor_metni3(s).encode(), **{"tablolar/" + k: v for k, v in tablolar3(s).items()}})
    kosu.tamamla({"surum": SURUM, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik})
    return s


def ana(sor=input, kok=None, kaynak_klasoru=None, yerel=None):
    """Tek kullanıcı sorusu burada sorulur. kok, kaynak_klasoru ve yerel yalnız sınamalarda verilir."""
    print("QHM TEST003 · uzun gecikmede ne kayboluyor? · yalnız CPU, yaklaşık birkaç dakika")
    print("E: sonuç özel Drive'ınıza yazılır. H: Drive'a hiçbir şey yazılmaz, sonuç ZIP olarak iner; TEST002 kaydınız /content altında")
    print("yoksa Google, kaydı yalnız okumak için Drive izni ister.")
    try:
        c = str(sor(SORU)).strip().upper()
    except (EOFError, RuntimeError):
        c = ""
    if c not in ("E", "H"):
        print("Geçersiz yanıt. Hiçbir şey yazılmadı; hücreyi yeniden çalıştırıp E veya H yazın.")
        return None
    gecici = tempfile.mkdtemp(prefix="qhm3_")
    try:
        if c == "E":
            proje = Path(kok) if kok else drive_bagla(False)
            klasor, hedef_kok, yer = arsiv_yolu(proje), proje / "TEST003" / "gercek", "özel Drive"
        else:
            klasor = kaynak_klasoru or yerel_kaynak(gecici) or arsiv_yolu(drive_bagla(True))
            hedef_kok, yer = Path(yerel) if yerel else (Path("/content") if Path("/content").is_dir() else Path.cwd()) / "QHM_TEST003_yerel", "yerel"
        kaynak = Kaynak(klasor)
        t2 = ozgun_kod(kaynak, gecici)
        t1 = t2.t1
        if c == "E":
            t1.paylasim_denetle(hedef_kok)
        deney, kosu_id = kimlikler(t1.ortam_ozeti())
        kilit = t1.Kilit(hedef_kok.parent if c == "E" else hedef_kok).al()
        try:
            kosu = kosu_sinifi(t1)(hedef_kok / deney / kosu_id, kilit)
            hazir = kosu.bitmis() is not None
            if hazir:
                s = json.loads(kosu.oku("TEST003.json"))
            else:
                if kosu.durum_oku():
                    print("Yarım koşu bulundu: sağlam aşamalar korunuyor, yalnız eksikler yapılacak.")
                s = deneyi_yap3(kosu, t2, kaynak, deney)
            ozet_goster(s, yer, kosu.d, hazir)
            if c == "H":
                z = hedef_kok / ("QHM_TEST003_sonuc_%s.zip" % kosu.kimlik)
                t1.guvenli_yaz(z, t1.zip_bayt({**{k: y.read_bytes() for k, y in kosu.degismezler().items()}, "TAMAM.json": kosu.oku("TAMAM.json")}), True)
                print("ZIP        : %s" % z)
                try:
                    from google.colab import files
                    files.download(str(z))
                except Exception:
                    print("İndirme kendiliğinden başlamadı; ZIP yukarıdaki yerde.")
            return {"sonuc": s, "dizin": str(kosu.d), "hazir": hazir}
        finally:
            kilit.birak()
    except Exception as h:
        if type(h).__name__ != "Durdur":
            raise
        print("\nDURDU: %s" % h)
        return None
    finally:
        shutil.rmtree(gecici, ignore_errors=True)


# ───────────────────────── 15. DEFTER ─────────────────────────
def defter_uret3(kaynaklar):
    """Tek hücre. Kaynak düz metin olarak gömülür ve özeti denetlenir; ağırlık veya özel veri gömülmez."""
    U = "'" * 3
    k = ["#" + "@title QHM TEST003 | bu hücreyi çalıştırın", "_D = {}"]
    for ad in ("QHM_TEST003_CPU.py", "test_qhm_003.py", "requirements.txt"):
        if U in kaynaklar[ad] or not kaynaklar[ad].endswith("\n"):
            raise Durdur("Kaynak deftere gömülemedi: " + ad)
        k.append("_D[%r] = r%s" % (ad, U + kaynaklar[ad] + U))
    k += ["_OZET = " + json.dumps({a: sha(v.encode()) for a, v in kaynaklar.items()}), "import hashlib, importlib.util, pathlib, tempfile",
          "for _a, _m in _D.items():", "    assert hashlib.sha256(_m.encode()).hexdigest() == _OZET[_a], 'Gömülü kaynak değişmiş: ' + _a",
          "_y = pathlib.Path(tempfile.mkdtemp(prefix='qhm3_kod_'))", "for _a, _m in _D.items():", "    (_y / _a).write_bytes(_m.encode())",
          "_s = importlib.util.spec_from_file_location('qhm_test003', _y / 'QHM_TEST003_CPU.py')",
          "qhm3 = importlib.util.module_from_spec(_s); _s.loader.exec_module(qhm3)", "_r = qhm3.ana(input)"]
    c = lambda m: m.splitlines(True)
    return json.dumps({"cells": [
        {"cell_type": "markdown", "id": "aciklama", "metadata": {}, "source": c(
            "# QHM TEST003: uzun gecikmede ne kayboluyor?\n\nTEST002'nin donuk ağları incelenir. Yeni eğitim, GPU ve yayın yoktur. Hücreyi çalıştırın; tek soru gelir.\n\n"
            "**E**: sonuç özel Drive'ınıza yazılır. **H**: Drive'a yazılmaz, sonuç ZIP olarak iner.")},
        {"cell_type": "code", "execution_count": None, "id": "test003", "metadata": {"cellView": "form"}, "outputs": [], "source": c("\n".join(k))}],
        "metadata": {"colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
        "nbformat": 4, "nbformat_minor": 5}, ensure_ascii=False, indent=1) + "\n"


if __name__ == "__main__":
    ana()

# -*- coding: utf-8 -*-
"""QHM TEST005 REV1 | Qwen-H3-Memory- | Proje sahibi: Mustafa Akbaş

Ajan üç karar verir; sonuçlar topluca, belirsiz ve gecikmiş olarak tek bir stok değişiminde görünür.
TEST004'ün 194 sayılık düzeltici yolu, hangi kararın payı olduğu söylenmeden bu sonuçtan öğrenebiliyor mu?
Yalnız CPU ve NumPy. Çevre, öğrenme, değerlendirme ve karar kuralları ayrı bölümlerdedir. Önceki testlerin parçaları qhm_ortak.py içindedir.
"""
import os
for _d in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_d, "1")
import importlib.util, io, json, shutil, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
import numpy as np
_o = importlib.util.spec_from_file_location("qhm_ortak", Path(__file__).resolve().parent / "qhm_ortak.py")
ortak = importlib.util.module_from_spec(_o)
_o.loader.exec_module(ortak)
Durdur, sha, guzel, npz_bayt, npz_oku, ag_ozeti, Kaynak = (getattr(ortak, a) for a in ("Durdur", "sha", "guzel", "npz_bayt", "npz_oku", "ag_ozeti", "Kaynak"))
tara, adim4, doldur, bolme, pay, yuzde, karsilastir, csv_bayt, tr, pp = (getattr(ortak, a) for a in ("tara", "adim4", "doldur", "bolme", "pay", "yuzde", "karsilastir", "csv_bayt", "tr", "pp"))
YOL, TEMIZ_ANAHTAR = ortak.YOL, ortak.TEMIZ_ANAHTAR

# ───────────────────────── 1. SABİTLER ─────────────────────────
SURUM, SEMA, KOK_ADI = "TEST005-REV1", 5, "Qwen-H3-Memory-"
KAYNAKLAR = {"TEST002": ("58edbad9bb9584b1", "K0001-e50fe246", "34a31a9b5751f34e2647089fb34cde61ed67e61c2e548d5e8872ed1f81f6290b"),
             "TEST003": ("36641a1f7a216bb0", "K0001-3819d5dd", "b4e6a93475f3131081e402a612707cf1ec172236d90432478cfe29418b568931"),
             "TEST004": ("47f6b905463d900c", "K0001-8637a4e9", "4e8d5bc66044ae1997bb8792376412caf92bee380ca4c7f820ca237dd4c53d4d")}
T4_JSON_SHA = "569f6432a6dd571aee35048beac61478dc81d6643d1cb16c23950d2502dc31a1"
TOHUMLAR, DUNYALAR, BASLANGIC, SIRALAR = (431, 719, 1013), ("A", "B"), (1, 2), (1, 2)
BEKLENEN = {"6": [147456, 147456], "7": [24576, 24576], "8": [24574, 24576], "eski": [768, 768]}
AYAR5 = {"uzunluk": (4, 6), "yasam": 16, "tur": 1024, "karar": 3, "kesif": 0.1, "hiz": {"yol": 1e-2, "ek": 1e-2, "hepsi": 1e-3}, "tekrar": 15, "eski": 16, "ek_birim": 4,
         "olcek": 6.0, "pay": {"toplu": 0.3, "tekil": 0.6}, "iz_sonum": 0.98, "yavas": 0.99, "ortalama": 0.9, "stok": 5, "stok_sinir": 10, "dusuk": 2, "basari": (0.8, 0.2), "kirpma": 1.0}
NOKTA = (0, 32, 128, 256, 512, 1024)                         # öğrenme eğrisinin tur sayıları
# kume: hangi ağırlıklar öğrenir. sinyal: tekil | toplu | karisik. iz: hangi kararların izi kullanılır.
KOL = {"I": {"kume": "yol", "sinyal": "tekil"}, "D": {"kume": "yol"}, "L": {"kume": "yol", "iz": "son"}, "F": {"kume": "yol", "sinyal": "karisik"}, "C": {"kume": "hepsi"}, "H": {"kume": "ek"},
       "DT": {"kume": "yol", "eski": 0}, "D0": {"kume": "yol", "tekrar": 0}, "DZ": {"kume": "yol", "iz": "yok"}, "W2": {"kume": "yol", "bekleme": 2}, "W5": {"kume": "yol", "bekleme": 5},
       "B5": {"kume": "yol", "karar": 5}, "DE": {"kume": "yol", "erken": True}, "LE": {"kume": "yol", "iz": "son", "erken": True}}
ANA, EK = ("A", "I", "D", "L", "F", "C", "H"), ("DT", "D0", "DZ", "W2", "W5", "B5", "DE", "LE")
KOL_ADI = {"A": "A donmuş TEST004 D", "I": "I tekil sonuç (bilgi kontrolü)", "D": "D toplu sonuç, 194 sayı", "L": "L yalnız son kararın izi", "F": "F sonucu karıştırılmış D", "C": "C bütün ağ",
           "H": "H ek yol, 388 yeni sayı", "DT": "DT eski tekrar kapalı", "D0": "D0 deneyim bankası kapalı", "DZ": "DZ izler sonuçtan önce silinir", "W2": "W2 iki adım bekleme",
           "W5": "W5 beş adım bekleme", "B5": "B5 beş karar", "DE": "DE erken bağlam, bütün izler", "LE": "LE erken bağlam, yalnız son iz"}
OLCEK = {"tur": 1024, "grup": "sinama", "devam": 4, "uzak": 128, "bolum": 128, "en_cok": 128, "ornekleme": 2000}
KURAL = {"dogruluk6": 75, "artis": 15, "karisik_fark": 10, "koken": 2, "erken_fark": 5, "baglam_fark": 10, "yasam_artis": 10, "uzak_dogruluk": 70, "uzak_artis": 10,
         "eski_en_az": 60, "kayip_en_cok": 3, "mimari_fark": 5}
SORU = "Drive’a kaydedilsin mi? (E/H) "


def rng5(*k):
    return np.random.default_rng([2005] + [int(x) for x in k])


PLAN_METNI = r"""# QHM TEST005 deney planı (REV1)

Bu plan ve kod, gerçek ağlarda yeni görevin hiçbir öğrenme sonucu görülmeden kilitlendi. Kural, hızlar ve ek yol ayrı tasarım kökenlerinde seçildi; ayrıntı MIMARI_KARARI.md içindedir.

## Sorular

1. Karar anına kadar ihtiyaç ve erken gözlem korunuyor mu?
2. Tek bir gecikmiş ve belirsiz sonuç, geçmişteki farklı kararlara öğrenme payı olarak dağıtılabiliyor mu?
3. Bu öğrenme stokları, yaşam süresini ve önceki becerileri nasıl etkiliyor?

## Başlangıç

TEST004 `47f6b905463d900c/K0001-8637a4e9` koşusunun on iki D ağı: üç köken x iki dünya x iki önceki sıra (S1, S2). Üç bağımsız köken sayılır. Her ağ önce TEST004 panelinde ölçülür; ağ bazında TEST004.json ile, toplamda 6 ara 147456/147456, 7 ara 24576/24576, 8 ara 24574/24576 ve eski görev 768/768 ile birebir tutmazsa koşu tanı bırakıp durur. İyileştirici sıfırdan başlar; TEST004'ün iyileştirici durumu taşınmaz.

## Görev

Geçit: ihtiyaç, **zemin**, ilk X/Y, 4-8 nötr işaret, son X/Y. Zemin, var olan dört nötr işaretten ilk ikisinden biridir; aynı işaretler sonra nötr olarak da gelir. Sözlük ve giriş boyutu değişmez.

- Zemin 0'da TEST004 kuralı geçerlidir, zemin 1'de kapılar yer değiştirir. Her gözlemde A ve B dünyalarının doğru kapısı terstir. İhtiyaç, zemin, ilk ve son işaretin dördü de gerekir; tek başına hiçbiri doğru kapıyı söylemez.
- Tek zemin işareti yeter: eski görevlerde ihtiyaçtan sonra hep X/Y gelir. Aynı dizinin iki farklı görev olmadığı ve bir denetçinin yalnız gözlemden doğru kapıyı bulduğu koşu başında sınanır.

Tur: aynı ihtiyaca yönelik üç geçit, üç karar, sonra tek sonuç. Doğru kapıda teslim olasılığı 0,8, ötekinde 0,2. En az iki teslim varsa ilgili stoka 2 eklenir; her tur 1 tüketilir. İki stok 5'ten başlar, üst sınır 10, sıfırda ölüm. Toplu teslim olasılığı 0, 1, 2, 3 doğru kapı için 0,104, 0,296, 0,704, 0,896'dır; hiçbir sonuç tekil kapıyı kesinleştirmez.

Öğrenciye görünen tek sonuç, tüketilen kaynağın stokundaki değişimdir (+1, 0, -1). Kullanılan sinyal: korunduysa +1, azaldıysa -1. Üst sınırda sıfır değişim başarıdır; başarısızlık her zaman -1 verir. Tur bitmeden stok, ölüm veya teslim açılmaz; tur içinde ağırlık değişmez. Ölümde stoklar 5'e döner, bekleyen iz kalmaz, ağırlıklar kalır.

## Öğrenme kuralı

Tahmin: `sonuç = ortalama + Σ_j e_j · m_j · 0,3/6` (e_j: yapılan eylem ±1, m_j: ağın karar farkı). Hata, tek sonuç ile bu toplam arasındaki farktır ve üç karara, her birinin kendi türeviyle geri verilir. Karardan sonuca geçen her adımda izin ağırlığı 0,98 ile çarpılır. Sonraki geçitlerin işaretleri de zaman sayılır. Bu dağıtım elle tasarlanmıştır; ağ sorumlu kararı kendiliğinden keşfetmez.

Politika: karar farkının işareti; %10 olasılıkla rastgele kapı. Kural eylemin değerini tahmin ettiği için önem ağırlığı gerekmez; doymuş olasılıkların türevi sorunu bu yüzden oluşmaz. Keşif, bütün kollarda aynı önceden üretilmiş sayılardan gelir.

16 koşut yaşam, 64 devre: 1024 tur, 3072 karar. Her devreden sonra 16 güncelleme: ilki yeni 16 turla, kalan 15'i kendi geçmiş turlarından 16'şar turla. Her güncellemede ayrıca 16 gerçek eski kayıt (8 TEST004, 4 TEST001, 4 TEST002) kendi kesin sonucuyla tekrar edilir. Adam: 194 sayı ve ek yol için 0,01, bütün ağ için 0,001; kırpma 1. Değerlendirilen ağ, ağırlıkların 0,99'luk yavaş ortalamasıdır. Türevler float32, ağırlık ve değerlendirme float64'tür.

## Kollar

| Kol | Öğrenen | Sonuç |
|---|---|---|
| A | yok | donmuş TEST004 D |
| I | 194 sayı | her seçimin kendi gürültülü teslimi, tur sonunda (bilgi kontrolü). G bununla özdeştir, ayrıca koşulmaz |
| **D** | 194 sayı | tek toplu stok sonucu |
| L | 194 sayı | D gibi, yalnız son kararın izi |
| F | 194 sayı | D gibi, sonuçlar aynı anda, aynı ihtiyaçtaki ve yakın stoktaki koşut yaşamlar arasında karıştırılır (çevrimiçi) |
| C | bütün ağ, 9780 sayı | tek toplu sonuç |
| H | eski yol donuk, 4 yeni birim, 388 sayı | tek toplu sonuç |

Bu kollar 12 başlangıcın hepsinde, iki yeni deneyim sırasıyla (Y1, Y2) koşar: 24 birim. H her durumda koşar; sonuca göre açılmaz.

Tanı kolları yalnız S1 ve Y1'de, altı ağda: DT (eski tekrar kapalı), D0 (geçmiş turların tekrarı yok), DZ (izler sonuçtan önce silinir), W2 ve W5 (sonuçtan önce 2 ve 5 boş adım), B5 (beş karar, en az üç teslim, 608 tur), DE ve LE (ters zemin yalnız ilk iki kararda görülür; bütün izler ve yalnız son iz).

## Veri bölmesi

TEST004'ün önek bölmesi: 128 eğitim, 32 geliştirme, 96 değerlendirme. Eğitim yalnız eğitim önekleri ve 4-6 aradır. Değerlendirme: 4 ara 96 önek, 6 ara önek başına 4 devam, 7 ve 8 ara TEST003 ve TEST004'te ölçülmemiş 128'er ara dizi; hepsi x 16 işaret birleşimi. Kısa (2-3 ara) diziler yalnız eski beceri ölçümünde kullanılır. Yaşam paneli 4 ve 6 aralı değerlendirme geçitlerindendir.

## Ölçüm

Ana ölçüm, yalnız ağırlık dosyaları ve ham işaretlerle açılan ayrı süreçten gelir. Öğrenme eğrisi 0, 32, 128, 256, 512, 1024 turda yalnız kayıt içindir. Yaşam: 128 bölüm, en çok 128 tur, eşlenmiş ihtiyaç, geçit ve rastgelelik; ölüm bölümü bitirir. Ayrıca beş kararlı yaşam, işaret çevirme çiftleri, sondalar, sabit akışta tek tek iz katkısı, tek seçimi çevirmenin etkisi, geri alma ve geri yükleme, eski görev, TEST004'ün 2-8 ara ve yaşam paneli.

## Karar kuralları

Ortalamalar 24 birim üzerindendir; köken tabloları ayrıca verilir. OLUMLU, OLUMSUZ, BELİRSİZ, GEÇERSİZ ayrı ayrı yazılır.

1. **Toplu sonuçtan öğrenme (D):** 6 arada ortalama doğruluk en az %75, A'dan en az 15 ve F'den en az 10 puan fazla. Eşikler tutar ama en az iki kökende, iki sıranın ikisinde de hem A hem F farkı artı değilse BELİRSİZ.
2. **Erken kararlara katkı:** yaşam panelinin ilk iki kararında D, L'den en az 5 puan iyi. Eşik tutar ama iki kökende tutarlı değilse BELİRSİZ. Karar kuralı konumdan bağımsız olduğundan L'nin başarısı mümkündür; asıl ayrım tanı koludur: ters zeminde DE, LE'den en az 10 puan iyi ve en az iki kökende artı.
3. **Yaşam (D, A):** ortalama fark en az 10 tur; bölüm düzeyinde %95 alt sınır artı değilse BELİRSİZ.
4. **Aktarım (D):** 7 ve 8 arada ayrı ayrı ortalama en az %70 ve A'dan en az 10 puan fazla.
5. **Koruma (D):** 24 birimin her birinde eski görev en az 60/64 ve TEST004'ün 4, 6, 7, 8 aralarında düşüş en çok 3 puan.
6. **Mimari:** C veya H, D'den ortalama en az 5 puan iyi ve üç kökende iki sırada da artıysa üstün. D ölçüt 1'i karşılıyorsa yeni mimari gerekmedi; karşılamıyor ve üstün bir kol karşılıyorsa gerekli.

Temiz açılış, geri alma, başlangıç eşitliği veya bütçe denetimi bozuksa GEÇERSİZ; eksik birim varsa BELİRSİZ. Hükümler birleştirilmez, sonuç görüldükten sonra değiştirilmez.

## Bütçe ve durma

Erken durma ve kontrol noktası seçimi yoktur. Kesilen koşu kaydedilmiş birimleri korur; yarım birim aynı tohumlarla baştan yapılır, bu yüzden yarım tur, iz veya iyileştirici durumu taşınmaz. GPU, Qwen ve dış servis kullanılmaz. Hiçbir ağ terfi ettirilmez.
"""


# ───────────────────────── 2. GÖREV, BÖLME VE PANELLER ─────────────────────────
# Geçit: ihtiyaç · ZEMİN · ilk X/Y · 4-8 nötr · son X/Y. Zemin, var olan dört nötr işaretten ilk ikisinden biridir; sözlük değişmez.
# Eski görevlerde ihtiyaçtan sonra hep X/Y gelir. Bu yüzden ikinci işaretin nötr olması yeni geçidi eskisinden ayırır; aynı dizi iki farklı görev olamaz.
# Zemin 0'da TEST004 kuralı geçerlidir, zemin 1'de kapılar yer değiştirir. A ve B dünyalarında her gözlemin doğru kapısı terstir.
V16 = np.array([[n, z, i, s] for n in (0, 1) for z in (0, 1) for i in (0, 1) for s in (0, 1)])     # ihtiyaç, zemin, ilk, son


def hedef5(v, dunya):
    """Yalnız çevre ve dış puanlayıcı kullanır."""
    k = np.bitwise_xor.reduce(np.asarray(v), axis=-1)
    return k if dunya == "A" else 1 - k


def dizi5(tohum, no, L, v):
    X, Y, ara = ortak.isaretler(tohum)
    v = np.asarray(v)
    return np.c_[np.where(v[:, 0] == 0, *ortak.IHTIYAC_ISARETI), ara[v[:, 1]], np.where(v[:, 2] == 0, X, Y), ara[ortak.ara_rakamlari(no, L)], np.where(v[:, 3] == 0, X, Y)]


GENIS = 12


def genis(d):
    return np.c_[d, np.full((len(d), GENIS - d.shape[1]), -1, np.int64)]


def akis5(sira, tur, karar, erken=False):
    """Dış olay akışı [devre, yaşam, karar]: ara_no, uzunluk, (n,z,i,s). Köken, dünya, başlangıç ve kol girmez. Bir turdaki üç geçidin ihtiyacı aynıdır."""
    V = AYAR5["yasam"]
    R, r = tur // V, rng5(1, sira, karar)
    N, bicim = R * V * karar, (R, V, karar)
    dagit = lambda m: np.concatenate([r.permutation(m) for _ in range(N // m + 1)])[:N]
    v = np.zeros(bicim + (4,), np.int64)
    v[..., 0] = np.stack([r.permutation(np.arange(V) % 2) for _ in range(R)])[:, :, None]
    q = dagit(8).reshape(bicim)
    v[..., 1], v[..., 2], v[..., 3] = q // 4, q // 2 % 2, q % 2
    if erken:                                                # tanı: ters zemin yalnız son olmayan kararlarda görülür
        v[:, :, -1, 1] = 0
    L = np.array(AYAR5["uzunluk"])[dagit(len(AYAR5["uzunluk"]))].reshape(bicim)
    onek = bolme()["egitim"][dagit(128)].reshape(bicim)
    return onek * 4 ** (L - 4) + (r.random(bicim) * 4.0 ** (L - 4)).astype(np.int64), L, v


def yeni_uzak(L, grup, adet):
    """7-8 ara: değerlendirme öneklerinden, TEST003 ve TEST004'te ölçülmüş ara diziler dışlanarak."""
    g, d = bolme()[grup], 4 ** (L - 4)
    aday = (g[:, None] * d + np.arange(d)).ravel()
    eski = np.concatenate([ortak.rng3(9, t, L).choice(4 ** L, 256, replace=False) for t in (431, 719, 1013)] + [ortak.uzak_ornek(L, "sinama", 256)[0]])
    return np.sort(rng5(2, L).choice(aday[~np.isin(aday, eski)], adet, replace=False))


def panel5(olcek):
    g = bolme()[olcek["grup"]]
    o = {4: g, 6: np.sort(np.concatenate([a * 16 + rng5(3, a).choice(16, olcek["devam"], replace=False) for a in g]))}
    o.update({L: yeni_uzak(L, olcek["grup"], olcek["uzak"]) for L in (7, 8)})
    return o


def panel_dizileri5(tohum, olcek):
    """Yeni görevin ham işaretleri ve ayrı puanlayıcı anahtarları; ardından TEST004'ün kendi değerlendirme paneli."""
    D, U, T, b = [], [], {}, 0
    for L, no in panel5(olcek).items():
        n, v = np.repeat(no, 16), np.tile(V16, (len(no), 1))
        T[L] = {"yer": slice(b, b + len(n)), "ara": n, "v": v}
        D.append(genis(dizi5(tohum, n, L, v)))
        U.append(np.full(len(n), L + 4))
        b += len(n)
    d, u, t = ortak.panel_dizileri(tohum, {**ortak.OLCEK, "grup": olcek["grup"], "uzak": 256 if olcek["grup"] == "sinama" else 16})
    T["t4"] = {"yer": slice(b, b + len(d)), "anahtar": t}
    return np.concatenate(D + [genis(d)]), np.concatenate(U + [u]), T


def yasam_paneli5(olcek, karar):
    """Bölüm x tur x karar: 4 ve 6 aralı değerlendirme geçitlerinin panel satır numarası, ihtiyaç ve çevre rastgeleliği. Bütün kollar ve ağlar aynısını yaşar."""
    P, r = panel5(olcek), rng5(4, karar)
    B, S = olcek["bolum"], olcek["en_cok"]
    n4, n6 = len(P[4]), len(P[6])
    ihtiyac, uzun = r.integers(0, 2, (B, S)), r.integers(0, 2, (B, S, karar))
    sat = np.where(uzun == 0, r.integers(0, n4, uzun.shape), n4 + r.integers(0, n6, uzun.shape))
    return {"satir": sat * 16 + ihtiyac[:, :, None] * 8 + r.integers(0, 8, uzun.shape), "ihtiyac": ihtiyac, "u": r.random(uzun.shape)}


def cakisma_denetimi(olcek):
    """Kaçak, çakışma ve çözülebilirlik. Denetçi yalnız gözlemden doğru kapıyı çıkarabilmeli; öğrenciye bağlı değildir."""
    b, o = bolme(), {}
    P = panel5(olcek)
    o["panel_onekleri_kapali"] = bool(all(np.isin(P[L] // 4 ** (L - 4), b[olcek["grup"]]).all() for L in P))
    kimlik = {}
    for s in SIRALAR:
        for K, e in ((3, False), (5, False), (3, True)):
            no, L, v = akis5(s, 1024 if K == 3 else 608, K, e)
            onek = no // 4 ** (L - 4)
            o["sira%d_%d%s_yalniz_egitim" % (s, K, "e" if e else "")] = bool(np.isin(onek, b["egitim"]).all() and set(np.unique(L)) == {4, 6})
            o["sira%d_%d%s_ihtiyac_ortak" % (s, K, "e" if e else "")] = bool((v[..., 0] == v[..., :1, 0]).all())
            kimlik["akis_%d_%d%s" % (s, K, "e" if e else "")] = sha(np.c_[no.ravel(), L.ravel(), v.reshape(-1, 4)].astype("<i8").tobytes())
    ornek = {}
    for t in (431, 719, 1013):
        D, U, T = panel_dizileri5(t, olcek)
        X, Y, ara = ortak.isaretler(t)
        yeni = np.concatenate([np.arange(len(D))[T[L]["yer"]] for L in P])
        satir = lambda j: [D[i, :U[i]].tobytes() for i in j]
        a, e = satir(yeni), set(satir(np.arange(len(D))[T["t4"]["yer"]]))
        o["%d_ayni_dizi_yok" % t] = len(set(a)) == len(a) and not (set(a) & e)
        d = D[yeni]                                          # denetçi: gözlenen dört işaretten kural
        son = d[np.arange(len(d)), U[yeni] - 1]
        g = np.stack([d[:, 0] == 7, d[:, 1] == ara[1], d[:, 2] == Y, son == Y], 1).astype(int)
        v = np.concatenate([T[L]["v"] for L in P])
        o["%d_denetci_cozer" % t] = bool(all((hedef5(g, w) == hedef5(v, w)).all() for w in DUNYALAR))
        o["%d_dunyalar_ters" % t] = bool((hedef5(v, "A") != hedef5(v, "B")).all())
        o["%d_tek_ipucu_yetmez" % t] = all(abs(float((v[:, k] == hedef5(v, "A")).mean()) - .5) < 1e-12 for k in range(4))
        ornek[str(t)] = {"zemin_isaretleri": ara[:2].tolist()}
    if not all(o.values()):
        raise Durdur("Görev veya veri bölmesi denetimi geçmedi: %s" % [k for k, v in o.items() if not v])
    kimlik.update({"panel_%d" % L: sha(v.astype("<i8").tobytes()) for L, v in P.items()})
    kimlik.update({"yasam_%d" % k: sha(b"".join(v.tobytes() for v in yasam_paneli5(olcek, k).values())) for k in (3, 5)})
    kimlik.update({"bolme_" + k: sha(v.astype("<i8").tobytes()) for k, v in b.items()})
    return {"denetim": o, "ozet": kimlik, "zemin": ornek, "adet": {"panel_%d" % L: 16 * len(v) for L, v in P.items()},
            "not": "Zeminli dizilerin hepsi yenidir. Önekler TEST004'ün değerlendirme önekleridir; zeminsiz halleri TEST003 ve TEST004'te görülmüştü. 7-8 aralı ara diziler daha önce ölçülmedi."}


# ───────────────────────── 3. ÇEVRE: ÜÇ KARAR, TEK TOPLU SONUÇ ─────────────────────────
def toplu_olasilik(karar=3):
    """k doğru kapı seçildiğinde çoğunluk teslimi olasılığı, k = 0..karar."""
    a, b = AYAR5["basari"]
    o = []
    for k in range(karar + 1):
        d = np.array([1.0])
        for j in range(karar):
            q = a if j < k else b
            d = np.convolve(d, [1 - q, q])
        o.append(float(d[karar // 2 + 1:].sum()))
    return o


class Yasam5:
    """Koşut yaşamlar. Bir turun bütün kararları verilmeden hiçbir sonuç, stok değişimi veya ölüm görünmez.
    Teslimler yalnız çevrenin içindedir. tekil_teslim() yalnız I kolunun bilgi kontrolü içindir ve tur sonunda açılır."""

    def __init__(self, adet):
        self.stok = np.full((adet, 2), AYAR5["stok"])
        self.dogum, self.olum = np.zeros(adet, np.int64), []
        self._durum = "KAPALI"

    def tur_ac(self, isaret, uzunluk, varyant, dunya, u):
        if self._durum != "KAPALI":
            raise Durdur("Önceki tur kapanmadan yeni tur açılamaz.")
        self._S, self._U, self._dogru, self._u = isaret, uzunluk, hedef5(varyant, dunya), u
        self._n, self._K, self._t, self._teslim, self._durum = varyant[:, 0, 0], isaret.shape[1], -1, [], "KARAR"

    def gozlemler(self, j):
        """j. geçidin işaretleri, sırayla: (geçerli mi, işaret). Kısa diziler biter; ağın durumu bekler."""
        if self._durum != "KARAR" or j != len(self._teslim):
            raise Durdur("Geçitler sırayla gözlenir.")
        self._t = j
        for t in range(int(self._U[:, j].max())):
            yield t < self._U[:, j], self._S[:, j, t]

    def karar(self, j, eylem):
        """Seçimi kaydeder. Hiçbir bilgi döndürmez."""
        if self._durum != "KARAR" or j != len(self._teslim) or self._t != j:
            raise Durdur("Karar, o geçit gözlendikten sonra ve bir kez verilir.")
        a, b = AYAR5["basari"]
        self._teslim.append(self._u[:, j] < np.where(np.asarray(eylem) == self._dogru[:, j], a, b))
        if len(self._teslim) == self._K:
            self._durum = "BEKLIYOR"

    def bekle(self, adim):
        """Sonuçtan önce boş zaman adımları. Yeni bilgi taşımaz; öğrencinin izi bu sürede söner."""
        if self._durum != "BEKLIYOR":
            raise Durdur("Bekleme yalnız son karardan sonra olur.")

    def sonuc(self):
        """Tek görünen sonuç: tüketilen kaynağın stokundaki doğal değişim (üst sınır sonrası). Ölen yaşam yeniden doğar."""
        if self._durum != "BEKLIYOR":
            raise Durdur("Bütün kararlar verilmeden sonuç açılmaz.")
        self._durum, i = "KAPALI", np.arange(len(self.stok))
        self._cogunluk = np.sum(self._teslim, 0) > self._K // 2
        once = self.stok[i, self._n].copy()
        self.stok[i, self._n] = np.minimum(once - 1 + 2 * self._cogunluk, AYAR5["stok_sinir"])
        fark, stok = self.stok[i, self._n] - once, self.stok.copy()
        olen = np.where(self.stok.min(1) <= 0)[0]
        for j in olen:
            self.olum.append((int(j), int(self._n[j])))
            self.stok[j] = AYAR5["stok"]
            self.dogum[j] += 1
        return fark, once, stok, olen

    def tekil_teslim(self):
        if self._durum != "KAPALI" or not self._teslim:
            raise Durdur("Tekil teslim tur bitmeden okunamaz.")
        return np.stack(self._teslim, 1)

    def denetci(self):
        """Dış puanlayıcı: doğru kapılar ve gerçek çoğunluk. Öğrenciye bağlanmaz."""
        return self._dogru, self._cogunluk


def yasam_oyna(dogru, panel):
    """Donuk politika yaşamı: dogru[bölüm, tur, karar]. Ölüm bölümü bitirir. Bütün kollar aynı ihtiyaç, geçit ve rastgeleliği görür."""
    B, S, K = dogru.shape
    a, b = AYAR5["basari"]
    basari = (panel["u"] < np.where(dogru, a, b)).sum(2) > K // 2
    stok, canli, tur = np.full((B, 2), AYAR5["stok"]), np.ones(B, bool), np.zeros(B, np.int64)
    neden, dusuk, azalan, teslim = np.full(B, -1), np.zeros(B, np.int64), np.zeros(B, np.int64), np.zeros(B, np.int64)
    i = np.arange(B)
    for t in range(S):
        n = panel["ihtiyac"][:, t]
        yeni = np.minimum(stok[i, n] - 1 + 2 * basari[:, t], AYAR5["stok_sinir"])
        azalan += canli & (yeni < stok[i, n])
        teslim += canli & basari[:, t]
        stok[i, n] = np.where(canli, yeni, stok[i, n])
        dusuk += canli & (stok.min(1) <= AYAR5["dusuk"])
        olen = canli & (yeni <= 0)
        neden[olen] = n[olen]
        canli = canli & ~olen
        tur += canli
    yas = np.minimum(tur + 1, S)                             # ölünen tur da yaşandı
    return {"tur": tur, "neden": neden, "ozet": {"ortalama_tur": round(float(tur.mean()), 4), "medyan_tur": float(np.median(tur)), "tamamlayan": pay(neden < 0), "susuzluktan_olen": int((neden == 0).sum()),
            "acliktan_olen": int((neden == 1).sum()), "toplu_teslim": [int(teslim.sum()), int(yas.sum())], "stok_azalan": [int(azalan.sum()), int(yas.sum())], "dusuk_stokta": [int(dusuk.sum()), int(yas.sum())]}}


# ───────────────────────── 4. HIZLI İLERİ VE GERİ HESAP ─────────────────────────
# Öğrenme türevleri tek duyarlıkla (float32), ağırlıklar ve bütün değerlendirme çift duyarlıkla tutulur.
class Paket:
    """Sağa hizalı diziler, uzunluğa göre sıralı: hepsi aynı anda biter, kısa olan sonra başlar."""

    def __init__(self, S, U):
        self.sira = np.argsort(-U, kind="stable")
        self.n, self.T = len(U), int(U.max())
        u = U[self.sira]
        self.S = S[self.sira, S.shape[1] - self.T:].T
        self.k = [int((u >= self.T - t).sum()) for t in range(self.T)]


def saga_yasla(D, U):
    S = np.zeros((len(D), GENIS), np.int64)
    for u in np.unique(U):
        j = U == u
        S[j, GENIS - u:] = D[j, :u]
    return S


def ileri5(p, B, tip=np.float32):
    Q = {k: v.astype(tip) for k, v in p.items()}
    tb = {k: (p["E"] @ p["W" + k] + p["b" + k]).astype(tip) for k in "zrh"}
    h, iz = np.zeros((B.n, p["bz"].size), tip), []
    for t in range(B.T):
        k = B.k[t]
        i, hp = B.S[t, :k], h[:k]
        z = 1 / (1 + np.exp(-(tb["z"][i] + hp @ Q["Uz"])))
        r = 1 / (1 + np.exp(-(tb["r"][i] + hp @ Q["Ur"])))
        rh = r * hp
        c = np.tanh(tb["h"][i] + rh @ Q["Uh"])
        y = hp + z * (c - hp)
        a = np.tanh(y @ Q["K"] + Q["c"])
        iz.append((k, i, hp, z, r, rh, c, y, a))
        yeni = y + a @ Q["Yd"]
        if k == B.n:
            h = yeni
        else:
            h = h.copy()
            h[:k] = yeni
    m = np.empty(B.n)
    m[B.sira] = h @ (Q["Va"][:, 1] - Q["Va"][:, 0]) + (Q["ba"][1] - Q["ba"][0])
    return m, (Q, iz, h)


def geri5(p, B, on, dm, kume):
    """dm: her dizinin karar farkına göre kayıp türevi. kume: yol | ek (ilk iki birim donuk) | hepsi."""
    Q, iz, h = on
    tip, hepsi = h.dtype, kume == "hepsi"
    d = dm[B.sira].astype(tip)
    dh = d[:, None] * (Q["Va"][:, 1] - Q["Va"][:, 0])
    g = {k: np.zeros_like(Q[k]) for k in YOL}
    if hepsi:
        x = h.T @ d
        g["Va"], g["ba"] = np.stack([-x, x], 1), np.array([-d.sum(), d.sum()])
        s, bir = {k: np.zeros((8, h.shape[1]), tip) for k in "zrh"}, np.eye(8, dtype=tip)
        g.update({"U" + k: np.zeros_like(Q["U" + k]) for k in "zrh"})
    for t in range(B.T - 1, -1, -1):
        k, i, hp, z, r, rh, c, y, a = iz[t]
        b = dh[:k]
        da = (b @ Q["Yd"].T) * (1 - a * a)
        g["Yd"] += a.T @ b
        g["K"] += y.T @ da
        g["c"] += da.sum(0)
        b = b + da @ Q["K"].T
        bz = b * z
        dz, dc = bz * (c - hp) * (1 - z), bz * (1 - c * c)
        u = dc @ Q["Uh"].T
        dr = u * rh * (1 - r)
        if hepsi:
            O = bir[i].T
            for ad, dd, giren in (("z", dz, hp), ("r", dr, hp), ("h", dc, rh)):
                s[ad] += O @ dd
                g["U" + ad] += giren.T @ dd
        yeni = b - bz + dz @ Q["Uz"].T + dr @ Q["Ur"].T + u * r
        if k == B.n:
            dh = yeni
        else:
            dh = dh.copy()
            dh[:k] = yeni
    if hepsi:
        g["E"] = sum(s[k] @ Q["W" + k].T for k in "zrh")
        for k in "zrh":
            g["W" + k], g["b" + k] = Q["E"].T @ s[k], s[k].sum(0)
    if kume == "ek":
        g["K"][:, :2], g["c"][:2], g["Yd"][:2] = 0, 0, 0
    return {k: v.astype(np.float64) for k, v in g.items()}


class Adam5:
    """Her kol sıfırdan başlayan iyileştiriciyle öğrenir; TEST004'ün iyileştirici durumu taşınmaz."""

    def __init__(self, hiz):
        self.hiz, self.t, self.m, self.v = hiz, 0, {}, {}

    def adim(self, p, g):
        self.t += 1
        c = min(1.0, AYAR5["kirpma"] / (np.sqrt(sum(float((x * x).sum()) for x in g.values())) + 1e-9))
        for k, x in g.items():
            self.m[k] = .9 * self.m.get(k, 0.0) + .1 * x * c
            self.v[k] = .999 * self.v.get(k, 0.0) + .001 * (x * c) ** 2
            p[k] = p[k] - self.hiz * (self.m[k] / (1 - .9 ** self.t)) / (np.sqrt(self.v[k] / (1 - .999 ** self.t)) + 1e-8)


# ───────────────────────── 5. ÖĞRENME: GECİKMİŞ TOPLU SONUÇTAN PAY ─────────────────────────
def ek_yol(p):
    """H: TEST004'ün iki birimi donuk kalır; yanına çıkışı sıfırdan başlayan dört yeni birim eklenir. İlk kararlar değişmez."""
    q, m, H = {k: v.copy() for k, v in p.items()}, AYAR5["ek_birim"], p["bz"].size
    q["K"], q["c"], q["Yd"] = np.c_[p["K"], rng5(5).normal(size=(H, m)) / np.sqrt(H)], np.r_[p["c"], np.zeros(m)], np.r_[p["Yd"], np.zeros((m, H))]
    return q


def sinyal_turevi(m, eylem, iz_w, toplu, ortalama, tekil=None):
    """Kararların payı hakkında bilgi yokken tek sonuçtan hata.
    Tahmin: sonuç = ortalama + Σ_j eylem_j · m_j · pay/olcek. Hata, turun tek sonucu ile üç katkının toplamı arasındaki farktır;
    aynı hata bütün kararlara, her birinin kendi iziyle (iz_w: geçen adım sayısıyla sönen ağırlık) dağıtılır. Hangi kararın payı olduğu söylenmez.
    tekil verilirse (I) her kararın kendi teslimi kullanılır."""
    b = AYAR5["pay"]["toplu" if tekil is None else "tekil"] / AYAR5["olcek"]
    f = eylem * m * b
    if tekil is not None:
        return -(tekil - f) * eylem * iz_w * b
    return -(toplu - ortalama - (f * (iz_w > 0)).sum(1))[:, None] * eylem * iz_w * b


def eski_kayitlar(tohum, sira, t1_yasam, t2_yasam, t4_yasam):
    """Gerçekten yaşanmış eski deneyimler: TEST004 D'nin kendi 1536 kararı, TEST001'den 32 kayıt, TEST002'nin yalnız gerçek 320 kararı."""
    ak, D = ortak.akis(sira, len(t4_yasam["D_eylem"])), []
    d4 = np.full((len(ak), GENIS), -1, np.int64)
    for L in (4, 5, 6):
        j = ak[:, 1] == L
        d4[j] = genis(ortak.dizi_yap(tohum, ak[j, 0], L, ak[j, 2:]))
    yon = lambda e, s: np.where(np.asarray(e) == 1, 1.0, -1.0) * s
    D.append((d4, ak[:, 1] + 3, yon(t4_yasam["D_eylem"], t4_yasam["D_sonuc"])))
    e1 = ortak.eski_banka(t1_yasam, tohum)
    D.append((genis(e1["dizi"]), e1["uzunluk"], yon(e1["eylem"], e1["getiri"])))
    j = t2_yasam["gercek"] == 1
    D.append((genis(t2_yasam["dizi"][j]), t2_yasam["uzunluk"][j], yon(t2_yasam["eylem"][j], t2_yasam["getiri"][j])))
    return [(saga_yasla(a, u), u, y) for a, u, y in D]


def yasa5(p0, eski, tohum, dunya, sira, kol, tur, izle=None):
    """Bir kolun çevrimiçi öğrenmesi: 16 koşut yaşam. Tur içinde ağırlık değişmez. Tur bitince 16 küçük güncelleme:
    ilki yeni turlarla, kalan 15'i kendi geçmiş turlarından; hepsinde aynı sayıda eski görev kaydı vardır."""
    c = {"sinyal": "toplu", "iz": "hepsi", "eski": AYAR5["eski"], "tekrar": AYAR5["tekrar"], "bekleme": 0, "karar": AYAR5["karar"], "erken": False, **KOL[kol]}
    V, K = AYAR5["yasam"], c["karar"]
    if K != AYAR5["karar"]:                                  # beş kararda yaklaşık eşit sayıda karar
        tur = tur * AYAR5["karar"] // K // V * V
    R = tur // V
    no, L, v = akis5(sira, tur, K, c["erken"])
    D = np.full((no.size, GENIS), -1, np.int64)
    for l in np.unique(L):
        j = L.ravel() == l
        D[j] = genis(dizi5(tohum, no.ravel()[j], l, v.reshape(-1, 4)[j]))
    S, U = saga_yasla(D, L.ravel() + 4).reshape(R, V, K, GENIS), L + 4
    D = D.reshape(R, V, K, GENIS)
    u_cevre, u_kesif, r_tekrar, r_karis = rng5(6, sira, K).random((R, V, K)), rng5(7, sira, K).random((R, V, K, 2)), rng5(8, sira), rng5(9, sira)
    p = ek_yol(p0) if c["kume"] == "ek" else {k: x.copy() for k, x in p0.items()}
    ogrenen = YOL if c["kume"] != "hepsi" else TEMIZ_ANAHTAR + YOL
    yavas = {k: p[k].copy() for k in ogrenen}                # değerlendirilen ağ: ağırlıkların yavaş ortalaması
    opt, cevre, ortalama = Adam5(AYAR5["hiz"][c["kume"]]), Yasam5(V), 0.0
    gecen = np.cumsum(U[:, :, ::-1], 2)[:, :, ::-1]          # karardan sonuca kadar geçen adım: sonraki geçitler + bekleme
    gecen = np.concatenate([gecen[:, :, 1:], np.zeros((R, V, 1), np.int64)], 2) + c["bekleme"]
    B = {"S": S.reshape(tur, K, GENIS), "U": U.reshape(tur, K), "eylem": np.zeros((tur, K)), "iz": (AYAR5["iz_sonum"] ** gecen).reshape(tur, K), "toplu": np.zeros(tur), "tekil": np.zeros((tur, K))}
    if c["iz"] == "son":
        B["iz"][:, :-1] = 0
    if c["iz"] == "yok":
        B["iz"][:] = 0
    kay = {k: [] for k in ("eylem", "kendi_dogru", "secim_dogru", "stok_once", "stok_farki", "sinyal", "verilen", "cogunluk", "olen", "ihtiyac")}
    son_ag = lambda: {**p, **yavas}
    h2 = c["eski"] // 4
    for r in range(R):
        if izle:
            izle(r * V, son_ag())
        cevre.tur_ac(D[r], U[r], v[r], dunya, u_cevre[r])
        kendi = np.zeros((V, K), np.int64)
        for j in range(K):
            sat = [x for x in cevre.gozlemler(j)]            # öğrenci yalnız bu işaretleri görür
            gorulen = np.stack([np.where(g, x, -1) for g, x in sat], 1)
            u = (gorulen >= 0).sum(1)
            m, _ = ileri5(p, Paket(saga_yasla(genis(gorulen), u), u))
            kendi[:, j] = m > 0
            k = u_kesif[r, :, j]
            e = np.where(k[:, 0] < AYAR5["kesif"], k[:, 1] < .5, m > 0).astype(np.int64)
            B["eylem"][r * V:(r + 1) * V, j] = np.where(e == 1, 1.0, -1.0)
            cevre.karar(j, e)
        cevre.bekle(c["bekleme"])
        fark, once, stok, olen = cevre.sonuc()
        toplu = np.where(fark >= 0, 1.0, -1.0)               # stok korunduysa +1 (üst sınırda sıfır fark da başarıdır), azaldıysa -1
        verilen = toplu.copy()
        if c["sinyal"] == "karisik":                         # aynı anda, aynı ihtiyaçtaki ve yakın stoktaki koşut yaşamlar arasında
            for n in (0, 1):
                q = np.where(v[r, :, 0, 0] == n)[0]
                q = q[np.argsort(once[q], kind="stable")]
                for w in range(0, len(q), 4):
                    verilen[q[w:w + 4]] = np.roll(toplu[q[w:w + 4]], r_karis.integers(1, 4))
        yer = slice(r * V, (r + 1) * V)
        B["toplu"][yer] = verilen
        if c["sinyal"] == "tekil":
            B["tekil"][yer] = np.where(cevre.tekil_teslim(), 1.0, -1.0)
        dogru, cog = cevre.denetci()                         # yalnız kayıt; öğrenmeye girmez
        for a, x in (("eylem", B["eylem"][yer] > 0), ("kendi_dogru", kendi == dogru), ("secim_dogru", (B["eylem"][yer] > 0) == (dogru == 1)), ("stok_once", once), ("stok_farki", fark),
                     ("sinyal", toplu), ("verilen", verilen), ("cogunluk", cog), ("olen", np.isin(np.arange(V), olen)), ("ihtiyac", v[r, :, 0, 0])):
            kay[a].append(np.asarray(x).copy())
        for tk in range(1 + c["tekrar"]):
            i = np.arange(r * V, (r + 1) * V) if tk == 0 else r_tekrar.integers(0, (r + 1) * V, V)
            es = [r_tekrar.integers(0, len(eski[q][1]), a) for q, a in enumerate((2 * h2, h2, h2))]
            SS = np.concatenate([B["S"][i].reshape(-1, GENIS)] + [eski[q][0][x] for q, x in enumerate(es)])
            UU = np.concatenate([B["U"][i].ravel()] + [eski[q][1][x] for q, x in enumerate(es)])
            yy = np.concatenate([eski[q][2][x] for q, x in enumerate(es)])
            pk = Paket(SS, UU)
            m, on = ileri5(p, pk)
            a = V * K
            g = sinyal_turevi(m[:a].reshape(V, K), B["eylem"][i], B["iz"][i], B["toplu"][i], ortalama, B["tekil"][i] if c["sinyal"] == "tekil" else None)
            e = -yy / (1 + np.exp(np.clip(m[a:] * yy, -60, 60))) / max(len(yy), 1)      # eski görev: tek kararın kesin sonucu, TEST004 kaybı
            opt.adim(p, geri5(p, pk, on, np.r_[g.ravel() * 3 / a, e], c["kume"]))
            for q in ogrenen:
                yavas[q] = AYAR5["yavas"] * yavas[q] + (1 - AYAR5["yavas"]) * p[q]
            if c["kume"] == "ek":                            # donuk iki birim yuvarlama bile görmez
                yavas["K"][:, :2], yavas["c"][:2], yavas["Yd"][:2] = p0["K"], p0["c"], p0["Yd"]
        ortalama = AYAR5["ortalama"] * ortalama + (1 - AYAR5["ortalama"]) * float(verilen.mean())
    if izle:
        izle(tur, son_ag())
    kay = {k: np.stack(x) for k, x in kay.items()}
    kay["butce"] = {"tur": tur, "karar": tur * K, "guncelleme": opt.t, "yeni_tur_sunumu": opt.t * V, "eski_kayit_sunumu": opt.t * 4 * h2, "kesif": int((u_kesif[..., 0] < AYAR5["kesif"]).sum()),
                    "ogrenen_sayi": int(sum(p[k].size for k in ogrenen)) - (194 if c["kume"] == "ek" else 0), "olum": len(cevre.olum),
                    "gecici": {"iz_agirligi": K, "banka_sayisi": int(tur * (K * (GENIS + 3) + 1)), "iyilestirici": 2 * int(sum(p[k].size for k in ogrenen)), "yavas_ortalama": int(sum(p[k].size for k in ogrenen))}}
    return son_ag(), kay


# ───────────────────────── 6. DEĞERLENDİRME: GERİ BİLDİRİMSİZ, TEMİZ SÜREÇ ─────────────────────────
TEMIZ_KOD5 = r"""import sys
import numpy as np
acilan = []
def _k(olay, a):
    if olay == "open" and isinstance(a[0], (str, bytes)):
        y = a[0] if isinstance(a[0], str) else a[0].decode("utf-8", "replace")
        if not y.endswith((".py", ".pyc", ".so")):
            acilan.append(y)
sys.addaudithook(_k)
with np.load(sys.argv[1], allow_pickle=False) as z:
    D, U = z["isaret"].astype(np.int64), z["uzunluk"].astype(np.int64)
s = lambda x: 1.0 / (1.0 + np.exp(-x))
def kos(p, sil):
    def adim(h, i):
        x = p["E"][i]
        z = s(x @ p["Wz"] + h @ p["Uz"] + p["bz"])
        r = s(x @ p["Wr"] + h @ p["Ur"] + p["br"])
        c = np.tanh(x @ p["Wh"] + (r * h) @ p["Uh"] + p["bh"])
        h = (1 - z) * h + z * c
        return h + np.tanh(h @ p["K"] + p["c"]) @ p["Yd"]
    cikti = np.zeros(len(D))
    for n in np.unique(U):
        i = np.where(U == n)[0]
        d, h = np.zeros(len(i), np.int64), np.zeros((1, p["bz"].size))
        for t in range(n):
            u, d = np.unique(d * 8 + D[i, t], return_inverse=True)
            h = adim(np.zeros((len(u), h.shape[1])) if sil else h[u // 8], u % 8)
        q = h @ p["Va"] + p["ba"]
        cikti[i] = (q[:, 1] - q[:, 0])[d]
    return cikti
sonuc = {}
for no, yol in enumerate(sys.argv[3:]):
    with np.load(yol, allow_pickle=False) as z:
        p = {k: z[k] for k in z.files}
    sonuc["acik%d" % no], sonuc["silik%d" % no] = kos(p, False), kos(p, True)
    del p
yasak = sorted(m for m in ("torch", "transformers", "google", "qhm_ortak", "qhm_test005") if m in sys.modules)
sonuc["not"] = np.array("|".join(yasak) + "#" + "|".join(sorted(set(acilan))))
with open(sys.argv[2], "wb") as f:
    np.savez(f, **sonuc)
"""


def temiz_ag5(p):
    return npz_bayt({k: p[k] for k in TEMIZ_ANAHTAR + YOL})


def temiz_ag_denetle5(b, birim=2):
    """Pakette yalnız öğrenilmiş ağırlıklar bulunabilir: gömme, GRU, çıkış ve düzeltici yol."""
    p = npz_oku(b)
    bicim = {"E": (8, 16), "Va": (48, 2), "ba": (2,), "K": (48, birim), "c": (birim,), "Yd": (birim, 48)}
    for k in "zrh":
        bicim.update({"W" + k: (16, 48), "U" + k: (48, 48), "b" + k: (48,)})
    if set(p) != set(bicim) or any(p[k].shape != s or p[k].dtype != np.float64 or not np.isfinite(p[k]).all() for k, s in bicim.items()):
        raise Durdur("Temiz ağ paketinde eksik, izinsiz veya geçersiz alan var.")
    return p


def temiz_kos5(aglar, D, U, karistir):
    """Yeni yalıtılmış Python süreci. Yalnız ağırlık dosyaları ve karışık sıralı ham işaretler verilir; her ağ ayrı dosyadan, sıfır durumla açılır."""
    for ad, b in aglar.items():
        temiz_ag_denetle5(b, 2 + AYAR5["ek_birim"] if ad == "H" else 2)
    with tempfile.TemporaryDirectory(prefix="qhm5_temiz_") as d:
        kod, girdi, cikti = (os.path.join(d, a) for a in ("oku.py", "girdi.npz", "cikti.npz"))
        yollar = [os.path.join(d, "ag%d.npz" % i) for i in range(len(aglar))]
        for yol, v in zip([kod, girdi] + yollar, [TEMIZ_KOD5.encode(), npz_bayt({"isaret": D[karistir].astype(np.int8), "uzunluk": U[karistir].astype(np.int8)})] + list(aglar.values())):
            Path(yol).write_bytes(v)
        ortam = {k: v for k, v in os.environ.items() if k in ("PATH", "SYSTEMROOT", "LD_LIBRARY_PATH")}
        ortam.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
        s = subprocess.run([sys.executable, "-I", kod, girdi, cikti, *yollar], cwd=d, env=ortam, capture_output=True, text=True)
        if s.returncode:
            raise Durdur("Temiz okuyucu açılamadı: " + s.stderr[-400:])
        with np.load(cikti, allow_pickle=False) as z:
            c = {k: z[k] for k in z.files}
        yasak, dosya = str(c.pop("not")).split("#")
        if yasak or set(dosya.split("|")) - {girdi, cikti, *yollar}:
            raise Durdur("Temiz okuyucu izinsiz kaynağa dokundu.")
    ters = np.argsort(karistir)
    return {ad: {"acik": c["acik%d" % i][ters], "silik": c["silik%d" % i][ters]} for i, ad in enumerate(aglar)}


def olcum5(v, f, dunya):
    """Yeni görevde bir uzunluk. Satırlar V16 sırasındadır; bütün oranlar [pay, payda]."""
    y, karar = hedef5(v, dunya) == 1, f > 0
    d, z = karar == y, np.where(y, 1.0, -1.0)
    o = {"dogru": pay(d), "dengeli_yuzde": round(50 * float(d[y].mean() + d[~y].mean()), 4), "marj_dogru_yon": round(float((f * z).mean()), 6), "log_kaybi": round(float(np.logaddexp(0, -f * z).mean()), 6),
         "zemin0": pay(d[v[:, 1] == 0]), "zemin1": pay(d[v[:, 1] == 1])}
    K, G = karar.reshape(-1, 2, 2, 2, 2), d.reshape(-1, 2, 2, 2, 2)
    for ad, eks in (("ihtiyac", 1), ("zemin", 2), ("ilk", 3), ("son", 4)):
        a, b = np.take(K, 0, eks), np.take(K, 1, eks)
        o["cift_" + ad] = {"karar_degisen": pay(a != b), "ikisi_de_dogru": pay(np.take(G, 0, eks) & np.take(G, 1, eks))}
    return o


def yeni_dogru(T, f, dunya):
    return {L: (f[T[L]["yer"]] > 0) == (hedef5(T[L]["v"], dunya) == 1) for L in T if L != "t4"}


def t4_dogru(T, f, dunya):
    return ortak.panel_dogru(T["t4"]["anahtar"], f[T["t4"]["yer"]], dunya)


def yasam_kararlari(dogru, panel):
    return np.concatenate([dogru[4], dogru[6]])[panel["satir"]]


# ───────────────────────── 7. MEKANİZMA ÖLÇÜMLERİ (YALNIZ KOPYADA VE DIŞ PUANLAYICIDA) ─────────────────────────
def iz_katkisi(p, tohum, dunya, sira, kay, tur=256):
    """Sabit akış: D'nin yaşadığı ilk turlar. Her karar konumunun izi tek başına güncellemeye ne katıyor?
    Yön ölçüsü: o izden gelen türevin, dış puanlayıcının etiketli türeviyle kosinüsü. Etiket öğrenciye verilmez."""
    V, K = AYAR5["yasam"], AYAR5["karar"]
    tur = min(tur, len(kay["sinyal"]) * V)
    no, L, v = (x.reshape((-1,) + x.shape[2:])[:tur] for x in akis5(sira, len(kay["sinyal"]) * V, K))
    D = np.full((tur * K, GENIS), -1, np.int64)
    for l in np.unique(L):
        j = L.ravel() == l
        D[j] = genis(dizi5(tohum, no.ravel()[j], l, v.reshape(-1, 4)[j]))
    pk = Paket(saga_yasla(D, L.ravel() + 4), L.ravel() + 4)
    m, on = ileri5(p, pk, np.float64)
    m, e = m.reshape(tur, K), np.where(kay["eylem"].reshape(-1, K)[:tur], 1.0, -1.0)
    U = L + 4
    w = AYAR5["iz_sonum"] ** np.concatenate([np.cumsum(U[:, ::-1], 1)[:, ::-1][:, 1:], np.zeros((tur, 1), int)], 1)
    R = kay["verilen"].ravel()[:tur]
    g = sinyal_turevi(m, e, w, R, float(R.mean()))
    vek = lambda dm: np.concatenate([x.ravel() for x in geri5(p, pk, on, dm.ravel() / (tur * K), "yol").values()])
    y = np.where(hedef5(v, dunya) == 1, 1.0, -1.0)
    ideal, tam = vek(-(y - m / AYAR5["olcek"])), vek(g)
    kos = lambda a, b: round(float(a @ b / max(np.linalg.norm(a) * np.linalg.norm(b), 1e-300)), 6)
    o = {"tam": {"norm": float(np.linalg.norm(tam)), "ideal_kosinus": kos(tam, ideal)}, "konum": []}
    for j in range(K):
        x = np.zeros_like(g)
        x[:, j] = g[:, j]
        x = vek(x)
        o["konum"].append({"norm": float(np.linalg.norm(x)), "tama_kosinus": kos(x, tam), "ideal_kosinus": kos(x, ideal), "ortalama_iz": round(float(w[:, j].mean()), 6)})
    return o


def tek_secim_etkisi(dogru, panel):
    """Aynı üçlüde yalnız bir seçimi doğru veya yanlış yap; çevre rastgeleliği aynı kalsın. Toplu teslimin değişimi (puan). Yalnız dış ölçüm."""
    a, b = AYAR5["basari"]
    K, o = dogru.shape[2], []
    for j in range(K):
        s = []
        for x in (True, False):
            q = dogru.copy()
            q[:, :, j] = x
            s.append(((panel["u"] < np.where(q, a, b)).sum(2) > K // 2).mean())
        o.append(round(100 * float(s[0] - s[1]), 4))
    return o


def tani5(p, tohum, dunya, olcek):
    """TEST003 sondaları, yeni görevde. Eğitim öneklerinde öğrenilir, değerlendirme öneklerinde sınanır; öğrenciye bağlanmaz.
    q: son işaretten önce gereken birleşim (ihtiyaç, zemin, ilk)."""
    b, S = bolme(), {}
    for L in (4, 6):
        for g in ("egitim", olcek["grup"]):
            n = b[g] if L == 4 else np.concatenate([a * 16 + rng5(3, a).choice(16, 2, replace=False) for a in b[g]])
            v = np.tile(V16[::2], (len(n), 1))
            d = dizi5(tohum, np.repeat(n, 8), L, v)[:, :-1]
            h = np.zeros((len(d), 48))
            for t in range(d.shape[1]):
                h = adim4(p, h, d[:, t])[0]
            S[L, g] = (h, np.where(np.bitwise_xor.reduce(v[:, :3], 1) == 1, 1.0, -1.0), v)
    k = olcek["grup"]
    ok = {L: ortak.okuyucu(*S[L, "egitim"][:2]) for L in (4, 6)}
    dene = lambda a, L: pay((ok[a](S[L, k][0]) > 0) == (S[L, k][1] > 0))
    X, Y, _ = ortak.isaretler(tohum)

    def sonra(g):
        h, _, v = S[6, g]
        return np.concatenate([adim4(p, h, np.full(len(h), a))[0] for a in (X, Y)]), np.concatenate([hedef5(np.c_[v[:, :3], np.full(len(v), s)], dunya) for s in (0, 1)])
    (H, y), (H2, y2) = sonra("egitim"), sonra(k)
    q = H2 @ p["Va"] + p["ba"]
    return {"q_4": dene(4, 4), "q_6": dene(6, 6), "q_4ten_6ya": dene(4, 6), "eylem_6_dogrusal": pay((ortak.okuyucu(H, y * 2.0 - 1)(H2) > 0) == (y2 == 1)), "eylem_6_ag": pay((q[:, 1] > q[:, 0]) == (y2 == 1))}


def geri_alma(P, p0, D, U):
    """TEST005 farkını geri al (TEST004 D'ye dön), geri yükle; TEST004 yolunu kapatmak ayrı bir işlemdir."""
    f0, n = tara(p0, D, U), {}
    for k in ("D", "L", "F", "I"):
        n[k + "_yol_disi_bayt_bayt_ayni"] = all(P[k][a].tobytes() == p0[a].tobytes() for a in TEMIZ_ANAHTAR)
    n["D_geri_alinca_ebeveyn"] = bool(np.array_equal(tara({**P["D"], **{a: p0[a] for a in YOL}}, D, U), f0))
    n["D_geri_yukleyince_ayni"] = bool(np.array_equal(tara({**p0, **{a: P["D"][a] for a in YOL}}, D, U), tara(P["D"], D, U)))
    h = P["H"]
    n["H_eski_agirliklar_ayni"] = all(h[a].tobytes() == p0[a].tobytes() for a in TEMIZ_ANAHTAR) and all(np.array_equal(x, p0[a]) for a, x in (("K", h["K"][:, :2]), ("c", h["c"][:2]), ("Yd", h["Yd"][:2])))
    n["H_ek_yol_kapali_ebeveyn"] = bool(np.array_equal(tara({**h, "K": h["K"][:, :2], "c": h["c"][:2], "Yd": h["Yd"][:2]}, D, U), f0))
    n["H_baslangicta_ebeveyn"] = bool(np.array_equal(tara(ek_yol(p0), D, U) > 0, f0 > 0))
    return n


# ───────────────────────── 8. BİR BİRİM: BİR AĞ, BİR BAŞLANGIÇ, BİR DENEYİM SIRASI ─────────────────────────
def ogrenme_ozeti(k):
    """Çevrimiçi kayıt: konum başına başarı, sinyal ve karıştırma. Tekil doğruluk yalnız dış puanlayıcıdan gelir."""
    K, V = k["eylem"].shape[2], k["eylem"].shape[1]
    dilim = max(1, 128 // V)
    s, g = k["sinyal"].ravel(), k["verilen"].ravel()
    kor = lambda a, b: round(float(np.corrcoef(a, b)[0, 1]), 6) if np.std(a) > 0 and np.std(b) > 0 else 0.0
    dogru_say = k["secim_dogru"].sum(2).ravel()
    return {"dilim128": [{"tur": (i + dilim) * V, "kendi_dogru": [pay(k["kendi_dogru"][i:i + dilim, :, j]) for j in range(K)], "toplu_arti": pay(k["sinyal"][i:i + dilim] > 0)} for i in range(0, len(k["eylem"]), dilim)],
            "stok_farki": {str(x): int((k["stok_farki"] == x).sum()) for x in (-1, 0, 1)}, "ust_sinirda_basari": int(((k["stok_farki"] == 0) & k["cogunluk"]).sum()),
            "sinyal_cogunlukla_ayni": bool(np.array_equal(k["sinyal"] > 0, k["cogunluk"])), "degisen_sinyal": pay(s != g), "kalan_korelasyon": kor(s, g),
            "dogru_sayisiyla_korelasyon": {"gercek": kor(dogru_say, s), "verilen": kor(dogru_say, g)}, "butce": k["butce"]}


def birim_olc5(p0, kayit, tohum, dunya, bas, sira, olcek):
    """Bütün kolları aynı kopyadan eğitir ve ölçer. Kontrol noktası seçimi yoktur; ölçülen her zaman son ağdır."""
    once, eski = ag_ozeti(p0), eski_kayitlar(tohum, bas, *kayit)
    D, U, T = panel_dizileri5(tohum, olcek)
    egri_yer, ilk_egri = np.arange(T[6]["yer"].start, T[6]["yer"].stop), []
    kollar = ANA[1:] + (EK if bas == 1 and sira == 1 else ())
    P, Y, sure, egri = {"A": p0}, {}, {}, {}
    for kol in kollar:
        e, t0, dis = [], time.process_time(), [0.0]

        def izle(n, p):
            if n in NOKTA or n == olcek["tur"]:
                z, f = time.process_time(), tara(p, D[egri_yer], U[egri_yer])
                if n == 0:                                   # başlangıç kararları A ile birebir aynı mı?
                    ilk_egri.append(sha((f > 0).tobytes()))
                g = (f > 0) == (hedef5(T[6]["v"], dunya) == 1)
                e.append({"tur": n, "6": pay(g), "zemin1": pay(g[T[6]["v"][:, 1] == 1])})
                dis[0] += time.process_time() - z
        P[kol], Y[kol] = yasa5(p0, eski, tohum, dunya, sira, kol, olcek["tur"], izle if kol in ANA else None)
        sure[kol], egri[kol] = round(time.process_time() - t0 - dis[0], 3), e
    if ag_ozeti(p0) != once:
        raise Durdur("Öğrenme ana kopyayı değiştirdi.")
    kr = rng5(10, sira).permutation(len(D))
    temiz = temiz_kos5({k: temiz_ag5(P[k]) for k in ANA}, D, U, kr)
    yp = {K: yasam_paneli5(olcek, K) for K in (3, 5)}
    grup = {L: T[L]["ara"] // 4 ** (L - 4) for L in T if L != "t4"}
    o, dog, t4d, tur_ = {"kol": {}}, {}, {}, {}
    for kol in ("A",) + kollar:
        ic = tara(P[kol], D, U)
        f = temiz[kol]["acik"] if kol in ANA else ic         # ana ölçüm temiz süreçten gelir
        dog[kol], t4d[kol] = yeni_dogru(T, f, dunya), t4_dogru(T, f, dunya)
        k = {"olcum": {str(L): olcum5(T[L]["v"], f[T[L]["yer"]], dunya) for L in grup}}
        k["t4"] = {str(L): pay(x) for L, x in t4d[kol].items()}
        x = t4d["A"]["eski"] & ~t4d[kol]["eski"]
        j = T["t4"]["yer"].start + T["t4"]["anahtar"]["eski"]["yer"].start
        k["t4_bozulan"] = {"eski": [{"no": int(q), "isaretler": D[j + q, :5].tolist()} for q in np.where(x)[0]], **{str(L): int((t4d["A"][L] & ~t4d[kol][L]).sum()) for L in t4d[kol] if L != "eski"}}
        z = T["t4"]["anahtar"]["yasam"]
        eski_yas = ortak.yasamlar((f[T["t4"]["yer"]][z["yer"]] > 0).astype(int), z["varyant"], dunya)
        k["eski_yasam"] = ortak.yasam_ozeti(eski_yas)
        q = {K: yasam_kararlari(dog[kol], yp[K]) for K in (3, 5)}
        y3 = yasam_oyna(q[3], yp[3])
        k["yasam"] = {**y3["ozet"], "tur": y3["tur"].tolist(), "neden": y3["neden"].tolist(), "konum_dogru": [pay(q[3][:, :, j]) for j in range(3)], "ilk_iki": pay(q[3][:, :, :2])}
        k["yasam5"] = yasam_oyna(q[5], yp[5])["ozet"]
        k["tek_secim_etkisi"] = tek_secim_etkisi(q[3], yp[3])
        if kol in ANA:
            k["temiz"] = {"karar_ayni": bool(np.array_equal(f > 0, ic > 0)), "en_buyuk_fark": float(np.abs(f - ic).max()), "karar": len(D), "gecit_ici_durum_silinince_6": pay(yeni_dogru(T, temiz[kol]["silik"], dunya)[6]),
                          "ag_sha256": sha(temiz_ag5(P[kol]))}
        if kol != "A":
            k["fark_A"] = {str(L): karsilastir(dog[kol][L], dog["A"][L], grup[L], olcek["ornekleme"]) for L in grup}
            k["egri"], k["egitim_cpu_s"], k["cevrimici"] = egri[kol], sure[kol], ogrenme_ozeti(Y[kol])
        o["kol"][kol] = k
    cift = [("D", x) for x in ("L", "F", "I", "C", "H")] + ([("DE", "LE"), ("D", "DT"), ("D", "D0"), ("D", "DZ"), ("D", "W2"), ("D", "W5")] if "DE" in kollar else [])
    o["kiyas"] = {"%s-%s" % c: {str(L): karsilastir(dog[c[0]][L], dog[c[1]][L], grup[L], olcek["ornekleme"]) for L in (4, 6, 7, 8)} for c in cift}
    bozuk = D[T[6]["yer"]][:, 1] == ortak.isaretler(tohum)[2][1]
    if not np.array_equal(bozuk, T[6]["v"][:, 1] == 1):
        raise Durdur("Zemin eşlemesi bozuk.")
    o["iz_katkisi"], o["tani"], o["geri_alma"] = iz_katkisi(p0, tohum, dunya, sira, Y["D"]), {k: tani5(P[k], tohum, dunya, olcek) for k in ("A", "D", "C", "H")}, geri_alma(P, p0, D, U)
    ayni = lambda a, b, n: all(np.array_equal(Y[a][x][:n], Y[b][x][:n]) for x in ("eylem", "sinyal", "stok_farki"))
    o["esleme"] = {"ilk_devre_kararlari_ayni": all(ayni("D", k, 1) for k in ANA[1:]), "butce_esit": len({json.dumps({a: b for a, b in Y[k]["butce"].items() if a in ("tur", "karar", "guncelleme", "yeni_tur_sunumu", "eski_kayit_sunumu", "kesif")}) for k in ANA[1:]}) == 1,
                   "baslangic_kararlari_ayni": set(ilk_egri) == {sha((temiz["A"]["acik"][egri_yer] > 0).tobytes())}}
    ad = "%s_%s_S%d_Y%d" % (tohum, dunya, bas, sira)
    d = {"birimler/%s.json" % ad: guzel(o), "ozel/yasam_kaydi_%s.npz" % ad: npz_bayt({"%s_%s" % (k, a): x.astype(np.int8) for k in kollar for a, x in Y[k].items() if a != "butce"}),
         "ozel/dogru_bitleri_%s.npz" % ad: npz_bayt({k: np.packbits(np.concatenate([dog[k][L] for L in (4, 6, 7, 8)])) for k in dog})}
    d.update({"temiz_ag/%s_%s.npz" % (ad, k): temiz_ag5(P[k]) for k in ("D", "C", "H")})
    return d


def birim_calis(is_dizini, ad):
    """Ayrı süreç: yalnız doğrulanmış girdi kopyalarını okur, çıktıyı geçici klasöre yazar. Drive'ı görmez."""
    y = Path(is_dizini)
    t, d, b, s = ad.split("_")
    oku = lambda a: npz_oku((y / (a + ".npz")).read_bytes())
    kayit = (oku("t1_%s_%s" % (t, d)), oku("t2_%s_%s" % (t, d)), oku("t4_%s_%s_%s" % (t, d, b)))
    c = io.BytesIO()
    np.savez(c, **{k: np.frombuffer(v, np.uint8) for k, v in birim_olc5(oku("ag_%s_%s_%s" % (t, d, b)), kayit, int(t), d, int(b[1:]), int(s[1:]), json.loads((y / "ayar.json").read_text("utf-8"))).items()})
    ortak.guvenli_yaz(y / (ad + ".cikti"), c.getvalue(), True)


# ───────────────────────── 9. ÖNCEDEN SABİT KARAR KURALLARI ─────────────────────────
def hukumler5(B):
    """B: birim adı -> birim JSON. Hükümler ayrı ayrıdır: OLUMLU, OLUMSUZ, BELIRSIZ, GECERSIZ."""
    adlar = ["%s_%s_S%d_Y%d" % (t, d, b, s) for t in TOHUMLAR for d in DUNYALAR for b in BASLANGIC for s in SIRALAR]
    if any(a not in B for a in adlar):
        return {k: {"hukum": "BELIRSIZ", "neden": "Eksik birim var."} for k in ("ogrenme", "erken", "erken_baglam", "yasam", "aktarim", "koruma", "mimari", "bilgi_kontrolu")}
    a = lambda k, u, L="6": yuzde(B[u]["kol"][k]["olcum"][L]["dogru"])
    ort = lambda f, q=adlar: float(np.mean([f(u) for u in q]))
    kok = lambda t, s=None: [u for u in adlar if u.startswith("%s_" % t) and (s is None or u.endswith("_Y%d" % s))]
    koken = lambda f: {str(t): {"Y%d" % s: round(ort(f, kok(t, s)), 4) for s in SIRALAR} for t in TOHUMLAR}
    tutarli = lambda f: sum(all(x > 0 for x in v.values()) for v in koken(f).values())
    gecerli = all(z["kol"][k]["temiz"]["karar_ayni"] for z in B.values() for k in ANA) and all(all(z["geri_alma"].values()) and all(z["esleme"].values()) for z in B.values())
    H, K = {}, KURAL

    def ogrenme(k):
        fa, ff = lambda u: a(k, u) - a("A", u), lambda u: a(k, u) - a("F", u)
        esik = ort(lambda u: a(k, u)) >= K["dogruluk6"] and ort(fa) >= K["artis"] and ort(ff) >= K["karisik_fark"]
        yon = sum(all(koken(fa)[str(t)]["Y%d" % s] > 0 and koken(ff)[str(t)]["Y%d" % s] > 0 for s in SIRALAR) for t in TOHUMLAR) >= K["koken"]
        return {"hukum": "GECERSIZ" if not gecerli else "OLUMLU" if esik and yon else "BELIRSIZ" if esik else "OLUMSUZ", "dogruluk6": ort(lambda u: a(k, u)), "A_farki": ort(fa), "F_farki": ort(ff),
                "koken_A_farki": koken(fa), "koken_F_farki": koken(ff), "ag_bazinda_75": sum(a(k, u) >= K["dogruluk6"] for u in adlar), "ag": len(adlar)}
    H["ogrenme"] = ogrenme("D")
    H["diger_kollar"] = {k: ogrenme(k) for k in ("I", "L", "C", "H")}
    ilk = lambda u: yuzde(B[u]["kol"]["D"]["yasam"]["ilk_iki"]) - yuzde(B[u]["kol"]["L"]["yasam"]["ilk_iki"])
    f = ort(ilk)
    H["erken"] = {"hukum": "GECERSIZ" if not gecerli else "OLUMSUZ" if f < K["erken_fark"] else "OLUMLU" if tutarli(ilk) >= K["koken"] else "BELIRSIZ", "fark": f, "koken": koken(ilk)}
    e = [u for u in adlar if "DE" in B[u]["kol"]]
    z1 = lambda k, u: yuzde(B[u]["kol"][k]["olcum"]["6"]["zemin1"])
    bf = {u: z1("DE", u) - z1("LE", u) for u in e}
    kb = {str(t): round(float(np.mean([x for u, x in bf.items() if u.startswith("%s_" % t)])), 4) for t in TOHUMLAR}
    f = float(np.mean(list(bf.values())))
    H["erken_baglam"] = {"hukum": "OLUMSUZ" if f < K["baglam_fark"] else "OLUMLU" if sum(x > 0 for x in kb.values()) >= K["koken"] else "BELIRSIZ", "fark": f, "koken": kb,
                         "DE_zemin1": float(np.mean([z1("DE", u) for u in e])), "LE_zemin1": float(np.mean([z1("LE", u) for u in e])), "A_zemin1": float(np.mean([z1("A", u) for u in e])), "ag": len(e)}
    tur = lambda k: np.array([B[u]["kol"][k]["yasam"]["tur"] for u in adlar], float)

    def yasam(k):
        x = tur(k) - tur("A")                                # [birim, bölüm]; bölümler bütün birimlerde eşlenmiş
        i = rng5(11).integers(0, x.shape[1], (4000, x.shape[1]))
        ar = [round(float(q), 3) for q in np.quantile(x.mean(0)[i].mean(1), [.025, .975])]
        kk = {str(t): round(float(np.mean([x[adlar.index(u)].mean() for u in kok(t)])), 4) for t in TOHUMLAR}
        return {"hukum": "OLUMSUZ" if x.mean() < K["yasam_artis"] else "OLUMLU" if ar[0] > 0 else "BELIRSIZ", "fark": float(x.mean()), "aralik95": ar, "koken": kk, "ortanca_fark": float(np.median(x)),
                "ortalama_tur": float(tur(k).mean()), "A_ortalama_tur": float(tur("A").mean())}
    H["yasam"] = yasam("D") if gecerli else {**yasam("D"), "hukum": "GECERSIZ"}
    H["yasam_diger"] = {k: yasam(k) for k in ("I", "L", "F", "C", "H")}

    def aktarim(k):
        o = {L: {"dogruluk": ort(lambda u: a(k, u, L)), "A_farki": ort(lambda u: a(k, u, L) - a("A", u, L)), "koken": koken(lambda u: a(k, u, L) - a("A", u, L))} for L in ("7", "8")}
        ok = all(x["dogruluk"] >= K["uzak_dogruluk"] and x["A_farki"] >= K["uzak_artis"] for x in o.values())
        return {"hukum": "GECERSIZ" if not gecerli else "OLUMLU" if ok else "OLUMSUZ", "uzunluk": o}

    def koruma(k):
        kotu = []
        for u in adlar:
            x, y = B[u]["kol"][k]["t4"], B[u]["kol"]["A"]["t4"]
            if x["eski"][0] < K["eski_en_az"]:
                kotu.append("%s eski görev %d/64" % (u, x["eski"][0]))
            kotu += ["%s %s ara %.1f puan" % (u, L, yuzde(x[L]) - yuzde(y[L])) for L in ("4", "6", "7", "8") if yuzde(y[L]) - yuzde(x[L]) > K["kayip_en_cok"]]
        kayip = lambda q: round(max(0.0, max(yuzde(B[u]["kol"]["A"]["t4"][L]) - yuzde(B[u]["kol"][k]["t4"][L]) for u in adlar for L in q)), 4)
        return {"hukum": "GECERSIZ" if not gecerli else "OLUMSUZ" if kotu else "OLUMLU", "ihlaller": kotu, "eski_en_dusuk": min(B[u]["kol"][k]["t4"]["eski"][0] for u in adlar), "en_buyuk_kayip": kayip("4678"),
                "iki_uc_ara_en_buyuk_kayip": kayip("23"), "eski_yasam_en_dusuk": min(B[u]["kol"][k]["eski_yasam"]["gecilen"] for u in adlar)}
    H["aktarim"], H["koruma"] = aktarim("D"), koruma("D")
    H["aktarim_diger"], H["koruma_diger"] = {k: aktarim(k) for k in ("L", "C", "H")}, {k: koruma(k) for k in ("I", "L", "F", "C", "H")}
    m = {}
    for k in ("C", "H"):
        g = lambda u: a(k, u) - a("D", u)
        m[k] = {"hukum": "USTUN" if ort(g) >= K["mimari_fark"] and tutarli(g) == len(TOHUMLAR) else "BELIRSIZ" if ort(g) >= K["mimari_fark"] else "USTUNLUK_GOSTERILMEDI", "fark": ort(g), "koken": koken(g)}
    H["mimari"] = {"hukum": "GECERSIZ" if not gecerli else "GEREKLI" if H["ogrenme"]["hukum"] != "OLUMLU" and any(H["diger_kollar"][k]["hukum"] == "OLUMLU" and m[k]["hukum"] == "USTUN" for k in m) else
                   "GEREKMEDI" if H["ogrenme"]["hukum"] == "OLUMLU" else "BELIRSIZ", "kol": m}
    g = lambda u: a("I", u) - a("D", u)
    H["bilgi_kontrolu"] = {"hukum": H["diger_kollar"]["I"]["hukum"], "I_dogruluk6": ort(lambda u: a("I", u)), "D_farki": ort(g), "koken": koken(g)}
    return H


# ───────────────────────── 10. SALT OKUNUR KAYNAKLAR VE BAŞLANGIÇ ─────────────────────────
def kaynak_yolu5(kok, ad):
    return Path(kok) / ad / "gercek" / KAYNAKLAR[ad][0] / KAYNAKLAR[ad][1]


KOD_YERI = {"QHM_TEST001_T4.py": "TEST002", "QHM_TEST002_T4.py": "TEST002", "QHM_TEST003_CPU.py": "TEST003", "QHM_TEST004_CPU.py": "TEST004"}


def kod_denetle5(K):
    """Gömülü ortak parçalar, arşivlerde mühürlü özgün kodla harfi harfine aynı mı? Arşivdeki kod çalıştırılmaz."""
    o, burada = {}, ortak.kod_parcalari(Path(ortak.__file__).read_text("utf-8"))
    for dosya, k in ortak.KAYNAK.items():
        b = K[KOD_YERI[dosya]].oku("kod/" + dosya)
        p = ortak.kod_parcalari(b.decode("utf-8"))
        fark = [a for a, h in k["parca"].items() if p.get(a) != h or burada.get(a) != h]
        if sha(b) != k["dosya"] or fark:
            raise Durdur("Ortak kod arşivdeki özgün kodla aynı değil: %s %s" % (dosya, fark))
        o[dosya] = {"sha256": sha(b), "alinan_parca": len(k["parca"])}
    return o


def ag_adlari():
    return ["%s_%s_S%d" % (t, d, b) for t in TOHUMLAR for d in DUNYALAR for b in BASLANGIC]


def baslangic_denetimi5(K):
    """On iki TEST004 D ağı kendi panelinde yeniden ölçülür; TEST004.json ile tek tek ve toplamda aynı olmalı."""
    b = K["TEST004"].oku("TEST004.json")
    if sha(b) != T4_JSON_SHA:
        raise Durdur("TEST004.json özeti beklenenden farklı.")
    t4, n, o, top = json.loads(b), [], {}, {}
    for ad in ag_adlari():
        t, d, _ = ad.split("_")
        D, U, T = ortak.panel_dizileri(int(t), ortak.OLCEK)
        ham = K["TEST004"].oku("temiz_ag/%s_D.npz" % ad)
        p = temiz_ag_denetle5(ham)
        f = tara(p, D, U)
        g = {str(L): pay(x) for L, x in ortak.panel_dogru(T, f, d).items()}
        g["yasam"] = ortak.yasam_ozeti(ortak.yasamlar((f[T["yasam"]["yer"]] > 0).astype(int), T["yasam"]["varyant"], d))["gecilen"]
        z = t4["birimler"][ad]["kol"]["D"]
        beklenen = {**{L: z["olcum"][L]["dogru"] for L in "2345678"}, "eski": z["eski"]["dogru"], "yasam": z["yasam"]["gecilen"]}
        n += ["%s %s: %s, TEST004 kaydı %s" % (ad, L, g[L], beklenen[L]) for L in beklenen if g[L] != beklenen[L]]
        o[ad] = g
        for L in BEKLENEN:
            top[L] = [x + y for x, y in zip(top.get(L, [0, 0]), g[L])]
    n += ["Toplam %s: %s, beklenen %s" % (L, top[L], BEKLENEN[L]) for L in BEKLENEN if top[L] != BEKLENEN[L]]
    v, q = json.loads(K["TEST004"].oku("veri_bolmesi.json"))["ozet"], bolme()
    n += ["Veri bölmesi TEST004 kaydından farklı: " + a for a in q if v[a] != sha(q[a].astype("<i8").tobytes())]
    return {"ag": o, "toplam": top, "uyusmazlik": n}


def kalibrasyon(olcek):
    """Görev zorluğu: aynı yaşam panelinde referans politikalar (ağsız)."""
    yp = {K: yasam_paneli5(olcek, K) for K in (3, 5)}
    n = sum(len(panel5(olcek)[L]) for L in (4, 6))
    v = np.tile(V16, (n, 1))
    y, r = hedef5(v, "A"), rng5(12)
    pol = {"ideal": y, "rastgele": None, "sabit_kapi": np.zeros(len(v), int), "yalniz_son_isaret": v[:, 3], "zemini_yok_sayan": hedef5(v * [1, 0, 1, 1], "A"), "hep_yanlis": 1 - y}
    o = {}
    for k, a in pol.items():
        o[k] = {}
        for K in (3, 5):
            q = r.random(yp[K]["satir"].shape) < .5 if a is None else (a == y)[yp[K]["satir"]]
            x = yasam_oyna(q, yp[K])
            o[k]["karar%d" % K] = {**x["ozet"], "kapi_dogru": pay(q)}
            if K == 3:
                o[k]["tur"] = x["tur"].tolist()
    return {"politika": o, "toplu_teslim_olasiligi": {str(K): [round(x, 6) for x in toplu_olasilik(K)] for K in (3, 5)}}


def kimlikler5(olcek):
    """Deney kimliği kod, plan ve kaynaklardan; koşu kimliği ayrıca ortamdan türer. Saat ve E/H girmez."""
    d = sha(guzel({"kod": sha(Path(__file__).read_bytes()), "ortak": sha(Path(ortak.__file__).read_bytes()), "plan": sha(PLAN_METNI.encode()), "kaynak": KAYNAKLAR, "tohumlar": list(TOHUMLAR),
                   "siralar": list(SIRALAR), "baslangic": list(BASLANGIC), "olcek": olcek, "ayar": AYAR5, "kol": KOL, "kural": KURAL, "sema": SEMA}))[:16]
    return d, "K0001-" + sha(guzel({"deney": d, **ortak.ortam_ozeti()}))[:8]


def birimleri_calistir5(adlar, is_dizini, bitti, isci):
    """Birimler ayrı süreçlerde koşar; biten birim hemen kaydedilir. Kesilirse yalnız kaydedilmemiş birim aynı tohumlarla baştan yapılır."""
    kuyruk, acik = list(adlar), {}
    ortam = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        while kuyruk or acik:
            while kuyruk and len(acik) < isci:
                a = kuyruk.pop(0)
                g = open(Path(is_dizini) / (a + ".hata"), "w+", encoding="utf-8")
                acik[a] = (subprocess.Popen([sys.executable, "-I", str(Path(__file__).resolve()), "--birim", str(is_dizini), a], env=ortam, stdout=g, stderr=g), g)
            for a, (s, g) in list(acik.items()):
                if s.poll() is None:
                    continue
                g.seek(0)
                m = g.read()
                g.close()
                del acik[a]
                if s.returncode:
                    raise Durdur("Birim %s tamamlanamadı: %s" % (a, m.strip()[-300:]))
                with np.load(Path(is_dizini) / (a + ".cikti"), allow_pickle=False) as z:
                    bitti(a, {k: z[k].tobytes() for k in z.files})
            time.sleep(.05)
    finally:
        for s, g in acik.values():
            s.kill()
            s.wait()
            g.close()


# ───────────────────────── 11. TABLOLAR VE EĞRİLER ─────────────────────────
def tablolar5(s):
    y = lambda p: round(yuzde(p), 4) if p[1] else ""
    d, c, e, ya, t, f, o, z_, m, kn, ka = ([] for _ in range(11))
    for u, b in s["birimler"].items():
        a0 = u.split("_")
        for kol, k in b["kol"].items():
            a = a0 + [kol]
            for L, x in k["olcum"].items():
                q = k.get("fark_A", {}).get(L)
                d.append(a + [L, *x["dogru"], y(x["dogru"]), x["dengeli_yuzde"], x["marj_dogru_yon"], x["log_kaybi"], y(x["zemin0"]), y(x["zemin1"])] + ([q["fark_puan"], *q["aralik95"], *q["duzelen"], *q["bozulan"]] if q else [""] * 7))
                c += [a + [L, i, *x["cift_" + i]["karar_degisen"], y(x["cift_" + i]["karar_degisen"]), *x["cift_" + i]["ikisi_de_dogru"], y(x["cift_" + i]["ikisi_de_dogru"])] for i in ("ihtiyac", "zemin", "ilk", "son")]
            e += [a + [x["tur"], *x["6"], y(x["6"]), y(x["zemin1"])] for x in k.get("egri", [])]
            v, w = k["yasam"], k["yasam5"]
            ya.append(a + [v["ortalama_tur"], v["medyan_tur"], *v["tamamlayan"], v["susuzluktan_olen"], v["acliktan_olen"], y(v["toplu_teslim"]), y(v["stok_azalan"]), y(v["dusuk_stokta"]), *[y(x) for x in v["konum_dogru"]], w["ortalama_tur"], *k["tek_secim_etkisi"]])
            t += [a + [L, *x, y(x), k["t4_bozulan"][L] if L != "eski" else len(k["t4_bozulan"]["eski"])] for L, x in k["t4"].items()] + [a + ["eski_yasam", k["eski_yasam"]["gecilen"], 64, "", ""]]
            z_ += [a + [x["no"], " ".join(map(str, x["isaretler"]))] for x in k["t4_bozulan"]["eski"]]
            if "cevrimici" in k:
                v, w = k["cevrimici"], k["cevrimici"]["butce"]
                o += [a + [x["tur"], *[y(q) for q in x["kendi_dogru"][:3]], y(x["toplu_arti"])] for x in v["dilim128"]]
                m.append(a + [w["tur"], w["karar"], w["guncelleme"], w["yeni_tur_sunumu"], w["eski_kayit_sunumu"], w["kesif"], w["ogrenen_sayi"], w["gecici"]["banka_sayisi"], w["gecici"]["iyilestirici"], w["olum"], *v["degisen_sinyal"],
                              v["kalan_korelasyon"], v["dogru_sayisiyla_korelasyon"]["gercek"], v["dogru_sayisiyla_korelasyon"]["verilen"], v["ust_sinirda_basari"], k["egitim_cpu_s"]])
        f += [a0 + [q, L, x["fark_puan"], *x["aralik95"], *x["duzelen"], *x["bozulan"]] for q, r in b["kiyas"].items() for L, x in r.items()]
        kn += [a0 + [kol, q, *x, y(x)] for kol, r in b["tani"].items() for q, x in r.items()]
        ka += [a0 + [j + 1, x["ortalama_iz"], x["norm"], x["tama_kosinus"], x["ideal_kosinus"]] for j, x in enumerate(b["iz_katkisi"]["konum"])] + [a0 + ["hepsi", "", b["iz_katkisi"]["tam"]["norm"], 1, b["iz_katkisi"]["tam"]["ideal_kosinus"]]]
    b = ["koken", "dunya", "baslangic", "sira"]
    return {
        "dogruluk.csv": csv_bayt(b + ["kol", "ara", "dogru", "toplam", "yuzde", "dengeli_yuzde", "dogru_yonlu_marj", "log_kaybi", "zemin0_yuzde", "zemin1_yuzde", "A_farki_puan", "alt95", "ust95", "duzelen", "A_yanlis", "bozulan", "A_dogru"], d),
        "ciftler.csv": csv_bayt(b + ["kol", "ara", "cevrilen", "karar_degisen", "cift", "yuzde", "ikisi_de_dogru", "cift2", "yuzde2"], c),
        "ogrenme_egrisi.csv": csv_bayt(b + ["kol", "tur", "ara6_dogru", "ara6_toplam", "ara6_yuzde", "ara6_zemin1_yuzde"], e),
        "konum_ogrenme.csv": csv_bayt(b + ["kol", "tur", "birinci_yuzde", "ikinci_yuzde", "ucuncu_yuzde", "toplu_olumlu_yuzde"], o),
        "yasam.csv": csv_bayt(b + ["kol", "ortalama_tur", "medyan_tur", "tamamlayan", "bolum", "susuzluktan_olen", "acliktan_olen", "toplu_teslim_yuzde", "stok_azalan_yuzde", "dusuk_stok_yuzde", "konum1", "konum2", "konum3", "bes_kararli_ortalama_tur",
                                   "tek_secim_etkisi1", "tek_secim_etkisi2", "tek_secim_etkisi3"], ya),
        "eski_beceri.csv": csv_bayt(b + ["kol", "panel", "dogru", "toplam", "yuzde", "bozulan"], t), "eski_gorevde_bozulan.csv": csv_bayt(b + ["kol", "ornek_no", "isaretler"], z_),
        "kol_karsilastirma.csv": csv_bayt(b + ["kiyas", "ara", "fark_puan", "alt95", "ust95", "duzelen", "taban_yanlis", "bozulan", "taban_dogru"], f), "sondalar.csv": csv_bayt(b + ["kol", "okunan", "dogru", "toplam", "yuzde"], kn),
        "iz_katkisi.csv": csv_bayt(b + ["konum", "ortalama_iz", "norm", "tama_kosinus", "ideal_kosinus"], ka),
        "butce_ve_sinyal.csv": csv_bayt(b + ["kol", "tur", "karar", "guncelleme", "yeni_tur_sunumu", "eski_kayit_sunumu", "kesif", "ogrenen_sayi", "gecici_banka", "gecici_iyilestirici", "olum", "degisen_sinyal", "toplam", "kalan_korelasyon",
                                              "dogru_sayisi_gercek_korelasyon", "dogru_sayisi_verilen_korelasyon", "ust_sinirda_basari", "egitim_cpu_s"], m)}


RENK = ("#257de0", "#f47230", "#00b894", "#f2a600")          # sıralı ve sabit; köken veya kol rengi değişmez


def _cerceve(g, y, baslik, lejant):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="system-ui,sans-serif" font-size="11" fill="#666666">' % (g, y), '<rect width="%d" height="%d" fill="#ffffff"/>' % (g, y),
         '<text x="40" y="24" font-size="15" font-weight="600" fill="#191919">%s</text>' % baslik]
    x = 40
    for c, m in lejant:
        o.append('<path d="M%d 44h18" stroke="%s" stroke-width="2"/><text x="%d" y="48">%s</text>' % (x, c, x + 24, m))
        x += 44 + 7 * len(m)
    return o


def ogrenme_svg(s):
    """Her kol ayrı çerçeve; çizgiler üç köken (dört başlangıç-dünya ve iki sıranın ortalaması)."""
    G, YU, B = 250, 130, s["birimler"]
    o = _cerceve(880, 460, "Yeni görevde 6 ara doğruluğu (%), yaşanan tur sayısına göre", [(RENK[i], "köken %d" % t) for i, t in enumerate(TOHUMLAR)])
    x = [e["tur"] for e in next(iter(B.values()))["kol"]["D"]["egri"]]
    for q, k in enumerate(ANA[1:]):
        x0, y0 = 40 + (q % 3) * 280, 76 + (q // 3) * 190
        px, py = lambda i: x0 + 8 + i * (G - 16) / max(len(x) - 1, 1), lambda v: y0 + 14 + YU * (1 - v / 100)
        o.append('<text x="%d" y="%d" font-size="12" font-weight="600" fill="#191919">%s</text>' % (x0, y0, KOL_ADI[k]))
        for v in (0, 50, 100):
            o.append('<path d="M%d %.1fh%d" stroke="#e7e7e7"/>' % (x0, py(v), G))
            if q % 3 == 0:
                o.append('<text x="%d" y="%.1f" text-anchor="end">%d</text>' % (x0 - 6, py(v) + 4, v))
        if k == "D":
            o.append('<path d="M%d %.1fh%d" stroke="#666666" stroke-width="1.5" stroke-dasharray="6 4"/>' % (x0, py(KURAL["dogruluk6"]), G))
        o += ['<text x="%.1f" y="%d" text-anchor="middle" font-size="10">%d</text>' % (px(i), y0 + YU + 30, v) for i, v in enumerate(x)]
        for i, t in enumerate(TOHUMLAR):
            z = [np.mean([yuzde(b["kol"][k]["egri"][j]["6"]) for u, b in B.items() if u.startswith("%s_" % t)]) for j in range(len(x))]
            o.append('<polyline fill="none" stroke="%s" stroke-width="2" stroke-linejoin="round" points="%s"/>' % (RENK[i], " ".join("%.1f,%.1f" % (px(j), py(v)) for j, v in enumerate(z))))
            o += ['<circle cx="%.1f" cy="%.1f" r="4" fill="%s" stroke="#ffffff" stroke-width="2"><title>köken %d, %d tur: %%%s</title></circle>' % (px(j), py(v), RENK[i], t, x[j], tr(v)) for j, v in enumerate(z)]
    o.append('<text x="40" y="448">Yatay eksende noktalar eşit aralıklıdır. Rastgele seçim %50 verir. Kesik çizgi: D için önceden konan %75 ölçütü. Sayılar: tablolar/ogrenme_egrisi.csv</text></svg>')
    return ("\n".join(o) + "\n").encode("utf-8")


def yasam_svg(s):
    """Hayatta kalan bölüm oranı: A, D, F ve ideal politika; bütün birimlerin ortalaması."""
    B, S = s["birimler"], s["olcek"]["en_cok"]
    seri = [("A donmuş", np.concatenate([b["kol"]["A"]["yasam"]["tur"] for b in B.values()])), ("D toplu sonuç", np.concatenate([b["kol"]["D"]["yasam"]["tur"] for b in B.values()])),
            ("F karıştırılmış", np.concatenate([b["kol"]["F"]["yasam"]["tur"] for b in B.values()])), ("ideal politika", np.array(s["kalibrasyon"]["politika"]["ideal"]["tur"]))]
    o = _cerceve(720, 360, "Hayatta kalan bölümler (%), tur ilerledikçe", [(RENK[i], a) for i, (a, _) in enumerate(seri)])
    px, py = lambda t: 50 + t * 520 / S, lambda v: 70 + 230 * (1 - v / 100)
    for v in (0, 25, 50, 75, 100):
        o.append('<path d="M50 %.1fh520" stroke="#e7e7e7"/><text x="44" y="%.1f" text-anchor="end">%d</text>' % (py(v), py(v) + 4, v))
    for t in range(0, S + 1, max(S // 4, 1)):
        o.append('<text x="%.1f" y="318" text-anchor="middle">%d</text>' % (px(t), t))
    for i, (a, x) in enumerate(seri):
        z = [100 * float((x >= t).mean()) for t in range(S + 1)]
        o.append('<polyline fill="none" stroke="%s" stroke-width="2" stroke-linejoin="round" points="%s"><title>%s</title></polyline>' % (RENK[i], " ".join("%.1f,%.1f" % (px(t), py(v)) for t, v in enumerate(z)), a))
    son = sorted([(100 * float((x >= S).mean()), a, i) for i, (a, x) in enumerate(seri)], reverse=True)
    y = -99.0
    for v, a, i in son:                                      # uç etiketleri; çakışırsa aşağı kaydırılır ve ince çizgiyle bağlanır
        y = max(py(v), y + 15)
        o.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="#666666" stroke-width="0.5"/><text x="592" y="%.1f">%s %%%s</text>' % (px(S) + 2, py(v), 588, y, y + 4, a, tr(v, 0)))
    o.append('<text x="50" y="346">Yatay eksen: tamamlanan tur. Bütün kollar aynı ihtiyaç ve çevre rastgeleliğini görür. Sayılar: tablolar/yasam.csv</text></svg>')
    return ("\n".join(o) + "\n").encode("utf-8")


# ───────────────────────── 12. RAPOR ─────────────────────────
HUKUM_ADI = {"OLUMLU": "olumlu", "OLUMSUZ": "olumsuz", "BELIRSIZ": "BELİRSİZ", "GECERSIZ": "GEÇERSİZ", "USTUN": "üstün", "USTUNLUK_GOSTERILMEDI": "üstünlük gösterilmedi", "GEREKLI": "gerekli göründü", "GEREKMEDI": "gerekmedi"}
SORULAR = ("194 parametreli yol toplu ve gecikmiş sonuçtan öğrenebildi mi?", "İlk kararlar da gelişti mi, yoksa son seçimler tek başına yeterli miydi?", "Gelişim daha uzun yaşam ve daha az ihtiyaç kaybı sağladı mı?",
           "Yeni bir mimari gerekti mi ve hangi somut sınıra çözüm getirdi?", "Eski öğrenci hangi becerileri korudu veya kaybetti?", "Dibekgöz'e aktarılmadan önce yalnız kopya öğrencide ne sınanabilir?")
yz = lambda x: "%" + tr(x)
pu = lambda x: ("+" if x > 0 else "") + tr(x)


def alti_cevap(s):
    """İlk sayfanın yanıtları. Yalnız önceden sabit hükümlerden ve sayılardan üretilir."""
    B, H = s["birimler"], s["hukumler"]
    ort = lambda k, L="6", q=None: float(np.mean([yuzde(b["kol"][k]["olcum"][L][q or "dogru"]) for b in B.values() if k in b["kol"]]))
    kok = lambda k: ", ".join("%s: %s" % (t, yz(np.mean([yuzde(b["kol"][k]["olcum"]["6"]["dogru"]) for u, b in B.items() if u.startswith("%s_" % t)]))) for t in TOHUMLAR)
    o, D, c = H["ogrenme"], H["ogrenme"]["hukum"], {}
    bas = {"OLUMLU": "Evet, bu yapay görevin sınırları içinde.", "OLUMSUZ": "Önceden konan ölçüte göre hayır.", "BELIRSIZ": "Belirsiz: ortalama ölçütü geçti, kökenler arasında tutarlı değil.", "GECERSIZ": "Ölçüm geçersiz; denetimlerden biri bozuk."}[D]
    c[1] = ["%s 6 arada doğruluk: donmuş %s, D %s, sonucu karıştırılan eş (F) %s. D'nin farkı donmuşa göre %s, F'ye göre %s puan." % (bas, yz(ort("A")), yz(ort("D")), yz(ort("F")), pu(o["A_farki"]), pu(o["F_farki"])),
            "Kökenlere göre D: %s. Tek tek %d ağın %d'i %%%d sınırına ulaştı." % (kok("D"), o["ag"], o["ag_bazinda_75"], KURAL["dogruluk6"]),
            "Her seçimin kendi gürültülü sonucu verilseydi (I) aynı 194 sayı %s öğreniyordu. Aradaki %s puan, toplu ve belirsiz sonucun bedelidir." % (yz(ort("I")), tr(H["bilgi_kontrolu"]["D_farki"])),
            "Sonucu geçmiş kararlara bağlayan iz elle tasarlandı: her karar aynı hatadan kendi iziyle pay alır. Ağ, hangi kararın sorumlu olduğunu kendiliğinden keşfetmedi."]
    e, b = H["erken"], H["erken_baglam"]
    kl = [np.mean([yuzde(x["kol"]["D"]["yasam"]["konum_dogru"][j]) for x in B.values()]) for j in range(3)]
    c[2] = ["Birinci, ikinci ve son kararda doğruluk: %s, %s, %s. Kural her konumda aynı olduğu için konumlar birlikte gelişir." % tuple(yz(x) for x in kl),
            "Yalnız son kararın izi (L) 6 arada %s verdi. İlk iki kararda D'nin L'den farkı %s puan; çoklu iz üstünlüğü hükmü: %s." % (yz(ort("L")), pu(e["fark"]), HUKUM_ADI[e["hukum"]]),
            "Ayrı tanı: ters zemin yalnız ilk iki kararda görülünce, bütün izlerle (DE) bu bağlamda %s, yalnız son izle (LE) %s. Erken izlerin gerekliliği hükmü: %s." % (yz(b["DE_zemin1"]), yz(b["LE_zemin1"]), HUKUM_ADI[b["hukum"]])]
    if e["hukum"] == "OLUMSUZ" and b["hukum"] == "OLUMLU":
        c[2].append("Yani son seçimler ortak kuralı öğretmeye büyük ölçüde yetti; yalnız erken kararlarda görülen bilgi için erken izler gerekliydi.")
    y = H["yasam"]
    oz = lambda k, a: float(np.mean([yuzde(x["kol"][k]["yasam"][a]) for x in B.values()]))
    c[3] = ["Yaşam hükmü: %s. Ortalama yaşam donmuşta %s, D'de %s tur (en çok %d); fark %s tur, %%95 aralık [%s; %s]." % (HUKUM_ADI[y["hukum"]], tr(y["A_ortalama_tur"]), tr(y["ortalama_tur"]), s["olcek"]["en_cok"], pu(y["fark"]), *(tr(x) for x in y["aralik95"])),
            "Kökenlere göre fark: %s tur." % ", ".join("%s: %s" % (t, pu(x)) for t, x in y["koken"].items()),
            "Stoku azalan turların oranı %s > %s; düşük stokta geçen süre %s > %s; bölümü tamamlama %s > %s." % tuple(yz(oz(k, a)) for a in ("stok_azalan", "dusuk_stokta", "tamamlayan") for k in ("A", "D")),
            "Karıştırılmış eşin (F) yaşam farkı %s tur; yaşam kazancını okurken bu da dikkate alınmalı." % pu(H["yasam_diger"]["F"]["fark"])]
    m = H["mimari"]
    c[4] = [{"GEREKMEDI": "Ana ölçüt için gerekmedi.", "GEREKLI": "Evet, 194 sayı ölçütü karşılamadı ve daha geniş kol karşıladı.", "BELIRSIZ": "Belirsiz: 194 sayı ölçütü karşılamadı, daha geniş kolların üstünlüğü de kesinleşmedi.", "GECERSIZ": "Ölçüm geçersiz."}[m["hukum"]] +
            " Toplu sonuçla H (eski yola dokunmayan 4 yeni birim, 388 sayı) %s, C (bütün ağ) %s." % (yz(ort("H")), yz(ort("C")))]
    c[4] += ["%s'nin D'den farkı %s puan: %s." % (k, pu(m["kol"][k]["fark"]), HUKUM_ADI[m["kol"][k]["hukum"]]) for k in ("H", "C")]
    q = lambda k: next(iter(B.values()))["kol"][k]["cevrimici"]["butce"]
    sn = lambda k: float(np.mean([x["kol"][k]["egitim_cpu_s"] for x in B.values()]))
    c[4].append("Öğrenen sayı D %d, H %d, C %d; ortalama eğitim süresi %s, %s, %s işlemci saniyesi. Deneyim sayısı aynıdır." % (*(q(k)["ogrenen_sayi"] for k in ("D", "H", "C")), *(tr(sn(k), 2) for k in ("D", "H", "C"))))
    k = H["koruma"]
    c[5] = ["Koruma hükmü: %s. Eski görevde en düşük %d/64; TEST004'ün 4, 6, 7, 8 aralarında en büyük kayıp %s puan." % (HUKUM_ADI[k["hukum"]], k["eski_en_dusuk"], tr(k["en_buyuk_kayip"])) + (" İhlaller: %s." % "; ".join(k["ihlaller"][:6]) if k["ihlaller"] else ""),
            "Ölçüt dışında: 2-3 arada en büyük kayıp %s puan; eski yaşam panelinde en düşük %s/64 geçit." % (tr(k["iki_uc_ara_en_buyuk_kayip"]), tr(k["eski_yasam_en_dusuk"]))]
    dt = [(b_["kol"]["DT"]["t4"]["eski"][0], yuzde(b_["kol"]["DT"]["t4"]["6"])) for b_ in B.values() if "DT" in b_["kol"]]
    if dt:
        c[5].append("Eski kayıt tekrarı kapatılınca (DT) eski görev en düşük %d/64, eski 6 ara ortalaması %s: koruma büyük ölçüde bu tekrardan geliyor." % (min(x[0] for x in dt), yz(np.mean([x[1] for x in dt]))) if min(x[0] for x in dt) < k["eski_en_dusuk"] else
                    "Eski kayıt tekrarı kapatılınca (DT) eski görev en düşük %d/64, eski 6 ara ortalaması %s." % (min(x[0] for x in dt), yz(np.mean([x[1] for x in dt]))))
    c[5].append("TEST005 farkı geri alınınca kararlar TEST004 D ile %s. Geri alınabilmek, hasarsız öğrenmek demek değildir." % ("birebir aynı" if all(x["geri_alma"]["D_geri_alinca_ebeveyn"] for x in B.values()) else "AYNI DEĞİL"))
    ak = H["aktarim"]
    c[6] = []
    if D == "OLUMLU":
        c[6].append("Toplu sonucu üç kararın katkı toplamı olarak tahmin edip hatayı izlerle dağıtan kural; sonucu karıştırılmış eşiyle birlikte.")
    if b["hukum"] == "OLUMLU":
        c[6].append("Erken bağlam tanısı: bir bilgiyi yalnız erken kararlarda göstererek izlerin gerçekten işe yarayıp yaramadığını ölçmek.")
    if D == "OLUMLU" or H["diger_kollar"]["H"]["hukum"] == "OLUMLU":
        c[6].append("Eski yolu donduran ek yol (H): kapatılınca eski öğrenci birebir geri gelir.")
    if not c[6]:
        c[6].append("Bu koşudan aktarılmaya değer bir öğrenme kuralı çıkmadı; yalnız ölçüm yöntemi denenebilir.")
    d0 = [yuzde(x["kol"]["D0"]["olcum"]["6"]["dogru"]) for x in B.values() if "D0" in x["kol"]]
    if d0:
        c[6].append("Bedel: geçmiş turların geçici bankası olmadan, yalnız çevrimiçi izle öğrenme (D0) %s verdi. Aktarımda banka boyutu ayrıca hesaba katılmalı." % yz(np.mean(d0)))
    c[6].append("7 ve 8 aralı aktarım hükmü: %s (7 ara %s, 8 ara %s)." % (HUKUM_ADI[ak["hukum"]], *(yz(ak["uzunluk"][L]["dogruluk"]) for L in "78")))
    c[6].append("Dibekgöz'de işe yarayacağı gösterilmedi. Hiçbir ağırlık aktarılmadı, hiçbir kopya terfi ettirilmedi.")
    return c


SINIRLAR = (
    "Üç bağımsız eğitim kökeni vardır. İki dünya, iki başlangıç ve iki sıra tekrar ölçümdür; yeni köken sayılmaz. Güven aralıkları köken belirsizliğini kapsamaz.",
    "Yeni görevin zeminli dizileri ilk kez ölçüldü, ama önekler ve ihtiyaç/ilk/son işaret düzeni TEST003 ve TEST004'ten tanıdıktır. TEST004 7 ve 8 aralı başka dizileri ölçmüştü; eğitimde 7-8 ara hiç kullanılmadı.",
    "Kural, hızlar, banka ve ek yol, gerçek ağlar görülmeden ayrı tasarım kökenlerinde seçildi. Orada da tek ağların sonucu denemeden denemeye belirgin oynadı.",
    "Öğrenmede iki ayrı bellek var: geçit içindeki 48 sayılık durum (her geçitte sıfırlanır) ve karardan sonuca kalan öğrenme izi. İz, geçmiş turların gözlem ve eylemlerini tutan geçici bankadan yeniden hesaplanır; sönümü elle konmuştur.",
    "Beş kararlı kolda çoğunluk kuralı da değişir; bu saf gecikme kanıtı değildir. Beklemede iz adım başına %2 söner; iyileştirici ölçeği büyük ölçüde dengeler, bu yüzden bekleme kolları güçlü bir dayanıklılık kanıtı sayılmaz.",
    "Donmuş ağın kararı konumdan bağımsızdır: her geçit sıfır durumla başlar. Konum farkları yalnız farklı geçit örneklerinden gelir.",
    "DT, D0, DZ, W2, W5, B5, DE ve LE yalnız birinci başlangıç ve birinci sırada, altı ağda koştu; keşif ve tanı içindir.",
    "Bölüm 128 turda kesilir; iyi politikaların yaşam farkı bu tavanla sıkışır.",
    "Qwen yüklenmedi. Hiçbir ağ ana öğrenciye terfi ettirilmedi.")


def rapor_metni5(s):
    li, c, B, H = lambda x: ["- " + z for z in x], alti_cevap(s), s["birimler"], s["hukumler"]
    T = lambda bas, k, r: ["**%s**" % bas, "", "| " + " | ".join(k) + " |", "|" + "---|" * len(k)] + ["| " + " | ".join(map(str, x)) + " |" for x in r] + [""]
    ad = lambda u: "%s-%s · %s · %s" % tuple(u.split("_"))
    y = ["# QHM TEST005 raporu", "", "Deney `%s` · Koşu `%s`" % (s["deney_kimligi"], s["kosu_kimligi"]), "", "Kaynaklar: " + ", ".join("%s `%s/%s`" % (k, *v[:2]) for k, v in KAYNAKLAR.items()) + ".", ""]
    for i, q in enumerate(SORULAR, 1):
        y += ["## %d. %s" % (i, q), ""] + li(c[i]) + [""]
    h = [("Toplu sonuçtan öğrenme (D)", H["ogrenme"]["hukum"]), ("Erken kararlara katkı (D, L)", H["erken"]["hukum"]), ("Erken bağlam tanısı (DE, LE)", H["erken_baglam"]["hukum"]), ("Yaşam katkısı (D, A)", H["yasam"]["hukum"]),
         ("7 ve 8 araya aktarım (D)", H["aktarim"]["hukum"]), ("Eski becerileri koruma (D)", H["koruma"]["hukum"]), ("Yeni mimari", H["mimari"]["hukum"]), ("Bilgi kontrolü (I)", H["bilgi_kontrolu"]["hukum"])]
    y += ["## Hükümler", ""] + T("Her hüküm ayrıdır", ["Ölçüm", "Hüküm"], [[a, HUKUM_ADI[b]] for a, b in h])
    y += T("Öteki kollar aynı ölçütlerle", ["Kol", "Öğrenme", "6 ara %", "A farkı", "F farkı", "Yaşam farkı (tur)", "Koruma"],
           [[KOL_ADI[k], HUKUM_ADI[v["hukum"]], tr(v["dogruluk6"]), pu(v["A_farki"]), pu(v["F_farki"]), pu(H["yasam_diger"][k]["fark"]), HUKUM_ADI[H["koruma_diger"][k]["hukum"]]] for k, v in H["diger_kollar"].items()])
    y += ["Eğriler: `ogrenme_egrisi.svg`, `yasam_egrisi.svg`", "", "## Bütün ağlar", ""]
    for L in ("4", "6", "7", "8"):
        y += T("Yeni görev, %s ara, temiz açılışta doğruluk %%" % L, ["Ağ · başlangıç · sıra"] + list(ANA), [[ad(u)] + [tr(yuzde(b["kol"][k]["olcum"][L]["dogru"])) for k in ANA] for u, b in B.items()])
    y += T("6 ara, D'nin donmuşa farkı ve %95 aralık; düzelen / bozulan", ["Ağ", "Fark", "Düzelen", "Bozulan", "Zemin 0 %", "Zemin 1 %"],
           [[ad(u), "%s [%s; %s]" % (pu(f["fark_puan"]), *(tr(q) for q in f["aralik95"])), pp(f["duzelen"]), pp(f["bozulan"]), tr(yuzde(b["kol"]["D"]["olcum"]["6"]["zemin0"])), tr(yuzde(b["kol"]["D"]["olcum"]["6"]["zemin1"]))] for u, b in B.items() for f in [b["kol"]["D"]["fark_A"]["6"]]])
    y += T("6 ara, tek işaret çevrilince iki karar da doğru % (D)", ["Ağ", "İhtiyaç", "Zemin", "İlk", "Son"], [[ad(u)] + [tr(yuzde(b["kol"]["D"]["olcum"]["6"]["cift_" + q]["ikisi_de_dogru"])) for q in ("ihtiyac", "zemin", "ilk", "son")] for u, b in B.items()])
    y += T("Yaşam: bölüm başına ortalama tur (ortanca)", ["Ağ"] + list(ANA), [[ad(u)] + ["%s (%s)" % (tr(b["kol"][k]["yasam"]["ortalama_tur"]), tr(b["kol"][k]["yasam"]["medyan_tur"], 0)) for k in ANA] for u, b in B.items()])
    y += T("Ölüm nedeni, bütün birimler toplamı", ["Kol", "Tamamlayan", "Susuzluk", "Açlık"], [[k, sum(b["kol"][k]["yasam"]["tamamlayan"][0] for b in B.values()), sum(b["kol"][k]["yasam"]["susuzluktan_olen"] for b in B.values()), sum(b["kol"][k]["yasam"]["acliktan_olen"] for b in B.values())] for k in ANA])
    k5 = s["kalibrasyon"]["politika"]
    y += T("Görev zorluğu: ağsız referans politikalar", ["Politika", "Doğru kapı %", "Ortalama tur, 3 karar", "Ortalama tur, 5 karar"], [[k.replace("_", " "), tr(yuzde(v["karar3"]["kapi_dogru"])), tr(v["karar3"]["ortalama_tur"]), tr(v["karar5"]["ortalama_tur"])] for k, v in k5.items()])
    y += ["Üç kararda 0, 1, 2, 3 doğru kapı için toplu teslim olasılığı: %s." % ", ".join(tr(x, 3) for x in s["kalibrasyon"]["toplu_teslim_olasiligi"]["3"]), ""]
    y += T("Eski beceriler, D: doğru / toplam", ["Ağ", "Eski /64", "2 ara", "3 ara", "4 ara", "6 ara", "7 ara", "8 ara", "Eski yaşam /64"], [[ad(u), v["eski"][0]] + ["%d/%d" % tuple(v[L]) for L in "234678"] + [tr(b["kol"]["D"]["eski_yasam"]["gecilen"])] for u, b in B.items() for v in [b["kol"]["D"]["t4"]]])
    e = [(u, b) for u, b in B.items() if "DE" in b["kol"]]
    y += ["## Tanı ve keşif kolları", ""]
    y += T("6 ara doğruluğu % (altı ağ, birinci başlangıç, birinci sıra)", ["Kol"] + [u.replace("_S1_Y1", "").replace("_", "-") for u, _ in e] + ["ortalama", "zemin 1 ort."],
           [[KOL_ADI[k]] + [tr(yuzde(b["kol"][k]["olcum"]["6"]["dogru"])) for _, b in e] + [tr(np.mean([yuzde(b["kol"][k]["olcum"]["6"][q]) for _, b in e])) for q in ("dogru", "zemin1")] for k in ("A", "D", "L") + EK])
    y += T("Sabit akışta her kararın izi güncellemeye ne katıyor? (birim ortalaması)", ["Konum", "Kalan iz", "Türev büyüklüğü", "Tam türevle uyum", "Etiketli yönle uyum"],
           [["%d. karar" % (j + 1)] + [tr(np.mean([b["iz_katkisi"]["konum"][j][q] for b in B.values()]), 3) for q in ("ortalama_iz", "norm", "tama_kosinus", "ideal_kosinus")] for j in range(3)])
    y += ["Bir üçlüde yalnız bir seçim yanlıştan doğruya çevrilince toplu teslim (D, puan): %s. Bu ölçüm öğrenciye verilmez." % ", ".join(pu(np.mean([b["kol"]["D"]["tek_secim_etkisi"][j] for b in B.values()])) for j in range(3)), ""]
    adlar = (("q_4", "erken birleşim, 4 ara"), ("q_6", "erken birleşim, 6 ara"), ("q_4ten_6ya", "4'te öğrenilen okuyucu 6'da"), ("eylem_6_dogrusal", "eylem, son durumdan"), ("eylem_6_ag", "ağın kararı"))
    y += T("Sondalar % (birim ortalaması)", ["Kol"] + [x for _, x in adlar], [[k] + [tr(np.mean([yuzde(b["tani"][k][q]) for b in B.values()])) for q, _ in adlar] for k in ("A", "D", "C", "H")])
    y += T("Öğrenme sırasında sinyal (birim ortalaması)", ["Kol", "Değişen sinyal %", "Doğru sayısıyla korelasyon, gerçek", "Doğru sayısıyla korelasyon, verilen", "Ölüm"],
           [[k, tr(np.mean([yuzde(b["kol"][k]["cevrimici"]["degisen_sinyal"]) for b in B.values()]))] + [tr(np.mean([b["kol"][k]["cevrimici"]["dogru_sayisiyla_korelasyon"][q] for b in B.values()]), 2) for q in ("gercek", "verilen")] + [tr(np.mean([b["kol"][k]["cevrimici"]["butce"]["olum"] for b in B.values()]))] for k in ("D", "F")])
    q = next(iter(B.values()))["kol"]["D"]["cevrimici"]["butce"]
    y += ["## Bütçe ve denetimler", ""] + li([
        "Her ana kol: %d tur, %d karar, %d güncelleme, %d yeni tur sunumu, %d eski kayıt sunumu, %d keşif seçimi. %s" % (q["tur"], q["karar"], q["guncelleme"], q["yeni_tur_sunumu"], q["eski_kayit_sunumu"], q["kesif"], "Bütün ana kollarda aynıydı." if all(b["esleme"]["butce_esit"] for b in B.values()) else "KOLLARDA AYNI DEĞİLDİ."),
        "D'nin geçici belleği: tur başına %d iz ağırlığı, %d sayılık deneyim bankası, %d iyileştirici sayısı, %d yavaş ortalama. Öğrenilen kalıcı sayı 194'tür; geçici bellek sonunda atılır." % (q["gecici"]["iz_agirligi"], q["gecici"]["banka_sayisi"], q["gecici"]["iyilestirici"], q["gecici"]["yavas_ortalama"]),
        "F çevrimiçi kontroldür: aynı anda, aynı ihtiyaçtaki ve yakın stoktaki koşut yaşamların sonuçları yer değiştirir. Geleceğe ait sonuç kullanılmaz.",
        "G kolu I ile matematiksel olarak özdeştir; ayrıca koşulmadı ve ayrı kanıt sayılmaz.",
        "Üst sınırda stok değişmeden kalan başarılı teslimler başarı sayıldı; görünen işaret gerçek çoğunlukla %s." % ("her turda aynıydı" if all(b["kol"][k]["cevrimici"]["sinyal_cogunlukla_ayni"] for b in B.values() for k in ANA[1:]) else "HER TURDA AYNI DEĞİLDİ"),
        "Temiz süreçte kararlar %s. Geri alma ve başlangıç eşitliği denetimleri: %s." % ("birebir aynı kaldı" if all(b["kol"][k]["temiz"]["karar_ayni"] for b in B.values() for k in ANA) else "AYNI KALMADI", "hepsi geçti" if all(all(b["geri_alma"].values()) and all(b["esleme"].values()) for b in B.values()) else "GEÇMEYEN VAR, birimler/ kayıtlarına bakın"),
        "Geçit içi durum her adımda silinince D'nin 6 ara doğruluğu %s." % yz(np.mean([yuzde(b["kol"]["D"]["temiz"]["gecit_ici_durum_silinince_6"]) for b in B.values()]))])
    y += ["", "## Sınırlar", ""] + li(SINIRLAR) + ["", "Süre: %s sn, yalnız CPU." % tr(s["sure_s"], 0)]
    return "\n".join(y) + "\n"


def ozet_goster5(s, yer, dizin, hazir):
    c, H = alti_cevap(s), s["hukumler"]
    print("\nDurum   : " + ("bitmiş koşu doğrulandı, yeniden çalıştırılmadı" if hazir else "tamamlandı ve doğrulandı"))
    print("Sonuç   : " + c[1][0])
    print("Yaşam   : " + c[3][0])
    print("Hüküm   : öğrenme %s | erken iz %s | erken bağlam %s | yaşam %s | aktarım %s | koruma %s | yeni mimari %s" % tuple(HUKUM_ADI[H[k]["hukum"]] for k in ("ogrenme", "erken", "erken_baglam", "yasam", "aktarim", "koruma", "mimari")))
    print("Maliyet : %s sn CPU, GPU yok, Qwen yüklenmedi" % tr(s["sure_s"], 0))
    print("Kayıt   : %s · %s" % (yer, dizin))
    print("Ayrıntı : rapor.md, TEST005.json, ogrenme_egrisi.svg, yasam_egrisi.svg, tablolar/")


# ───────────────────────── 13. AKIŞ ─────────────────────────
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


ZIP_ADI = {"TEST002": "QHM_TEST002_kayit_%s.zip", "TEST003": "QHM_TEST003_sonuc_%s.zip", "TEST004": "QHM_TEST004_sonuc_%s.zip"}


def yerel_kaynak5(ad, gecici, icerik=Path("/content")):
    """H yolu: /content altındaki klasör veya kayıt ZIP'i, sonra zaten bağlı Drive. Yoksa None."""
    if (kaynak_yolu5(icerik / KOK_ADI, ad) / "TAMAM.json").is_file():
        return kaynak_yolu5(icerik / KOK_ADI, ad)
    z = icerik / (ZIP_ADI[ad] % KAYNAKLAR[ad][1])
    if z.is_file():
        h = Path(gecici) / ("kaynak_" + ad)
        with zipfile.ZipFile(z) as a:
            if any(n.startswith("/") or "\\" in n or ".." in n.split("/") for n in a.namelist()):
                raise Durdur("Kaynak ZIP güvenli değil.")
            a.extractall(h)
        return h
    if (kaynak_yolu5(icerik / "drive/MyDrive" / KOK_ADI, ad) / "TAMAM.json").is_file():
        return kaynak_yolu5(icerik / "drive/MyDrive" / KOK_ADI, ad)
    return None


def deneyi_yap5(kosu, K, deney, olcek, gecici, isci):
    burasi, t0 = Path(__file__).resolve().parent, time.time()
    if not kosu.parca_saglam("baslangic"):                   # plan ve kurallar her ölçümden önce mühürlenir
        d = {"karar_belgesi.md": PLAN_METNI.encode(), "ortam.json": guzel(ortak.ortam_ozeti()), "yapilandirma.json": guzel({
            "surum": SURUM, "sema": SEMA, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik, "plan_sha256": sha(PLAN_METNI.encode()), "ayar": AYAR5, "kol": KOL, "kol_adi": KOL_ADI, "kural": KURAL, "olcek": olcek,
            "tohumlar": list(TOHUMLAR), "baslangic": list(BASLANGIC), "siralar": list(SIRALAR), "egri_noktalari": list(NOKTA), "rng": "default_rng([2005, ...])"})}
        for ad in ("QHM_TEST005_CPU.py", "qhm_ortak.py", "test_qhm_005.py", "requirements.txt"):
            if (burasi / ad).exists():
                d["kod/" + ad] = (burasi / ad).read_bytes()
        kosu.parca_yaz("baslangic", d)
    if not kosu.parca_saglam("kaynak"):
        b = {"ortak_kod": kod_denetle5(K), **baslangic_denetimi5(K)}
        if b["uyusmazlik"]:
            ortak.guvenli_yaz(kosu.d / "tani.json", guzel(b), True)
            raise Durdur("Başlangıç sayıları TEST004 ile uyuşmadı: %s. Öğrenme başlatılmadı; tani.json yazıldı." % "; ".join(b["uyusmazlik"][:4]))
        kosu.parca_yaz("kaynak", {"baslangic_denetimi.json": guzel(b), "gorev_denetimi.json": guzel(cakisma_denetimi(olcek)), "kalibrasyon.json": guzel(kalibrasyon(olcek))})
        print("Kaynak doğrulandı: TEST004'ün on iki D ağı kendi sayılarını birebir verdi.")
    adlar = ["%s_Y%d" % (a, s) for a in ag_adlari() for s in SIRALAR]
    eksik = [a for a in adlar if not kosu.parca_saglam("birim_" + a)]
    is_ = Path(gecici) / "is"
    is_.mkdir()
    ortak.guvenli_yaz(is_ / "ayar.json", guzel(olcek))
    for t in TOHUMLAR:                                       # devamda da bütün girdiler zincire girsin
        for d in DUNYALAR:
            ortak.guvenli_yaz(is_ / ("t1_%s_%s.npz" % (t, d)), K["TEST002"].oku("ozel/eski_yasam_%s_%s.npz" % (t, d)))
            ortak.guvenli_yaz(is_ / ("t2_%s_%s.npz" % (t, d)), K["TEST002"].oku("ozel/yasam_%s_%s.npz" % (t, d)))
    for a in ag_adlari():
        ortak.guvenli_yaz(is_ / ("ag_%s.npz" % a), K["TEST004"].oku("temiz_ag/%s_D.npz" % a))
        ortak.guvenli_yaz(is_ / ("t4_%s.npz" % a), K["TEST004"].oku("ozel/yasam_kaydi_%s.npz" % a))
    bitti_ = [len(adlar) - len(eksik)]

    def bitti(ad, dosyalar):
        kosu.parca_yaz("birim_" + ad, dosyalar)
        bitti_[0] += 1
        print("Birim %d/%d kaydedildi: %s-%s, başlangıç %s, sıra %s" % (bitti_[0], len(adlar), *ad.replace("_S", "_").replace("_Y", "_").split("_")), flush=True)
    birimleri_calistir5(eksik, is_, bitti, isci)
    for k in K.values():
        k.yeniden_denetle()
    if not kosu.parca_saglam("zincir"):
        kod_denetle5(K)
        K["TEST004"].oku("TEST004.json")
        K["TEST004"].oku("veri_bolmesi.json")
        kosu.parca_yaz("zincir", {"kaynak_zinciri.json": guzel({**{a: {"deney": KAYNAKLAR[a][0], "kosu": KAYNAKLAR[a][1], "tamam_sha256": KAYNAKLAR[a][2], "okunan": k.okunan} for a, k in K.items()}, "once_sonra_ayni": True}),
                                  "sure.json": guzel({"sure_s": round(time.time() - t0, 1), "bitis": ortak.simdi()})})
    B = {a: json.loads(kosu.oku("birimler/%s.json" % a)) for a in adlar}
    s = {"surum": SURUM, "sema": SEMA, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik, "olcek": olcek, "baslangic": json.loads(kosu.oku("baslangic_denetimi.json")), "gorev": json.loads(kosu.oku("gorev_denetimi.json")),
         "kalibrasyon": json.loads(kosu.oku("kalibrasyon.json")), "birimler": B, "hukumler": hukumler5(B), **json.loads(kosu.oku("sure.json"))}
    s = json.loads(guzel(s))
    kosu.parca_yaz("sonuc", {"TEST005.json": guzel(s), "rapor.md": rapor_metni5(s).encode(), "ogrenme_egrisi.svg": ogrenme_svg(s), "yasam_egrisi.svg": yasam_svg(s), **{"tablolar/" + k: v for k, v in tablolar5(s).items()}})
    kosu.tamamla({"surum": SURUM, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik})
    return s


def ana(sor=input, kok=None, kaynak_kok=None, yerel=None, olcek=None, isci=None):
    """Tek kullanıcı sorusu burada sorulur. Öteki değişkenler yalnız sınamalarda verilir."""
    print("QHM TEST005 · ajan gecikmiş ve toplu yaşam sonucundan öğrenebiliyor mu? · yalnız CPU")
    print("E: sonuç özel Drive'ınıza yazılır. H: Drive'a hiçbir şey yazılmaz, sonuç ZIP olarak iner; önceki özel ağlar /content altında yoksa yalnız okumak için Drive izni istenir.")
    try:
        c = str(sor(SORU)).strip().upper()
    except (EOFError, RuntimeError):
        c = ""
    if c not in ("E", "H"):
        print("Geçersiz yanıt. Hiçbir şey yazılmadı; hücreyi yeniden çalıştırıp E veya H yazın.")
        return None
    gecici = tempfile.mkdtemp(prefix="qhm5_")
    try:
        if c == "E":
            proje = Path(kok) if kok else drive_bagla(False)
            yollar, hedef_kok, yer = {a: kaynak_yolu5(proje, a) for a in KAYNAKLAR}, proje / "TEST005" / "gercek", "özel Drive"
        else:
            yollar = {a: kaynak_yolu5(kaynak_kok, a) if kaynak_kok else yerel_kaynak5(a, gecici) for a in KAYNAKLAR}
            if None in yollar.values():
                proje = drive_bagla(True)
                yollar = {a: y or kaynak_yolu5(proje, a) for a, y in yollar.items()}
            hedef_kok, yer = Path(yerel) if yerel else (Path("/content") if Path("/content").is_dir() else Path.cwd()) / "QHM_TEST005_yerel", "yerel"
        K = {a: Kaynak(a, y, KAYNAKLAR[a][2]) for a, y in yollar.items()}
        if c == "E":
            ortak.paylasim_denetle(hedef_kok)
        olcek = {**OLCEK, **(olcek or {})}
        deney, kosu_id = kimlikler5(olcek)
        kilit = ortak.Kilit(hedef_kok.parent if c == "E" else hedef_kok).al()
        try:
            kosu = ortak.Kosu4(hedef_kok / deney / kosu_id, kilit)
            hazir = kosu.bitmis() is not None
            if hazir:
                s = json.loads(kosu.oku("TEST005.json"))
            else:
                if kosu.durum_oku():
                    print("Yarım koşu bulundu: sağlam birimler korunuyor, yalnız eksikler yapılacak.")
                s = deneyi_yap5(kosu, K, deney, olcek, gecici, isci or max(1, min(2, os.cpu_count() or 1)))
            ozet_goster5(s, yer, kosu.d, hazir)
            if c == "H":
                z = hedef_kok / ("QHM_TEST005_sonuc_%s.zip" % kosu.kimlik)
                ortak.guvenli_yaz(z, ortak.zip_bayt({**{k: y.read_bytes() for k, y in kosu.degismezler().items()}, "TAMAM.json": kosu.oku("TAMAM.json")}), True)
                print("ZIP     : %s" % z)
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


# ───────────────────────── 14. DEFTER ─────────────────────────
def defter_uret5(kaynaklar):
    """Tek hücre. Kaynak düz metin olarak gömülür ve özeti denetlenir; ağırlık veya özel veri gömülmez."""
    U = "'" * 3
    k = ["#" + "@title QHM TEST005 | bu hücreyi çalıştırın", "_D = {}"]
    for ad in ("QHM_TEST005_CPU.py", "qhm_ortak.py", "test_qhm_005.py", "requirements.txt"):
        if U in kaynaklar[ad] or not kaynaklar[ad].endswith("\n"):
            raise Durdur("Kaynak deftere gömülemedi: " + ad)
        k.append("_D[%r] = r%s" % (ad, U + kaynaklar[ad] + U))
    k += ["_OZET = " + json.dumps({a: sha(v.encode()) for a, v in kaynaklar.items()}), "import hashlib, importlib.util, pathlib, tempfile",
          "for _a, _m in _D.items():", "    assert hashlib.sha256(_m.encode()).hexdigest() == _OZET[_a], 'Gömülü kaynak değişmiş: ' + _a",
          "_y = pathlib.Path(tempfile.mkdtemp(prefix='qhm5_kod_'))", "for _a, _m in _D.items():", "    (_y / _a).write_bytes(_m.encode())",
          "_s = importlib.util.spec_from_file_location('qhm_test005', _y / 'QHM_TEST005_CPU.py')",
          "qhm5 = importlib.util.module_from_spec(_s); _s.loader.exec_module(qhm5)", "_r = qhm5.ana(input)"]
    c = lambda m: m.splitlines(True)
    return json.dumps({"cells": [
        {"cell_type": "markdown", "id": "aciklama", "metadata": {}, "source": c(
            "# QHM TEST005: gecikmiş ve toplu sonuçtan öğrenme\n\nTEST004'te öğrenmiş ağların kopyaları üç kararın tek toplu sonucundan öğrenir; özgün ağlar değişmez. GPU ve yayın yoktur. Hücreyi çalıştırın; tek soru gelir.\n\n"
            "**E**: sonuç özel Drive'ınıza yazılır. **H**: Drive'a yazılmaz, sonuç ZIP olarak iner.")},
        {"cell_type": "code", "execution_count": None, "id": "test005", "metadata": {"cellView": "form"}, "outputs": [], "source": c("\n".join(k))}],
        "metadata": {"colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
        "nbformat": 4, "nbformat_minor": 5}, ensure_ascii=False, indent=1) + "\n"


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--birim":
        birim_calis(sys.argv[2], sys.argv[3])
    else:
        ana()

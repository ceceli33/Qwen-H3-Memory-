# -*- coding: utf-8 -*-
"""QHM TEST006 REV1 | Qwen-H3-Memory- | Proje sahibi: Mustafa Akbaş

Dört ayrı soru: hangi deneyim saklanmalı, yeni bağlantı ne zaman gerekli, yeni çevre öğrenilirken eski beceri korunuyor mu,
donmuş Qwen'in olay tepkisi anı seçimine bir şey katıyor mu? Yalnız CPU ve NumPy. Qwen yüklenmez.
TEST005 kodu (QHM_TEST005_CPU.py, qhm_ortak.py) bayt bayt aynıdır; koşuda arşiv özetiyle denetlenir.
"""
import os
for _d in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_d, "1")
import importlib.util, io, json, shutil, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
import numpy as np
_o = importlib.util.spec_from_file_location("qhm_test005", Path(__file__).resolve().parent / "QHM_TEST005_CPU.py")
q5 = importlib.util.module_from_spec(_o)
_o.loader.exec_module(q5)
ortak = q5.ortak
Durdur, sha, guzel, npz_bayt, npz_oku, ag_ozeti, Kaynak = (getattr(ortak, a) for a in ("Durdur", "sha", "guzel", "npz_bayt", "npz_oku", "ag_ozeti", "Kaynak"))
tara, bolme, pay, yuzde, csv_bayt, tr, pp = (getattr(ortak, a) for a in ("tara", "bolme", "pay", "yuzde", "csv_bayt", "tr", "pp"))
YOL, TEMIZ_ANAHTAR = ortak.YOL, ortak.TEMIZ_ANAHTAR
HEPSI = TEMIZ_ANAHTAR + YOL

# ───────────────────────── 1. SABİTLER ─────────────────────────
SURUM, SEMA, KOK_ADI = "TEST006-REV1", 6, "Qwen-H3-Memory-"
KAYNAKLAR = {"TEST001": ("72faff340e7c14cd", "K0001-d210f85a", "37ff777b94e54df69734593de289663b8693915158cd064d0ef75f5cc01d1e1e"),
             "TEST002": q5.KAYNAKLAR["TEST002"], "TEST004": q5.KAYNAKLAR["TEST004"],
             "TEST005": ("e9a9cfa45739e923", "K0001-3293dc20", "635fca1533b4275c929435f8a748d1809da3b60901cc6819f7560fd4e159d74d")}
OZET = {"TEST005.json": "37081689326fa3a39224b8a61542378a88c5f8b150fb7cad0418ebfe8558064a", "kod/QHM_TEST005_CPU.py": "97ee65ee631626e32ba8ca44d9a09668c0836a28e947917f43ec4adfd6be45ea",
        "ozel/tepki.npz": "1c6adac07ebfcaab92a2fe80c02091cc0e74b76590dad6f74fe7d5bea16fef78"}
QWEN = {"model": "Qwen/Qwen2.5-1.5B-Instruct", "parametre": "498d0a6899aff991b5872248d526b8bad3164aa95a5e3525777a715c4c60fe6b"}
TOHUMLAR, DUNYALAR = (431, 719, 1013), ("A", "B")
# Tarama: S1/Y1 başlangıcı, iki yeni deneyim sırası. Doğrulama: başka başlangıç (S2/Y2) ve üçüncü sıra; kollar ve eşikler önceden sabit.
KUME = {"Z1": ("S1", "Y1", 1), "Z2": ("S1", "Y1", 2), "Z3": ("S2", "Y2", 3)}
TARAMA, DOGRULAMA = ("Z1", "Z2"), ("Z3",)
AYAR = {"yasam": 16, "tur": 1024, "karar": 3, "uzunluk": (4, 6), "kesif": 0.1, "sunum": 16, "kapasite": 64, "hiz": {"yol": 1e-2, "hepsi": 1.5e-3}, "yavas": 0.99, "ortalama": 0.9, "iz_sonum": 0.98, "pay": 0.3 / 6,
        "yedek": (64, 16, 8, 8), "yedek_sunum": (4, 2, 1, 1), "bag": 8.0, "marj_sinir": 12.0, "donus": 256,
        "secici": {"secim": 3.0, "ridge": 0.05, "basinc": 1.0, "basinc_ust": 8.0, "ek": 8}, "sabit_kural": 0.5, "buyume": {"esik": 0.9, "birikim": 1.5, "birim": 2, "en_cok": 2}}
NOKTA, DONUS_NOKTA = (0, 32, 64, 128, 256, 512, 1024), (0, 32, 64, 128, 256)
# pol: neyin çıkarılacağı. yedek: sabit (ayrı pay) | yok | karma (tek banka). hedef: eski kayıtta öğrencinin kendi eski karar farkı ya da yazılı sonuç.
_T = {"kume": "hepsi", "pol": "FIFO", "kap": 64, "sunum": 16, "yedek": "sabit", "hedef": "fark", "ogren": True, "kod": None, "ek_birim": 0, "buyume": None}
_Y = {**_T, "kume": "yol"}
KOL = {"R0": {**_T, "pol": "YOK", "sunum": 1}, "R1": {**_T, "pol": "YOK"}, "FIFO": _T, "R": {**_T, "pol": "R"}, "P": {**_T, "pol": "P"}, "M": {**_T, "pol": "M"}, "M0": {**_T, "pol": "M", "ogren": False}, "TAM": {**_T, "kap": 1024},
       "FIFO16": {**_T, "kap": 16}, "FIFO256": {**_T, "kap": 256}, "M16": {**_T, "pol": "M", "kap": 16}, "M256": {**_T, "pol": "M", "kap": 256},
       "KUCUK": _Y, "BASTAN": {**_Y, "ek_birim": 4}, "G": {**_Y, "buyume": "G"}, "RAST": {**_Y, "buyume": "Z"},
       "KAPALI": {**_T, "yedek": "yok", "kap": 160, "sunum": 24}, "KARMA": {**_T, "pol": "M", "yedek": "karma", "kap": 160, "sunum": 24}, "KARMA0": {**_T, "pol": "M", "ogren": False, "yedek": "karma", "kap": 160, "sunum": 24}, "SONUC": {**_T, "hedef": "sonuc"},
       **{k: {**_T, "pol": "M", "kod": k} for k in ("Q", "QK", "QZ", "K", "S")}}
KOL_ADI = {"D0": "donmuş TEST005 C", "R0": "R0 belleksiz, tek sunum", "R1": "R1 yalnız mevcut tur, 16 sunum", "FIFO": "FIFO son 64 tur", "R": "R rezervuar 64", "P": "P sabit kural 64", "M": "M öğrenen seçici 64", "M0": "M0 seçici öğrenmesi kapalı",
           "TAM": "Tam banka 1024", "KUCUK": "sabit küçük, 194 sayı", "BASTAN": "4 ek birim baştan açık", "G": "G kendi sinyaliyle açılan", "RAST": "aynı sayıda, rastgele zamanda", "KAPALI": "eski tekrar kapalı", "SABIT": "sabit eski pay",
           "KARMA": "öğrenen saklama, tek banka", "KARMA0": "rastgele saklama, tek banka", "SONUC": "sabit pay, yazılı sonuç hedefli", "Q": "Q gerçek Qwen tepkisi", "QK": "QK satırları karışık", "QZ": "QZ turdan tura kopuk", "K": "K rastgele olay kodu", "S": "S basit sonuç özellikleri"}
ASAMA = ("ani", "bag", "uyum", "qwen")
KOLLAR = {"Z1": {"ani": ("R0", "R1", "FIFO", "R", "P", "M", "M0", "TAM"), "bag": ("KUCUK", "BASTAN", "G", "RAST"), "uyum": ("KAPALI", "KARMA", "KARMA0", "SONUC"), "qwen": ("Q", "QK", "QZ", "K", "S")},
          "Z2": {"ani": ("R0", "FIFO", "R", "P", "M", "M0"), "bag": ("KUCUK", "BASTAN", "G", "RAST"), "uyum": ("KAPALI", "KARMA"), "qwen": ("Q", "K", "S")},
          "Z3": {"ani": ("FIFO", "R", "P", "M", "M0"), "bag": ("KUCUK", "BASTAN", "G", "RAST"), "uyum": ("KAPALI", "KARMA"), "qwen": ("Q", "K", "S")}}
CEVRIMDISI = ("P", "M", "M0")
OLCEK = {"tur": 1024, "donus": 256, "grup": "sinama", "devam": 2, "uzak": 96, "bolum": 128, "en_cok": 128, "ornekleme": 4000}
KURAL = {"ani_puan": 5, "ani_tur": 8, "koken": 2, "buyume_puan": 5, "esdeger_puan": 2, "uyum_puan": 15, "uyum_tur": 10, "donus_puan": 3, "donus_tur": 5, "eski_en_az": 60, "qwen_puan": 3, "qwen_tur": 512, "uzak_puan": 10}
SORU = "Drive’a kaydedilsin mi? (E/H) "


def kapasite_aglari():
    """Küçük kapasite kontrolü ve Qwen kapalı eşdeğerliği: her kökenden bir ağ, sonuca bakmadan sabit."""
    return ["%d_%s" % x for x in zip(TOHUMLAR, "ABA")]


def rng6(*k):
    return np.random.default_rng([2006] + [int(x) for x in k])


PLAN_METNI = r"""# QHM TEST006 deney planı (REV1)

Bu plan, kod ve eşikler gerçek ağlarda yeni çevrenin hiçbir öğrenme sonucu görülmeden kilitlendi. Kurallar, hızlar ve ayarlar 12 ayrı tasarım kökeninin 24 ağında seçildi; ayrıntı ve elenenler MIMARI_KARARI.md içindedir.

## Dört soru, dört ayrı hüküm

1. Ajan hangi deneyimlerini saklayacağını kendi sonraki sonuçlarından öğrenebilir mi?
2. Yeni bağlantı yararlı mı ve ağ zamanını kendi sinyalinden belirleyebilir mi?
3. Yeni çevreyi öğrenirken önceki yaşam becerileri korunuyor mu?
4. Donmuş Qwen'in olay sinyali, eşit koşullarda anı seçimini iyileştirip öğrenmeyi hızlandırıyor mu?

Hükümler tek bir sonuçta toplanmaz ve sonuç görüldükten sonra değiştirilmez.

## Başlangıç

TEST005 `e9a9cfa45739e923/K0001-3293dc20`. Ana aile C (bütün ağın öğrendiği kopya, 9780 sayı). Koşu başında 24 C ve 24 D ağı kendi TEST005 panellerinde yeniden ölçülür; yeni görev, eski görevler ve yaşam turları TEST005.json ile birebir tutmazsa koşu durur. Test skoruna göre öğrenci seçilmez. D ailesi yalnız ayrı bir karşılaştırmada kullanılır: eğitim geçmişi farklıdır.

| Küme | Başlangıç | Yeni deneyim sırası | Amaç |
|---|---|---|---|
| Z1, Z2 | S1/Y1 | 1 ve 2 | tarama |
| Z3 | S2/Y2 | 3 | doğrulama |

Her kümede üç köken x iki dünya = altı öğrenci. En iyi rakip yalnız taramada seçilir ve doğrulamada aynı rakiple karşılaştırılır.

## Çevre

O, TEST005 çevresidir ve değişmez: ihtiyaç, zemin, ilk X/Y, 4-8 nötr işaret, son X/Y. N'de zemin iki kez gözlenir: ihtiyaç, zemin, zemin, ilk X/Y, 4-8 nötr, son X/Y. İki zemin gözlemi aynıysa kapılar TEST004 düzenindedir; zemin değişmişse kapılar yer değiştirir. Sözlük aynıdır; görev, evre veya dünya kimliği verilmez. Bir dizi iki farklı hedef alamaz. İhtiyaç, iki zemin, ilk ve son işaret tek tek %50 verir; eski kural ne ilk ne ikinci zeminle yeter.

Stok, üç kararın tek gürültülü sonucu, üst sınır ve ölüm fiziği TEST005'tekiyle aynıdır (stok 5, üst 10, teslim 0,8/0,2, çoğunluk +2, tüketim 1). Üst sınırdaki sıfır değişim başarıdır.

Eğitim: yalnız 128 eğitim öneki, 4 ve 6 ara. Ölçüm: 96 kapalı önek; 4 ara hepsi, 6 ara önek başına 2 devam, 7 ve 8 ara önceki testlerde ölçülmemiş 96'şar ara dizi; hepsi x 32 işaret birleşimi. Aynı öneğin bütün zeminleri, ihtiyaçları ve karşıt eşleri aynı bölümdedir. Yaşam: 128 bölüm, en çok 128 tur, eşlenmiş rastgelelik. Değerlendirmede keşif, öğrenme ve ödül kapalıdır.

## Ortak öğrenme kuralı

16 koşut yaşam x 64 devre = 1024 tur, 3072 karar. Tur içinde ağırlık değişmez. Devre bitince her tamamlanmış tur sırayla bir güncelleme alır: mevcut tur bir kez, bankadan tekdüze 15 eski tur, ayrıca eski paydan 8 tur. Sonra o turun yazma kararı verilir. Toplam 1024 güncelleme, 16.384 yeni tur sunumu, 8192 eski sunum. Banka boşken mevcut tur tekrarlanır. Toplam yerine ortalama türev kullanılır.

Sonuçtan pay, TEST005 kuralıdır: `sonuç = ortalama + Σ e_j·m_j·0,3/6`, iz 0,98^adım. Adam hızı bütün ağda 0,0015, küçük yolda 0,01; değerlendirilen ağ 0,99'luk yavaş ortalamadır.

**Eski pay:** öğrencinin kendi TEST005 yaşamından 64 tur; TEST004'ten 16, TEST001 ve TEST002'den 8'er üçlü paket. Hepsi doğrulanmış eğitim kayıtlarıdır; yeni toplanan deneyim yoktur. Hedef, öğrencinin TEST006 başındaki kendi karar farkıdır: `(m - m0)²`, ağırlık 8.

## I. Neyi saklamalı?

Kapasite 64 tur; bütün bankalardan tekdüze okunur, yalnız yazma/çıkarma kararı değişir.

- R0: bankasız, tek sunum. R1 (Z1): yalnız mevcut tur, 16 sunum (ortalama türev R0 ile aynıdır; yeni bilgi taşımaz).
- FIFO: son 64 tur. R: eşit olasılıklı rezervuar. TAM: 1024 turun hepsi (Z1).
- P (sabit kural): `sunum/15 + 0,5·|güncel hata|` en büyük olan kayıt çıkar.
- M (öğrenen seçici): kayıt değeri `v = w·φ - ρ·sunum/15`; çıkacak kayıt `exp(-3·v)` ile örneklenir (keşif). φ: yazılırkenki |hata|, sonuç, sonuç x beklenti, düşük stok, ihtiyaç, yaş, sunum sayısı, güncel |hata|, benzer bağlam yoğunluğu, ortalama |karar farkı|.
  - Fayda: r devresinde sunulan i kaydının son kat türevi g_i ile, r+1 devresinin 16 gerçek turunun eylem-sonuç kanıtı `Σ (y - ȳ) e h` arasındaki iç çarpım. Turlar eğitime girmeden ölçülür. Fayda devre içinde merkezlenir, değişken ölçekle bölünür ve ±4'te kesilir.
  - w: bu faydayı öngören ridge regresyonu (0,05), unutma yok, başlangıç 0.
  - ρ: başlangıç 0, `ρ ← kes(ρ + taze hata - banka hatası, 0, 8)`. Ezber arttıkça çok sunulmuş kayıt daha kolay çıkar.
- M0: aynı hesap, w ve ρ hep 0; her kaydın çıkma olasılığı eşittir.

Ek kontroller: kapasite 16 ve 256 (FIFO ve M, her kökenden bir ağ, Z1); FIFO kolunun yaşadığı aynı karar ve sonuçlarda yalnız tutmanın değiştiği çevrimdışı eş (P, M, M0; Z1). Saklanmayan turun kopyası tutulmaz. Kapalı panel, tekil teslim ve doğru kapı seçiciye girmez.

## II. Ne zaman bağlanmalı?

Sorun: TEST005 C kopyasında yalnız K, c, Yd (194 sayı) güncellenince yeni zemin ilişkisi zayıf öğreniliyor. Bütün kollar aynı kopya, FIFO bankası ve hızla başlar.

- Sabit küçük: 194 sayı. Baştan açık: 4 ek birim (toplam 582 sayı).
- G: her devrede `b ← max(0, b + ortalama taze hata² - 0,9)`; b > 1,5 olunca iki birim gerçekten ayrılır (giriş küçük rastgele, çıkış 0) ve b sıfırlanır. En çok iki kez. 1 değeri, sonucu hiç bilmemeye karşılıktır. Eşik elle konmuştur.
- Rastgele zaman: G ile aynı sayıda birim, G'den bağımsız çekilen turlarda. G'nin kaydı yalnız sayı eşlemek için kullanılır.
- Bütün ağ: I. modülün FIFO kolu.
- Değişmeyen çevre: G, O'da 1024 tur daha yaşar; gereksiz açılma sayılır (Z1).

Birimler kesilir, geri takılır ve ilk yola dönülür. Tetiklenmezse zorla açılmaz.

## III. Uyum ve unutma

Akışlar O → N → O ve O → N → N; ikinci evre 256 tur. Dönüşte önce hiç güncelleme yapılmadan ölçülür, sonra 0, 32, 64, 128, 256 turda. Toplam bellek her kolda 160 tur yeri, toplam sunum 24:

- Sabit pay: 64 yeni + 96 eski (I. modülün FIFO kolu). Eski tekrar kapalı: 160 yeni.
- Öğrenen tek banka (KARMA): 160 yer başta 96 eski kayıtla açılır; M'nin seçicisi neyin çıkacağına karar verir. Eski/yeni bilgisi verilmez. KARMA0: seçici öğrenmesi kapalı eş (Z1).
- SONUC: sabit pay, aynı kayıtlar, hedef yazılı sonuç (Z1).
- Banka durumu: açık; silinmiş (ağırlık ve iyileştirici sürer); yalnız ağırlık dosyasından açılmış. Son ikisi yalnız Z1'de.

Sıfır noktası her öğrencinin kendi TEST005 durumudur. Her aşamada TEST001 64 karar, TEST004 2-8 ara, TEST005 paneli ve yaşamı, N paneli ve yaşamı ölçülür.

## IV. Qwen yalnız yazma seçicisinde

TEST001'in arşivlenmiş `t8` tablosu (48 satır x 8). Satır: net stok değişimi (arttı, azaldı, sabit) x kalıp x kaynak (su, tahıl); 24 satır kullanılır. Kalıp dünyadan, kapıdan ve sonuçtan bağımsız çekilir. Kod, tur sonuçlandıktan sonra yalnız seçicinin φ'sine 8 sayı olarak eklenir; öğrencinin girdisine, kaybına, eylemine veya bağlantı tetiğine girmez. Satırlar kaynak kimliğini ve sonucu taşır; tablo bu bilginin sabit bir dönüşümüdür.

M: kod sıfır. Q: gerçek satır. QK: sabit satır karışımı. QZ: her tur, olaydan bağımsız bir satır. K: aynı olay satırına sabit rastgele kod, satır normları eş. S: kaynak, değişim yönü, stok düzeyi gibi 8 basit özellik. Boyut, seçici ve bütçe aynıdır. QK ve QZ yalnız Z1'dedir. Arşiv eksikse Q ailesi ölçülmez ve hüküm BELİRSİZ yazılır.

## Karar kuralları

Tarama ve doğrulama ayrı ayrı sınanır: ikisi de geçerse OLUMLU, ikisi de geçmezse OLUMSUZ, biri geçerse BELİRSİZ. Temiz açılış, başlangıç eşliği, geri alma veya Qwen kapalı eşdeğerliği bozuksa GEÇERSİZ.

1. **Anı:** M, taramada 6 arada en iyi olan R/FIFO/P/M0'a göre 6 arada en az 5 puan veya yaşamda en az 8 tur kazanır; en az iki kökende artı; öteki ölçünün %95 aralığı bütünüyle eksi değildir.
2. **Bağlantı:** G, sabit küçükten en az 5 puan iyi ve iki kökende artı. Ayrı hükümler: gereksinim (baştan açık - küçük ≥ 5), zamanlama (G - rastgele zaman ≥ 5 ve G en çok 2 puan geride), verimlilik (G baştan açıktan en çok 2 puan geride ve daha az birim x tur; gereksinim olumlu değilse BELİRSİZ).
3. **Uyum:** N'de donmuşa göre en az 15 puan ve 10 tur; O'da 4 ve 6 arada ortalama en çok 3 puan, yaşamda 5 tur kayıp; başta 64/64 olan TEST001 görevi her öğrencide en az 60/64. Öğrenci bazında ihlaller tek tek yazılır. Ayrı hükümler: 7 ve 8 ara (ikisi de ≥ 10 puan), O'da 256 turdan sonra N kaybı ≤ 3 puan.
4. **Qwen:** ilk 512 turun normalize 6 ara eğri alanında Q, hem K'yi hem S'yi en az 3 puan geçer ve iki kökende artıdır; ayrıca QK ve QZ'den iki kökende artı ayrılır. Ayrılmazsa BELİRSİZ.

Eğri 0, 32, 64, 128, 256, 512, 1024 turda ölçülür. %95 aralıkları önek veya yaşam bölümü yeniden örneklemesidir; üç köken ayrı tabloda verilir.

## Bütçe ve durma

Erken durma ve kontrol noktası seçimi yoktur. Kesilen koşu bitmiş aşamaları korur; yarım aşama aynı tohumlarla baştan yapılır. Uyum aşaması, anı aşamasının bütün öğrenci durumunu (ağırlık, iyileştirici, banka, eski pay, seçici, stok, izler, RNG) kayıttan devralır. GPU, model indirme ve dış servis yoktur. Hiçbir ağ terfi ettirilmez.
"""


# ───────────────────────── 2. ÇEVRE: ESKİ (O) VE YENİ (N) ─────────────────────────
# O: ihtiyaç · zemin · ilk X/Y · 4-8 nötr · son X/Y (TEST005, değişmedi). N: ihtiyaç · zemin · zemin · ilk X/Y · 4-8 nötr · son X/Y.
# N'de iki zemin gözlemi aynıysa kapılar TEST004 düzenindedir; zemin iki gözlem arasında değişmişse kapılar yer değiştirir.
# İşaret sözlüğü aynıdır. İkinci zeminin bulunması gözlemin kendisidir; ayrıca görev veya evre numarası verilmez.
V16 = q5.V16
V32 = np.array([[n, a, b, i, s] for n in (0, 1) for a in (0, 1) for b in (0, 1) for i in (0, 1) for s in (0, 1)])   # ihtiyaç, birinci zemin, ikinci zemin, ilk, son
GEN = 13                                                     # en uzun N dizisi: 8 ara + 5


def hedef6(v, dunya):
    """Yalnız çevre ve dış puanlayıcı kullanır. Sütun sayısı çevreyi belirler: 4 = O, 5 = N."""
    k = np.bitwise_xor.reduce(np.asarray(v), axis=-1)
    return k if dunya == "A" else 1 - k


def dizi6(tohum, no, L, v):
    v = np.asarray(v)
    if v.shape[1] == 4:
        return q5.dizi5(tohum, no, L, v)
    X, Y, ara = ortak.isaretler(tohum)
    return np.c_[np.where(v[:, 0] == 0, *ortak.IHTIYAC_ISARETI), ara[v[:, 1]], ara[v[:, 2]], np.where(v[:, 3] == 0, X, Y), ara[ortak.ara_rakamlari(no, L)], np.where(v[:, 4] == 0, X, Y)]


def genis6(d, g=GEN):
    return np.c_[d, np.full((len(d), g - d.shape[1]), -1, np.int64)]


def akis6(sira, evre, ortam, tur):
    """Dış olay akışı [devre, yaşam, karar]. Köken, dünya ve kol girmez; bütün kollar aynı akışı görür. Yalnız eğitim önekleri."""
    V, K = AYAR["yasam"], AYAR["karar"]
    R, r, c = tur // V, rng6(1, sira, evre, ortam == "N"), 5 if ortam == "N" else 4
    N, b = R * V * K, (R, V, K)
    dagit = lambda m: np.concatenate([r.permutation(m) for _ in range(N // m + 1)])[:N]
    v = np.zeros(b + (c,), np.int64)
    v[..., 0] = np.stack([r.permutation(np.arange(V) % 2) for _ in range(R)])[:, :, None]
    x = dagit(2 ** (c - 1)).reshape(b)
    for a in range(1, c):
        v[..., a] = x >> (c - 1 - a) & 1
    L = np.array(AYAR["uzunluk"])[dagit(2)].reshape(b)
    onek = bolme()["egitim"][dagit(128)].reshape(b)
    return onek * 4 ** (L - 4) + (r.random(b) * 4.0 ** (L - 4)).astype(np.int64), L, v


def bolum_kur(tohum, sira, evre, ortam, tur):
    """Bir yaşam bölümünün olayları ve çevre/keşif rastgeleliği."""
    no, L, v = akis6(sira, evre, ortam, tur)
    G, R, w = q5.GENIS, len(no), v.reshape(-1, v.shape[-1])
    D = np.full((no.size, G), -1, np.int64)
    for l in np.unique(L):
        j = L.ravel() == l
        D[j] = genis6(dizi6(tohum, no.ravel()[j], l, w[j]), G)
    U = L + v.shape[-1]
    gecen = np.concatenate([np.cumsum(U[:, :, ::-1], 2)[:, :, ::-1][:, :, 1:], np.zeros(U.shape[:2] + (1,), np.int64)], 2)
    b = U.shape
    return {"no": no, "L": L, "v": v, "D": D.reshape(b + (G,)), "S": q5.saga_yasla(D, U.ravel()).reshape(b + (G,)), "U": U, "iz": AYAR["iz_sonum"] ** gecen, "u": rng6(2, sira, evre).random(b), "kesif": rng6(3, sira, evre).random(b + (2,)),
            "kalip": rng6(4, sira, evre).integers(0, 4, b[:2])}


class Cevre6(q5.Yasam5):
    """TEST005'in stok, sonuç ve ölüm fiziği. Yalnız doğru kapı N'nin beş sütunlu varyantından da okunabilir."""

    def tur_ac(self, isaret, uzunluk, varyant, dunya, u):
        if self._durum != "KAPALI":
            raise Durdur("Önceki tur kapanmadan yeni tur açılamaz.")
        self._S, self._U, self._dogru, self._u = isaret, uzunluk, hedef6(varyant, dunya), u
        self._n, self._K, self._t, self._teslim, self._durum = varyant[:, 0, 0], isaret.shape[1], -1, [], "KARAR"


def panel6(olcek):
    """N değerlendirme ara dizileri: yalnız kapalı önekler. 7-8 ara, TEST003-005'te ölçülenlerin dışından."""
    g = bolme()[olcek["grup"]]
    o = {4: g, 6: np.concatenate([a * 16 + rng6(5, a).choice(16, olcek["devam"], replace=False) for a in g])}
    for L in (7, 8):
        d = 4 ** (L - 4)
        aday = (g[:, None] * d + np.arange(d)).ravel()
        eski = np.concatenate([ortak.rng3(9, t, L).choice(4 ** L, 256, replace=False) for t in (431, 719, 1013)] + [ortak.uzak_ornek(L, "sinama", 256)[0], q5.yeni_uzak(L, olcek["grup"], min(128, len(aday) // 4))])
        o[L] = np.sort(rng6(6, L).choice(aday[~np.isin(aday, eski)], olcek["uzak"], replace=False))
    return o


class Olcer:
    """Donmuş kopya ölçümü: N ve O panelleri, eski görevler, iki yaşam. Öğrenciye hiçbir şey döndürmez."""

    def __init__(self, tohum, dunya, olcek):
        self.t, self.d, self.olcek = tohum, dunya, olcek
        D, U, self.T, b = [], [], {}, 0
        for L, no in panel6(olcek).items():
            n, v = np.repeat(no, 32), np.tile(V32, (len(no), 1))
            self.T[L] = {"yer": slice(b, b + len(n)), "ara": n, "v": v, "y": hedef6(v, dunya) == 1}
            D.append(genis6(dizi6(tohum, n, L, v)))
            U.append(np.full(len(n), L + 5))
            b += len(n)
        self.D, self.U = np.concatenate(D), np.concatenate(U)
        self.o5 = {**q5.OLCEK, **({} if olcek["grup"] == "sinama" else {k: olcek[k] for k in ("grup", "devam", "uzak", "bolum", "en_cok")})}
        self.Do, self.Uo, self.To = q5.panel_dizileri5(tohum, self.o5)
        self.yo = q5.yasam_paneli5(self.o5, 3)
        r, B, S = rng6(7), olcek["bolum"], olcek["en_cok"]
        n4, n6 = len(panel6(olcek)[4]), len(panel6(olcek)[6])
        iht, uz = r.integers(0, 2, (B, S)), r.integers(0, 2, (B, S, 3))
        s = np.where(uz == 0, r.integers(0, n4, uz.shape), n4 + r.integers(0, n6, uz.shape))
        self.yn = {"satir": s * 32 + iht[:, :, None] * 16 + r.integers(0, 16, uz.shape), "ihtiyac": iht, "u": r.random(uz.shape)}
        z = self.T[6]["yer"]                                 # eğri paneli: her önekten bir 6 aralı dizi
        ilk = np.arange(z.start, z.stop).reshape(-1, 32)[::olcek["devam"]].ravel()
        self.egri_yer, self.egri_y = ilk, self.T[6]["y"][ilk - z.start]
        z = self.To[6]["yer"]
        self.egri_o = np.arange(z.start, z.stop).reshape(-1, 16)[::self.o5["devam"]].ravel()

    def egri(self, p, eski=False):
        k = (tara(p, self.D[self.egri_yer], self.U[self.egri_yer]) > 0) == self.egri_y
        o = {"N6": pay(k), "onek": k.reshape(-1, 32).sum(1).tolist()}
        if eski:
            j = self.egri_o
            o["O6"] = pay((tara(p, self.Do[j], self.Uo[j]) > 0) == (q5.hedef5(self.To[6]["v"], self.d) == 1)[j - self.To[6]["yer"].start])
        return o

    def olc(self, p):
        return self.puanla(tara(p, self.D, self.U), tara(p, self.Do, self.Uo))

    def puanla(self, f, fo):
        dn, do, o = {}, q5.yeni_dogru(self.To, fo, self.d), {"N": {}}
        for L, t in self.T.items():
            k, v = f[t["yer"]] > 0, t["v"]
            dn[L] = k == t["y"]
            fark = v[:, 1] != v[:, 2]
            eski = lambda a: pay(k == (hedef6(np.delete(v, a, 1), self.d) == 1))
            o["N"][str(L)] = {"dogru": pay(dn[L]), "zemin_ayni": pay(dn[L][~fark]), "zemin_degisen": pay(dn[L][fark]), "eski_kural_ilk_zemin": eski(2), "eski_kural_son_zemin": eski(1)}
        o["onek_N6"] = dn[6].reshape(len(bolme()[self.olcek["grup"]]), -1).sum(1).tolist()
        o["O"] = {str(L): pay(x) for L, x in do.items()}
        o["t4"] = {str(L): pay(x) for L, x in q5.t4_dogru(self.To, fo, self.d).items()}
        for ad, d, y in (("yasam_N", dn, self.yn), ("yasam_O", do, self.yo)):
            x = q5.yasam_oyna(q5.yasam_kararlari(d, y), y)
            o[ad] = {**x["ozet"], "tur": x["tur"].tolist()}
        return o


def cakisma_denetimi6(olcek):
    """Kaçak, çakışma, tek ipucu ve çözülebilirlik. Denetçi yalnız gözlemden doğru kapıyı çıkarabilmeli."""
    b, P, o, kimlik = bolme(), panel6(olcek), {}, {}
    o["panel_onekleri_kapali"] = bool(all(np.isin(P[L] // 4 ** (L - 4), b[olcek["grup"]]).all() for L in P))
    for z, (_, _, s) in KUME.items():
        for evre, ortam in ((0, "N"), (0, "O"), (1, "N"), (1, "O")):
            no, L, v = akis6(s, evre, ortam, 1024 if evre == 0 else 256)
            o["%s_%d%s_yalniz_egitim" % (z, evre, ortam)] = bool(np.isin(no // 4 ** (L - 4), b["egitim"]).all() and set(np.unique(L)) == {4, 6} and (v[..., 0] == v[..., :1, 0]).all())
            kimlik["akis_%s_%d%s" % (z, evre, ortam)] = sha(np.c_[no.ravel(), L.ravel(), v.reshape(-1, v.shape[-1])].astype("<i8").tobytes())
    for t in (431, 719, 1013):
        X, Y, ara = ortak.isaretler(t)
        satir, gor = set(), 0
        for L, no in P.items():
            v = np.tile(V32, (len(no), 1))
            d = dizi6(t, np.repeat(no, 32), L, v)
            satir |= {x.tobytes() for x in genis6(d)}
            gor += len(d)
            g = np.stack([d[:, 0] == ortak.IHTIYAC_ISARETI[1], d[:, 1] == ara[1], d[:, 2] == ara[1], d[:, 3] == Y, d[:, -1] == Y], 1).astype(int)
            o["%d_%d_denetci_cozer" % (t, L)] = bool(all((hedef6(g, w) == hedef6(v, w)).all() for w in DUNYALAR))
            y = hedef6(v, "A")
            o["%d_%d_tek_ipucu_yetmez" % (t, L)] = all(abs(float((v[:, k] == y).mean()) - .5) < 1e-12 for k in range(5))
            o["%d_%d_eski_kural_yetmez" % (t, L)] = all(abs(float((hedef6(np.delete(v, k, 1), "A") == y).mean()) - .5) < 1e-12 for k in (1, 2))
        D, U, T = q5.panel_dizileri5(t, q5.OLCEK)
        o["%d_ayni_dizi_yok" % t] = len(satir) == gor and not satir & {x.tobytes() for x in genis6(D)}
    if not all(o.values()):
        raise Durdur("Görev veya veri bölmesi denetimi geçmedi: %s" % [k for k, v in o.items() if not v])
    kimlik.update({"panel_N%d" % L: sha(v.astype("<i8").tobytes()) for L, v in P.items()})
    return {"denetim": o, "ozet": kimlik, "adet": {"N%d" % L: 32 * len(v) for L, v in P.items()}, "gorunen_degiskenler": {
        "karardan önce": "o geçidin işaretleri (ihtiyaç, zemin, X/Y, nötr); tur içi durum her geçitte sıfırlanır", "üç karardan sonra": "ihtiyaç duyulan kaynağın net stok değişimi, iki stokun yeni değeri",
        "sonuçtan sonra, eğitimden önce": "o turun tahmin hatası ve önceki turda sunulmuş kayıtların faydası", "hiçbir zaman": "tekil teslim, doğru kapı, dünya, çevre adı, evre numarası, kapalı panel"}}


# ───────────────────────── 3. BELLEK, SEÇİCİ VE BAĞLANTI AÇMA ─────────────────────────
ALAN = {"S": (3, q5.GENIS), "U": (3,), "e": (3,), "w": (3,), "y": (), "o": (), "tip": (), "bagli": (), "m0": (3,)}
NF = 10                                                      # yazma anı ve güncel kayıt özellikleri; ayrıca 8 sayılık olay kodu yeri
OZELLIK = ("yazılırkenki mutlak hata", "sonuç", "sonuç x beklenti", "düşük stok", "ihtiyaç", "yaş", "sunum sayısı", "güncel mutlak hata", "benzer bağlam yoğunluğu", "ortalama mutlak karar farkı")


class Banka:
    """Sınırlı sayıda tamamlanmış tur. Üzerine yazılan kaydın kopyası kalmaz."""

    def __init__(self, kap):
        self.kap, self.k = kap, 0
        tam = ("S", "U", "tip", "bagli")
        self.a = {x: np.zeros((kap,) + s, np.int64 if x in tam else float) for x, s in ALAN.items()}
        self.a.update(no=np.full(kap, -1), F=np.zeros((kap, NF + AYAR["secici"]["ek"])), sunum=np.zeros(kap), hata=np.zeros(kap), baglam=np.zeros(kap, np.int64), dusuk=np.zeros(kap), tutarli=np.zeros(kap))

    def koy(self, j, x):
        for k, v in x.items():
            self.a[k][j] = v

    def al(self, i):
        return {k: self.a[k][i] for k in ALAN}


def tur_turevi(m, z):
    """Kayıt başına karar farkı türevi ve tur hatası. Üç tür hedef:
    turun tek sonucu (TEST005 kuralı), tek kararın kesin sonucu (TEST004 kaybı), öğrencinin o kaydı ilk gördüğündeki kendi karar farkı."""
    b, s = AYAR["pay"], AYAR["marj_sinir"]
    f = z["e"] * m * b
    h = z["y"] - z["o"] - f.sum(1)
    g = -h[:, None] * z["e"] * z["w"] * b
    t = z["tip"] == 1
    if t.any():
        g[t] = -z["e"][t] / (1 + np.exp(np.clip(m[t] * z["e"][t], -60, 60)))
        h[t] = 0
    c = z["bagli"] == 1
    if c.any():
        q = np.clip(m[c], -s, s) - np.clip(z["m0"][c], -s, s)
        g[c], h[c] = AYAR["bag"] * q / 36, q.sum(1) * b
    return g, h


class Secici:
    """Kaydın gelecekteki faydasını özelliklerinden tahmin eden doğrusal seçici ve bir unutma basıncı. İkisi de sıfırdan başlar.
    Fayda: kaydın son kat türevinin, SONRAKİ gerçek turların (eğitime girmeden önceki) eylem-sonuç kanıtıyla iç çarpımı.
    Basınç: taze turların hatası bankadaki kayıtların hatasını aştıkça artar (ezber belirtisi); çok sunulmuş kaydı çıkarmaya iter."""

    def __init__(self, ogren=True):
        self.d = NF + AYAR["secici"]["ek"]
        self.A, self.b, self.w = np.zeros((self.d,) * 2), np.zeros(self.d), np.zeros(self.d)
        self.basinc, self.olcek, self.n, self.ogren = 0.0, 0.0, 0, ogren

    def fayda_isle(self, F, u):
        F, u = F - F.mean(0), u - u.mean()
        self.olcek = u.std() + 1e-9 if self.n == 0 else .9 * self.olcek + .1 * (u.std() + 1e-9)
        u, self.n = np.clip(u / self.olcek, -4, 4), self.n + 1
        t = F @ self.w
        uyum = float(np.corrcoef(t, u)[0, 1]) if t.std() > 1e-9 and u.std() > 1e-9 else 0.0
        self.A, self.b = self.A + F.T @ F / len(u), self.b + F.T @ u / len(u)
        if self.ogren:
            self.w = np.linalg.solve(self.A + AYAR["secici"]["ridge"] * np.eye(self.d), self.b)
        return uyum

    def basinc_isle(self, taze, banka):
        if self.ogren:
            self.basinc = float(np.clip(self.basinc + AYAR["secici"]["basinc"] * (taze - banka), 0, AYAR["secici"]["basinc_ust"]))

    def cikar(self, F, x):
        """Düşük değerli kaydın çıkma olasılığı yüksektir ; keşif bu örneklemeden gelir. w=0, basınç=0: hepsi eşit."""
        s = F @ self.w
        s = s / (s.std() + 1e-9) if s.std() > 1e-9 else 0 * s
        s = s - self.basinc * F[:, 6]
        p = np.exp(-AYAR["secici"]["secim"] * (s - s.min()))
        return min(int(np.searchsorted(np.cumsum(p) / p.sum(), x)), len(p) - 1)


class Adam6:
    """Adam, bütün öğrenen sayılar tek vektörde. Sonradan açılan bağlantının adım sayacı ayrıdır; eski sayıların durumu bozulmadan sıfırdan başlar."""

    def __init__(self, hiz, p, og):
        self.hiz, self.og, self.t = hiz, tuple(og), 0
        self.bicimle(p)
        n = sum(p[k].size for k in self.og)
        self.m, self.v, self.n = np.zeros(n), np.zeros(n), np.zeros(n)

    def bicimle(self, p):
        self.bicim, b = [], 0
        for k in self.og:
            self.bicim.append((k, slice(b, b + p[k].size), p[k].shape))
            b += p[k].size

    def duz(self, d):
        return np.concatenate([d[k].ravel() for k in self.og])

    def ac(self, x):
        return {k: x[d].reshape(s) for k, d, s in self.bicim}

    def adim(self, p, yavas, g):
        """Bir adım ve yavaş ortalama. p ve yavas yeni dizilerle güncellenir."""
        x = self.duz(g).astype(np.float64)
        x *= min(1.0, 1 / (np.sqrt(float(x @ x)) + 1e-9))
        self.t += 1
        self.n += 1
        self.m = .9 * self.m + .1 * x
        self.v = .999 * self.v + .001 * x * x
        n = self.n if self.n[-1] != self.t or self.n[0] != self.t else self.t
        w = self.duz(p) - self.hiz * (self.m / (1 - .9 ** n)) / (np.sqrt(self.v / (1 - .999 ** n)) + 1e-8)
        c = AYAR["yavas"]
        p.update(self.ac(w))
        yavas.update(self.ac(c * self.duz(yavas) + (1 - c) * w))

    def genislet(self, m, p):
        for a in "mvn":
            z = self.ac(getattr(self, a))
            H = z["K"].shape[0]
            z["K"], z["c"], z["Yd"] = np.c_[z["K"], np.zeros((H, m))], np.r_[z["c"], np.zeros(m)], np.r_[z["Yd"], np.zeros((m, H))]
            setattr(self, a, self.duz(z))
        self.bicimle(p)


def bagla(p, adet, no):
    """Gerçekten yeni ağırlık ayırır: girişi küçük rastgele, çıkışı sıfır. Açıldığı anda hiçbir karar değişmez."""
    H = p["bz"].size
    return {**p, "K": np.c_[p["K"], rng6(8, no).normal(size=(H, adet)) / np.sqrt(H)], "c": np.r_[p["c"], np.zeros(adet)], "Yd": np.r_[p["Yd"], np.zeros((adet, H))]}


def eski_yedek(tohum, kayit, p0, bagli):
    """Eski anılar için ayrılmış sabit pay: 64 gerçek TEST005 turu ve üçlü paketler halinde 32 TEST004/001/002 kaydı (toplam 96 tur yeri).
    kayit: {'eski': q5.eski_kayitlar çıktısı, 't5': TEST005 yaşam kaydı, 'sira': Y}. Değerlendirme dizisi girmez.
    bagli: hedef, bu öğrencinin TEST006 başındaki kendi karar farkıdır (yeni deneyim eklemez)."""
    r, k = rng6(9, tohum), kayit["t5"]
    no, L, v = q5.akis5(kayit["sira"], k["eylem"].shape[0] * 16, 3)
    n, G = no.shape[0] * 16, q5.GENIS
    D = np.full((no.size, G), -1, np.int64)
    for l in np.unique(L):
        j = L.ravel() == l
        D[j] = q5.genis(q5.dizi5(tohum, no.ravel()[j], l, v.reshape(-1, 4)[j]))
    U = L.reshape(-1, 3) + 4
    S = q5.saga_yasla(D, U.ravel()).reshape(-1, 3, G)
    w = AYAR["iz_sonum"] ** np.c_[np.cumsum(U[:, ::-1], 1)[:, ::-1][:, 1:], np.zeros(n, np.int64)]
    y, o, x = k["verilen"].reshape(-1, 16).astype(float), [], 0.0
    for a in y:                                              # her tur, o anda geçerli olan ortalamayla saklanır
        o += [x] * 16
        x = AYAR["ortalama"] * x + (1 - AYAR["ortalama"]) * float(a.mean())
    z = {a: [] for a in ALAN}
    i = r.permutation(n)[:AYAR["yedek"][0]]
    ek = {"dusuk": [k["stok_once"].ravel()[i] + k["stok_farki"].ravel()[i] <= q5.AYAR5["dusuk"]], "baglam": [v.reshape(-1, 3, 4)[i, -1, 0] * 4 + v.reshape(-1, 3, 4)[i, -1, 1] * 2]}
    parca = [{"S": S[i], "U": U[i], "e": np.where(k["eylem"].reshape(-1, 3)[i], 1.0, -1.0), "w": w[i], "y": y.ravel()[i], "o": np.array(o)[i], "tip": np.zeros(len(i), int)}]
    for (S1, U1, y1), m in zip(kayit["eski"], AYAR["yedek"][1:]):
        i = np.resize(r.permutation(len(y1)), 3 * m).reshape(-1, 3)
        parca.append({"S": S1[i], "U": U1[i], "e": y1[i], "w": np.ones((m, 3)), "y": np.zeros(m), "o": np.zeros(m), "tip": np.ones(m, int)})
        ek["dusuk"].append(np.zeros(m))
        ek["baglam"].append((S1[i][:, -1] == ortak.IHTIYAC_ISARETI[1]).any(1) * 4)
    B = Banka(sum(AYAR["yedek"]))
    B.k = B.kap
    for a in ("S", "U", "e", "w", "y", "o", "tip"):
        B.a[a][:] = np.concatenate([q[a] for q in parca])
    B.a["dusuk"][:], B.a["baglam"][:] = np.concatenate(ek["dusuk"]), np.concatenate(ek["baglam"])
    B.a["no"][:] = -1 - np.arange(B.kap)
    m0 = q5.ileri5(p0, q5.Paket(B.a["S"].reshape(-1, G), B.a["U"].ravel()))[0].reshape(-1, 3)
    B.a["m0"][:], B.a["bagli"][:] = m0, int(bagli)
    f = B.a["e"] * m0 * AYAR["pay"]
    F = B.a["F"]
    F[:, 0], F[:, 1], F[:, 2], F[:, 3], F[:, 4], F[:, 9] = 0, B.a["y"], B.a["y"] * f.sum(1), B.a["dusuk"], np.where(B.a["baglam"] >= 4, 1, -1), np.abs(m0).mean(1) / 6
    return B


# ───────────────────────── 4. QWEN OLAY TABLOSU VE EŞLERİ ─────────────────────────
def olay_satiri(ihtiyac, fark, kalip):
    """TEST001 sözlüğü: değişim (arttı, azaldı, sabit) x kalıp x kaynak. İhtiyaç 0 su, 1 tahıl. Üst sınırdaki sıfır değişim 'sabit' satırıdır."""
    s = np.where(np.asarray(fark) > 0, 0, np.where(np.asarray(fark) < 0, 1, 2))
    return s * 16 + np.asarray(kalip) * 4 + np.asarray(ihtiyac)


DESTEKLENEN = np.sort(np.concatenate([olay_satiri(n, f, np.arange(4)) for n in (0, 1) for f in (1, -1, 0)]))


def kod_tablosu(t8):
    """Kullanılan 24 satır ortalanır; satır normu ortalaması 1 yapılır. K aynı satır normlarını taşıyan sabit rastgele koddur."""
    olcekle = lambda x: x / max(float(np.linalg.norm(x[DESTEKLENEN], axis=1).mean()), 1e-12)
    q = olcekle(t8 - t8[DESTEKLENEN].mean(0))
    k = rng6(10).normal(size=t8.shape)
    k = k - k[DESTEKLENEN].mean(0)
    k = k / np.linalg.norm(k, axis=1, keepdims=True) * np.linalg.norm(q, axis=1, keepdims=True)
    p = np.arange(len(t8))                                   # sabit karışım: aynı satırlar, olayla bağı değişmiş; hiçbir satır yerinde kalmaz
    n = 0
    while (p[DESTEKLENEN] == DESTEKLENEN).any():
        p[DESTEKLENEN] = rng6(11, n).permutation(DESTEKLENEN)
        n += 1
    return {"Q": q, "K": k, "QK": q[p], "QZ": q}


def basit_ozellik(ihtiyac, fark, once, en_az):
    """S: aynı olayın gözlenebilir basit özellikleri, 8 sayı, ortalama norm 1."""
    f = np.asarray(fark)
    x = np.stack([np.where(np.asarray(ihtiyac) == 1, 1.0, -1.0), f > 0, f < 0, f == 0, np.asarray(once) / 5 - 1, np.asarray(en_az) <= q5.AYAR5["dusuk"], np.asarray(en_az) / 5 - 1, np.where(f >= 0, 1.0, -1.0)], -1).astype(float)
    return x / 2.0


# ───────────────────────── 5. ÖĞRENCİ ─────────────────────────
class Agac:
    """Dizilerin önek ağacı: aynı işaretlerle başlayan dizilerin ortak adımları bir kez hesaplanır, türevleri toplanır.
    Matematik q5.ileri5 / q5.geri5 ile aynıdır; sınamada özgünle karşılaştırılır."""

    def __init__(self, S, U):
        """S: sağa yaslı işaretler (q5.saga_yasla)."""
        n, G = S.shape
        t = np.arange(G)[None] + (G - U)[:, None]            # sola yasla
        D = np.where(t < G, np.take_along_axis(S, np.minimum(t, G - 1), 1), -1)[:, :int(U.max())]
        us = 9 ** np.arange(D.shape[1] - 1, -1, -1, dtype=np.int64)
        sira = np.argsort((D + 1) @ us, kind="stable")
        D, u = D[sira], U[sira]
        yeni = np.ones(D.shape, bool)
        yeni[1:] = np.logical_or.accumulate(D[1:] != D[:-1], 1)
        dolu = np.arange(D.shape[1])[None] < u[:, None]
        yeni &= dolu
        no = np.cumsum(yeni, 0) - 1                          # derinlikteki düğüm numarası
        self.n, self.T, self.adet = n, D.shape[1], yeni.sum(0)
        self.bas = np.concatenate([[0], np.cumsum(self.adet)])
        self.isaret, self.ana, self.kes, self.kes_ana = [], [], [], []
        for q in range(self.T):
            j = np.flatnonzero(yeni[:, q])
            self.isaret.append(D[j, q])
            a = no[j, q - 1] if q else np.zeros(len(j), np.int64)
            self.ana.append(a)
            f = np.ones(len(a), bool)
            np.not_equal(a[1:], a[:-1], f[1:])
            k = np.flatnonzero(f)
            self.kes.append(k)
            self.kes_ana.append(a[k])
        self.son = np.empty(n, np.int64)                     # dizinin bittiği düğüm
        self.son[sira] = self.bas[u - 1] + no[np.arange(n), u - 1]


def ileri6(p, B):
    f, H = np.float32, p["bz"].size
    U2, Uh, K, c, Yd = np.concatenate([p["Uz"], p["Ur"]], 1).astype(f), p["Uh"].astype(f), p["K"].astype(f), p["c"].astype(f), p["Yd"].astype(f)
    T2, Th = np.concatenate([p["E"] @ p["Wz"] + p["bz"], p["E"] @ p["Wr"] + p["br"]], 1).astype(f), (p["E"] @ p["Wh"] + p["bh"]).astype(f)
    N = int(B.bas[-1])
    HP, ZR, RH, C, Y, A, HS = (np.empty((N, x), f) for x in (H, 2 * H, H, H, H, c.size, H))
    h = np.zeros((1, H), f)
    for t in range(B.T):
        s, i = slice(B.bas[t], B.bas[t + 1]), B.isaret[t]
        hp = HP[s]
        np.take(h, B.ana[t], 0, out=hp, mode="clip")
        zr = hp @ U2
        zr += T2[i]
        np.negative(zr, zr)
        np.exp(zr, zr)
        zr += 1
        np.reciprocal(zr, ZR[s])
        x = np.multiply(ZR[s][:, H:], hp, RH[s]) @ Uh
        x += Th[i]
        np.tanh(x, C[s])
        np.subtract(C[s], hp, x)
        x *= ZR[s][:, :H]
        x += hp
        Y[s] = x
        a = x @ K
        a += c
        np.tanh(a, A[s])
        x += A[s] @ Yd
        HS[s] = h = x
    va = (p["Va"][:, 1] - p["Va"][:, 0]).astype(f)
    son = HS[B.son]
    return (son @ va + f(p["ba"][1] - p["ba"][0])).astype(np.float64), (HP, ZR, RH, C, Y, A, son, va, U2, Uh, K, Yd)


def geri6(p, B, on, dm, hepsi):
    HP, ZR, RH, C, Y, A, son, va, U2, Uh, K, Yd = on
    f, H, N = np.float32, son.shape[1], len(HP)
    DH = np.bincount(B.son, weights=dm, minlength=N).astype(f)[:, None] * va
    BB, DA, DZR, DC = np.empty((N, H), f), np.empty((N, A.shape[1]), f), np.empty((N, 2 * H), f), np.empty((N, H), f)
    KT, YT, U2T, UhT = K.T, Yd.T, U2.T, Uh.T
    for t in range(B.T - 1, -1, -1):
        s = slice(B.bas[t], B.bas[t + 1])
        b = DH[s]
        BB[s] = b
        a = A[s]
        da = b @ YT
        da *= 1 - a * a
        DA[s] = da
        b += da @ KT
        z, r, cc, dz = ZR[s][:, :H], ZR[s][:, H:], C[s], DZR[s]
        bz = b * z
        x = cc - HP[s]
        x *= bz
        x *= 1 - z
        dz[:, :H] = x
        x = 1 - cc * cc
        x *= bz
        DC[s] = x
        if t == 0 and not hepsi:
            break
        u = x @ UhT
        x = u * RH[s]
        x *= 1 - r
        dz[:, H:] = x
        if t:
            u *= r
            b -= bz
            b += u
            b += dz @ U2T
            DH[B.bas[t - 1] + B.kes_ana[t]] += np.add.reduceat(b, B.kes[t], 0)
    g = {"K": Y.T @ DA, "c": DA.sum(0), "Yd": A.T @ BB}
    if hepsi:
        d = dm.astype(f)
        x = son.T @ d
        g["Va"], g["ba"] = np.stack([-x, x], 1), np.array([-d.sum(), d.sum()])
        U = HP.T @ DZR
        g["Uz"], g["Ur"], g["Uh"] = U[:, :H], U[:, H:], RH.T @ DC
        O = np.zeros((8, N), f)
        O[np.concatenate(B.isaret), np.arange(N)] = 1
        s, sh = O @ DZR, O @ DC
        S = {"z": s[:, :H], "r": s[:, H:], "h": sh}
        g["E"] = sum(S[k] @ p["W" + k].T for k in "zrh")
        for k in "zrh":
            g["W" + k], g["b" + k] = p["E"].T @ S[k], S[k].sum(0)
    return g


class Ogrenci:
    """16 koşut yaşam. Bir devrede üç karar verilir, tek sonuç gelir; sonra her tamamlanmış tur sırayla işlenir:
    mevcut tur bir kez + bankadan tekdüze çekilen eski turlar + sabit eski pay ile bir güncelleme, ardından yazma/çıkarma kararı."""

    def __init__(self, p0, kol, tohum, dunya, sira, yedek=None, tablo=None, hiz=None, zaman=(), kol_ad=""):
        self.c = c = dict(kol)
        self.ad, self.t, self.d, self.sira, self.tablo, self.zaman = kol_ad, tohum, dunya, sira, tablo, tuple(zaman)
        self.p = {k: v.copy() for k, v in p0.items()}
        if c["ek_birim"]:
            self.p = bagla(self.p, c["ek_birim"], 1)
        self.og = HEPSI if c["kume"] == "hepsi" else YOL
        self.yavas = {k: self.p[k].copy() for k in self.og}
        self.opt = Adam6(hiz or AYAR["hiz"][c["kume"]], self.p, self.og)
        self.B, self.Z = Banka(c["kap"]), None
        if c["yedek"] == "sabit":
            self.Z = yedek
        elif c["yedek"] == "karma":                          # tek banka: eski kayıtlar yerlerini savunmak zorunda
            for k in self.B.a:
                self.B.a[k][:yedek.k] = yedek.a[k]
            self.B.k = yedek.k
        self.sec = Secici(c["ogren"])
        self.cevre, self.ort, self.tur = Cevre6(AYAR["yasam"]), 0.0, 0
        self.r = {k: rng6(20 + i, sira) for i, k in enumerate(("banka", "yedek", "cikar"))}
        self.bekleyen, self.birikim, self.acilis, self.durdu = None, 0.0, [], False
        self.birim_tur, self.say = 0, {k: 0 for k in ("karar", "guncelleme", "yeni_sunum", "eski_sunum", "olum", "ileri_dizi")}
        self.kay, self.tutma, self.fayda, self.devre_ist = {}, [], [], []
        self.sunum_say = np.zeros(4096, np.int64)            # yalnız kayıt: her turun toplam geri sunumu

    def ag(self):
        """Değerlendirilen ağ: öğrenen ağırlıkların yavaş ortalaması."""
        return {**self.p, **self.yavas}

    # ── özellikler ──
    def _ozellik(self, a, no):
        F = a["F"].copy()
        F[:, 5], F[:, 6], F[:, 7] = np.minimum((no - a["no"]) / 128, 4), a["sunum"] / 15, np.minimum(a["hata"], 4)
        F[:, 8] = (np.bincount(a["baglam"], minlength=8)[a["baglam"]] / len(F) - .125) * 8
        return F

    def _kod(self, x, r, iht, fark, once, en_az):
        k = self.c["kod"]
        if k is None:
            return 0.0
        if k == "S":
            return basit_ozellik(iht, fark, once, en_az)
        s = olay_satiri(iht, fark, x["kalip"][r])
        if k == "QZ":                                        # olayla bağı kopuk: her tur, desteklenen satırlardan bağımsız bir örnek
            s = DESTEKLENEN[rng6(12, self.sira, self.tur // 16).integers(0, len(DESTEKLENEN), len(s))]
        return self.tablo[k][s]

    @staticmethod
    def _son_kat(g, h):
        n = len(g)
        return np.c_[np.einsum("ij,ijk->ik", g, h.reshape(n, 3, -1)), g.sum(1)]

    def _ileri(self, S, U):
        P = Agac(S.reshape(-1, S.shape[-1]), U.ravel())
        m, on = ileri6(self.p, P)
        self.say["ileri_dizi"] += P.n
        return P, m.reshape(-1, 3), on

    def yasa(self, bolum, noktalar=(), izle=None, kayit=None, zorla=None, dur=None):
        """bolum: bolum_kur çıktısı. kayit: başka bir kolun yaşanmış kararları ve sonuçları (yalnız çevrimdışı tutma kontrolü).
        zorla: kaydedilmiş çıkarma kararları (yeniden oynatma). dur: bu devreden önce dur (kesinti sınaması)."""
        V, K, c, A = AYAR["yasam"], AYAR["karar"], self.c, AYAR
        R, bas = len(bolum["no"]), getattr(self, "_devre", 0)
        if bas == 0:
            self._ilk = self.tur
        for r in range(bas, R):
            if dur is not None and r >= dur:
                self._devre = r
                return self
            if izle and r * V in noktalar:
                izle(r * V, self.ag())
            self._devre_yasa(bolum, r, kayit, zorla)
        self._devre = 0
        if izle and R * V in noktalar:
            izle(R * V, self.ag())
        return self

    def _devre_yasa(self, x, r, kayit, zorla):
        V, K, c, A = AYAR["yasam"], AYAR["karar"], self.c, AYAR
        S, U, v, iz = x["S"][r], x["U"][r], x["v"][r], x["iz"][r]
        ilk, G = self.tur, q5.GENIS
        P, m, on = self._ileri(S, U)
        q = x["kesif"][r]
        eyl = np.where(q[..., 0] < A["kesif"], q[..., 1] < .5, m > 0).astype(np.int64)
        if kayit is None:                                    # öğrenci yalnız işaretleri görür; üç karar bitmeden sonuç yoktur
            cv = self.cevre
            cv.tur_ac(x["D"][r], U, v, self.d, x["u"][r])
            for j in range(K):
                for _ in cv.gozlemler(j):
                    pass
                cv.karar(j, eyl[:, j])
            cv.bekle(0)
            fark, once, stok, olen = cv.sonuc()
            en_az = stok.min(1)
            dogru = cv.denetci()[0]
            self.say["olum"] += len(olen)
        else:
            eyl, fark, once, en_az = (kayit[a][ilk // V].astype(np.int64) for a in ("eylem", "fark", "once", "en_az"))
            dogru = hedef6(v, self.d)
        self.say["karar"] += V * K
        e, y = np.where(eyl == 1, 1.0, -1.0), np.where(fark >= 0, 1.0, -1.0)
        yeni = {"S": S, "U": U, "e": e, "w": iz, "y": y, "o": np.full(V, self.ort), "tip": np.zeros(V, np.int64), "bagli": np.zeros(V, np.int64), "m0": np.zeros((V, 3))}
        g0, h0 = tur_turevi(m, yeni)
        taze = float((h0 ** 2).mean())
        ogr = c["pol"] == "M"
        uyum = 0.0
        if ogr:                                              # 1) önceki devrede sunulan kayıtların faydası, bu turlar eğitime girmeden ölçülür
            hs = on[6]                                       # her dizinin son durumu
            if self.bekleyen is not None:
                kanit = self._son_kat(-(y - y.mean())[:, None] * e * iz * A["pay"], hs).mean(0)
                u = self.bekleyen["g"] @ kanit
                uyum = self.sec.fayda_isle(self.bekleyen["F"], u)
                n = len(u)
                self.fayda.append(np.stack([self.bekleyen["no"], np.full(n, ilk // V - 1), np.full(n, ilk // V), u]).astype(np.float32))
                self.bekleyen = None
            if self.B.k == self.B.kap:
                self.sec.basinc_isle(taze, float((self.B.a["hata"] ** 2).mean()))
        bag_ = v[:, -1, 0] * 4 + v[:, -1, 1] * 2 + (v[:, -1, 2] if v.shape[-1] == 5 else 0)     # son geçidin gözlenen ihtiyaç ve zemin işaretleri
        F = np.zeros((V, NF + A["secici"]["ek"]))
        F[:, 0], F[:, 1], F[:, 2], F[:, 3], F[:, 4], F[:, 9] = np.abs(h0), y, y * (e * m * A["pay"]).sum(1), en_az <= q5.AYAR5["dusuk"], v[:, 0, 0] * 2 - 1, np.abs(m).mean(1) / 6
        F[:, NF:] = self._kod(x, r, v[:, 0, 0], fark, once, en_az)
        tutarli = ((eyl == dogru).sum(1) >= 2) == (y > 0)    # yalnız dış ölçüm
        a, no0, bek = self.B.a, self.tur, {"g": [], "F": [], "no": []}
        for i in range(V):                                   # 2) her tur: bir güncelleme, sonra yazma kararı
            no = no0 + i
            tek = {k: z[i:i + 1] for k, z in yeni.items()}
            if c["sunum"] == 1:
                bi, z = None, [tek]
            elif c["pol"] == "YOK" or self.B.k == 0:
                bi, z = None, [tek] * c["sunum"]
            else:
                bi = self.r["banka"].integers(0, self.B.k, c["sunum"] - 1)
                z = [tek, self.B.al(bi)]
            nb = c["sunum"]
            if self.Z is not None:
                s = np.cumsum((0,) + A["yedek"])
                z = z + [self.Z.al(np.concatenate([self.r["yedek"].integers(s[q], s[q + 1], n) for q, n in enumerate(A["yedek_sunum"])]))]
            z = {k: np.concatenate([q[k] for q in z]) for k in ALAN}
            P, m, on = self._ileri(z["S"], z["U"])
            g, h = tur_turevi(m, z)
            if bi is not None:
                np.add.at(a["sunum"], bi, 1)
                np.add.at(self.sunum_say, a["no"][bi][a["no"][bi] >= 0], 1)
                if ogr:
                    hs = on[6]
                    j, ilk_ = np.unique(bi, return_index=True)
                    bek["g"].append(self._son_kat(g[1:nb], hs[3:3 * nb])[ilk_])
                    alt = {k: a[k][:self.B.k] for k in ("F", "no", "sunum", "hata", "baglam")}
                    bek["F"].append(self._ozellik(alt, no)[j])
                    bek["no"].append(a["no"][j])
                a["hata"][bi] = np.abs(h[1:nb])
            agirlik = np.full(len(g), 1 / 16)
            agirlik[:nb] = 1 / min(nb, 16)
            self.opt.adim(self.p, self.yavas, geri6(self.p, P, on, (g * agirlik[:, None]).ravel(), c["kume"] == "hepsi"))
            for k, n in (("guncelleme", 1), ("yeni_sunum", nb if c["yedek"] != "karma" or bi is None else 1 + int((a["no"][bi] >= 0).sum())), ("eski_sunum", (0 if self.Z is None else sum(A["yedek_sunum"])) + (int((a["no"][bi] < 0).sum()) if bi is not None and c["yedek"] == "karma" else 0))):
                self.say[k] += n
            self.tur += 1
            if c["pol"] == "YOK":
                continue
            j = self._yer(no, F[i], abs(h0[i]), bag_[i], None if zorla is None else int(zorla[no]))
            self.tutma.append((no, j, int(a["no"][j]) if 0 <= j < self.B.kap and self.B.k > j else -10 ** 6))
            if j < self.B.kap:
                self.B.k = max(self.B.k, j + 1)
                self.B.koy(j, {**{k: q[i] for k, q in yeni.items()}, "no": no, "F": F[i], "sunum": 0, "hata": abs(h0[i]), "baglam": bag_[i], "dusuk": en_az[i] <= q5.AYAR5["dusuk"], "tutarli": tutarli[i]})
        if bek["g"]:
            self.bekleyen = {k: np.concatenate(q) for k, q in bek.items()}
        self.ort = A["ortalama"] * self.ort + (1 - A["ortalama"]) * float(y.mean())
        birim = self.p["c"].size
        self.birim_tur += birim * V
        if c["buyume"]:                                      # 3) bağlantı kararı: yalnız bu öğrencinin geçmiş tahmin hataları
            self._buyu(taze, x)
        for k, q in (("eylem", eyl), ("fark", fark), ("once", once), ("en_az", en_az), ("dogru", eyl == dogru), ("iht", v[:, 0, 0]), ("satir", olay_satiri(v[:, 0, 0], fark, x["kalip"][r]))):
            self.kay.setdefault(k, []).append(np.asarray(q).astype(np.int8))
        k = self.B.k
        if k:
            yb = a["no"][:k] >= 0
            sf = lambda q: float(q.mean()) if len(q) else 0.0
            self.devre_ist.append([taze, k, sf(self.tur - 1 - a["no"][:k][yb]), sf(a["dusuk"][:k][yb]), sf(a["y"][:k][yb] > 0), float(np.bincount(a["baglam"][:k][yb], minlength=8).min() / max(yb.sum(), 1)), sf(a["tutarli"][:k][yb]), float(a["sunum"][:k].max()), 1 - sf(yb), self.sec.basinc, uyum, birim])
        else:
            self.devre_ist.append([taze, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, birim])

    def _yer(self, no, F, hata, baglam, zorla):
        """Yeni turun yazılacağı yer; kap = yazma. Karar, turun kendi güncellemesinden sonradır."""
        B, c = self.B, self.c
        x = self.r["cikar"].random()                         # her kolda aynı sayıda çekilir
        if zorla is not None:
            return zorla
        if B.k < B.kap:
            return B.k
        if c["pol"] == "FIFO":
            return no % B.kap
        if c["pol"] == "R":
            return min(int(x * (no + 1)), B.kap)
        a = {"F": np.r_[B.a["F"], F[None]], "no": np.r_[B.a["no"], no], "sunum": np.r_[B.a["sunum"], 0], "hata": np.r_[B.a["hata"], hata], "baglam": np.r_[B.a["baglam"], baglam]}
        if c["pol"] == "P":                                  # sabit kural: çok sunulmuş ve hatası büyük kalan kaydı çıkar
            return int(np.argmax(a["sunum"] / 15 + AYAR["sabit_kural"] * np.minimum(a["hata"], 2)))
        return self.sec.cikar(self._ozellik(a, no), x)

    def _buyu(self, taze, x):
        q = AYAR["buyume"]
        self.birikim = max(0.0, self.birikim + taze - q["esik"])
        ac = self.birikim > q["birikim"] if self.c["buyume"] == "G" else self.tur in self.zaman
        if not ac or len(self.acilis) >= q["en_cok"]:
            return
        P = q5.Paket(self.B.a["S"][:self.B.k].reshape(-1, q5.GENIS), self.B.a["U"][:self.B.k].ravel())
        once = q5.ileri5(self.p, P)[0]
        yeni = bagla(self.p, q["birim"], 1 + len(self.acilis))
        sonra = q5.ileri5(yeni, P)[0]
        self.acilis.append({"tur": self.tur, "birikim": round(self.birikim, 6), "birim": int(yeni["c"].size), "karar_ayni": bool(np.array_equal(once > 0, sonra > 0)), "en_buyuk_fark": float(np.abs(once - sonra).max())})
        n = q["birim"]
        self.p, self.birikim = yeni, 0.0
        self.yavas = {**self.yavas, "K": np.c_[self.yavas["K"], yeni["K"][:, -n:]], "c": np.r_[self.yavas["c"], yeni["c"][-n:]], "Yd": np.r_[self.yavas["Yd"], yeni["Yd"][-n:]]}
        self.opt.genislet(n, self.p)

    # ── bütün durum tek pakette; devamda ve dallanmada aynı öğrenci ──
    def durum(self):
        d = {"p/" + k: v for k, v in self.p.items()}
        d.update({"y/" + k: v for k, v in self.yavas.items()})
        d.update({"o/" + a: getattr(self.opt, a) for a in "mvn"})
        d.update({"b/" + k: v for k, v in self.B.a.items()})
        if self.Z is not None:
            d.update({"z/" + k: v for k, v in self.Z.a.items()})
        d.update({"s/A": self.sec.A, "s/b": self.sec.b, "s/w": self.sec.w, "e/stok": self.cevre.stok, "e/dogum": self.cevre.dogum, "e/olum": np.array(self.cevre.olum, np.int64).reshape(-1, 2)})
        if self.bekleyen is not None:
            d.update({"g/" + k: v for k, v in self.bekleyen.items()})
        d.update({"k/" + k: np.stack(v) for k, v in self.kay.items()})
        d["t/tutma"], d["t/ist"] = np.array(self.tutma, np.int64).reshape(-1, 3), np.array(self.devre_ist, float).reshape(-1, 12)
        d["t/sunum"] = self.sunum_say
        d["t/fayda"] = np.concatenate(self.fayda, 1) if self.fayda else np.zeros((4, 0), np.float32)
        j = {"rng": {k: v.bit_generator.state for k, v in self.r.items()}, "k": self.B.k, "ort": self.ort, "tur": self.tur, "t": self.opt.t, "sec": [self.sec.basinc, self.sec.olcek, self.sec.n, self.sec.ogren], "birikim": self.birikim, "acilis": self.acilis,
             "birim_tur": self.birim_tur, "say": self.say, "devre": getattr(self, "_devre", 0), "ilk": getattr(self, "_ilk", 0)}
        d["json"] = np.frombuffer(json.dumps(j).encode(), np.uint8)
        return d

    def yukle(self, d):
        al = lambda o: {k[len(o):]: d[k].copy() for k in d if k.startswith(o)}
        self.p, self.yavas = al("p/"), al("y/")
        self.opt.m, self.opt.v, self.opt.n = (d["o/" + a].copy() for a in "mvn")
        self.opt.bicimle(self.p)
        self.B.a = al("b/")
        self.B.kap = len(self.B.a["no"])
        z = al("z/")
        self.Z = None
        if z:
            self.Z = Banka(len(z["no"]))
            self.Z.a, self.Z.k = z, len(z["no"])
        self.sec.A, self.sec.b, self.sec.w = d["s/A"].copy(), d["s/b"].copy(), d["s/w"].copy()
        self.cevre.stok, self.cevre.dogum, self.cevre.olum = d["e/stok"].copy(), d["e/dogum"].copy(), [tuple(int(a) for a in q) for q in d["e/olum"]]
        self.bekleyen = al("g/") or None
        self.kay = {k: list(v) for k, v in al("k/").items()}
        self.tutma, self.devre_ist = [tuple(int(a) for a in q) for q in d["t/tutma"]], [list(q) for q in d["t/ist"]]
        self.sunum_say = d["t/sunum"].copy()
        self.fayda = [d["t/fayda"]] if d["t/fayda"].size else []
        j = json.loads(d["json"].tobytes().decode())
        for k, s in j["rng"].items():
            self.r[k].bit_generator.state = s
        self.B.k, self.ort, self.tur, self.opt.t, self.birikim, self.acilis, self.birim_tur, self.say = j["k"], j["ort"], j["tur"], j["t"], j["birikim"], j["acilis"], j["birim_tur"], j["say"]
        self.sec.basinc, self.sec.olcek, self.sec.n, self.sec.ogren = j["sec"]
        self._devre, self._ilk = j["devre"], j["ilk"]
        return self


# ───────────────────────── 6. BİR BİRİM: BİR AĞ, BİR SIRA, BİR AŞAMA ─────────────────────────
def temiz_ag_denetle6(b):
    """Pakette yalnız öğrenilmiş ağırlıklar bulunabilir; düzeltici yol 2, 4 veya 6 birimdir."""
    p = npz_oku(b)
    n = p["c"].size if "c" in p else 0
    if n not in (2, 4, 6):
        raise Durdur("Temiz ağ paketinde izinsiz birim sayısı.")
    return q5.temiz_ag_denetle5(b, n)


# TEST005'in okuyucusu; önek ağacı bir kez kurulur ve bütün ağlarda kullanılır. Açılan dosyalar aynı biçimde denetlenir.
TEMIZ_KOD6 = q5.TEMIZ_KOD5[:q5.TEMIZ_KOD5.index("def kos(p, sil):")] + r"""agac = []
for n in np.unique(U):
    i = np.where(U == n)[0]
    d, adim = np.zeros(len(i), np.int64), []
    for t in range(n):
        u, d = np.unique(d * 8 + D[i, t], return_inverse=True)
        adim.append((u // 8, u % 8))
    agac.append((i, d, adim))
def kos(p):
    cikti = np.zeros(len(D))
    for i, d, adim in agac:
        h = np.zeros((1, p["bz"].size))                      # her dizi sıfır durumla başlar
        for ana, isaret in adim:
            x, h = p["E"][isaret], h[ana]
            z = s(x @ p["Wz"] + h @ p["Uz"] + p["bz"])
            r = s(x @ p["Wr"] + h @ p["Ur"] + p["br"])
            c = np.tanh(x @ p["Wh"] + (r * h) @ p["Uh"] + p["bh"])
            h = (1 - z) * h + z * c
            h = h + np.tanh(h @ p["K"] + p["c"]) @ p["Yd"]
        q = h @ p["Va"] + p["ba"]
        cikti[i] = (q[:, 1] - q[:, 0])[d]
    return cikti
sonuc = {}
for no, yol in enumerate(sys.argv[3:]):
    with np.load(yol, allow_pickle=False) as z:
        p = {k: z[k] for k in z.files}
    sonuc["acik%d" % no] = kos(p)
    del p
""" + q5.TEMIZ_KOD5[q5.TEMIZ_KOD5.index("yasak = sorted("):].replace('"qhm_test005"', '"qhm_test005", "qhm_test006"')


def temiz_kos6(aglar, D, U):
    """Yeni yalıtılmış Python süreci: yalnız ağırlık dosyaları ve karışık sıralı ham işaretler. Google, torch ve proje modülü açılırsa durur."""
    kr = rng6(30).permutation(len(D))
    with tempfile.TemporaryDirectory(prefix="qhm6_temiz_") as d:
        kod, girdi, cikti = (os.path.join(d, a) for a in ("oku.py", "girdi.npz", "cikti.npz"))
        yol = [os.path.join(d, "ag%d.npz" % i) for i in range(len(aglar))]
        for y, p in zip(yol, aglar.values()):
            b = npz_bayt({k: p[k] for k in HEPSI})
            temiz_ag_denetle6(b)
            Path(y).write_bytes(b)
        Path(kod).write_bytes(TEMIZ_KOD6.encode())
        Path(girdi).write_bytes(npz_bayt({"isaret": D[kr].astype(np.int8), "uzunluk": U[kr].astype(np.int8)}))
        ortam = {k: v for k, v in os.environ.items() if k in ("PATH", "SYSTEMROOT", "LD_LIBRARY_PATH")}
        ortam.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
        s = subprocess.run([sys.executable, "-I", kod, girdi, cikti, *yol], cwd=d, env=ortam, capture_output=True, text=True)
        if s.returncode:
            raise Durdur("Temiz okuyucu açılamadı: " + s.stderr[-400:])
        with np.load(cikti, allow_pickle=False) as z:
            c = {k: z[k] for k in z.files}
        yasak, dosya = str(c.pop("not")).split("#")
        if yasak or set(dosya.split("|")) - {girdi, cikti, *yol}:
            raise Durdur("Temiz okuyucu izinsiz kaynağa dokundu.")
    ters = np.argsort(kr)
    return {ad: c["acik%d" % i][ters] for i, ad in enumerate(aglar)}


def cevrimici_ozet(a, ogrenen, cpu):
    """Yaşarken tutulan kayıtların özeti. 'tutarlı' payı yalnız dış ölçümdür."""
    K = {k: np.stack(v) for k, v in a.kay.items()}
    ist = np.array(a.devre_ist, float)
    dolu = ist[8:][ist[8:, 1] > 0] if len(ist) > 8 else ist[ist[:, 1] > 0]
    ad = ("taze_hata", "kayit", "ortalama_yas", "dusuk_stok_payi", "olumlu_sonuc_payi", "en_az_baglam_payi", "tutarli_kayit_payi", "en_cok_sunum", "eski_kayit_payi", "unutma_basinci", "fayda_tahmin_uyumu", "birim")
    y = {k: round(float(x), 5) for k, x in zip(ad, dolu.mean(0))} if len(dolu) else {}
    n = max(1, 128 // AYAR["yasam"])
    s = a.sunum_say[:a.tur]
    return {"banka": y, "essiz_sunulan": int((s > 0).sum()), "en_cok_sunulan_kayit": int(s.max()) if len(s) else 0, "sunum_yarisi_kac_kayitta": int(np.searchsorted(np.cumsum(np.sort(s)[::-1]), s.sum() / 2) + 1) if s.sum() else 0,
            "akis": {"dusuk_stok_payi": pay(K["en_az"] <= q5.AYAR5["dusuk"]), "olumlu_sonuc_payi": pay(K["fark"] >= 0)}, "stok_farki": {str(x): int((K["fark"] == x).sum()) for x in (-1, 0, 1)},
            "dilim128": [{"tur": (i + n) * AYAR["yasam"], "secim_dogru": pay(K["dogru"][i:i + n]), "taze_hata": round(float(ist[i:i + n, 0].mean()), 5), "basinc": round(float(ist[i:i + n, 9].mean()), 4), "eski_payi": round(float(ist[i:i + n, 8].mean()), 4)} for i in range(0, len(ist), n)],
            "secici": {"agirlik": [round(float(x), 5) for x in a.sec.w], "basinc": round(a.sec.basinc, 5), "guncelleme": a.sec.n if a.sec.ogren else 0},
            "butce": {**a.say, "tur": a.tur, "ogrenen_sayi": ogrenen, "birim_tur": a.birim_tur, "karar_carpimi": int(48 * (3 * 48 + 2 * a.p["c"].size)), "gecici_sayi": int(a.B.kap * (3 * (q5.GENIS + 4) + 3) + (0 if a.Z is None else a.Z.kap * (3 * (q5.GENIS + 4) + 3)) + 3 * ogrenen)},
            "acilis": a.acilis, "egitim_cpu_s": round(cpu, 3)}


def birim_olc6(g, ad, olcek):
    """g: doğrulanmış girdi kopyaları. Bütün kollar aynı kopyadan başlar; ölçülen hep son ağdır, kontrol noktası seçilmez."""
    t_, d, z, asama = ad.split("_")
    t, (S, Y, sira) = int(t_), KUME[z]
    p0, eski, tablo = g["ag_C"], q5.eski_kayitlar(t, int(S[1:]), g["t1"], g["t2"], g["t4"]), kod_tablosu(g["t8"]) if "t8" in g else None
    once = ag_ozeti(p0)
    al = lambda k: {a[len(k) + 1:]: v for a, v in g["t5"].items() if a.startswith(k + "_")}
    kayit = {"eski": eski, "t5": al("C"), "sira": int(Y[1:])}
    yedek = lambda bagli=True, p=p0, k=kayit: eski_yedek(t, k, p, bagli)
    O, bolum = Olcer(t, d, olcek), bolum_kur(t, sira, 0, "N", olcek["tur"])
    aglar, cik, ozel, ogr = {"D0": p0}, {"kol": {}}, {}, {}

    def kos(kol, isim=None, p=p0, b=bolum, zaman=(), y=None, **k):
        c, e, x, t0 = KOL[kol], [], [0.0], time.process_time()
        a = Ogrenci(p, c, t, d, sira, yedek=y or yedek(c["hedef"] == "fark"), tablo=tablo, zaman=zaman, kol_ad=kol)

        def izle(n, w):
            q = time.process_time()
            e.append({"tur": n, **O.egri(w)})
            x[0] += time.process_time() - q
        a.yasa(b, NOKTA + (olcek["tur"],), izle, **k)
        isim = isim or kol
        aglar[isim], ogr[isim] = a.ag(), a
        cik["kol"][isim] = {"egri": e, "cevrimici": cevrimici_ozet(a, a.opt.m.size, time.process_time() - t0 - x[0])}
        return a

    def donus(isim, kur):
        """N yaşamından sonra: O'ya dönüş veya N'de devam. Evre numarası verilmez; ilk ölçüm hiçbir güncelleme yapılmadan alınır."""
        for ortam in ("O", "N"):
            if ortam == "N" and isim.startswith("SABIT_"):
                continue
            a, e = kur(), []
            a.yasa(bolum_kur(t, sira, 1, ortam, olcek["donus"]), DONUS_NOKTA + (olcek["donus"],), lambda n, w: e.append({"tur": n, **O.egri(w, True)}))
            aglar[isim + ">" + ortam] = a.ag()
            cik["kol"][isim + ">" + ortam] = {"O6_baslangic": o6, "egri": e, "cevrimici": cevrimici_ozet(a, a.opt.m.size, 0.0)}

    kollar, o6 = KOLLAR[z][asama], O.egri(p0, True)["O6"]
    if asama == "ani":
        for k in kollar:
            kos(k)
        if z == "Z1" and "%s_%s" % (t_, d) in olcek["kapasite_aglari"]:
            for k in ("FIFO16", "FIFO256", "M16", "M256"):
                kos(k)
        if z == "Z1":                                        # çevrimdışı eşlenmiş kontrol: aynı kararlar ve sonuçlar, yalnız tutma değişir
            f = {a: np.stack(ogr["FIFO"].kay[a]) for a in ("eylem", "fark", "once", "en_az")}
            for k in CEVRIMDISI:
                kos(k, "CD_" + k, kayit=f)
        ozel["durum_FIFO"] = ogr["FIFO"].durum()
    if asama == "bag":
        for k in kollar:
            n = len(ogr["G"].acilis) if k == "RAST" else 0   # yalnız sayı eşlenir; zamanlar G'den bağımsız çekilir
            kos(k, zaman=sorted((rng6(13, t, d == "B", sira).choice(np.arange(1, max(olcek["tur"] // 16, 2)), n, replace=False) * 16).tolist()))
        q = {a: v for a, v in aglar["G"].items()}
        kes = {**q, "K": q["K"][:, :2], "c": q["c"][:2], "Yd": q["Yd"][:2]}
        aglar["G_ek_kesik"] = kes
        ilk = {**q, **{a: p0[a] for a in YOL}}
        f = lambda w: tara(w, O.D, O.U)
        n = q["c"].size - 2
        geri = {**kes, "K": np.c_[kes["K"], q["K"][:, 2:]], "c": np.r_[kes["c"], q["c"][2:]], "Yd": np.r_[kes["Yd"], q["Yd"][2:]]}
        cik["geri_alma"] = {"yol_disi_bayt_bayt_ayni": all(q[a].tobytes() == p0[a].tobytes() for a in TEMIZ_ANAHTAR), "ilk_yol_takilinca_ebeveyn": bool(np.array_equal(f(ilk), f(p0))),
                            "kesip_geri_takinca_ayni": bool(np.array_equal(f(geri), f(q))), "acilinca_karar_ayni": all(x["karar_ayni"] and x["en_buyuk_fark"] < 1e-4 for a in ogr.values() for x in a.acilis), "acilan_birim": n}
        if z == "Z1":
            kos("G", "G_O", b=bolum_kur(t, sira, 0, "O", olcek["tur"]))         # değişmeyen çevrede gereksiz açılma
            aglar["D5"] = g["ag_D"]                          # D ailesi: farklı eğitim geçmişi, ayrı karşılaştırma
            kos("KUCUK", "D5_KUCUK", p=g["ag_D"], y=yedek(p=g["ag_D"], k={**kayit, "t5": al("D")}))
    if asama == "uyum":
        for k in kollar:
            kos(k)
        aglar["SABIT"] = {}
        bos = {**KOL["KAPALI"]}

        def sabit():
            return Ogrenci(p0, KOL["FIFO"], t, d, sira, yedek=yedek()).yukle(g["durum_FIFO"])
        aglar["SABIT"] = sabit().ag()
        donus("SABIT", sabit)
        if z == "Z1":
            def bosalt():                                    # ağırlık, iyileştirici ve stok sürer; geçici banka ve eski pay silinir
                a = sabit()
                a.c, a.Z, a.B = bos, None, Banka(bos["kap"])
                return a
            donus("SABIT_bos", bosalt)
            paket = npz_bayt(aglar["SABIT"])                 # temiz süreç: yalnız ağırlık dosyası kalır
            donus("SABIT_temiz", lambda: Ogrenci(npz_oku(paket), bos, t, d, sira))
        for k in ("KAPALI", "KARMA"):
            s = ogr[k].durum()
            donus(k, lambda k=k, s=s: Ogrenci(p0, KOL[k], t, d, sira, yedek=yedek()).yukle(s))
    if asama == "qwen":
        for k in kollar:
            if tablo is not None or k == "S":
                kos(k)
            elif k == "K":                                   # arşiv yoksa K'nin normları da kurulamaz
                cik["eksik"] = "Qwen arşivi yok: Q, QK, QZ ve norm eşi K ölçülmedi."
        if z == "Z1" and "%s_%s" % (t_, d) in olcek["kapasite_aglari"] and "Q" in ogr:   # aynı anı kararları, Qwen ve seçici kapalı: öğrenci birebir aynı mı?
            zor = np.array([x[1] for x in ogr["Q"].tutma])
            a = Ogrenci(p0, {**KOL["M"], "ogren": False}, t, d, sira, yedek=yedek()).yasa(bolum, zorla=zor)
            cik["qwen_kapali_esdeger"] = {"agirlik": all(a.ag()[k].tobytes() == aglar["Q"][k].tobytes() for k in HEPSI), "karar": bool(np.array_equal(np.stack(a.kay["eylem"]), np.stack(ogr["Q"].kay["eylem"]))), "secici_farkli": not np.array_equal(a.sec.w, ogr["Q"].sec.w)}
    if ag_ozeti(p0) != once:
        raise Durdur("Öğrenme ana kopyayı değiştirdi.")
    n = len(O.D)
    f = temiz_kos6(aglar, np.concatenate([O.D, genis6(O.Do)]), np.concatenate([O.U, O.Uo]))
    ayni = {}
    for k, p in aglar.items():                               # ana ölçüm temiz süreçten gelir
        ic = np.concatenate([tara(p, O.D[O.egri_yer], O.U[O.egri_yer]), tara(p, O.Do[O.egri_o], O.Uo[O.egri_o])])     # süreç içi eş: N ve O'nun 6 ara eğri paneli
        ayni[k] = bool(np.array_equal(ic > 0, f[k][np.r_[O.egri_yer, n + O.egri_o]] > 0))
        cik["kol"].setdefault(k, {})["olc"] = O.puanla(f[k][:n], f[k][n:])
        cik["kol"][k]["ag_sha256"] = ag_ozeti(p)
    cik["temiz_karar_ayni"] = ayni
    ilk = {k: q["egri"][0]["N6"] for k, q in cik["kol"].items() if "egri" in q and ">" not in k and not k.startswith("D5")}
    cik["esleme"] = {"baslangic_ayni": len({tuple(v) for v in ilk.values()}) <= 1,
                     "ilk_devre_ayni": len({np.stack(a.kay["eylem"])[0].tobytes() for k, a in ogr.items() if not k.startswith(("D5", "G_O"))}) <= 1}
    try:
        import resource
        cik["tepe_bellek_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    except ImportError:
        cik["tepe_bellek_mb"] = None
    sec = [k for k in aglar if k in ("FIFO", "P", "M", "TAM", "KUCUK", "BASTAN", "G", "KAPALI", "KARMA", "Q", "SABIT>O", "SABIT>N")]
    dos = {"birimler/%s.json" % ad: guzel(cik), "ozel/adaylar_%s.npz" % ad: npz_bayt({"%s/%s" % (k, a): v for k in sec for a, v in aglar[k].items()}),
           "ozel/yasam_%s.npz" % ad: npz_bayt({**{"%s/%s" % (k, a): np.stack(v) for k, o in ogr.items() for a, v in o.kay.items()}, **{k + "/tutma": np.array(o.tutma, np.int32).reshape(-1, 3) for k, o in ogr.items()},
                                              **{k + "/fayda": np.concatenate(o.fayda, 1) for k, o in ogr.items() if o.fayda and k in ("M", "Q", "KARMA") and z == "Z1"}})}
    dos.update({"ozel/%s_%s.npz" % (k, ad): npz_bayt(v) for k, v in ozel.items()})
    return dos


def birim_calis(is_dizini, ad):
    """Ayrı süreç: yalnız doğrulanmış girdi kopyalarını okur, çıktıyı geçici klasöre yazar. Drive'ı görmez."""
    y = Path(is_dizini)
    t, d, z, asama = ad.split("_")
    S, Y, _ = KUME[z]
    oku = lambda a: npz_oku((y / (a + ".npz")).read_bytes())
    g = {"ag_C": oku("ag_%s_%s_%s_%s_C" % (t, d, S, Y)), "t1": oku("t1_%s_%s" % (t, d)), "t2": oku("t2_%s_%s" % (t, d)), "t4": oku("t4_%s_%s_%s" % (t, d, S)), "t5": oku("t5_%s_%s_%s_%s" % (t, d, S, Y))}
    if asama == "bag" and z == "Z1":
        g["ag_D"] = oku("ag_%s_%s_%s_%s_D" % (t, d, S, Y))
    if asama == "uyum":
        g["durum_FIFO"] = oku("durum_%s_%s_%s" % (t, d, z))
    if asama == "qwen" and (y / "t8.npz").exists():
        g["t8"] = oku("t8")["t8"]
    c = io.BytesIO()
    np.savez(c, **{k: np.frombuffer(v, np.uint8) for k, v in birim_olc6(g, ad, json.loads((y / "ayar.json").read_text("utf-8"))).items()})
    ortak.guvenli_yaz(y / (ad + ".cikti"), c.getvalue(), True)


def birim_adlari():
    """Önce anı aşaması: uyum aşaması onun FIFO durumunu devralır. Qwen aşaması M'yi anı aşamasından alır."""
    return ["%d_%s_%s_%s" % (t, d, z, a) for a in ASAMA for z in KUME for t in TOHUMLAR for d in DUNYALAR]


# ───────────────────────── 7. ÖNCEDEN SABİT KARAR KURALLARI ─────────────────────────
HUKUM_ADI = {"OLUMLU": "olumlu", "OLUMSUZ": "olumsuz", "BELIRSIZ": "BELİRSİZ", "GECERSIZ": "GEÇERSİZ", "GOSTERILMEDI": "ek değer gösterilmedi"}
AGLAR = ["%d_%s" % (t, d) for t in TOHUMLAR for d in DUNYALAR]
N6 = lambda e: yuzde(e["olc"]["N"]["6"]["dogru"])
YN, YO = (lambda e: e["olc"]["yasam_N"]["ortalama_tur"]), (lambda e: e["olc"]["yasam_O"]["ortalama_tur"])


def birlestir(B):
    """birim adı -> JSON'dan (küme, ağ, kol) -> kayıt."""
    o = {}
    for ad, b in B.items():
        t, d, z, _ = ad.split("_")
        for k, e in b["kol"].items():
            o.setdefault((z, t + "_" + d), {}).setdefault(k, e)
    return o


def egri_alani(e, son):
    """İlk 'son' turun normalize öğrenme eğrisi alanı (yüzde)."""
    x = [(q["tur"], yuzde(q["N6"])) for q in e["egri"] if q["tur"] <= son]
    return sum((b[0] - a[0]) * (a[1] + b[1]) / 2 for a, b in zip(x, x[1:])) / (x[-1][0] - x[0][0])


def kiyas(M, a, b, kume, olcu):
    """Eşlenmiş fark a-b. Aralık yalnız önek (veya yaşam bölümü) seçiminin değişkenliğini kapsar; köken belirsizliğini kapsamaz."""
    if any(k not in M.get((z, g), {}) for z in kume for g in AGLAR for k in (a, b)):
        return None
    f, G = [], []
    for z in kume:
        for g in AGLAR:
            x, y = M[z, g][a], M[z, g][b]
            if olcu in ("N6", "alan"):
                if olcu == "N6":
                    p = [np.array(e["olc"]["onek_N6"], float) for e in (x, y)]
                    n = x["olc"]["N"]["6"]["dogru"][1] / len(p[0])
                else:
                    p = []
                    for e in (x, y):
                        q = [(k["tur"], np.array(k["onek"], float)) for k in e["egri"] if k["tur"] <= KURAL["qwen_tur"]]
                        p.append(sum((s[0] - r[0]) * (r[1] + s[1]) / 2 for r, s in zip(q, q[1:])) / (q[-1][0] - q[0][0]))
                    n = 32
                G.append(100 * (p[0] - p[1]) / n)
            else:
                G.append(np.array(x["olc"][olcu]["tur"], float) - np.array(y["olc"][olcu]["tur"], float))
            f.append(float(G[-1].mean()))
    G = np.array(G)
    i = rng6(40).integers(0, G.shape[1], (4000, G.shape[1]))
    kok = {str(t): round(float(np.mean([v for v, (z, g) in zip(f, [(z, g) for z in kume for g in AGLAR]) if g.startswith("%d_" % t)])), 4) for t in TOHUMLAR}
    return {"fark": round(float(np.mean(f)), 4), "aralik95": [round(float(q), 4) for q in np.quantile(G.mean(0)[i].mean(1), [.025, .975])], "koken": kok, "ag": [round(v, 4) for v in f], "arti_koken": sum(v > 0 for v in kok.values())}


def hukumler6(B):
    """Dört modülün hükümleri ayrıdır. Tarama ve doğrulama kümelerinin ikisi de geçerse OLUMLU, ikisi de geçmezse OLUMSUZ, biri geçerse BELIRSIZ."""
    M, K, H = birlestir(B), KURAL, {}
    iki = lambda f: (f(TARAMA), f(DOGRULAMA))
    var = lambda *k: all(x in M.get((z, g), {}) for z in KUME for g in AGLAR for x in k)
    karar = lambda q: "BELIRSIZ" if None in q or q[0] != q[1] else "OLUMLU" if q[0] else "OLUMSUZ"
    ort = lambda f, k, kume=TARAMA + DOGRULAMA: float(np.mean([f(M[z, g][k]) for z in kume for g in AGLAR]))
    gecerli = all(all(b["temiz_karar_ayni"].values()) and all(b["esleme"].values()) and all(v for k, v in b.get("geri_alma", {}).items() if k != "acilan_birim") and all(b.get("qwen_kapali_esdeger", {"x": True}).values()) for b in B.values())
    bitir = lambda h: {**h, "hukum": h["hukum"] if gecerli else "GECERSIZ"}
    eksik = {"hukum": "BELIRSIZ", "neden": "Eksik birim veya kol var."}

    # I. anı seçimi
    if var("M", "R", "FIFO", "P", "M0"):
        rakip = max(("R", "FIFO", "P", "M0"), key=lambda k: ort(N6, k, TARAMA))

        def gecti(kume):
            n, y = kiyas(M, "M", rakip, kume, "N6"), kiyas(M, "M", rakip, kume, "yasam_N")
            return bool((n["fark"] >= K["ani_puan"] and n["arti_koken"] >= K["koken"] and y["aralik95"][1] >= 0) or (y["fark"] >= K["ani_tur"] and y["arti_koken"] >= K["koken"] and n["aralik95"][1] >= 0))
        q = iki(gecti)
        H["ani"] = bitir({"hukum": karar(q), "gecen": list(q), "en_iyi_rakip": rakip, "N6": {k: ort(N6, k) for k in ("D0", "R", "FIFO", "P", "M", "M0")}, "yasam": {k: ort(YN, k) for k in ("D0", "R", "FIFO", "P", "M", "M0")},
                          "fark": {k: {z: {o: kiyas(M, "M", k, kk, o) for o in ("N6", "yasam_N")} for z, kk in (("tarama", TARAMA), ("dogrulama", DOGRULAMA))} for k in ("R", "FIFO", "P", "M0")}})
        a = {k: kiyas(M, *k.split("-"), ("Z1",), "N6") for k in ("R1-R0", "FIFO-R0", "TAM-FIFO", "TAM-M")}     # aynı altı öğrencide
        H["ani_ayristirma"] = a
    else:
        H["ani"] = eksik

    # II. büyüme: gereksinim, zamanlama ve verimlilik ayrı
    if var("KUCUK", "BASTAN", "G", "RAST"):
        g = lambda a, b, e, k: (lambda x: x["fark"] >= e and x["arti_koken"] >= K["koken"])(kiyas(M, a, b, k, "N6"))
        q = iki(lambda k: g("G", "KUCUK", K["buyume_puan"], k))
        H["buyume"] = bitir({"hukum": karar(q), "gecen": list(q)})
        q = iki(lambda k: g("BASTAN", "KUCUK", K["buyume_puan"], k))
        H["buyume_gereksinim"] = bitir({"hukum": karar(q), "gecen": list(q)})
        q = iki(lambda k: g("G", "RAST", K["buyume_puan"], k) and kiyas(M, "G", "BASTAN", k, "N6")["fark"] >= -K["esdeger_puan"])
        H["buyume_zamanlama"] = bitir({"hukum": "GOSTERILMEDI" if karar(q) == "OLUMSUZ" else karar(q), "gecen": list(q)})
        oran = {k: float(np.mean([M[z, x][k]["cevrimici"]["butce"]["birim_tur"] for z in KUME for x in AGLAR])) for k in ("KUCUK", "BASTAN", "G", "RAST")}
        q = iki(lambda k: kiyas(M, "G", "BASTAN", k, "N6")["fark"] >= -K["esdeger_puan"])
        H["buyume_verimlilik"] = bitir({"hukum": "BELIRSIZ" if H["buyume_gereksinim"]["hukum"] != "OLUMLU" else karar(q) if oran["G"] < oran["BASTAN"] else "OLUMSUZ", "gecen": list(q), "birim_tur": oran})
        gerek = [len(M["Z1", x]["G_O"]["cevrimici"]["acilis"]) for x in AGLAR]
        ac = {"%s_%s" % (x, z): [y["tur"] for y in M[z, x]["G"]["cevrimici"]["acilis"]] for z in KUME for x in AGLAR}
        H["buyume"].update({"N6": {k: ort(N6, k) for k in ("D0", "KUCUK", "RAST", "G", "BASTAN", "FIFO", "G_ek_kesik")}, "yasam": {k: ort(YN, k) for k in ("D0", "KUCUK", "RAST", "G", "BASTAN", "FIFO")}, "acilis": ac, "gereksiz_acilan_ag": sum(x > 0 for x in gerek), "gereksiz_acilis": gerek,
                            "fark": {k: {z: {o: kiyas(M, *k.split("-"), kk, o) for o in ("N6", "yasam_N")} for z, kk in (("tarama", TARAMA), ("dogrulama", DOGRULAMA))} for k in ("G-KUCUK", "G-BASTAN", "G-RAST", "BASTAN-KUCUK", "FIFO-G")}})
    else:
        H["buyume"] = eksik

    # III. uyum ve unutma: sıfır noktası her öğrencinin kendi TEST005 durumu
    def uyum(k):
        if not var(k, k + ">O", k + ">N"):
            return eksik
        L = ("4", "6")
        kay = lambda e, f, L: yuzde(f["olc"]["O"][L]) - yuzde(e["olc"]["O"][L])
        ort_ = lambda f, kume: float(np.mean([f(M[z, g][k], M[z, g]["D0"]) for z in kume for g in AGLAR]))
        kazanc = iki(lambda kk: kiyas(M, k, "D0", kk, "N6")["fark"] >= K["uyum_puan"] and kiyas(M, k, "D0", kk, "yasam_N")["fark"] >= K["uyum_tur"])
        ihlal, eski_ok = [], {z: True for z in KUME}
        for z in KUME:
            for g in AGLAR:
                e, f, ad = M[z, g][k], M[z, g]["D0"], "%s %s" % (g.replace("_", "-"), z)
                ihlal += ["%s O %s ara %.1f puan" % (ad, l, kay(e, f, l)) for l in L if kay(e, f, l) > K["donus_puan"]]
                if YO(f) - YO(e) > K["donus_tur"]:
                    ihlal.append("%s O yaşamı %.1f tur" % (ad, YO(f) - YO(e)))
                if f["olc"]["t4"]["eski"][0] == 64 and e["olc"]["t4"]["eski"][0] < K["eski_en_az"]:
                    ihlal.append("%s TEST001 görevi %d/64" % (ad, e["olc"]["t4"]["eski"][0]))
                    eski_ok[z] = False
        donus = iki(lambda kk: all(ort_(lambda e, f, l=l: kay(e, f, l), kk) <= K["donus_puan"] for l in L) and ort_(lambda e, f: YO(f) - YO(e), kk) <= K["donus_tur"] and all(eski_ok[z] for z in kk))
        ek = lambda ad: [next((q["tur"] for q in M[z, g][ad]["egri"] if yuzde(q["O6"]) >= yuzde(M[z, g][ad]["O6_baslangic"]) - K["donus_puan"]), None) for z in KUME for g in AGLAR if ad in M[z, g]]
        nd = iki(lambda kk: float(np.mean([N6(M[z, g][k]) - N6(M[z, g][k + ">O"]) for z in kk for g in AGLAR])) <= K["donus_puan"])
        uz = iki(lambda kk: all(float(np.mean([yuzde(M[z, g][k]["olc"]["N"][l]["dogru"]) - yuzde(M[z, g]["D0"]["olc"]["N"][l]["dogru"]) for z in kk for g in AGLAR])) >= K["uzak_puan"] for l in "78"))
        k1, k2 = karar(kazanc), karar(donus)
        son = lambda ad, f: float(np.mean([f(M[z, g][ad]) for z in KUME for g in AGLAR]))
        O_ = lambda l: (lambda e: yuzde(e["olc"]["O"][l]))
        return bitir({"hukum": "OLUMLU" if k1 == k2 == "OLUMLU" else "OLUMSUZ" if "OLUMSUZ" in (k1, k2) else "BELIRSIZ", "kazanc": k1, "donus": k2, "yeni_beceri_donuste": karar(nd), "uzak": karar(uz), "ihlaller": ihlal,
                      "N6": {"baslangic": son("D0", N6), "N": son(k, N6), "N>O": son(k + ">O", N6), "N>N": son(k + ">N", N6)}, "O4": {"baslangic": son("D0", O_("4")), "N": son(k, O_("4")), "N>O": son(k + ">O", O_("4")), "N>N": son(k + ">N", O_("4"))},
                      "O6": {"baslangic": son("D0", O_("6")), "N": son(k, O_("6")), "N>O": son(k + ">O", O_("6")), "N>N": son(k + ">N", O_("6"))}, "yasam_N": {"baslangic": son("D0", YN), "N": son(k, YN), "N>O": son(k + ">O", YN), "N>N": son(k + ">N", YN)},
                      "yasam_O": {"baslangic": son("D0", YO), "N": son(k, YO), "N>O": son(k + ">O", YO), "N>N": son(k + ">N", YO)}, "eski_en_dusuk": min(M[z, g][k]["olc"]["t4"]["eski"][0] for z in KUME for g in AGLAR),
                      "ek_deneyim": {a: ek(a) for a in (k + ">O",) + (("SABIT_bos>O", "SABIT_temiz>O") if k == "SABIT" else ())}, "kazanc_fark": {z: {o: kiyas(M, k, "D0", kk, o) for o in ("N6", "yasam_N", "yasam_O")} for z, kk in (("tarama", TARAMA), ("dogrulama", DOGRULAMA))}})
    H["uyum"] = uyum("SABIT")
    H["uyum_diger"] = {k: uyum(k) for k in ("KAPALI", "KARMA")}

    # IV. Qwen: aynı seçici, aynı boyut; birincil ölçü ilk 512 turun eğri alanı
    if var("Q", "K", "S", "M"):
        d = {k: {z: kiyas(M, "Q", k, kk, "alan") for z, kk in (("tarama", TARAMA), ("dogrulama", DOGRULAMA))} for k in ("K", "S", "M")}
        d.update({k: {"tarama": kiyas(M, "Q", k, ("Z1",), "alan")} for k in ("QK", "QZ")})
        q = [all(d[k][z] and d[k][z]["fark"] >= K["qwen_puan"] and d[k][z]["arti_koken"] >= K["koken"] for k in ("K", "S")) for z in ("tarama", "dogrulama")]
        ayri = all(d[k]["tarama"] and d[k]["tarama"]["arti_koken"] >= K["koken"] and d[k]["tarama"]["fark"] > 0 for k in ("QK", "QZ"))
        h = karar(q)
        H["qwen"] = bitir({"hukum": "BELIRSIZ" if h == "OLUMLU" and not ayri else h, "gecen": q, "karisik_kontrollerden_ayrildi": ayri, "alan": {k: ort(lambda e: egri_alani(e, K["qwen_tur"]), k) for k in ("M", "Q", "K", "S")}, "fark": d,
                           "son": {k: {z: {o: kiyas(M, "Q", k, kk, o) for o in ("N6", "yasam_N")} for z, kk in (("tarama", TARAMA), ("dogrulama", DOGRULAMA))} for k in ("K", "S")},
                           "N6": {k: ort(N6, k) for k in ("M", "Q", "K", "S")}, "yasam": {k: ort(YN, k) for k in ("M", "Q", "K", "S")}})
        hedef = 65
        H["qwen"]["hedefe_ulasma"] = {k: [next((q["tur"] for q in M[z, g][k]["egri"] if yuzde(q["N6"]) >= hedef), None) for z in KUME for g in AGLAR] for k in ("M", "Q", "K", "S")}
    else:
        H["qwen"] = {"hukum": "BELIRSIZ", "neden": "Qwen arşivi veya birim eksik; öteki üç modül etkilenmedi."}
    H["gecerli"] = gecerli
    return H


# ───────────────────────── 8. SALT OKUNUR KAYNAKLAR VE BAŞLANGIÇ ─────────────────────────
def kaynak_yolu6(kok, ad):
    return Path(kok) / ad / "gercek" / KAYNAKLAR[ad][0] / KAYNAKLAR[ad][1]


def qwen_kaynagi(yol):
    """Tepki arşivi: özet, model kimliği, sözlük eşlemesi. Eksik veya bozuksa (None, neden); öteki modüller sürer."""
    try:
        K = Kaynak("TEST001", yol, KAYNAKLAR["TEST001"][2])
        b = K.oku("ozel/tepki.npz")
        m, olay = json.loads(K.oku("model.json"))["model"], json.loads(K.oku("ozel/olaylar.json"))
        if sha(b) != OZET["ozel/tepki.npz"] or m["model"] != QWEN["model"] or {m["parametre_sha256_once"], m["parametre_sha256_sonra"]} != {QWEN["parametre"]}:
            raise Durdur("Qwen tepki tablosunun veya modelin kimliği beklenenden farklı.")
        t8 = npz_oku(b)["t8"]
        artis, azalis = ("arttı", "yükseldi", "çoğaldı", "büyüdü"), ("azaldı", "düştü", "eksildi", "küçüldü")
        for f, kok in ((1, artis), (-1, azalis), (0, ("değişmedi", "aynı kaldı", "sabit kaldı", "olduğu gibi kaldı"))):
            for n, ad in ((0, "su"), (1, "tahıl")):
                for k in range(4):
                    s = olay[int(olay_satiri(n, f, k))].rstrip(".")
                    if not s.endswith(kok[k]) or ad not in s.split():
                        raise Durdur("Olay sözlüğü ile satır eşlemesi uyuşmuyor.")
        if t8.shape != (48, 8) or not np.isfinite(t8).all():
            raise Durdur("Tepki tablosunun biçimi beklenenden farklı.")
        return K, None
    except (Durdur, OSError, KeyError, ValueError) as h:
        return None, str(h)


def baslangic_denetimi6(K):
    """TEST005 kodu, sözleşmesi ve 24 C + 24 D ağı kendi panelinde: TEST005.json'daki ham sayılarla tek tek aynı olmalı."""
    T5, n, o = K["TEST005"], [], {}
    burasi = Path(__file__).resolve().parent
    for ad in ("QHM_TEST005_CPU.py", "qhm_ortak.py"):
        if T5.oku("kod/" + ad) != (burasi / ad).read_bytes():
            raise Durdur("Gömülü %s, TEST005 arşivindeki kodla aynı değil." % ad)
    if T5.ozet["kod/QHM_TEST005_CPU.py"] != OZET["kod/QHM_TEST005_CPU.py"] or T5.ozet["TEST005.json"] != OZET["TEST005.json"]:
        raise Durdur("TEST005 kod veya sonuç özeti beklenenden farklı.")
    t5 = json.loads(T5.oku("TEST005.json"))["birimler"]
    adlar = [(t, d, s, y, k) for t in TOHUMLAR for d in DUNYALAR for s in ("S1", "S2") for y in ("Y1", "Y2") for k in "CD"]
    panel = {t: q5.panel_dizileri5(t, q5.OLCEK) for t in TOHUMLAR}
    yp = q5.yasam_paneli5(q5.OLCEK, 3)
    for t, d, s, y, k in adlar:
        ad = "%d_%s_%s_%s" % (t, d, s, y)
        b = T5.oku("temiz_ag/%s_%s.npz" % (ad, k))
        p, z = q5.temiz_ag_denetle5(b), t5[ad]["kol"][k]
        D, U, T = panel[t]
        f = tara(p, D, U)
        dog = q5.yeni_dogru(T, f, d)
        ys = q5.yasam_oyna(q5.yasam_kararlari(dog, yp), yp)
        g = {"O%s" % L: pay(x) for L, x in dog.items()}
        g.update({"t4_%s" % L: pay(x) for L, x in q5.t4_dogru(T, f, d).items()})
        g["yasam_tur"] = sha(json.dumps(ys["tur"].tolist()).encode())[:16]
        bek = {"O%s" % L: x["dogru"] for L, x in z["olcum"].items()}
        bek.update({"t4_%s" % L: x for L, x in z["t4"].items()})
        bek["yasam_tur"] = sha(json.dumps(z["yasam"]["tur"]).encode())[:16]
        n += ["%s %s %s: %s, TEST005 kaydı %s" % (ad, k, a, g.get(a), x) for a, x in bek.items() if g.get(a) != x]
        if sum(v.size for v in p.values()) != 9780:
            n.append("%s %s: sayı adedi 9780 değil" % (ad, k))
        if z["temiz"]["ag_sha256"] != sha(b):
            n.append("%s %s: ağ özeti kayıttan farklı" % (ad, k))
        o[ad + "_" + k] = {**g, "ortalama_tur": ys["ozet"]["ortalama_tur"]}
    e = {}
    for t in TOHUMLAR:                                       # TEST002'nin yaşanmış olayları bu eşlemeyle aynı satırları vermiş mi?
        for d in DUNYALAR:
            z = npz_oku(K["TEST002"].oku("ozel/yasam_%d_%s.npz" % (t, d)))
            i = (z["dizi"][..., 0] == ortak.IHTIYAC_ISARETI[1]).astype(int)
            f = np.take_along_axis(z["degisim"], i[..., None], 2)[..., 0]
            e["%d_%s" % (t, d)] = pay(olay_satiri(i, f, (z["metin"] % 16) // 4) == z["metin"])
    n += ["TEST002 %s olay eşlemesi %s" % a for a in e.items() if a[1][0] != a[1][1]]
    return {"ag": o, "olay_eslemesi": e, "uyusmazlik": n, "not": "24 C ve 24 D ağı üç eğitim kökeninden gelir; 48 bağımsız öğrenci değildir. C: TEST004 D'den sonra bütün ağın öğrendiği kopya. D: aynı kökten yalnız 194 sayının öğrendiği kopya."}


def kimlikler6(olcek, qwen):
    """Deney kimliği kod, plan ve kaynaklardan; koşu kimliği ayrıca ortamdan türer. Saat ve E/H girmez."""
    b = Path(__file__).resolve().parent
    d = sha(guzel({"kod": {a: sha((b / a).read_bytes()) for a in (Path(__file__).name, "QHM_TEST005_CPU.py", "qhm_ortak.py")}, "plan": sha(PLAN_METNI.encode()), "kaynak": {k: v for k, v in KAYNAKLAR.items() if qwen or k != "TEST001"},
                   "tohumlar": list(TOHUMLAR), "kume": KUME, "olcek": olcek, "ayar": AYAR, "kol": KOL, "kollar": KOLLAR, "kural": KURAL, "sema": SEMA}))[:16]
    return d, "K0001-" + sha(guzel({"deney": d, **ortak.ortam_ozeti()}))[:8]


# ───────────────────────── 9. TABLOLAR VE EĞRİLER ─────────────────────────
def tablolar6(s):
    y, a, e, o, b, c, dn, sc, kt = lambda p: round(yuzde(p), 4) if p[1] else "", [], [], [], [], [], [], [], []
    for ad, r in s["birimler"].items():
        u = ad.split("_")
        for k, x in r["kol"].items():
            z = u + [k]
            if "olc" in x:
                q = x["olc"]
                a += [z + ["N", L, *v["dogru"], y(v["dogru"]), y(v["zemin_ayni"]), y(v["zemin_degisen"]), y(v["eski_kural_ilk_zemin"]), y(v["eski_kural_son_zemin"])] for L, v in q["N"].items()]
                a += [z + ["O", L, *v, y(v), "", "", "", ""] for L, v in q["O"].items()] + [z + ["TEST001" if L == "eski" else "TEST004", L, *v, y(v), "", "", "", ""] for L, v in q["t4"].items()]
                o += [z + [m, v["ortalama_tur"], v["medyan_tur"], *v["tamamlayan"], v["susuzluktan_olen"], v["acliktan_olen"], y(v["toplu_teslim"]), y(v["dusuk_stokta"])] for m in ("yasam_N", "yasam_O") for v in [q[m]]]
            e += [z + [v["tur"], *v["N6"], y(v["N6"]), y(v["O6"]) if "O6" in v else ""] for v in x.get("egri", [])]
            if "cevrimici" in x:
                v = x["cevrimici"]
                w = v["butce"]
                b.append(z + [w["tur"], w["karar"], w["guncelleme"], w["yeni_sunum"], w["eski_sunum"], w["ogrenen_sayi"], w["birim_tur"], w["karar_carpimi"], w["gecici_sayi"], w["olum"], v["egitim_cpu_s"]])
                h = v["banka"]
                c.append(z + [v["essiz_sunulan"], v["en_cok_sunulan_kayit"], v["sunum_yarisi_kac_kayitta"], *[h.get(i, "") for i in ("ortalama_yas", "dusuk_stok_payi", "olumlu_sonuc_payi", "en_az_baglam_payi", "tutarli_kayit_payi", "en_cok_sunum", "eski_kayit_payi")], y(v["akis"]["dusuk_stok_payi"]), y(v["akis"]["olumlu_sonuc_payi"])])
                dn += [z + [i + 1, q["tur"], q["birikim"], q["birim"], int(q["karar_ayni"]), q["en_buyuk_fark"]] for i, q in enumerate(v["acilis"])]
                if v["secici"]["guncelleme"]:
                    sc.append(z + [v["secici"]["guncelleme"], v["secici"]["basinc"], h.get("fayda_tahmin_uyumu", ""), *v["secici"]["agirlik"]])
    for ad, h in (("ani", s["hukumler"]["ani"]), ("buyume", s["hukumler"]["buyume"]), ("qwen", s["hukumler"]["qwen"])):
        for k, v in h.get("fark", {}).items():
            for z, w in v.items():
                for m, q in (w.items() if w and "fark" not in w else [("alan", w)]):
                    if q:
                        kt.append([ad, k, z, m, q["fark"], *q["aralik95"], *[q["koken"][str(t)] for t in TOHUMLAR], q["arti_koken"]])
    g = ["koken", "dunya", "kume", "asama", "kol"]
    return {"dogruluk.csv": csv_bayt(g + ["cevre", "ara", "dogru", "toplam", "yuzde", "zemin_ayni_yuzde", "zemin_degisen_yuzde", "eski_kural_ilk_zeminle_uyum", "eski_kural_son_zeminle_uyum"], a), "gelisim_egrisi.csv": csv_bayt(g + ["tur", "N6_dogru", "N6_toplam", "N6_yuzde", "O6_yuzde"], e),
            "yasam.csv": csv_bayt(g + ["cevre", "ortalama_tur", "medyan_tur", "tamamlayan", "bolum", "susuzluktan_olen", "acliktan_olen", "teslim_yuzde", "dusuk_stok_yuzde"], o),
            "butce.csv": csv_bayt(g + ["tur", "karar", "guncelleme", "yeni_tur_sunumu", "eski_tur_sunumu", "ogrenen_sayi", "etkin_birim_x_tur", "adim_basina_carpim", "gecici_sayi", "olum", "egitim_cpu_s"], b),
            "kayit_secimi.csv": csv_bayt(g + ["essiz_sunulan", "bir_kaydin_en_cok_sunumu", "sunumlarin_yarisi_kac_kayitta", "ortalama_yas", "banka_dusuk_stok_payi", "banka_olumlu_payi", "en_az_baglam_payi", "tutarli_payi_dis_olcum", "bankada_en_cok_sunum", "eski_kayit_payi", "akis_dusuk_stok_yuzde", "akis_olumlu_yuzde"], c),
            "baglanti_acilma.csv": csv_bayt(g + ["sira", "tur", "biriken_hata", "birim", "karar_ayni", "en_buyuk_fark"], dn), "secici.csv": csv_bayt(g + ["guncelleme", "unutma_basinci", "tahmin_uyumu"] + ["w_" + x.replace(" ", "_") for x in OZELLIK] + ["w_kod%d" % i for i in range(8)], sc),
            "eslenmis_farklar.csv": csv_bayt(["modul", "kiyas", "kume", "olcu", "fark", "alt95", "ust95"] + ["koken_%d" % t for t in TOHUMLAR] + ["arti_koken"], kt)}


RENK = ("#257de0", "#f47230", "#00b894", "#f2a600")          # sıralı ve sabit; renk kola bağlıdır, sıralamaya değil


def _cizgi_kutu(x0, y0, G, YU, baslik, x_ad, seri, alt, ust):
    """seri: [(ad, [y...])]. Eşit aralıklı noktalar; en çok dört çizgi, üstte açıklama."""
    n = len(x_ad)
    px, py = lambda i: x0 + 8 + i * (G - 16) / max(n - 1, 1), lambda v: y0 + 40 + YU * (1 - (v - alt) / (ust - alt))
    o = ['<text x="%d" y="%d" font-size="12" font-weight="600" fill="#191919">%s</text>' % (x0, y0, baslik)]
    x = x0
    for i, (a, _) in enumerate(seri):
        o.append('<path d="M%.0f %dh14" stroke="%s" stroke-width="2"/><text x="%.0f" y="%d" font-size="10">%s</text>' % (x, y0 + 17, RENK[i], x + 18, y0 + 21, a))
        x += 30 + 5.6 * len(a)
    for v in range(alt, ust + 1, 20 if alt else 25):
        o.append('<path d="M%d %.1fh%d" stroke="#e7e7e7"/><text x="%d" y="%.1f" text-anchor="end" font-size="10">%d</text>' % (x0, py(v), G, x0 - 6, py(v) + 4, v))
    o += ['<text x="%.1f" y="%d" text-anchor="middle" font-size="10">%s</text>' % (px(i), y0 + YU + 56, a) for i, a in enumerate(x_ad)]
    for i, (a, v) in enumerate(seri):
        o.append('<polyline fill="none" stroke="%s" stroke-width="2" stroke-linejoin="round" points="%s"/>' % (RENK[i], " ".join("%.1f,%.1f" % (px(j), py(q)) for j, q in enumerate(v))))
        o += ['<circle cx="%.1f" cy="%.1f" r="4" fill="%s" stroke="#ffffff" stroke-width="2"><title>%s, %s tur: %%%s</title></circle>' % (px(j), py(q), RENK[i], a, x_ad[j], tr(q)) for j, q in enumerate(v)]
    return o


def _svg(g, y, baslik, ic, alt):
    return ("\n".join(['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="system-ui,sans-serif" font-size="11" fill="#666666">' % (g, y), '<rect width="%d" height="%d" fill="#ffffff"/>' % (g, y),
                       '<text x="40" y="26" font-size="15" font-weight="600" fill="#191919">%s</text>' % baslik] + ic + ['<text x="40" y="%d">%s</text></svg>' % (y - 14, alt)]) + "\n").encode("utf-8")


def gelisim_svg(s):
    M = birlestir(s["birimler"])
    x = [q["tur"] for q in M["Z1", AGLAR[0]]["FIFO"]["egri"]]
    ort = lambda k: [float(np.mean([yuzde(M[z, g][k]["egri"][j]["N6"]) for z in KUME for g in AGLAR])) for j in range(len(x))]
    ic = []
    for i, (b, kk) in enumerate((("I. Hangi deneyim saklandı", ("FIFO", "P", "M", "M0")), ("II. Küçük yolda bağlantı", ("KUCUK", "RAST", "G", "BASTAN")), ("III. Eski tekrarın biçimi", ("FIFO", "KAPALI", "KARMA")), ("IV. Seçicinin olay girdisi", ("M", "Q", "K", "S")))):
        kk = [k for k in kk if all(k in M[z, g] for z in KUME for g in AGLAR)]
        ic += _cizgi_kutu(50 + (i % 2) * 420, 60 + (i // 2) * 270, 380, 160, b, x, [({"FIFO": "SABİT" if i == 2 else "FIFO", "KUCUK": "sabit küçük", "BASTAN": "baştan açık", "RAST": "rastgele zaman"}.get(k, k), ort(k)) for k in kk], 40, 100)
    return _svg(880, 610, "Yeni çevrede 6 ara doğruluğu (%), yaşanan tur sayısına göre", ic, "Üç kökenin iki dünyası ve üç sırasının ortalaması. Yatay eksende noktalar eşit aralıklıdır. Rastgele seçim %50 verir. Sayılar: tablolar/gelisim_egrisi.csv")


def donus_svg(s):
    M = birlestir(s["birimler"])
    x = [q["tur"] for q in M["Z1", AGLAR[0]]["SABIT>O"]["egri"]]
    ort = lambda k, a: [float(np.mean([yuzde(M["Z1", g][k]["egri"][j][a]) for g in AGLAR])) for j in range(len(x))]
    kk = [("SABIT>O", "sabit pay"), ("SABIT_temiz>O", "yalnız ağırlık"), ("KAPALI>O", "eski kapalı"), ("KARMA>O", "tek banka")]
    ic = _cizgi_kutu(50, 60, 380, 160, "Eski çevre (O), 6 ara %", x, [(a, ort(k, "O6")) for k, a in kk], 40, 100) + _cizgi_kutu(470, 60, 380, 160, "Yeni çevre (N), 6 ara %", x, [(a, ort(k, "N6")) for k, a in kk], 40, 100)
    return _svg(880, 340, "N'den O'ya dönüş: dönüşten sonra yaşanan tur sayısı", ic, "0: hiçbir güncelleme yapılmadan ölçüm. Z1 kümesi, altı öğrencinin ortalaması. Sayılar: tablolar/gelisim_egrisi.csv")


def yasam_svg(s):
    M, S = birlestir(s["birimler"]), s["olcek"]["en_cok"]
    x = list(range(0, S + 1, max(S // 8, 1)))
    f = lambda k, y: [100 * float(np.mean([np.mean(np.array(M[z, g][k]["olc"][y]["tur"]) >= t) for z in KUME for g in AGLAR])) for t in x]
    kk = [("D0", "donmuş başlangıç"), ("KUCUK", "sabit küçük"), ("FIFO", "FIFO"), ("M", "M")]
    k2 = [("D0", "donmuş başlangıç"), ("KAPALI", "eski kapalı"), ("FIFO", "sabit pay"), ("KARMA", "tek banka")]
    ic = _cizgi_kutu(50, 60, 380, 160, "Yeni çevre (N)", x, [(a, f(k, "yasam_N")) for k, a in kk], 0, 100) + _cizgi_kutu(470, 60, 380, 160, "Eski çevre (O)", x, [(a, f(k, "yasam_O")) for k, a in k2], 0, 100)
    return _svg(880, 340, "Hayatta kalan yaşam bölümleri (%), tur ilerledikçe", ic, "Bütün kollar aynı ihtiyaç ve çevre rastgeleliğini görür. N'yi yaşadıktan sonra, donmuş kopyada. Sayılar: tablolar/yasam.csv")


# ───────────────────────── 10. RAPOR ─────────────────────────
SORULAR = ("Ajan hangi deneyimlerini saklayacağını kendi sonraki sonuçlarından öğrenebildi mi?", "Yeni bağlantı yararlı mıydı ve ağ zamanını kendi sinyalinden belirleyebildi mi?",
           "Yeni çevreyi öğrenirken önceki yaşam becerilerini koruyabildi mi?", "Donmuş Qwen'in olay sinyali anı seçimini iyileştirip öğrenmeyi hızlandırdı mı?")
yz = lambda x: "%" + tr(x)
pu = lambda x: ("+" if x > 0 else "") + tr(x)
SINIRLAR = (
    "Üç bağımsız eğitim kökeni vardır. Dünya, başlangıç ve sıra tekrarları yeni köken sayılmaz. %95 aralıkları yalnız önek veya yaşam bölümü seçimini kapsar; köken ve koşu belirsizliğini kapsamaz.",
    "Tek koşular oynaktır: tasarım ağlarında yuvarlama düzeyindeki bir fark bile tek öğrencinin sonucunu 10 puandan fazla değiştirebildi. Bu yüzden tek ağ sayıları değil, eşlenmiş ortalamalar ve köken tutarlılığı okunmalı.",
    "N çevresi yapaydır: aynı işaret sözlüğü, ikinci bir zemin gözlemi. O'dan farkı gözlenebilir; öğrenci için çevre değişimini tanıma sorunu bu testte kolaydır.",
    "Eski payın hedefi öğrencinin TEST006 başındaki kendi karar farkıdır. Yeni bilgi vermez ama 96 kayıtlık sabit yer ve her güncellemede 8 sunum ister. TEST004 aralarındaki kayıplar ayrı tabloda verilir.",
    "Öğrenen seçicinin özellikleri, fayda tanımı ve basınç denetimi elle tasarlandı; öğrenilen yalnız ağırlıkları ve basıncın değeridir. Bağlantı açma eşiği de elle konmuştur, ağın bulduğu bir kural değildir.",
    "Fayda, birinci dereceden bir yaklaşımdır: son katta türev ile sonraki turların eylem-sonuç kanıtının uyumu. Tek gürültülü sonuç yüzünden zayıf bir sinyaldir.",
    "Qwen tablosu sabittir ve yalnız kaynak ile sonuç bilgisini taşır; ajana yeni bilgi veremez. Arşiv yeni zemin ilişkisini temsil etmez. Sonuç biyolojik amigdala iddiası değildir.",
    "R1, QK, QZ, çevrimdışı kontrol ve farklı kapasiteler yalnız tarama kümesinin bir bölümünde koştu. D ailesinin eğitim geçmişi C'den farklıdır; ikisinin farkı mimari farkı sayılmaz.",
    "Bölüm 128 turda kesilir; iyi politikaların yaşam farkı bu tavanla sıkışır.")
YENILIK = (
    "Bilinen yöntemler: FIFO ve rezervuar bankası, deneyim tekrarı, hataya göre öncelik, sınıra gelince ağ genişletme, Page'in birikimli toplam (CUSUM) değişim denetimi, eski çıktıya bağlı tekrar (dark experience replay ve öğrenmeyi unutmama ailesi), doğrusal ridge regresyonu.",
    "Bu projede eklenen seçici kuralı: v = w·φ - ρ·n/15. w, bir devrede sunulan kayıtların u_i = <g_i, Σ_j (y_j - ȳ) e_j h_j> değerini öngörür; g_i kaydın son kat türevi, toplam ise bir sonraki devrenin henüz eğitime girmemiş gerçek turlarıdır. ρ, taze hata ile banka hatası arasındaki farkla artar. En yakın bilinen alternatifler: türev uyumuna dayalı örnek seçimi ve öncelikli tekrar. Ayıracak deney: aynı yazma sırasında u yerine g_i'nin büyüklüğünü kullanan eş ve ρ'nun sabit tutulduğu eş.",
    "Bu projede eklenen bağlama kuralı: gecikmiş toplu sonuçla yaşanmış eski turda, gürültülü sonucu yeniden öğretmek yerine öğrencinin aynı üç kararındaki eski farkını (m - m0)² ile korumak. Ayıracak kontrol bu koşuda vardır: SONUC kolu, aynı kayıtlar ve sunum sayısı, hedef yazılı sonuç.",
    "Literatür taranmadı; bu kurallar için öncelik veya ilk olma iddiası yoktur.",
    "Elenen fikirler (tasarım ağlarında): faydayı hata azalmasıyla ölçmek (zor ve gürültülü kaydı seçti, FIFO'nun 10 puan altında), yalnız büyük hatalı veya yalnız küçük hatalı kaydı tutmak, bağlam dengeli FIFO, yeni bağlantıyı geri gelen hatanın ana yönüne kurmak (rastgele girişten ayrılmadı), son 128 turun ortalama hatasına bakan tetik (değişmeyen çevrede 24 ağın 18'inde gereksiz açılma), eski kaydı yalnız yazılı sonucuyla tekrar etmek (eski çevrede 6 ara %78'den %64-68'e düştü).")


def dort_cevap(s):
    """İlk sayfa: önceden sabit hükümlerden ve sayılardan üretilir."""
    H, c, M = s["hukumler"], {}, birlestir(s["birimler"])
    ad = lambda h: HUKUM_ADI[h["hukum"]]
    ort = lambda k, f=N6, kume=TARAMA + DOGRULAMA: float(np.mean([f(M[z, g][k]) for z in kume for g in AGLAR if k in M[z, g]]))
    sn = lambda k: float(np.mean([M[z, g][k]["cevrimici"]["egitim_cpu_s"] for z in KUME for g in AGLAR if k in M[z, g]]))
    h = H["ani"]
    if "fark" in h:
        r = h["en_iyi_rakip"]
        f = h["fark"][r]
        a = H["ani_ayristirma"]
        en = max(("R", "FIFO", "P", "M", "M0"), key=lambda k: h["N6"][k])
        c[1] = ["**Hüküm: %s.** Öğrenen seçici (M) yeni çevrede 6 arada %s; aynı kapasitedeki en iyi rakip %s ile farkı taramada %s, doğrulamada %s puan. Ölçüt en az %d puandı." % (ad(h), yz(h["N6"]["M"]), KOL_ADI[r], pu(f["tarama"]["N6"]["fark"]), pu(f["dogrulama"]["N6"]["fark"]), KURAL["ani_puan"]),
                "Ne işe yaradı: 64 kayıtlık bankada en yüksek ortalama %s ile %s. M'nin seçici öğrenmesi kapalı eşinden (M0) farkı taramada %s, doğrulamada %s puan; rezervuardan (R) farkı %s ve %s." % (yz(h["N6"][en]), KOL_ADI[en], *(pu(h["fark"][k][z]["N6"]["fark"]) for k in ("M0", "R") for z in ("tarama", "dogrulama"))),
                "Hangi kontrol ayırdı (Z1, altı öğrenci): aynı turu 16 kez sunmak (R1) tek sunuma göre %s puan; farklı eski turları sunmak (FIFO - R0) %s puan; bankayı 1024 tura çıkarmak (TAM - FIFO) %s puan. Tekrar miktarı, geçmiş çeşitliliği ve kapasite böyle ayrıldı." % (pu(a["R1-R0"]["fark"]), pu(a["FIFO-R0"]["fark"]), pu(a["TAM-FIFO"]["fark"])),
                "Bedeli: 64 tur yeri, 1024 güncelleme ve 16.384 yeni tur sunumu bütün ana kollarda aynı. Seçici 10 özellik ağırlığı ve bir basınç sayısı öğrenir; eğitim süresi FIFO'da %s, M'de %s işlemci saniyesi." % (tr(sn("FIFO"), 1), tr(sn("M"), 1))]
        w = [M[z, g]["M"]["cevrimici"]["secici"]["basinc"] for z in KUME for g in AGLAR]
        if np.mean(w) > .9 * AYAR["secici"]["basinc_ust"]:
            c[1].append("Unutma basıncı koşu sonunda üst sınıra (%d) dayandı (ortalama %s): öğrenilen seçici, pratikte çok sunulmuş kaydı çıkaran basit bir kurala yaklaştı." % (AYAR["secici"]["basinc_ust"], tr(np.mean(w))))
    else:
        c[1] = ["**Hüküm: BELİRSİZ.** Eksik birim var."]
    h = H["buyume"]
    if "fark" in h:
        n, z = h["N6"], H["buyume_zamanlama"]
        bt = H["buyume_verimlilik"]["birim_tur"]
        c[2] = ["**Hüküm: ağın kendi açtığı bağlantı %s; bağlantı gereksinimi %s; zamanlamanın ek değeri: %s.** Yalnız 194 sayı öğrenen küçük yol %s, kendi sinyaliyle açılan (G) %s, baştan açık eş %s, rastgele zamanda açılan %s." % (ad(h), HUKUM_ADI[H["buyume_gereksinim"]["hukum"]], HUKUM_ADI[z["hukum"]], *(yz(n[k]) for k in ("KUCUK", "G", "BASTAN", "RAST"))),
                "Ne işe yaradı: G'nin küçük sabitten farkı taramada %s, doğrulamada %s puan. Açılan birimler kesilince doğruluk %s olur; geri takılınca kararlar birebir döner." % (*(pu(h["fark"]["G-KUCUK"][k]["N6"]["fark"]) for k in ("tarama", "dogrulama")), yz(n["G_ek_kesik"])),
                "Hangi kontrol ayırdı: G - baştan açık %s ve %s puan; G - rastgele zaman %s ve %s puan (tarama, doğrulama). Değişmeyen eski çevrede gereksiz bağlantı açılan ağ: %d/6." % (*(pu(h["fark"][q][k]["N6"]["fark"]) for q in ("G-BASTAN", "G-RAST") for k in ("tarama", "dogrulama")), h["gereksiz_acilan_ag"]),
                "Bedeli: etkin birim x tur ortalaması G %s, baştan açık %s, küçük %s. Öğrenen sayı 194'ten en çok 582'ye çıkar; bütün ağ güncellemesi (9780 sayı) aynı deneyimle %s verdi. Tetik eşiği elle konmuştur." % (*(tr(bt[k], 0) for k in ("G", "BASTAN", "KUCUK")), yz(n["FIFO"]))]
    else:
        c[2] = ["**Hüküm: BELİRSİZ.** Eksik birim var."]
    h, d = H["uyum"], H["uyum_diger"]
    if "N6" in h:
        q = lambda k, a, b="N": d[k][a][b] if a in d[k] else float("nan")
        ek = h["ek_deneyim"]
        say = lambda k: "%d/%d" % (sum(x == 0 for x in ek[k]), len(ek[k]))
        c[3] = ["**Hüküm: %s (yeni çevrede kazanç %s, eskiye dönüşte koruma %s).** Sabit eski payla N'de 6 ara önce %s, sonra %s; yaşam önce %s, sonra %s tur. O'ya dönüldüğünde, hiç güncelleme yapılmadan 6 ara önce %s, sonra %s; yaşam önce %s, sonra %s tur." % (ad(h), HUKUM_ADI[h["kazanc"]], HUKUM_ADI[h["donus"]], *(yz(h["N6"][k]) for k in ("baslangic", "N")), *(tr(h["yasam_N"][k]) for k in ("baslangic", "N")), *(yz(h["O6"][k]) for k in ("baslangic", "N")), *(tr(h["yasam_O"][k]) for k in ("baslangic", "N"))),
                "Ne işe yaradı: eski turlarda gürültülü sonucu değil, öğrencinin kendi eski karar farkını hedef almak. Aynı kayıtlar ve aynı sunumla yazılı sonucu hedef alan eş (SONUC) O'da %s verdi." % yz(ort("SONUC", lambda e: yuzde(e["olc"]["O"]["6"]), ("Z1",))),
                "Hangi kontrol ayırdı: eski tekrar kapalıyken O 6 ara %s ve TEST001 görevi en düşük %s/64; öğrenen tek banka (KARMA) O'da %s, en düşük %s/64. Sabit payda TEST001 en düşük %d/64." % (yz(q("KAPALI", "O6")), d["KAPALI"].get("eski_en_dusuk", "-"), yz(q("KARMA", "O6")), d["KARMA"].get("eski_en_dusuk", "-"), h["eski_en_dusuk"]),
                "Dönüşte başlangıç düzeyine (en çok 3 puan altı) ek deneyim istemeden ulaşan öğrenci: banka açık %s, banka silinmiş %s, yalnız ağırlık dosyasından açılmış %s. O'da 256 tur yaşayınca N 6 ara %s iken %s oldu (yeni beceriyi koruma hükmü: %s)." % (say("SABIT>O"), say("SABIT_bos>O"), say("SABIT_temiz>O"), yz(h["N6"]["N"]), yz(h["N6"]["N>O"]), HUKUM_ADI[h["yeni_beceri_donuste"]]),
                "7-8 araya aktarım hükmü (N): %s. Öğrenci bazında ölçüt ihlali: %s." % (HUKUM_ADI[h["uzak"]], "; ".join(h["ihlaller"][:8]) + (" ve %d tane daha" % (len(h["ihlaller"]) - 8) if len(h["ihlaller"]) > 8 else "") if h["ihlaller"] else "yok"),
                "Bedeli: 96 kayıtlık ayrı eski pay ve her güncellemede 8 eski sunum. TEST004 görevinin 6 arası: başta %s, sonda %s." % tuple(yz(ort(k, lambda e: yuzde(e["olc"]["t4"]["6"]))) for k in ("D0", "FIFO"))]
    else:
        c[3] = ["**Hüküm: BELİRSİZ.** Eksik birim var."]
    h = H["qwen"]
    if "fark" in h:
        g = h["fark"]
        c[4] = ["**Hüküm: %s.** İlk 512 turun eğri alanında gerçek tepkinin (Q) farkı: rastgele olay koduna (K) göre taramada %s, doğrulamada %s puan; basit sonuç özelliklerine (S) göre %s ve %s. Ölçüt ikisinde de en az %d puandı." % (ad(h), *(pu(g[k][z]["fark"]) for k in ("K", "S") for z in ("tarama", "dogrulama")), KURAL["qwen_puan"]),
                "Ne işe yaradı: Qwen kapalı seçiciye (M) göre fark %s ve %s puan. Eğri alanları: M %s, Q %s, K %s, S %s." % (*(pu(g["M"][z]["fark"]) for z in ("tarama", "dogrulama")), *(yz(h["alan"][k]) for k in ("M", "Q", "K", "S"))),
                "Hangi kontrol ayırdı: Q'nun, satırları karışık tabloya (QK) farkı %s, olay bağı kopuk tabloya (QZ) farkı %s puan%s. Aynı anı kararları sabitlenip Qwen kapatılınca öğrencinin kararları ve ağırlıkları birebir aynı kaldı: Qwen yalnız yazma seçimine dokunuyor." % (*(pu(g[k]["tarama"]["fark"]) for k in ("QK", "QZ")), "" if h["karisik_kontrollerden_ayrildi"] else "; tutarlı bir ayrılma yok"),
                "Bedeli: bu koşuda model yüklenmedi, 24 satırlık sabit tablo okundu. Son 6 ara: Q %s, K %s, S %s; yaşam %s, %s, %s tur." % (*(yz(h["N6"][k]) for k in "QKS"), *(tr(h["yasam"][k]) for k in "QKS"))]
    else:
        c[4] = ["**Hüküm: BELİRSİZ.** %s" % h["neden"]]
    return c


def en_kucuk_yontem(s):
    H = s["hukumler"]
    o = []
    if H["uyum"]["hukum"] == "OLUMLU" or H["uyum"].get("donus") == "OLUMLU":
        o.append("Yalnız kopyada sınanacak en küçük yöntem: yeni deneyim öğrenilirken 96 eski turu, öğrencinin kendi eski karar farkına bağlayarak küçük ve sabit bir payla tekrar etmek. Denetimi de aynı deneyde koşulmalı: aynı kayıtlar, yazılı sonuç hedefiyle.")
    else:
        o.append("Bu koşu, kopyada sınanmaya hazır bir koruma yöntemi göstermedi; yalnız ölçüm düzeni (dönüşte güncellemesiz ölçüm ve eşlenmiş kontroller) kullanılabilir.")
    o.append("Dibekgöz'de işe yarayacağı gösterilmedi. Hiçbir ağırlık aktarılmadı, hiçbir aday ana öğrenciye terfi ettirilmedi.")
    return o


def rapor_metni6(s):
    li, B, H, M = lambda x: ["- " + z for z in x], s["birimler"], s["hukumler"], birlestir(s["birimler"])
    T = lambda bas, k, r: ["**%s**" % bas, "", "| " + " | ".join(k) + " |", "|" + "---|" * len(k)] + ["| " + " | ".join(map(str, x)) + " |" for x in r] + [""]
    ort = lambda k, f, kume, t=None: [f(M[z, g][k]) for z in kume for g in AGLAR if k in M[z, g] and (t is None or g.startswith("%d_" % t))]
    h_ = lambda x: tr(np.mean(x)) if x else "-"
    y = ["# QHM TEST006 raporu", "", "Deney `%s` · Koşu `%s`" % (s["deney_kimligi"], s["kosu_kimligi"]), "", "Kaynaklar: " + ", ".join("%s `%s/%s`" % (k, *v[:2]) for k, v in KAYNAKLAR.items() if k in s["kaynaklar"]) + "." + ("" if "TEST001" in s["kaynaklar"] else " TEST001 Qwen arşivi kullanılamadı: %s" % s["qwen_eksik"]), ""]
    c = dort_cevap(s)
    for i, q in enumerate(SORULAR, 1):
        y += ["## %d. %s" % (i, q), ""] + li(c[i]) + [""]
    y += ["## Dibekgöz için", ""] + li(en_kucuk_yontem(s)) + [""]
    h = [("I. Anı seçimi (M)", H["ani"]["hukum"]), ("II. Kendi sinyaliyle bağlantı (G)", H["buyume"]["hukum"])]
    if "buyume_gereksinim" in H:
        h += [("II. Bağlantı gereksinimi", H["buyume_gereksinim"]["hukum"]), ("II. Zamanlamanın ek değeri", H["buyume_zamanlama"]["hukum"]), ("II. Daha az bağlantıyla aynı başarı", H["buyume_verimlilik"]["hukum"])]
    h += [("III. Uyum ve koruma", H["uyum"]["hukum"])] + ([("III. Yeni beceri, O'ya dönüşten sonra", H["uyum"]["yeni_beceri_donuste"]), ("III. 7-8 araya aktarım", H["uyum"]["uzak"])] if "uzak" in H["uyum"] else []) + [("IV. Qwen'in anı seçimine katkısı", H["qwen"]["hukum"])]
    y += ["## Hükümler", ""] + T("Her hüküm ayrıdır. Tarama ve doğrulama kümelerinin ikisi de geçerse olumlu, ikisi de geçmezse olumsuz, yalnız biri geçerse BELİRSİZ", ["Ölçüm", "Hüküm"], [[a, HUKUM_ADI[b]] for a, b in h])
    y += ["Eğriler: `gelisim_egrisi.svg`, `donus_egrisi.svg`, `yasam_egrisi.svg`", "", "## Bütün kollar", ""]
    oku = {"N 4": lambda e: yuzde(e["olc"]["N"]["4"]["dogru"]), "N 6": N6, "N 7": lambda e: yuzde(e["olc"]["N"]["7"]["dogru"]), "N 8": lambda e: yuzde(e["olc"]["N"]["8"]["dogru"]), "N yaşam": YN, "O 6": lambda e: yuzde(e["olc"]["O"]["6"]), "O yaşam": YO, "TEST004 6": lambda e: yuzde(e["olc"]["t4"]["6"])}
    kk = ["D0", "R0", "R1", "FIFO", "R", "P", "M", "M0", "TAM", "KUCUK", "BASTAN", "G", "RAST", "KAPALI", "KARMA", "KARMA0", "SONUC", "Q", "QK", "QZ", "K", "S"]
    for ad, kume in (("Tarama (S1/Y1 başlangıcı, iki sıra)", TARAMA), ("Doğrulama (S2/Y2 başlangıcı, üçüncü sıra)", DOGRULAMA)):
        y += T(ad + ": ortalama doğruluk % ve yaşam turu; TEST001 en düşük /64", ["Kol"] + list(oku) + ["TEST001", "öğrenci"],
               [[KOL_ADI[k]] + [h_(ort(k, f, kume)) for f in oku.values()] + [min(ort(k, lambda e: e["olc"]["t4"]["eski"][0], kume)), len(ort(k, N6, kume))] for k in kk if ort(k, N6, kume)])
    y += T("Yeni çevre, 6 ara %: köken başına (tarama / doğrulama)", ["Kol"] + [str(t) for t in TOHUMLAR], [[KOL_ADI[k]] + ["%s / %s" % (h_(ort(k, N6, TARAMA, t)), h_(ort(k, N6, DOGRULAMA, t))) for t in TOHUMLAR] for k in kk if ort(k, N6, TARAMA)])
    far = lambda q: "%s [%s; %s] · %d/3 köken" % (pu(q["fark"]), tr(q["aralik95"][0]), tr(q["aralik95"][1]), q["arti_koken"]) if q else "-"
    r = []
    for m, kl in (("ani", "M - "), ("buyume", ""), ("qwen", "Q - ")):
        for k, v in H[m].get("fark", {}).items():
            if m == "qwen":
                r.append([kl + k, "eğri alanı", far(v.get("tarama")), far(v.get("dogrulama"))])
            else:
                r += [[(kl + k).replace("-", " - ") if m == "buyume" else kl + k, {"N6": "6 ara puan", "yasam_N": "yaşam turu"}[o], far(v["tarama"][o]), far(v["dogrulama"][o])] for o in ("N6", "yasam_N")]
    y += T("Eşlenmiş farklar, %95 aralık (yalnız önek veya bölüm seçimi) ve farkın artı olduğu köken sayısı", ["Kıyas", "Ölçü", "Tarama", "Doğrulama"], r)
    u = {"SABIT": H["uyum"], **H["uyum_diger"]}
    y += T("O > N > O ve O > N > N: ortalamalar", ["Kol", "Ölçü", "başlangıç", "N sonunda", "O'ya dönüp 256 tur", "N'de 256 tur daha"], [[KOL_ADI[k], a, *(tr(v[b][x]) for x in ("baslangic", "N", "N>O", "N>N"))] for k, v in u.items() if "N6" in v for a, b in (("N 6 ara %", "N6"), ("O 4 ara %", "O4"), ("O 6 ara %", "O6"), ("N yaşam", "yasam_N"), ("O yaşam", "yasam_O"))])
    if "ihlaller" in H["uyum"]:
        y += ["Sabit payda öğrenci bazında ihlaller: " + ("; ".join(H["uyum"]["ihlaller"]) or "yok") + ".", ""]
    k4 = ["%s %s: %s puan" % (g.replace("_", "-"), z, tr(100 - oku["TEST004 6"](M[z, g]["FIFO"]))) for z in KUME for g in AGLAR if 100 - oku["TEST004 6"](M[z, g]["FIFO"]) > KURAL["donus_puan"]]
    y += ["TEST004 görevinin 6 arasında 3 puandan fazla kayıp (ölçüt dışında, sabit pay): %s." % ("; ".join(k4) or "yok"), ""]
    ist = lambda k, a: h_([M[z, g][k]["cevrimici"]["banka"].get(a, 0) * (100 if "payi" in a else 1) for z in KUME for g in AGLAR if k in M[z, g]])
    y += T("Bankada ne tutuldu? (tarama ve doğrulama ortalaması)", ["Kol", "eşsiz sunulan", "ortalama yaş", "bir kaydın en çok sunumu", "düşük stok %", "olumlu %", "en az görülen bağlam %", "sonucu doğru yönü gösteren % (dış ölçüm)", "eski kayıt %"],
           [[KOL_ADI[k], h_([M[z, g][k]["cevrimici"]["essiz_sunulan"] for z in KUME for g in AGLAR if k in M[z, g]]), *(ist(k, a) for a in ("ortalama_yas", "en_cok_sunum", "dusuk_stok_payi", "olumlu_sonuc_payi", "en_az_baglam_payi", "tutarli_kayit_payi", "eski_kayit_payi"))] for k in ("FIFO", "R", "P", "M", "M0", "TAM", "KAPALI", "KARMA", "KARMA0", "Q", "K", "S") if k in M["Z1", AGLAR[0]]])
    w = [M[z, g]["M"]["cevrimici"]["secici"] for z in KUME for g in AGLAR]
    y += T("M'nin öğrendiği ağırlıklar: artı değer kaydı tutmaya, eksi değer çıkarmaya iter (ortalama ve işareti artı olan öğrenci)", ["Özellik", "ortalama", "artı"], [[OZELLIK[i], tr(np.mean([x["agirlik"][i] for x in w]), 3), "%d/%d" % (sum(x["agirlik"][i] > 0 for x in w), len(w))] for i in range(NF)] + [["unutma basıncı (sonda)", tr(np.mean([x["basinc"] for x in w]), 2), "-"]])
    z1 = [g for g in AGLAR if "CD_M" in M["Z1", g]]
    y += T("Çevrimdışı eşlenmiş kontrol: FIFO kolunun yaşadığı aynı kararlar ve sonuçlar, yalnız tutma değişir (Z1, 6 ara %)", ["Tutma"] + [g.replace("_", "-") for g in z1] + ["ortalama"], [[k] + [tr(N6(M["Z1", g][a])) for g in z1] + [tr(np.mean([N6(M["Z1", g][a]) for g in z1]))] for k, a in (("FIFO", "FIFO"), ("P", "CD_P"), ("M", "CD_M"), ("M0", "CD_M0"))])
    kp = kapasite_aglari()
    y += T("Kapasite kontrolü (üç öğrenci, Z1, 6 ara %)", ["Kol", "16", "64", "256"], [[k, *(tr(np.mean([N6(M["Z1", g][k + e]) for g in kp])) for e in ("16", "", "256"))] for k in ("FIFO", "M")])
    if "acilis" in H["buyume"]:
        y += T("Bağlantı açılma turları (G)", ["Öğrenci", "ikişer birimin açıldığı turlar"], [[k.replace("_", "-"), ", ".join(map(str, v)) or "açılmadı"] for k, v in H["buyume"]["acilis"].items()])
        y += ["Değişmeyen O çevresinde açılma sayısı, ağ sırasıyla: %s." % ", ".join(map(str, H["buyume"]["gereksiz_acilis"])), ""]
    y += T("D ailesi (TEST005 D başlangıcı, farklı eğitim geçmişi; yalnız 194 sayı, Z1)", ["Ağ", "başlangıç N 6", "sonra N 6", "başlangıç O 6", "sonra O 6"], [[g.replace("_", "-"), *(tr(f(M["Z1", g][k])) for f in (N6, oku["O 6"]) for k in ("D5", "D5_KUCUK"))] for g in AGLAR])
    if "hedefe_ulasma" in H["qwen"]:
        q = H["qwen"]["hedefe_ulasma"]
        y += T("Eğri panelinde %65'e ilk ulaşılan ölçüm noktası (18 öğrenci)", ["Kol", "ulaşan", "ortanca tur"], [[KOL_ADI[k], sum(x is not None for x in v), tr(np.median([x if x is not None else 2048 for x in v]), 0)] for k, v in q.items()])
    y += ["## Yenilik notu", ""] + li(YENILIK) + ["", "## Sınırlar", ""] + li(SINIRLAR)
    bel = [b["tepe_bellek_mb"] for b in B.values() if b.get("tepe_bellek_mb")]
    y += ["", "Süre %s sn (yalnız son oturum), birim başına en yüksek bellek %s MB. Eğitimde toplam %d yaşam turu, %d karar yaşandı; başlangıçtaki 48 ağ TEST005 sayılarını birebir verdi." % (tr(s["sure_s"], 0), tr(max(bel), 0) if bel else "-", *(sum(e["cevrimici"]["butce"][a] for b in B.values() for k, e in b["kol"].items() if "cevrimici" in e and not k.startswith("CD_") and ">" not in k) for a in ("tur", "karar"))), ""]
    return "\n".join(y)


def ozet_goster6(s, yer, dizin, hazir):
    H = s["hukumler"]
    print("\n" + ("Bu koşu daha önce tamamlanmış; yalnız özeti gösteriliyor." if hazir else "TEST006 tamamlandı."))
    for a, h in (("Anı seçimi        ", "ani"), ("Yeni bağlantı     ", "buyume"), ("Uyum ve koruma    ", "uyum"), ("Qwen olay sinyali ", "qwen")):
        print("%s: %s" % (a, HUKUM_ADI[H[h]["hukum"]]))
    if "N6" in H["ani"]:
        print("Yeni çevre 6 ara  : donmuş %s, FIFO %s, P %s, M %s" % tuple(yz(H["ani"]["N6"][k]) for k in ("D0", "FIFO", "P", "M")))
    if "O6" in H["uyum"]:
        print("Eski çevre 6 ara  : önce %s, N'yi öğrendikten sonra %s" % (yz(H["uyum"]["O6"]["baslangic"]), yz(H["uyum"]["O6"]["N"])))
    print("Kayıt (%s): %s" % (yer, dizin))
    print("Rapor   : rapor.md")


# ───────────────────────── 11. AKIŞ ─────────────────────────
def birimleri_calistir6(adlar, is_dizini, bitti, isci):
    """Aşamalar ayrı süreçlerde koşar; biten aşama hemen kaydedilir. Uyum aşaması, aynı öğrencinin FIFO durumunu bekler.
    Kesilirse yalnız kaydedilmemiş aşama aynı tohumlarla baştan yapılır; devralınan öğrenci durumu kayıttan eksiksiz okunur."""
    kuyruk, acik, y = list(adlar), {}, Path(is_dizini)
    ortam = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    hazir = lambda a: not a.endswith("_uyum") or (y / ("durum_%s.npz" % a[:-5])).exists()
    try:
        while kuyruk or acik:
            while len(acik) < isci:
                a = next((x for x in kuyruk if hazir(x)), None)
                if a is None:
                    break
                kuyruk.remove(a)
                g = open(y / (a + ".hata"), "w+", encoding="utf-8")
                acik[a] = (subprocess.Popen([sys.executable, "-I", str(Path(__file__).resolve()), "--birim", str(is_dizini), a], env=ortam, stdout=g, stderr=g), g)
            if not acik:
                raise Durdur("Bekleyen aşamanın girdisi yok: %s" % kuyruk[0])
            for a, (s, g) in list(acik.items()):
                if s.poll() is None:
                    continue
                g.seek(0)
                m = g.read()
                g.close()
                del acik[a]
                if s.returncode:
                    raise Durdur("Aşama %s tamamlanamadı: %s" % (a, m.strip()[-300:]))
                with np.load(y / (a + ".cikti"), allow_pickle=False) as z:
                    bitti(a, {k: z[k].tobytes() for k in z.files})
                (y / (a + ".cikti")).unlink()
            time.sleep(.05)
    finally:
        for s, g in acik.values():
            s.kill()
            s.wait()
            g.close()


ZIP_ADI = {"TEST001": "QHM_TEST001_kayit_%s.zip", **q5.ZIP_ADI, "TEST005": "QHM_TEST005_sonuc_%s.zip"}


def yerel_kaynak6(ad, gecici, icerik=Path("/content")):
    """H yolu: /content altındaki klasör veya kayıt ZIP'i, sonra zaten bağlı Drive. Yoksa None."""
    if (kaynak_yolu6(icerik / KOK_ADI, ad) / "TAMAM.json").is_file():
        return kaynak_yolu6(icerik / KOK_ADI, ad)
    z = icerik / (ZIP_ADI[ad] % KAYNAKLAR[ad][1])
    if z.is_file():
        h = Path(gecici) / ("kaynak_" + ad)
        with zipfile.ZipFile(z) as a:
            if any(n.startswith("/") or "\\" in n or ".." in n.split("/") for n in a.namelist()):
                raise Durdur("Kaynak ZIP güvenli değil.")
            a.extractall(h)
        return h
    if (kaynak_yolu6(icerik / "drive/MyDrive" / KOK_ADI, ad) / "TAMAM.json").is_file():
        return kaynak_yolu6(icerik / "drive/MyDrive" / KOK_ADI, ad)
    return None


def deneyi_yap6(kosu, K, deney, olcek, gecici, isci, qwen_eksik):
    burasi, t0 = Path(__file__).resolve().parent, time.time()
    if not kosu.parca_saglam("baslangic"):                   # plan ve kurallar her ölçümden önce mühürlenir
        d = {"karar_belgesi.md": PLAN_METNI.encode(), "ortam.json": guzel(ortak.ortam_ozeti()), "yapilandirma.json": guzel({
            "surum": SURUM, "sema": SEMA, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik, "plan_sha256": sha(PLAN_METNI.encode()), "ayar": AYAR, "kol": KOL, "kol_adi": KOL_ADI, "kollar": KOLLAR, "kume": KUME, "kural": KURAL, "olcek": olcek,
            "tohumlar": list(TOHUMLAR), "egri_noktalari": list(NOKTA), "rng": "default_rng([2006, ...])", "qwen_eksik": qwen_eksik})}
        for ad in ("QHM_TEST006_CPU.py", "QHM_TEST005_CPU.py", "qhm_ortak.py", "test_qhm_006.py", "requirements.txt"):
            if (burasi / ad).exists():
                d["kod/" + ad] = (burasi / ad).read_bytes()
        kosu.parca_yaz("baslangic", d)
    if not kosu.parca_saglam("kaynak"):
        b = baslangic_denetimi6(K)
        if b["uyusmazlik"]:
            ortak.guvenli_yaz(kosu.d / "tani.json", guzel(b), True)
            raise Durdur("Başlangıç sayıları TEST005 ile uyuşmadı: %s. Öğrenme başlatılmadı; tani.json yazıldı." % "; ".join(b["uyusmazlik"][:4]))
        kosu.parca_yaz("kaynak", {"baslangic_denetimi.json": guzel(b), "gorev_denetimi.json": guzel(cakisma_denetimi6(olcek))})
        print("Kaynak doğrulandı: TEST005'in 24 C ve 24 D ağı kendi sayılarını birebir verdi.%s" % ("" if "TEST001" in K else " Qwen arşivi yok; öteki üç modül sürüyor."))
    adlar = birim_adlari()
    eksik = [a for a in adlar if not kosu.parca_saglam("birim_" + a)]
    is_ = Path(gecici) / "is"
    is_.mkdir()
    yaz = lambda a, b: ortak.guvenli_yaz(is_ / a, b)
    yaz("ayar.json", guzel({**olcek, "kapasite_aglari": kapasite_aglari()}))
    for t in TOHUMLAR:                                       # devamda da bütün girdiler zincire girsin
        for d in DUNYALAR:
            yaz("t1_%s_%s.npz" % (t, d), K["TEST002"].oku("ozel/eski_yasam_%s_%s.npz" % (t, d)))
            yaz("t2_%s_%s.npz" % (t, d), K["TEST002"].oku("ozel/yasam_%s_%s.npz" % (t, d)))
            for S, Y in sorted({v[:2] for v in KUME.values()}):
                u = "%s_%s_%s" % (t, d, S)
                yaz("t4_%s.npz" % u, K["TEST004"].oku("ozel/yasam_kaydi_%s.npz" % u))
                yaz("t5_%s_%s.npz" % (u, Y), K["TEST005"].oku("ozel/yasam_kaydi_%s_%s.npz" % (u, Y)))
                for k in "CD":
                    yaz("ag_%s_%s_%s.npz" % (u, Y, k), K["TEST005"].oku("temiz_ag/%s_%s_%s.npz" % (u, Y, k)))
    if "TEST001" in K:
        yaz("t8.npz", K["TEST001"].oku("ozel/tepki.npz"))
    durum = lambda a: "ozel/durum_FIFO_%s.npz" % a
    for a in adlar:
        if a.endswith("_ani") and a not in eksik:
            yaz("durum_%s.npz" % a[:-4], kosu.oku(durum(a)))
    bitti_, asama = [len(adlar) - len(eksik)], {"ani": "anı seçimi", "bag": "bağlantı", "uyum": "uyum", "qwen": "Qwen kontrolü"}

    def bitti(ad, dosyalar):
        kosu.parca_yaz("birim_" + ad, dosyalar)
        t, d, z, s = ad.split("_")
        if s == "ani":
            yaz("durum_%s.npz" % ad[:-4], dosyalar[durum(ad)])
        bitti_[0] += 1
        print("Aşama %d/%d kaydedildi: %s-%s %s, %s (%d sn)" % (bitti_[0], len(adlar), t, d, z, asama[s], time.time() - t0), flush=True)
    birimleri_calistir6(eksik, is_, bitti, isci)
    for k in K.values():
        k.yeniden_denetle()
    if not kosu.parca_saglam("zincir"):
        for a in ("QHM_TEST005_CPU.py", "qhm_ortak.py"):
            K["TEST005"].oku("kod/" + a)
        K["TEST005"].oku("TEST005.json")
        kosu.parca_yaz("zincir", {"kaynak_zinciri.json": guzel({**{a: {"deney": KAYNAKLAR[a][0], "kosu": KAYNAKLAR[a][1], "tamam_sha256": KAYNAKLAR[a][2], "okunan": k.okunan} for a, k in K.items()}, "qwen_modeli": QWEN if "TEST001" in K else None, "once_sonra_ayni": True}),
                                  "sure.json": guzel({"sure_s": round(time.time() - t0, 1), "bitis": ortak.simdi()})})
    B = {a: json.loads(kosu.oku("birimler/%s.json" % a)) for a in adlar}
    s = json.loads(guzel({"surum": SURUM, "sema": SEMA, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik, "olcek": olcek, "kaynaklar": sorted(K), "qwen_eksik": qwen_eksik, "baslangic": json.loads(kosu.oku("baslangic_denetimi.json")),
                          "gorev": json.loads(kosu.oku("gorev_denetimi.json")), "birimler": B, "hukumler": hukumler6(B), **json.loads(kosu.oku("sure.json"))}))
    kosu.parca_yaz("sonuc", {"TEST006.json": guzel(s), "rapor.md": rapor_metni6(s).encode(), "gelisim_egrisi.svg": gelisim_svg(s), "donus_egrisi.svg": donus_svg(s), "yasam_egrisi.svg": yasam_svg(s), **{"tablolar/" + k: v for k, v in tablolar6(s).items()}})
    kosu.tamamla({"surum": SURUM, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik})
    return s


def ana(sor=input, kok=None, kaynak_kok=None, yerel=None, olcek=None, isci=None):
    """Tek kullanıcı sorusu burada sorulur. Öteki değişkenler yalnız sınamalarda verilir."""
    print("QHM TEST006 · hangi deneyim saklanmalı, yeni bağlantı ne zaman gerekli? · yalnız CPU")
    print("E: sonuç özel Drive'ınıza yazılır. H: Drive'a hiçbir şey yazılmaz, sonuç ZIP olarak iner; önceki özel kayıtlar /content altında yoksa yalnız okumak için Drive izni istenir.")
    try:
        c = str(sor(SORU)).strip().upper()
    except (EOFError, RuntimeError):
        c = ""
    if c not in ("E", "H"):
        print("Geçersiz yanıt. Hiçbir şey yazılmadı; hücreyi yeniden çalıştırıp E veya H yazın.")
        return None
    gecici = tempfile.mkdtemp(prefix="qhm6_")
    try:
        if c == "E":
            proje = Path(kok) if kok else q5.drive_bagla(False)
            yollar, hedef_kok, yer = {a: kaynak_yolu6(proje, a) for a in KAYNAKLAR}, proje / "TEST006" / "gercek", "özel Drive"
        else:
            yollar = {a: kaynak_yolu6(kaynak_kok, a) if kaynak_kok else yerel_kaynak6(a, gecici) for a in KAYNAKLAR}
            if None in yollar.values():
                proje = q5.drive_bagla(True)
                yollar = {a: y or kaynak_yolu6(proje, a) for a, y in yollar.items()}
            hedef_kok, yer = Path(yerel) if yerel else (Path("/content") if Path("/content").is_dir() else Path.cwd()) / "QHM_TEST006_yerel", "yerel"
        K = {a: Kaynak(a, y, KAYNAKLAR[a][2]) for a, y in yollar.items() if a != "TEST001"}
        q, eksik = qwen_kaynagi(yollar["TEST001"])
        if q is not None:
            K["TEST001"] = q
        else:
            print("Uyarı: Qwen arşivi kullanılamıyor (%s) Qwen ölçümü BELİRSİZ yazılacak." % eksik)
        if c == "E":
            ortak.paylasim_denetle(hedef_kok)
        olcek = {**OLCEK, **(olcek or {})}
        deney, kosu_id = kimlikler6(olcek, q is not None)
        kilit = ortak.Kilit(hedef_kok.parent if c == "E" else hedef_kok).al()
        try:
            kosu = ortak.Kosu4(hedef_kok / deney / kosu_id, kilit)
            hazir = kosu.bitmis() is not None
            if hazir:
                s = json.loads(kosu.oku("TEST006.json"))
            else:
                if kosu.durum_oku():
                    print("Yarım koşu bulundu: sağlam aşamalar korunuyor, yalnız eksikler yapılacak.")
                s = deneyi_yap6(kosu, K, deney, olcek, gecici, isci or max(1, min(2, os.cpu_count() or 1)), eksik)
            ozet_goster6(s, yer, kosu.d, hazir)
            if c == "H":
                z = hedef_kok / ("QHM_TEST006_sonuc_%s.zip" % kosu.kimlik)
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


# ───────────────────────── 12. DEFTER ─────────────────────────
DOSYALAR = ("QHM_TEST006_CPU.py", "QHM_TEST005_CPU.py", "qhm_ortak.py", "test_qhm_006.py", "requirements.txt")


def defter_uret6(kaynaklar):
    """Tek hücre. Kaynaklar düz metin olarak gömülür ve özetleri denetlenir; ağırlık veya özel veri gömülmez."""
    U = "'" * 3
    k = ["#" + "@title QHM TEST006 | bu hücreyi çalıştırın", "_D = {}"]
    for ad in DOSYALAR:
        m = kaynaklar[ad]
        if U in m or not m.endswith("\n"):
            raise Durdur("Kaynak deftere gömülemedi: " + ad)
        k.append("_D[%r] = r%s" % (ad, U + m + U))
    k += ["_OZET = " + json.dumps({a: sha(kaynaklar[a].encode()) for a in DOSYALAR}), "import hashlib, importlib.util, pathlib, tempfile",
          "for _a, _m in _D.items():", "    assert hashlib.sha256(_m.encode()).hexdigest() == _OZET[_a], 'Gömülü kaynak değişmiş: ' + _a",
          "_y = pathlib.Path(tempfile.mkdtemp(prefix='qhm6_kod_'))", "for _a, _m in _D.items():", "    (_y / _a).write_bytes(_m.encode())",
          "_s = importlib.util.spec_from_file_location('qhm_test006', _y / 'QHM_TEST006_CPU.py')",
          "qhm6 = importlib.util.module_from_spec(_s); _s.loader.exec_module(qhm6)", "_r = qhm6.ana(input)"]
    c = lambda m: m.splitlines(True)
    return json.dumps({"cells": [
        {"cell_type": "markdown", "id": "aciklama", "metadata": {}, "source": c(
            "# QHM TEST006: neyi saklamalı, ne zaman bağlanmalı?\n\nTEST005'te öğrenmiş ağların kopyaları yeni bir çevrede yaşar; özgün ağlar değişmez. GPU, model indirme ve yayın yoktur. Hücreyi çalıştırın; tek soru gelir.\n\n"
            "**E**: sonuç özel Drive'ınıza yazılır. **H**: Drive'a yazılmaz, sonuç ZIP olarak iner.")},
        {"cell_type": "code", "execution_count": None, "id": "test006", "metadata": {"cellView": "form"}, "outputs": [], "source": c("\n".join(k))}],
        "metadata": {"colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
        "nbformat": 4, "nbformat_minor": 5}, ensure_ascii=False, indent=1) + "\n"


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--birim":
        birim_calis(sys.argv[2], sys.argv[3])
    else:
        ana()

# -*- coding: utf-8 -*-
"""QHM TEST007 REV2 | Qwen-H3-Memory- | Proje sahibi: Mustafa Akbaş

Uzun süreli öğrenme, gerektiğinde büyüme, geri alınabilir budama ve eski becerilerin korunması. Yalnız CPU ve NumPy; Qwen çağrılmaz.
TEST006 ve TEST005 kodu (QHM_TEST006_CPU.py, QHM_TEST005_CPU.py, qhm_ortak.py) bayt bayt aynıdır; koşuda arşiv özetiyle denetlenir.
"""
import os
for _d in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_d, "1")
import copy, importlib.util, io, json, shutil, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
import numpy as np
_o = importlib.util.spec_from_file_location("qhm_test006", Path(__file__).resolve().parent / "QHM_TEST006_CPU.py")
q6 = importlib.util.module_from_spec(_o)
_o.loader.exec_module(q6)
q5, ortak = q6.q5, q6.ortak
Durdur, sha, guzel, npz_bayt, npz_oku, ag_ozeti, Kaynak = (getattr(ortak, a) for a in ("Durdur", "sha", "guzel", "npz_bayt", "npz_oku", "ag_ozeti", "Kaynak"))
tara, bolme, pay, yuzde, csv_bayt, tr = (getattr(ortak, a) for a in ("tara", "bolme", "pay", "yuzde", "csv_bayt", "tr"))
YOL, HEPSI, TEMIZ_ANAHTAR = q6.YOL, q6.HEPSI, q6.TEMIZ_ANAHTAR


def rng7(*k):
    return np.random.default_rng([2007] + [int(x) for x in k])


# ───────────────────────── 1. SABİTLER ─────────────────────────
SURUM, SEMA, KOK_ADI = "TEST007-REV2", 7, "Qwen-H3-Memory-"
KAYNAKLAR = {**{k: q6.KAYNAKLAR[k] for k in ("TEST002", "TEST004", "TEST005")}, "TEST006": ("60eba3f5341aa804", "K0001-b7852391", "ca16db5be630c2891ce92723bde392c120b9714650bb4c94bfea6cd99451bb7f")}
OZET = {"TEST006.json": "3596bfcb8340fafa58c4d3b673dc7eadfc9e9a51fcb64579945231708a2677bb", "kod/QHM_TEST006_CPU.py": "b153b91368003f47789e2718382b51992bd4f5354454be288df9a885cd33be0a"}
TOHUMLAR, DUNYALAR = (431, 719, 1013), ("A", "B")
# A: tarama, TEST005 S1/Y1 kopyaları. B: doğrulama, S2/Y2 kopyaları ve bağımsız akış. Son sayı yeni deneyim sırasıdır; TEST006 1-3'ü kullanmıştı.
KUME7 = {"A": ("S1", "Y1", 4), "B": ("S2", "Y2", 5)}
AKIS = {"donus": (("O", 256), ("N", 1024), ("O", 1024), ("N", 1024)), "sabit": (("O", 1024),), "gurultu": (("Og", 1024),)}
EVRE = ("O1", "N1", "O2", "N2")
UZUN = 3072                                                  # 1024. turdan 4096. tura
NOKTA7, UZUN_NOKTA = (0, 32, 64, 128, 256, 512, 1024), (0, 256, 512, 1024, 2048, 3072)
AYAR7 = {"buyume": {"hata_esik": .9, "pencere": 16, "en_az": 8, "duzensizlik": 2.0, "bekleme": 256, "birim": 2},
         "golge": {"guncelleme": 16, "sunum": 16, "en_az": 6, "en_cok": 16, "kanit": 0.7, "rampa": 8},
         "budama": {"aralik": 4, "pencere": 16, "yas": 256, "bekleme": 128, "baski": .004, "muaf": .06, "degisen": .02, "eski_donen": .015, "kritik": .06, "kritik_en_az": 8, "arsiv": 4, "uyku": .06, "geri_kanit": 1.5, "geri_en_az": 4}}
_T = {**q6._T, "kural": None, "budama": None, "tavan": 6, "pay": 0}
_Y = {**_T, "kume": "yol"}
KOL7 = {"HEPSI": _T, "SONUC": {**_T, "hedef": "sonuc"}, "KAPALI": {**_T, "yedek": "yok", "kap": 160, "sunum": 24}, "PAY": {**_T, "pay": 32}, "KUCUK": _Y, "BASTAN": {**_Y, "ek_birim": 4}, "G": {**_Y, "buyume": "G", "kural": "G"},
        "Y": {**_Y, "kural": "Y"}, "YS": {**_Y, "kural": "YS"}, "YB": {**_Y, "kural": "Y", "budama": "SEC"}, "YR": {**_Y, "kural": "Y", "budama": "RAST"}, "BASTANB": {**_Y, "ek_birim": 4, "budama": "SEC"}}
KOL_ADI7 = {"D0": "donmuş TEST005 C", "HEPSI": "bütün ağ, 96 eski kayıt", "SONUC": "bütün ağ, eski kayıtta yazılı sonuç", "KAPALI": "bütün ağ, eski tekrar kapalı", "PAY": "bütün ağ, eski payı bölüşen", "KUCUK": "sabit küçük (2 birim)", "BASTAN": "baştan büyük (6 birim)", "G": "TEST006 büyüme kuralı (G)",
            "Y": "yeni büyüme kuralı (Y)", "YS": "yeni kural, gölgesiz (YS)", "YB": "yeni kural + budama (YB)", "YR": "yeni kural + rastgele silme (YR)", "BASTANB": "baştan büyük + budama"}
UZUN_KOL = ("KUCUK", "G", "BASTAN", "HEPSI")
KISA = ("KUCUK", "YS")                                       # dönüşlü akışta yalnız O1 ve N1
ASAMA7 = {"A": ("kur", "uzun", "degisen", "budama", "sabit", "kalici", "pay"), "B": ("degisen", "budama", "sabit", "kalici")}
KOLLAR7 = {"A": {"degisen": ("KUCUK", "YS", "G", "BASTAN"), "budama": ("Y", "YB", "YR"), "sabit": ("G", "Y", "YS", "BASTAN", "BASTANB"), "kalici": ("HEPSI",), "pay": ("SONUC", "KAPALI", "PAY")},
           "B": {"degisen": ("G", "BASTAN"), "budama": ("Y", "YB"), "sabit": ("G", "Y"), "kalici": ("HEPSI", "PAY")}}
OLCEK7 = {**{k: q6.OLCEK[k] for k in ("grup", "devam", "uzak", "bolum", "en_cok")}, "oran": 1}
KURAL7 = {"yeniden_kurma": 1e-12, "yetisme_puan": 2, "yetisme_tur": 5, "secici_puan": 2, "budama_oran": .85, "budama_puan": 2, "budama_tur": 5, "secim_puan": 2, "koruma_puan": 3, "koruma_tur": 5, "eski_en_az": 60, "pay_puan": 3, "hedef": (70, 75)}
SORU = "Drive’a kaydedilsin mi? (E/H) "


PLAN_METNI = r"""# QHM TEST007 deney planı (REV2)

Arşivden dönen birim önceliklidir. İki yeni birim sığmazsa gölge iptal edilir. Altı birim sınırı geçilemez. REV1’den yalnız doğrulanan kur, uzun ve değişen akış sonuçları taşınabilir. Budamalar yeniden çalışır.

Bu plan, kod ve eşikler gerçek ağlarda (431, 719, 1013) TEST007'nin hiçbir öğrenme sonucu görülmeden kilitlendi. Bütün ayarlar ayrı tasarım kökenlerinde seçildi; elenenler MIMARI_KARARI.md içindedir. Gerçek kökenlerde yalnız iki şey önceden çalıştırıldı: kayıtlı TEST005/TEST006 sayılarının yeniden ölçülmesi ve TEST006 Z1'in sonucu zaten bilinen ilk 1024 turunun yeniden kurulması (altı öğrencide de bütün kararlar aynı çıktı).

## Sorular

1. Büyüyen ağ, uzun eğitimde baştan büyük ağa yetişiyor mu; eski becerilere maliyeti ne?
2. Yeni büyüme kuralı gerçek kapasite ihtiyacını gürültüden ayırıyor mu?
3. Eklenen birimler zarar vermeden kaldırılabiliyor mu; hangisinin kaldırıldığı önemli mi?
4. Çevre değişip geri dönünce eski ve yeni beceriler kalıyor mu?

Her alt soru ayrı hüküm alır. Hüküm sonuç görüldükten sonra değişmez.

## Başlangıçlar: hangi akış hangi kopyadan?

| Deney | Küme | Başlangıç | Akış |
|---|---|---|---|
| I. Uzun eğitim | A | TEST006 Z1 1024. tur adayları (S1/Y1, birinci sıra) | N, 1024. turdan 4096. tura |
| II, III | A (tarama) | TEST005 S1/Y1 C kopyaları | sıra 4 |
| II, III | B (doğrulama) | TEST005 S2/Y2 C kopyaları | sıra 5, bağımsız olaylar |

Her küme üç köken x iki dünya = altı öğrenci. A ve B aynı üç eğitim kökeninden gelir; bağımsız köken sayısı üçtür. Deney I'in doğrulama kümesi yoktur; TEST006 aday sayısı buna yetmez ve süre bütçesi aşılırdı.

**Devam biçimi.** Bütün ağ kolunun tam durumu TEST006 arşivindedir. Küçük, G ve baştan büyük kolların ilk 1024 turu aynı veri, rastgelelik ve kodla yeniden yaşanır. Üç kolda da bütün kararlar ve karar farkları kayıtla aynıysa ve ağırlık farkı en çok 1e-12 ise kesintisiz devam edilir; bayt eşitliği ayrıca yazılır. Altı öğrencinin birinde bile tutmazsa bütün kollar, bütün öğrencilerde, kayıtlı ağırlıktan başlar: iyileştirici, yeni tur bankası, ortalama sonuç ve stok sıfırdan. Bu durumda sonuç "ağırlıktan devam" diye yazılır.

## Çevre

O ve N TEST006 ile aynıdır: üç kararın tek gürültülü sonucu, stok üst sınırı ve ölüm fiziği değişmez. Gürültülü O'da yalnız teslim olasılığı 0,8/0,2 yerine 0,65/0,35'tir. Akışlar: O 1024; gürültülü O 1024; O 256 > N 1024 > O 1024 > N 1024. Zorlaşan O > N akışı, dönüşlü akışın ilk iki bölümüdür ve N1 sonunda ayrıca ölçülür. Evre adı, değişim zamanı, dünya, gürültü düzeyi veya doğru kapı öğrenciye verilmez.

Kapalı ölçüm TEST006 panelleridir: N ve O 4, 6, 7, 8 ara; TEST001; TEST004; N ve O yaşamı (128 bölüm, en çok 128 tur). Büyüme, budama ve geri alma yalnız yaşanan turları ve eski payı görür.

## Ortak öğrenme kuralı

TEST006 kuralı değişmez: 16 koşut yaşam, devre başına 16 güncelleme, her güncellemede 16 yeni tur (banka 64) ve 8 eski kayıt (96), Adam (yol 0,01; bütün ağ 0,0015), değerlendirmede 0,99'luk yavaş ortalama. Eski hedef, öğrencinin başlangıç kopyasındaki karar farkıdır; bir defa yazılır.

## II. Büyüme ve budama

Düzeltici yol `a = tanh(hK + c)`, `h ← h + a·Yd`. 2 birim 194, 6 birim 582 öğrenen sayı; bütün ağ 9780. Sınır 2-6 birim.

- **KUCUK**, **BASTAN**, **G** (TEST006: birikmiş hata > 1,5), **HEPSI** (bütün ağ).
- **Y**, yeni kural. Son 8-16 devrede ortalama hata² ≥ 0,9 ve bağlam düzensizliği U ≥ 2 ise iki birimlik gölge başlar. `U = (gᵀ(XᵀX)⁺g / s² - k) / √(2k)`; X turda her gözlenen bağlamdan kaç karar verildiği (ortalanmış), `g = Xᵀ(y - ȳ)`, y turun tek sonucu. Gölge aynı bankadan öğrenir ve karar vermez. Sonraki gerçek turların sonucunu, onlar eğitime girmeden, ne kadar daha iyi öngördüğü toplanır: `T = Σ d·h / √Σ (d·h)²` (d gölgenin katkısı, h kalan hata). En az 6 devrede T ≥ 0,7 olursa birimler açılır; 16 devrede olmazsa gölge bırakılır. Açılışta çıkış sıfırdır, gölge çıkışı 8 devrede eklenir. Açılmalar arası en az 256 tur.
- **YS**: aynı tetik, gölgesiz. Gölgenin yararını ayırır.
- **YB**: Y + budama. Kararların %6'sından azını değiştiren ek birimin çıkışı her güncellemede 0,004 küçültülür. 256 turdan yaşlı birimler 64 turda bir tek tek susturulup son 256 turda ölçülür. Silme koşulu: değişen karar ≤ %2, 96 eski kayıtta dönen karar ≤ %1,5, düşük stokta ve her bağlamda ayrı ayrı ≤ %6. Bir defada tek birim; iki değişiklik arası en az 128 tur. Silme gerçek yeniden boyutlandırmadır; tam kopya arşive girer ve geri takınca ağın aynı olduğu o anda sınanır. En çok 4 arşiv kaydı. Arşivdeki birim karar vermeden izlenir; kanıtı ≥ 1,5 olursa aynı kimlikle döner. Kimlik yeniden kullanılmaz.
- **YR** (yalnız A): YB'nin ilk silmesinden hemen önceki tam kopyadan ayrılır; YB'nin silme turlarında rastgele bir ek birim çıkarır. Aynı anda bütün kardeş silmeler dışarıdan ölçülür; seçime girmez.
- Baştan büyük + budama (yalnız A, değişmeyen O).

Gölge, denetim ve yedek hesabı bütçede ayrı yazılır.

## III. Kalıcı öğrenme

Hepsi bütün ağı günceller; toplam bellek 160 tur yeri, toplam sunum 24.

- **HEPSI** (ana): 96 eski kaydın hepsi O ve daha eski becerilerdendir; N'ye ayrılmış kalıcı yer yoktur.
- **PAY**: aynı 96 yerin 32'si (TEST005 turlarından) olumlu sonuç alan yeni turlara verilir. Hedef o andaki kendi karar farkıdır ve bir defa yazılır. Toplam yer ve sunum değişmez.
- **SONUC** (A): aynı kayıtlar, hedef yazılı gürültülü sonuç. **KAPALI** (A): eski tekrar yok; 160 yeni tur, 24 sunum.
- Her geçişte ilk ölçüm güncellemesizdir; sonra 32, 64, 128, 256, 512, 1024. tur. İkinci N geçişinde (A) banka açık, banka boş ve yalnız ağırlık dosyasından kurulan yeni öğrenci ayrı izlenir (son ikisi 256 tur). Ağırlık dosyasının kararları ayrıca yeni bir süreçte denetlenir.
- Yanlış alışkanlık: başta O'da doğru ve yanlış olan kararların ne kadarının sürdüğü ayrı sayılır.

## Karar kuralları

- **Yetişme.** 4096. turda N 6 arada G - BASTAN ≥ -2 puan ve yaşamda ≥ -5 tur değilse olumsuz. Sağlanır ve %95 aralıkların alt uçları da bu sınırların üstündeyse olumlu; aralık genişse belirsiz.
- **Seçici büyüme.** Değişmeyen O'da (ve ayrıca gürültülü O'da) birim açan öğrenci sayısı G'den az değilse olumsuz. Azsa ve N1 sonunda Y - G ≥ -2 puan iki kümede de sağlanırsa olumlu, birinde sağlanırsa belirsiz. İki kural da hiç açmazsa belirsiz.
- **Budama.** Etkin birim x tur ≤ Y'nin %85'i; N1, N2'de N ve O2'de O kaybı ≤ 2 puan; N2 ve O2'de yaşam kaybı ≤ 5 tur. İki kümede de sağlanırsa olumlu, birinde belirsiz, hiçbirinde olumsuz. Hiç silme olmazsa "güvenle silinecek birim bulunmadı" yazılır.
- **Seçim üstünlüğü.** N2'de YB - YR ≥ 2 puan ve kökenlerin en az ikisinde artı değilse "üstünlük gösterilmedi".
- **Koruma.** O: N1 sonunda, başlangıca göre; N: O2 sonunda, N1 sonuna göre. Güncellemesiz kayıp ≤ 3 puan ve ≤ 5 tur, TEST001 her öğrencide ≥ 60/64. Kümeler budamadaki gibi birleşir. HEPSI ve PAY ayrı.
- **Hedef.** N2'de O 6 arada HEPSI - SONUC ≥ 3 puan ve kökenlerin en az ikisinde artı.
- **Bölüşen pay.** O2'de N 6 arada PAY - HEPSI ≥ 3 puan ve PAY'da O koruması; iki küme kuralı.

Aralıklar altı öğrenci arasındaki değişkenlikten t dağılımıyla hesaplanır; aynı öğrencinin kararları bağımsız tekrar sayılmaz. Temiz süreçteki kararlar, ilk devre eşitliği, silme-geri takma eşitliği veya TEST006 başlangıç sayıları tutmazsa hükümler geçersizdir.

## Koşmadan bilinen beklenti

Tasarım ağlarında budama hedefi tutmadı (birim x tur yaklaşık %7 azaldı) ve gölgenin ek yararı görülmedi. Eşikler buna göre yumuşatılmadı; olumsuz sonuç geçerli bir sonuçtur.

## Bütçe

Yalnız CPU. TEST006 Colab'da 2303 saniye sürmüştü. Hedef 30-45 dakika. Bütçe için küçültülen yardımcı kollar: KUCUK ve YS yalnız O1 ve N1'de yaşar; YR, SONUC, KAPALI, banka durumu ve BASTANB yalnız A kümesindedir. Qwen çağrılmaz.
"""


# ───────────────────────── 2. AKIŞLAR VE ÖLÇÜM ─────────────────────────
def gurultu(b):
    """Aynı O, daha belirsiz ödül: teslim olasılığı 0,8/0,2 yerine 0,65/0,35. Yalnız dış rastgele sayı eşlenir; öğrenciye bildirilmez."""
    u = b["u"]
    return {**b, "u": np.where(u < .35, .2 * u / .35, np.where(u < .65, .2 + .6 * (u - .35) / .3, .8 + .2 * (u - .65) / .35))}


def bolum7(tohum, sira, akis, i):
    """Akışın i. bölümü. Olaylar sıra ve bölüm numarasından türer; kol, kapasite ve ölçüm sonucu girmez. Her bölümde akış yenidir."""
    ortam, tur = AKIS[akis][i]
    b = q6.bolum_kur(tohum, sira, 20 + 10 * list(AKIS).index(akis) + i, ortam[0], tur)
    return gurultu(b) if ortam.endswith("g") else b


class Olcer7(q6.Olcer):
    """TEST006'nın kapalı panelleri ve yaşamları aynen. Ek: başlangıçtaki doğru ve yanlış O kararlarının ne kadarı sürüyor?"""

    def aliskanlik(self, fo, f0):
        z = self.To[6]["yer"]
        y = q5.hedef5(self.To[6]["v"], self.d) == 1
        a, b = (f0[z] > 0) == y, (fo[z] > 0) == y
        return {"yanlis_kalan": pay((~b)[~a]), "dogru_kalan": pay(b[a])}

    def hepsi(self, p):
        return self.puanla(tara(p, self.D, self.U), tara(p, self.Do, self.Uo))


def birim_kesimi(a, O):
    """Dış ölçüm: ek birim kesilince hangi beceri değişiyor? N ve O 6 ara eğri paneli, TEST001'in 64 kararı."""
    p, z = a.ag(), O.To["t4"]
    j = np.arange(len(O.Do))[z["yer"]][z["anahtar"]["eski"]["yer"]]
    eski = lambda w: tara(w, O.Do[j], O.Uo[j]) > 0
    ol = lambda w: {k: v for k, v in O.egri(w, True).items() if k != "onek"}
    t = eski(p)
    return {"tam": ol(p), "kesik": {str(b): {**ol(w), "TEST001_degisen": int((eski(w) != t).sum())} for i, b in enumerate(a.kimlik) if b >= 2 for w in [yoldan_cikar(p, i)]}}


# ───────────────────────── 3. BÜYÜYEN VE BUDANABİLEN ÖĞRENCİ ─────────────────────────
def yola_ekle(p, K, c, Yd, yer=None):
    """Düzeltici yola birim ekler; yer verilmezse sona."""
    i = p["c"].size if yer is None else min(yer, p["c"].size)
    return {**p, "K": np.insert(p["K"], [i] * len(c), K, 1), "c": np.insert(p["c"], [i] * len(c), c), "Yd": np.insert(p["Yd"], [i] * len(c), Yd, 0)}


def yoldan_cikar(p, i):
    return {**p, "K": np.delete(p["K"], i, 1), "c": np.delete(p["c"], i), "Yd": np.delete(p["Yd"], i, 0)}


class Ogrenci7(q6.Ogrenci):
    """TEST006 öğrencisi; öğrenme kuralı, banka, eski pay ve çevre aynıdır. Eklenenler:
    birim kimlikleri, karar vermeyen gölge aday, kanıta bağlı büyüme, tek tek susturarak denetim, arşivli gerçek silme ve geri alma.
    kol: TEST006 alanları + kural (None | 'G' | 'Y'), budama (None | 'SEC' | 'RAST'), tavan."""

    def __init__(self, p0, kol, *a, **k):
        super().__init__(p0, kol, *a, **k)
        self.sunum_say = np.zeros(8192, np.int64)
        self.kimlik = list(range(self.p["c"].size))
        self.sonraki = len(self.kimlik)
        self.bilgi = {i: {"tur": 0, "neden": "baştan"} for i in self.kimlik if i >= 2}
        self.son_degisim, self.golge, self.golge_no, self.bos_tur, self.pencere = 0, None, 0, 0, []
        self.rampa, self.arsiv, self.denetim, self.gunluk = [], [], {}, []
        self.r["golge"], self.r["budama"], self.r["pay"] = (rng7(20 + i, self.sira) for i in range(3))
        self.pay_say, self.budama_izle = 0, None
        self.mal = {k: 0 for k in ("golge_ileri", "golge_guncelleme", "denetim_ileri", "arsiv_sayi_tur", "golge_tur", "arsiv_en_cok")}

    def yaz(self, olay, **k):
        self.gunluk.append({"tur": self.tur, "olay": olay, **k})

    def _yer(self, no, F, hata, baglam, zorla):
        """FIFO, yarıda boşaltılmış bankada da gerçekten en eski turu çıkarır (düzenli akışta TEST006 ile aynı yer)."""
        j = super()._yer(no, F, hata, baglam, zorla)
        return int(np.argmin(self.B.a["no"])) if zorla is None and self.c["pol"] == "FIFO" and self.B.k == self.B.kap else j

    # ── bir devre ──
    def _devre_yasa(self, x, r, kayit, zorla):
        c, on = self.c, {}
        if c["kural"] in ("Y", "YS") or c["budama"]:
            A = q6.Agac(x["S"][r].reshape(-1, q5.GENIS), x["U"][r].ravel())
            m = lambda p: q6.ileri6(p, A)[0].reshape(-1, 3)
            on["a"] = m(self.p)                              # taze turlar henüz eğitime girmedi; öğrencinin eylemine dokunulmaz
            if self.golge:
                on["g"] = m(self._golgeli())
                self.mal["golge_ileri"] += A.n
            if c["budama"]:
                for i, b in enumerate(self.kimlik):
                    if b >= 2:
                        on[b] = m(yoldan_cikar(self.p, i))
                        self.mal["denetim_ileri"] += A.n
                for z in self.arsiv:
                    on["+%d" % z["kimlik"]] = m(yola_ekle(self.p, z["K"], z["c"], z["Yd"], z["yer"]))
                    self.mal["denetim_ileri"] += A.n
        super()._devre_yasa(x, r, kayit, zorla)
        self.mal["golge_tur"] += 16 * bool(self.golge)
        self.mal["arsiv_sayi_tur"] += 16 * 97 * len(self.arsiv)
        if c.get("pay"):
            self._pay_yaz()
        if on:
            self._olc(on, x["v"][r])
            self._rampa()
            if c["budama"]:
                self._baski()
            if c["kural"] in ("Y", "YS"):
                self._karar_buyu()
            if c["budama"]:
                self._karar_buda()

    def _taze(self):
        a = self.B.a
        j = np.argsort(a["no"][:self.B.k])[-16:]
        if not np.array_equal(a["no"][j], np.arange(self.tur - 16, self.tur)):
            raise Durdur("Denetim turları bankada bulunamadı.")
        return {k: a[k][j] for k in ("e", "y", "o", "baglam", "dusuk")}

    def _olc(self, on, v):
        """Bütün sayımlar turlar eğitime girmeden önceki kararlarla ve sonradan gözlenen tek sonuçla yapılır."""
        t, b = self._taze(), q6.AYAR["pay"]
        f = {k: (t["e"] * m * b).sum(1) for k, m in on.items()}
        h = t["y"] - t["o"] - f["a"]
        self.h_son = float((h ** 2).mean())
        bag = v[..., 0] * 4 + v[..., 1] * 2 + (v[..., 2] if v.shape[-1] == 5 else 0)     # üç kararın gözlenen ihtiyaç ve zemin işaretleri
        X = np.zeros((16, 8))
        for j in range(3):
            np.add.at(X, (np.arange(16), bag[:, j]), 1.0)
        self.pencere = (self.pencere + [np.c_[X, t["y"], (h ** 2)]])[-AYAR7["buyume"]["pencere"]:]
        if "g" in on:
            d = f["g"] - f["a"]
            self.golge["say"] = self.golge["say"] + np.array([1, (d * h).sum(), ((d * h) ** 2).sum()])
        for k in on:
            if k in ("a", "g"):
                continue
            i, var = (k, 1) if isinstance(k, int) else (int(k[1:]), -1)      # -1: arşivdeki birim, takılı hâliyle ölçülür
            don = (on[k] > 0) != (on["a"] > 0)
            d = var * (f["a"] - f[k])                        # birimin sonuç beklentisine katkısı
            u = don.any(1)
            w = np.r_[don.sum(), 48, don[t["dusuk"] > 0].sum(), 3 * (t["dusuk"] > 0).sum(), np.bincount(bag.ravel(), don.ravel(), 8), np.bincount(bag.ravel(), minlength=8), u.sum(), (t["y"] - t["o"])[u].sum(), (d * h).sum(), ((d * h) ** 2).sum()]
            self.denetim[i] = (self.denetim.get(i, []) + [w])[-AYAR7["budama"]["pencere"]:]
            s = np.sum(self.denetim[i], 0)
            if var > 0 and len(self.denetim[i]) >= 8:        # geçmişteki en büyük etki unutulmaz: az kullanılan birim kalıcı silinemez
                self.bilgi[i]["etki_tepe"] = max(self.bilgi[i].get("etki_tepe", 0.0), float(s[0] / s[1]))

    def duzensizlik(self):
        """Sonuçlar gözlenen bağlamlar arasında gürültünün açıklayamayacağı kadar farklı mı? 0 dolayı: hata her yere eşit yayılmış (gürültü)."""
        z = np.concatenate(self.pencere)
        X, y = z[:, :8], z[:, 8] - z[:, 8].mean()
        X = X[:, X.sum(0) > 0]
        X = X - X.mean(0)
        k = X.shape[1] - 1
        if k < 1 or not y.any():
            return 0.0
        g = X.T @ y
        return float((g @ np.linalg.pinv(X.T @ X, rcond=1e-8) @ g / (y @ y / len(y)) - k) / np.sqrt(2 * k))

    # ── gölge aday: aynı gözlenmiş eylemin sonucunu tahmin eder, karar vermez ──
    def _golge_ac(self, **k):
        H, n = self.p["bz"].size, AYAR7["buyume"]["birim"]
        g = {"K": rng7(30, self.sira, self.golge_no).normal(size=(H, n)) / np.sqrt(H), "c": np.zeros(n), "Yd": np.zeros((n, H))}
        self.golge_no += 1
        self.golge = {"p": g, "y": {k_: v.copy() for k_, v in g.items()}, "opt": q6.Adam6(q6.AYAR["hiz"]["yol"], g, YOL), "say": np.zeros(3), "bas": self.tur}
        self.yaz("gölge başladı", **k)

    def _golgeli(self):
        g = self.golge["p"]
        return yola_ekle(self.p, g["K"], g["c"], g["Yd"])

    def _golge_egit(self):
        q, g, n = AYAR7["golge"], self.golge, self.p["c"].size
        s, r = np.cumsum((0,) + q6.AYAR["yedek"]), self.r["golge"]
        for _ in range(q["guncelleme"]):
            z = [self.B.al(r.integers(0, self.B.k, q["sunum"]))]
            if self.Z is not None:
                z.append(self.Z.al(np.concatenate([r.integers(s[i], s[i + 1], m) for i, m in enumerate(q6.AYAR["yedek_sunum"])])))
            z = {k: np.concatenate([a[k] for a in z]) for k in q6.ALAN}
            p, P = self._golgeli(), q6.Agac(z["S"].reshape(-1, q5.GENIS), z["U"].ravel())
            m, on = q6.ileri6(p, P)
            G = q6.geri6(p, P, on, (q6.tur_turevi(m.reshape(-1, 3), z)[0] / 16).ravel(), False)
            g["opt"].adim(g["p"], g["y"], {"K": G["K"][:, n:], "c": G["c"][n:], "Yd": G["Yd"][n:]})
            self.mal["golge_ileri"] += P.n
            self.mal["golge_guncelleme"] += 1

    def _kanit(self):
        _, dh, kare = self.golge["say"]
        return float(dh / np.sqrt(kare)) if kare > 0 else 0.0

    def _karar_buyu(self):
        """1) Hata yüksek VE bağlamlar arasında düzensizse gölge başlar. 2) Gölge sonraki gerçek sonuçları daha iyi öngörürse birim açılır.
        3) Kanıt gelmezse gölge bırakılır ve bir süre beklenir. Gürültü hatayı yükseltir ama düzensizliği yükseltmez."""
        b, q = AYAR7["buyume"], AYAR7["golge"]
        if self.golge is None:
            son = max(self.son_degisim, self.bos_tur)
            if self.p["c"].size + b["birim"] > self.c["tavan"] or len(self.pencere) < b["en_az"] or (son and self.tur - son < b["bekleme"]):
                return
            h, u = float(np.concatenate(self.pencere)[:, 9].mean()), self.duzensizlik()
            if h >= b["hata_esik"] and u >= b["duzensizlik"]:
                if self.c["kural"] == "YS":                  # yalın eş: gölge yok, birim doğrudan küçük rastgele girişle açılır
                    self._golge_ac(hata=round(h, 4), duzensizlik=round(u, 4))
                    self._ac(0)
                else:
                    self._golge_ac(hata=round(h, 4), duzensizlik=round(u, 4))
                    self._golge_egit()
            return
        n, t = self.golge["say"][0], self._kanit()
        if n >= q["en_az"] and t >= q["kanit"]:
            self._ac(q["rampa"], kanit=round(t, 4))
        elif n >= q["en_cok"]:
            self.yaz("gölge bırakıldı", kanit=round(t, 4))
            self.golge, self.bos_tur = None, self.tur
        else:
            self._golge_egit()

    def _golge_iptal(self):
        self.yaz("gölge bırakıldı", neden="geri dönüş sonrası kapasite", etkin=int(self.p["c"].size))
        self.golge, self.bos_tur = None, self.tur

    def _ac(self, rampa, **k):
        g = self.golge["p"]
        if self.p["c"].size + len(g["c"]) > self.c["tavan"]:
            self._golge_iptal()
            return
        yeni = [self.sonraki + i for i in range(len(g["c"]))]
        A = q6.Agac(self.B.a["S"][:self.B.k].reshape(-1, q5.GENIS), self.B.a["U"][:self.B.k].ravel())
        once = q6.ileri6(self.p, A)[0]
        self._ekle_birim(yeni, g["K"], g["c"], np.zeros_like(g["Yd"]), None, None)
        sonra = q6.ileri6(self.p, A)[0]
        ne = [z for z in self.gunluk if z["olay"] == "gölge başladı"][-1]
        for i, b in enumerate(yeni):
            self.bilgi[b] = {"tur": self.tur, "neden": "hata %.2f, düzensizlik %.1f" % (ne["hata"], ne["duzensizlik"]) + (", gölge kanıtı %.1f" % k["kanit"] if k else "")}
            if rampa:
                self.rampa.append({"kimlik": b, "adim": g["Yd"][i] / rampa, "kalan": rampa})
        self.sonraki += len(yeni)
        self.yaz("açıldı", birim=yeni, golge_suresi=self.tur - self.golge["bas"], karar_ayni=bool(np.array_equal(once > 0, sonra > 0)), en_buyuk_fark=float(np.abs(once - sonra).max()), **k)
        self.golge, self.son_degisim = None, self.tur

    def _rampa(self):
        """Açılış anında çıkış sıfırdır; gölgede öğrenilen çıkış sekiz devrede eşit adımlarla eklenir."""
        for z in self.rampa:
            if z["kimlik"] in self.kimlik:
                Y = self.p["Yd"].copy()
                Y[self.kimlik.index(z["kimlik"])] += z["adim"]
                self.p["Yd"] = Y
            z["kalan"] -= 1
        self.rampa = [z for z in self.rampa if z["kalan"] and z["kimlik"] in self.kimlik]

    # ── gerçek yeniden boyutlandırma ──
    def _iyilestirici(self, f):
        o = self.opt
        for a in "mvn":
            setattr(o, a, f(o.ac(getattr(o, a)), a))
        o.bicimle(self.p)
        for a in "mvn":
            setattr(o, a, o.duz(getattr(o, a)))

    def _ekle_birim(self, kimlik, K, c, Yd, yer, eski):
        """eski: arşivdeki ortalama ve momentler; yoksa yeni birim sıfır momentle, ortalaması kendisiyle başlar."""
        if len(kimlik) != len(c) or self.p["c"].size + len(c) > self.c["tavan"]:
            raise Durdur("Birim ekleme sınırı aşıldı.")
        yer = self.p["c"].size if yer is None else min(yer, self.p["c"].size)
        self.p = yola_ekle(self.p, K, c, Yd, yer)
        y = eski["y"] if eski else (K, c, Yd)
        self.yavas = yola_ekle(self.yavas, *y, yer)
        self._iyilestirici(lambda z, a: yola_ekle(z, *(eski[a] if eski else (np.zeros_like(K), np.zeros_like(c), np.zeros_like(Yd))), yer))
        self.kimlik[yer:yer] = list(kimlik)

    def _al_birim(self, b):
        i = self.kimlik.index(b)
        dilim = lambda z: (z["K"][:, i:i + 1].copy(), z["c"][i:i + 1].copy(), z["Yd"][i:i + 1].copy())
        K, c, Yd = dilim(self.p)
        return {"kimlik": b, "yer": i, "K": K, "c": c, "Yd": Yd, "y": dilim(self.yavas), **{a: dilim(self.opt.ac(getattr(self.opt, a))) for a in "mvn"}, "tur": self.tur}

    def cikar(self, b, neden, **k):
        """Gerçek silme: birim bütün dizilerden kalkar, tam kopyası arşive girer. Geri takınca aynı kararları verdiği o anda sınanır."""
        z, once = self._al_birim(b), {k_: v for k_, v in self.p.items()}
        i = z["yer"]
        self.p, self.yavas = yoldan_cikar(self.p, i), yoldan_cikar(self.yavas, i)
        self._iyilestirici(lambda q, a: yoldan_cikar(q, i))
        del self.kimlik[i]
        geri = yola_ekle(self.p, z["K"], z["c"], z["Yd"], i)
        ayni = all(np.array_equal(geri[a], once[a]) for a in YOL)
        if not ayni:
            raise Durdur("Silinen birim geri takılınca ağ aynı olmadı.")
        self.arsiv.append(z)
        self.denetim.pop(b, None)
        self.bilgi[b]["kapanis_tur"] = self.tur
        self.son_degisim = self.tur
        self.rampa = [q for q in self.rampa if q["kimlik"] != b]
        self.mal["arsiv_en_cok"] = max(self.mal["arsiv_en_cok"], 97 * 5 * len(self.arsiv))
        self.yaz("çıkarıldı", birim=[b], neden=neden, geri_takinca_ayni=ayni, **k)
        if len(self.arsiv) > AYAR7["budama"]["arsiv"]:       # sınırlı yedek: önce hiç etkisi görülmemiş olan kalıcı silinir, kimliği bir daha kullanılmaz
            q = self.arsiv.pop(min(range(len(self.arsiv)), key=lambda i: self.bilgi[self.arsiv[i]["kimlik"]].get("etki_tepe", 0.0)))
            self.yaz("arşivden kalıcı silindi", birim=[q["kimlik"]])

    def geri_al(self, b, **k):
        if self.p["c"].size >= self.c["tavan"]:
            raise Durdur("Geri almak için yer yok.")
        i = next(i for i, z in enumerate(self.arsiv) if z["kimlik"] == b)
        z = self.arsiv.pop(i)
        self._ekle_birim([b], z["K"], z["c"], z["Yd"], z["yer"], z)
        self.denetim.pop(b, None)
        self.son_degisim = self.tur
        self.bilgi[b].pop("kapanis_tur", None)
        if self.golge and self.p["c"].size + len(self.golge["p"]["c"]) > self.c["tavan"]:
            self._golge_iptal()
        self.yaz("geri alındı", birim=[b], ayri_kalan_tur=self.tur - z["tur"], **k)

    # ── budama ──
    def _baski(self):
        """Küçültme baskısı: eklenmiş birimlerin çıkışı her turda sabit bir adım sıfıra çekilir; sonuç onu desteklemiyorsa birim kendiliğinden söner."""
        s, sus = AYAR7["budama"]["baski"] * 16, AYAR7["budama"]["muaf"]
        Y = self.p["Yd"].copy()
        for i, b in enumerate(self.kimlik):
            v = np.sum(self.denetim[b], 0) if b >= 2 and len(self.denetim.get(b, ())) >= 8 else None
            if v is not None and v[0] / v[1] < sus:          # kararların belli bir payını taşıyan birime dokunulmaz
                Y[i] *= max(0.0, 1 - s / (np.linalg.norm(Y[i]) + 1e-12))
        self.p["Yd"] = Y

    def adaylar(self):
        q = AYAR7["budama"]
        return [b for b in self.kimlik if b >= 2 and self.tur - self.bilgi[b]["tur"] >= q["yas"] and len(self.denetim.get(b, ())) >= q["pencere"]]

    def birim_raporu(self, b):
        """Birim susturulunca ne değişiyor? Yakın geçmişin taze turları, düşük stok, her bağlam ayrı ayrı ve korunan 96 eski kayıt."""
        s = np.sum(self.denetim[b], 0)
        i, z, q = self.kimlik.index(b), self.Z.a, AYAR7["budama"]
        P = q6.Agac(z["S"].reshape(-1, q5.GENIS), z["U"].ravel())
        a, k = (q6.ileri6(p, P)[0].reshape(-1, 3) for p in (self.p, yoldan_cikar(self.p, i)))
        self.mal["denetim_ileri"] += 2 * P.n
        bag, say = s[4:12], s[12:20]
        yeter = say >= 3 * q["kritik_en_az"]
        return {"degisen": float(s[0] / s[1]), "etki_tepe": self.bilgi[b].get("etki_tepe", 0.0), "dusuk_stok_degisen": float(s[2] / s[3]) if s[3] >= 3 * q["kritik_en_az"] else None, "dusuk_stok_karar": int(s[3]),
                "en_cok_baglam": float((bag[yeter] / say[yeter]).max()) if yeter.any() else None, "eski_donen": float(((a > 0) != (k > 0)).mean()), "eski_fark": float(np.sqrt(((a - k) ** 2).mean())),
                "degisen_turda_sonuc": float(s[21] / s[20]) if s[20] else None, "kanit": float(s[22] / np.sqrt(s[23] + 1e-12)), "cikis_boyu": float(np.linalg.norm(self.p["Yd"][i]))}

    def silinebilir(self, d):
        q = AYAR7["budama"]
        return bool(d["degisen"] <= q["degisen"] and d["eski_donen"] <= q["eski_donen"] and (d["dusuk_stok_degisen"] is None or d["dusuk_stok_degisen"] <= q["kritik"]) and (d["en_cok_baglam"] is None or d["en_cok_baglam"] <= q["kritik"]))

    def _karar_buda(self):
        q = AYAR7["budama"]
        for z in list(self.arsiv):                           # arşivdeki birim karar vermeden izlenir; sonraki sonuçlar onu desteklerse aynı kimlikle döner
            v = self.denetim.get(z["kimlik"], ())
            if len(v) < q["geri_en_az"] or self.p["c"].size >= self.c["tavan"]:
                continue
            s = np.sum(v, 0)
            t = s[22] / np.sqrt(s[23] + 1e-12)
            if t >= q["geri_kanit"] and s[0] / s[1] > q["degisen"]:
                self.geri_al(z["kimlik"], kanit=round(float(t), 4), degisen=round(float(s[0] / s[1]), 4))
                return
        if self.c["budama"] == "RAST":                       # eş: YB'nin silme turlarında, aynı sayıda, rastgele ek birim
            ad = [b for b in self.kimlik if b >= 2]
            if self.tur in self.zaman and ad:
                self.cikar(int(self.r["budama"].choice(ad)), "rastgele")
            return
        if self.tur // 16 % q["aralik"] or self.tur - self.son_degisim < q["bekleme"]:
            return
        ad = self.adaylar()
        if not ad:
            return
        R = {b: self.birim_raporu(b) for b in ad}
        uy = [b for b in ad if self.silinebilir(R[b])]
        yuv = lambda d: {k: None if v is None else round(v, 5) for k, v in d.items()}
        self.yaz("denetim", rapor={str(b): yuv(d) for b, d in R.items()}, silinebilir=uy)
        if uy:
            b = min(uy, key=lambda i: R[i]["degisen"])
            if self.budama_izle:
                self.budama_izle(self, b, ad)                # yalnız dış ölçüm; seçimi değiştirmez
            self.cikar(b, "uykuya alındı" if R[b]["etki_tepe"] > q["uyku"] else "etkisiz", **yuv(R[b]))

    # ── eski payın bir bölümünü yeni becerilere ayırmak (PAY) ──
    def _pay_yaz(self):
        """96 yer ve 8 sunum değişmez. TEST005 turlarına ayrılmış 64 yerin son 'pay' kadarı, olumlu sonuç almış yeni turlara verilir;
        hedef, o anda bir defa yazılan kendi karar farkıdır. Kaçıncı olumlu tur olduğuna göre rastgele yer değiştirir (en çok 512'lik pencere)."""
        n, Z, a = self.c["pay"], self.Z.a, self.B.a
        i = np.argsort(a["no"][:self.B.k])[-16:]
        i = i[a["y"][i] > 0]
        if not len(i):
            return
        m = q6.ileri6(self.ag(), q6.Agac(a["S"][i].reshape(-1, q5.GENIS), a["U"][i].ravel()))[0].reshape(-1, 3)
        self.mal["denetim_ileri"] += 3 * len(i)
        for k, b in enumerate(i):
            self.pay_say += 1
            u = self.r["pay"].random()
            j = self.pay_say - 1 if self.pay_say <= n else int(u * min(self.pay_say, 512))
            if j >= n:
                continue
            j += q6.AYAR["yedek"][0] - n
            for x in ("S", "U", "e", "w", "y", "o", "no", "baglam"):
                Z[x][j] = a[x][b]
            Z["m0"][j], Z["bagli"][j], Z["tip"][j] = m[k], 1, 0

    # ── TEST006'nın G kuralı aynen; yalnız kimlik ve günlük eklenir ──
    def _buyu(self, taze, x):
        if self.c["buyume"] != "G":
            return
        n = len(self.acilis)
        super()._buyu(taze, x)
        if len(self.acilis) > n:
            yeni = [self.sonraki, self.sonraki + 1]
            self.sonraki += 2
            self.kimlik += yeni
            for b in yeni:
                self.bilgi[b] = {"tur": self.tur, "neden": "birikmiş hata %.2f" % self.acilis[-1]["birikim"]}
            self.son_degisim = self.tur
            self.yaz("açıldı", birim=yeni, birikim=self.acilis[-1]["birikim"])

    # ── bütün durum ──
    def durum(self):
        d = super().durum()
        birim = lambda o, z: {**{"%s/%s" % (o, k): z[k] for k in ("K", "c", "Yd")}, **{"%s/%s/%d" % (o, k, i): v for k in "ymvn" for i, v in enumerate(z[k])}}
        for i, z in enumerate(self.arsiv):
            d.update(birim("7a%d" % i, z))
        for i, z in enumerate(self.rampa):
            d["7r%d" % i] = z["adim"]
        for b, v in self.denetim.items():
            d["7d/%d" % b] = np.array(v)
        if self.pencere:
            d["7p"] = np.stack(self.pencere)
        g = self.golge
        if g:
            d.update({"7g/p/" + k: v for k, v in g["p"].items()})
            d.update({"7g/y/" + k: v for k, v in g["y"].items()})
            d.update({"7g/o/" + a: getattr(g["opt"], a) for a in "mvn"})
            d["7g/say"] = g["say"]
        d["json7"] = np.frombuffer(json.dumps({"kimlik": self.kimlik, "sonraki": self.sonraki, "bilgi": {str(k): v for k, v in self.bilgi.items()}, "son_degisim": self.son_degisim, "golge_no": self.golge_no, "bos_tur": self.bos_tur, "gunluk": self.gunluk, "mal": self.mal, "pay_say": self.pay_say,
                                               "rampa": [[z["kimlik"], z["kalan"]] for z in self.rampa], "arsiv": [[z["kimlik"], z["yer"], z["tur"]] for z in self.arsiv], "golge": [g["bas"], g["opt"].t] if g else None}).encode(), np.uint8)
        return {k: np.array(v) for k, v in d.items()}        # gerçek kopya: öğrenci yaşamayı sürdürünce kayıt değişmez

    def yukle(self, d):
        super().yukle(d)
        if "json7" not in d:                                 # TEST006'nın tam durum dosyası: ek birim, gölge ve arşiv yoktur
            if len(self.sunum_say) < 8192:
                self.sunum_say = np.r_[self.sunum_say, np.zeros(8192 - len(self.sunum_say), np.int64)]
            self.kimlik = list(range(self.p["c"].size))
            self.sonraki = len(self.kimlik)
            return self
        j = json.loads(d["json7"].tobytes().decode())
        for k in ("kimlik", "sonraki", "son_degisim", "golge_no", "bos_tur", "gunluk", "mal", "pay_say"):
            setattr(self, k, j[k])
        self.bilgi = {int(k): v for k, v in j["bilgi"].items()}
        self.rampa = [{"kimlik": b, "adim": d["7r%d" % i].copy(), "kalan": n} for i, (b, n) in enumerate(j["rampa"])]
        self.arsiv = [{"kimlik": b, "yer": y, "tur": t, **{k: d["7a%d/%s" % (i, k)].copy() for k in ("K", "c", "Yd")}, **{k: tuple(d["7a%d/%s/%d" % (i, k, q)].copy() for q in range(3)) for k in "ymvn"}} for i, (b, y, t) in enumerate(j["arsiv"])]
        self.denetim = {int(k[3:]): list(d[k]) for k in d if k.startswith("7d/")}
        self.pencere = list(d["7p"]) if "7p" in d else []
        self.golge = None
        if j["golge"]:
            p, y = ({k: d["7g/%s/%s" % (o, k)].copy() for k in YOL} for o in "py")
            o = q6.Adam6(q6.AYAR["hiz"]["yol"], p, YOL)
            o.m, o.v, o.n, o.t = d["7g/o/m"].copy(), d["7g/o/v"].copy(), d["7g/o/n"].copy(), j["golge"][1]
            self.golge = {"p": p, "y": y, "opt": o, "say": d["7g/say"].copy(), "bas": j["golge"][0]}
        return self

    def agirliktan_basla(self, tur):
        """Yalnız kayıtlı ağırlıklardan devam: iyileştirici, yeni tur bankası, ortalama sonuç ve stok her kolda aynı biçimde sıfırdan başlar."""
        self.tur = tur
        self.yaz("ağırlıktan başlatıldı")
        return self


# ───────────────────────── 4. BİR AŞAMA: BİR AĞ, BİR KÜME, BİR DENEY ─────────────────────────
def temiz_ag_denetle7(b):
    """Pakette yalnız öğrenilmiş ağırlıklar bulunabilir; düzeltici yol 2-6 birimdir (gerçek silme ara boyları da üretir)."""
    p = npz_oku(b)
    n = p["c"].size if "c" in p else 0
    if not 2 <= n <= 6:
        raise Durdur(f"Temiz ağ paketinde izinsiz birim sayısı {n}.")
    return q5.temiz_ag_denetle5(b, n)


q6.temiz_ag_denetle6 = temiz_ag_denetle7                     # TEST006'nın temiz okuyucusu aynen; yalnız izinli birim sayısı genişler


def cevrimici7(a, cpu, sinir):
    """Yaşarken gözlenenler; 'seçim doğru' yalnız dış ölçümdür. sinir: bölüm uçları (tur)."""
    K, ist = {k: np.stack(v) for k, v in a.kay.items()}, np.array(a.devre_ist, float)
    n0 = a.tur // 16 - len(ist)
    olum = np.array([z[0] for z in a.cevre.olum]) if a.cevre.olum else np.zeros(0)
    return {"bolum": [{"son_tur": u, "secim_dogru": pay(K["dogru"][b // 16 - n0:u // 16 - n0]), "taze_hata": round(float(ist[b // 16 - n0:u // 16 - n0, 0].mean()), 5), "dusuk_stok": pay(K["en_az"][b // 16 - n0:u // 16 - n0] <= q5.AYAR5["dusuk"]), "olumlu": pay(K["fark"][b // 16 - n0:u // 16 - n0] >= 0)} for b, u in zip(sinir, sinir[1:]) if u > b],
            "olum": int(a.say["olum"]), "butce": {**a.say, **a.mal, "tur": a.tur, "birim_tur": a.birim_tur, "ogrenen_sayi": int(a.opt.m.size), "son_birim": int(a.p["c"].size), "karar_carpimi": int(48 * (3 * 48 + 2 * a.p["c"].size)),
                                                    "gecici_sayi": int(a.B.kap * (3 * (q5.GENIS + 4) + 3) + (0 if a.Z is None else a.Z.kap * (3 * (q5.GENIS + 4) + 3)) + 3 * a.opt.m.size + 97 * 5 * len(a.arsiv))},
            "olay": [z for z in a.gunluk if z["olay"] != "denetim"], "denetim_sayisi": sum(z["olay"] == "denetim" for z in a.gunluk), "birim": {str(k): v for k, v in a.bilgi.items()}, "kimlik": a.kimlik, "egitim_cpu_s": round(cpu, 3)}


def oran(n, olcek):
    return max(16, n // olcek["oran"] // 16 * 16)


def asama_olc(g, ad, olcek):
    """g: doğrulanmış girdi kopyaları. Kapalı panel hiçbir öğrenme, büyüme, budama veya seçim kararına girmez."""
    t_, d, kume, asama = ad.split("_")
    t, (S, Y, sira) = int(t_), KUME7[kume]
    p0, eski = g["ag_C"], q5.eski_kayitlar(t, int(S[1:]), g["t1"], g["t2"], g["t4"])
    kayit = {"eski": eski, "t5": {k[2:]: v for k, v in g["t5"].items() if k.startswith("C_")}, "sira": int(Y[1:])}
    once, O = ag_ozeti(p0), Olcer7(t, d, olcek)
    yedek = lambda c: q6.eski_yedek(t, kayit, p0, c["hedef"] == "fark") if c["yedek"] != "yok" else None      # hedefler başlangıç kopyasında bir defa yazılır
    aglar, cik, ozel, gunluk, ogr = {"D0": p0}, {"kol": {}}, {}, {}, {}
    kisa = lambda w: {k: v for k, v in O.egri(w, True).items() if k != "onek"}
    kur = lambda kol, p=p0, s=sira, **k: Ogrenci7(p, KOL7[kol], t, d, s, yedek=yedek(KOL7[kol]), kol_ad=kol, **k)

    def bolumler(akis):
        return [{**b, **{}} if olcek["oran"] == 1 else {k: v[:oran(len(b["no"]) * 16, olcek) // 16] for k, v in b.items()} for b in (bolum7(t, sira, akis, i) for i in range(len(AKIS[akis])))]

    def yasat(a, isim, B, bas=0, devre=0, onceki=None, evre=None, son=None, nokta=NOKTA7, sonunda=None):
        """Bölümleri sırayla yaşat. Her bölümün 0 noktası, hiçbir güncelleme yapılmadan alınır."""
        e, cpu, sinir = onceki or [], 0.0, [a.tur - 16 * devre]
        nk = tuple(oran(n, olcek) if n else 0 for n in nokta)
        for i in range(bas, len(B) if son is None else son):
            c, x = [z for z in e if z["bolum"] == i], [0.0]

            def izle(n, w, i=i):
                q = time.process_time()
                e.append({"bolum": i, "tur": n, **kisa(w)})
                x[0] += time.process_time() - q
            a.simdi = i
            if devre and i == bas:
                a._devre, a._ilk = devre, a.tur - 16 * devre
            t0 = time.process_time()
            a.yasa(B[i], nk + (len(B[i]["no"]) * 16,), izle)
            cpu += time.process_time() - t0 - x[0]
            sinir.append(a.tur)
            aglar["%s@%s" % (isim, evre[i] if evre else "son")] = a.ag()
            if sonunda:
                sonunda(a, i)
        ogr[isim], gunluk[isim] = a, a.gunluk
        cik["kol"].setdefault(isim, {}).update({"egri": e, "cevrimici": cevrimici7(a, cpu, sinir)})
        return a

    if asama == "kur":                                       # TEST006'nın ilk 1024 turu yeniden yaşanır: bütün kararlar ve ağırlıklar aynı mı?
        b, es = q6.bolum_kur(t, 1, 0, "N", 1024), {}
        for k in ("KUCUK", "G", "BASTAN"):
            a = kur(k, s=1).yasa(b)
            w, h = a.ag(), {y: g["aday"][k + "/" + y] for y in HEPSI}
            boy = all(w[y].shape == h[y].shape for y in HEPSI)
            z = {"bayt_ayni": boy and all(w[y].tobytes() == h[y].tobytes() for y in HEPSI), "en_buyuk_fark": max(float(np.abs(w[y] - h[y]).max()) for y in HEPSI) if boy else None,
                 "karar_ayni": bool(np.array_equal(np.stack(a.kay["eylem"]), g["yasam006"][k + "/eylem"]) and np.array_equal(np.stack(a.kay["fark"]), g["yasam006"][k + "/fark"])), "acilis": [x["tur"] for x in a.acilis]}
            z["kabul"] = bool(boy and z["karar_ayni"] and z["en_buyuk_fark"] <= KURAL7["yeniden_kurma"])
            es[k] = z
            if not z["kabul"]:
                break                                        # biri bile tutmazsa bütün kollar ağırlıktan başlar
            ozel["devam_%s" % k] = a.durum()
        cik["yeniden_kurma"] = es
        if not all(z["kabul"] for z in es.values()):
            ozel.clear()
        return {"birimler/%s.json" % ad: guzel(cik), **{"ozel/%s_%s.npz" % (k, ad): npz_bayt(v) for k, v in ozel.items()}}
    if asama == "uzun":
        n = oran(UZUN, olcek)
        b = q6.bolum_kur(t, 1, 10, "N", n)
        aday = {k: {x: (g["aday"][k + "/" + x] if k != "HEPSI" else g["durum_FIFO"]["y/" + x]) for x in HEPSI} for k in UZUN_KOL}
        for k in UZUN_KOL:
            if olcek["kesintisiz"]:
                a = kur(k, s=1).yukle(g["durum_FIFO"] if k == "HEPSI" else g["devam_" + k])
            else:                                            # tavan dolu olduğu için G ve baştan büyük bundan sonra aynı mimaridir
                a = Ogrenci7(aday[k], {**KOL7[k], "ek_birim": 0, "buyume": None, "kural": None}, t, d, 1, yedek=yedek(KOL7[k]), kol_ad=k).agirliktan_basla(1024)
            aglar[k + "@1024"] = aday[k]
            e, orta = [], oran(1024, olcek)

            def izle(m, w, k=k):
                e.append({"bolum": 0, "tur": m, **kisa(w)})
                if m == orta:
                    aglar[k + "@2048"] = w
            t0, ilk = time.process_time(), a.tur
            a.yasa(b, tuple(oran(m, olcek) if m else 0 for m in UZUN_NOKTA) + (n,), izle)
            aglar[k + "@4096"] = a.ag()
            ogr[k], gunluk[k] = a, a.gunluk
            cik["kol"][k] = {"egri": e, "cevrimici": cevrimici7(a, time.process_time() - t0, [ilk + i * n // 3 // 16 * 16 for i in range(3)] + [a.tur])}
        cik["devam"] = "kesintisiz" if olcek["kesintisiz"] else "ağırlıktan"
    if asama in ("degisen", "kalici", "pay"):
        B = bolumler("donus")
        for k in KOLLAR7[kume][asama]:
            sakla = {}

            def sonunda(a, i, k=k, sakla=sakla):
                if i in (1, 3) and k in ("G", "BASTAN"):
                    sakla[EVRE[i]] = birim_kesimi(a, O)
                if i == 2 and k == "HEPSI" and kume == "A":
                    sakla["durum"] = a.durum()
            yasat(kur(k), k, B, evre=EVRE, son=2 if k in KISA else None, sonunda=sonunda)
            if "N1" in sakla:
                cik["kol"][k]["kesim"] = {z: v for z, v in sakla.items() if z != "durum"}
            if "durum" in sakla:                             # N'ye ikinci geçiş: banka açık (ana kol), banka boş, yalnız kalıcı ağırlık
                kis = [B[3] if olcek["oran"] > 1 else {x: v[:16] for x, v in B[3].items()}]
                a = kur(k).yukle(sakla["durum"])
                a.c, a.Z, a.B = dict(KOL7["KAPALI"]), None, q6.Banka(KOL7["KAPALI"]["kap"])
                yasat(a, "HEPSI_bos", kis, evre=("N2b",))
                a = Ogrenci7(npz_oku(npz_bayt(aglar["HEPSI@O2"])), KOL7["KAPALI"], t, d, sira, kol_ad="temiz")
                yasat(a, "HEPSI_temiz", kis, evre=("N2b",))
    if asama == "budama":
        B, kes = bolumler("donus"), {}

        def sonunda(a, i):
            if i in (1, 3):
                kes.setdefault(a.ad, {})[EVRE[i]] = birim_kesimi(a, O)
        yasat(kur("Y"), "Y", B, evre=EVRE, sonunda=sonunda)
        a, fark, kar = kur("YB"), {}, []

        def dis(a, secilen, uygun):                          # aynı anlık kopyadan kardeşler: hangi birim çıksa ne olurdu? Seçimi etkilemez.
            if not fark:
                fark.update(durum=a.durum(), bolum=a.simdi, tur=a.tur)
            w = a.ag()
            kar.append({"tur": a.tur, "secilen": secilen, "once": kisa(w), "kardes": {str(b): kisa(yoldan_cikar(w, a.kimlik.index(b))) for b in a.kimlik if b >= 2}})
        a.budama_izle = dis
        yasat(a, "YB", B, evre=EVRE, sonunda=sonunda)
        cik["kol"]["YB"]["kardes"] = kar
        if "YR" in KOLLAR7[kume][asama]:
            if fark:                                         # YB ile bütün geçmiş ortaktır; ayrılık ilk silmede başlar
                zaman = [z["tur"] for z in a.gunluk if z["olay"] == "çıkarıldı"]
                r = kur("YR", zaman=zaman).yukle(fark["durum"])
                ek = [b for b in r.kimlik if b >= 2]
                r.cikar(int(r.r["budama"].choice(ek)), "rastgele")
                ilk = sum(len(B[i]["no"]) for i in range(fark["bolum"])) * 16
                yasat(r, "YR", B, bas=fark["bolum"], devre=(fark["tur"] - ilk) // 16, onceki=[dict(z) for z in cik["kol"]["YB"]["egri"] if z["bolum"] < fark["bolum"] or (z["bolum"] == fark["bolum"] and z["tur"] < fark["tur"] - ilk + 1)], evre=EVRE, sonunda=sonunda)
                for i in range(fark["bolum"]):
                    aglar["YR@" + EVRE[i]] = aglar["YB@" + EVRE[i]]
                cik["kol"]["YR"]["ayrilma_tur"] = fark["tur"]
            else:
                cik["yr_yok"] = "YB hiçbir birimi silmedi; rastgele eş koşulmadı."
        for k, v in kes.items():
            cik["kol"][k]["kesim"] = v
    if asama == "sabit":
        for akis in ("sabit", "gurultu"):
            B = bolumler(akis)
            for k in KOLLAR7[kume][asama]:
                if akis == "gurultu" and k.startswith("BASTAN"):
                    continue
                yasat(kur(k), "%s|%s" % (k, akis), B)
    if ag_ozeti(p0) != once:
        raise Durdur("Öğrenme ana kopyayı değiştirdi.")
    n = len(O.D)
    f = q6.temiz_kos6(aglar, np.concatenate([O.D, q6.genis6(O.Do)]), np.concatenate([O.U, O.Uo]))
    cik["olc"], ayni, on = {}, {}, None
    if "onceki" in g:                                        # uzun kollarda sıfır noktası TEST006'nın 1024. turu
        on = g["onceki"]
    for k, p in aglar.items():                               # ana ölçüm: yalnız ağırlık dosyasından açılan yeni süreç
        ic = np.concatenate([tara(p, O.D[O.egri_yer], O.U[O.egri_yer]), tara(p, O.Do[O.egri_o], O.Uo[O.egri_o])])
        ayni[k] = bool(np.array_equal(ic > 0, f[k][np.r_[O.egri_yer, n + O.egri_o]] > 0))
        cik["olc"][k] = {**O.puanla(f[k][:n], f[k][n:]), "aliskanlik": O.aliskanlik(f[k][n:], f["D0"][n:]), "ag_sha256": ag_ozeti(p), "birim": int(p["c"].size)}
    if on and all(olcek[k] == q6.OLCEK[k] for k in ("grup", "devam", "uzak", "bolum", "en_cok")):
        cik["test006_ile_ayni"] = {k: all(json.loads(json.dumps(cik["olc"][k + "@1024"][x])) == on[k][x] for x in ("N", "O", "t4", "yasam_N", "yasam_O")) for k in UZUN_KOL}
    cik["temiz_karar_ayni"] = ayni
    cik["ilk_devre_ayni"] = len({np.stack(a.kay["eylem"])[0].tobytes() for k, a in ogr.items() if "|" not in k and k not in ("HEPSI_bos", "HEPSI_temiz") and asama != "uzun"}) <= 1
    try:
        import resource
        cik["tepe_bellek_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    except ImportError:
        cik["tepe_bellek_mb"] = None
    sec = [k for k in aglar if k != "D0" and k.endswith(("@N1", "@N2", "@4096"))]
    return {"birimler/%s.json" % ad: guzel(cik), "gunluk/%s.json" % ad: guzel(gunluk), "ozel/adaylar_%s.npz" % ad: npz_bayt({"%s/%s" % (k, a): v for k in sec for a, v in aglar[k].items()}),
            "ozel/yasam_%s.npz" % ad: npz_bayt({"%s/%s" % (k, a): np.stack(v) for k, o in ogr.items() for a, v in o.kay.items()}),
            **{"ozel/son_durum_%s_%s.npz" % (k, ad): npz_bayt(ogr[k].durum()) for k in ("HEPSI", "YB") if k in ogr and asama in ("kalici", "budama", "uzun")}}


def birim_calis7(is_dizini, ad):
    """Ayrı süreç: yalnız doğrulanmış girdi kopyalarını okur, çıktıyı geçici klasöre yazar. Drive'ı görmez."""
    y = Path(is_dizini)
    t, d, kume, asama = ad.split("_")
    S, Y, _ = KUME7[kume]
    oku = lambda a: npz_oku((y / (a + ".npz")).read_bytes())
    olcek = json.loads((y / "ayar.json").read_text("utf-8"))
    g = {"ag_C": oku("ag_%s_%s_%s_%s" % (t, d, S, Y)), "t1": oku("t1_%s_%s" % (t, d)), "t2": oku("t2_%s_%s" % (t, d)), "t4": oku("t4_%s_%s_%s" % (t, d, S)), "t5": oku("t5_%s_%s_%s_%s" % (t, d, S, Y))}
    if asama in ("kur", "uzun"):
        g["aday"], g["yasam006"] = oku("aday_%s_%s" % (t, d)), oku("yasam006_%s_%s" % (t, d))
    if asama == "uzun":
        olcek["kesintisiz"] = json.loads((y / "devam_yolu.json").read_text("utf-8"))["kesintisiz"]
        g["durum_FIFO"], g["onceki"] = oku("durum_%s_%s" % (t, d)), json.loads((y / ("onceki_%s_%s.json" % (t, d))).read_text("utf-8"))
        if olcek["kesintisiz"]:
            g.update({"devam_" + k: oku("devam_%s_%s_%s" % (k, t, d)) for k in ("KUCUK", "G", "BASTAN")})
    c = io.BytesIO()
    np.savez(c, **{k: np.frombuffer(v, np.uint8) for k, v in asama_olc(g, ad, olcek).items()})
    ortak.guvenli_yaz(y / (ad + ".cikti"), c.getvalue(), True)


def asama_adlari():
    """Önce yeniden kurma denemesi: uzun eğitimin nasıl başlayacağına bütün öğrenciler için birlikte karar verilir."""
    return ["%d_%s_%s_%s" % (t, d, k, a) for k, aa in ASAMA7.items() for a in aa for t in TOHUMLAR for d in DUNYALAR]


# ───────────────────────── 5. ÖNCEDEN SABİT KARAR KURALLARI ─────────────────────────
HUKUM7 = {"OLUMLU": "olumlu", "OLUMSUZ": "olumsuz", "BELIRSIZ": "BELİRSİZ", "GECERSIZ": "GEÇERSİZ", "GOSTERILMEDI": "üstünlük gösterilmedi", "SILME_YOK": "güvenle silinecek birim bulunmadı"}
AGLAR = ["%d_%s" % (t, d) for t in TOHUMLAR for d in DUNYALAR]
T_KRITIK = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571}
n6, n8, o6 = (lambda e: yuzde(e["N"]["6"]["dogru"])), (lambda e: yuzde(e["N"]["8"]["dogru"])), (lambda e: yuzde(e["O"]["6"]))
yN, yO, e1, e4 = (lambda e: e["yasam_N"]["ortalama_tur"]), (lambda e: e["yasam_O"]["ortalama_tur"]), (lambda e: e["t4"]["eski"][0]), (lambda e: yuzde(e["t4"]["6"]))


def topla(B):
    """birim JSON'larını (küme, ağ) -> {olc, kol, ...} biçiminde birleştirir."""
    o = {}
    for ad, b in B.items():
        t, d, kume, asama = ad.split("_")
        z = o.setdefault((kume, t + "_" + d), {"olc": {}, "kol": {}})
        for k in ("olc", "kol"):
            if k == "olc" or asama != "uzun":                # uzun eğitimin kolları z["uzun"]["kol"] içinde ayrı durur; dönüşlü akışla karışmaz
                z[k].update({a: v for a, v in b.get(k, {}).items() if a not in z[k]})
        z[asama] = b
    return o


def es_fark(M, a, b, f, kume):
    """Eşlenmiş öğrenci farkları. Aralık, ağlar arası değişkenlikten t dağılımıyla hesaplanır; önek seçimi ayrıca örneklenmez."""
    x = [(g, f(M[k, g]["olc"][a]) - f(M[k, g]["olc"][b])) for k in kume for g in AGLAR if (k, g) in M and a in M[k, g]["olc"] and b in M[k, g]["olc"]]
    if len(x) < len(kume) * len(AGLAR):
        return None
    v = np.array([q for _, q in x])
    if len(kume) > 1:                                        # aynı kökenin iki kümesi bağımsız ağ sayılmaz: önce ağ içinde ortalanır
        v = np.array([np.mean([q for g, q in x if g == h]) for h in AGLAR])
    h = T_KRITIK[len(v) - 1] * v.std(ddof=1) / np.sqrt(len(v)) if len(v) > 1 else float("inf")
    return {"fark": round(float(v.mean()), 4), "aralik95": [round(float(v.mean() - h), 4), round(float(v.mean() + h), 4)] if np.isfinite(h) else None, "ag": {"%s" % g: round(float(q), 4) for g, q in x} if len(kume) == 1 else [round(float(q), 4) for q in v],
            "koken": {str(t): round(float(np.mean([q for g, q in x if g.startswith("%d_" % t)])), 4) for t in TOHUMLAR}}


def ort(M, k, f, kume):
    return float(np.mean([f(M[z, g]["olc"][k]) for z in kume for g in AGLAR]))


def hukumler7(B, adlar):
    """Her alt soru ayrı hüküm alır. Tarama (A) ve doğrulama (B) kümeleri ayrı sınanır: ikisi de geçerse OLUMLU, ikisi de geçmezse OLUMSUZ, biri geçerse BELIRSIZ."""
    M, K, H = topla(B), KURAL7, {}
    if set(adlar) - set(B):
        return {k: {"hukum": "BELIRSIZ", "neden": "Eksik aşama var."} for k in ("yetisme", "secici", "gurultu", "budama", "secim", "koruma_O", "koruma_N", "hedef", "pay", "pay_O")} | {"gecerli": False}
    gecerli = all(all(b.get("temiz_karar_ayni", {"x": True}).values()) and b.get("ilk_devre_ayni", True) and all(b.get("test006_ile_ayni", {"x": True}).values()) for b in B.values()) and all(
        z.get("karar_ayni", True) and z.get("geri_takinca_ayni", True) for b in B.values() for e in b["kol"].values() for z in e["cevrimici"]["olay"])
    bitir = lambda h: {**h, "hukum": h["hukum"] if gecerli else "GECERSIZ"}
    iki = lambda f: (lambda a, b: "OLUMLU" if a and b else "BELIRSIZ" if a or b else "OLUMSUZ")(f("A"), f("B"))
    F = lambda a, b, f, *k: es_fark(M, a, b, f, k)

    # I. yetişme
    f = {n: {t: F("G@" + t, "BASTAN@" + t, g, "A") for t in ("1024", "2048", "4096")} for n, g in (("N6", n6), ("yasam_N", yN))}
    s, y = f["N6"]["4096"], f["yasam_N"]["4096"]
    nokta = s["fark"] >= -K["yetisme_puan"] and y["fark"] >= -K["yetisme_tur"]
    dar = s["aralik95"] is not None and s["aralik95"][0] >= -K["yetisme_puan"] and y["aralik95"][0] >= -K["yetisme_tur"]
    son = {}
    for k in UZUN_KOL:
        e = [M["A", g]["uzun"]["kol"][k]["egri"] for g in AGLAR]
        son[k] = {str(h): [next((z["tur"] for z in x if yuzde(z["N6"]) >= h), None) for x in e] for h in K["hedef"]}
    e6 = lambda k, h: float(np.mean([yuzde(next(x for x in M["A", g]["uzun"]["kol"][k]["egri"] if x["tur"] == h)["N6"]) for g in AGLAR]))
    tt = sorted({x["tur"] for x in M["A", AGLAR[0]]["uzun"]["kol"]["G"]["egri"]})
    H["yetisme"] = bitir({"son_1024_degisim": {k: round(e6(k, tt[-1]) - e6(k, tt[-2]), 4) for k in UZUN_KOL}, "hukum": "OLUMSUZ" if not nokta else "OLUMLU" if dar else "BELIRSIZ", "fark": f, "devam": B[next(a for a in adlar if a.endswith("_uzun"))]["devam"],
                          "duzey": {n: {k: {t: ort(M, k + "@" + t, g, "A") for t in ("1024", "2048", "4096")} for k in UZUN_KOL} for n, g in (("N4", lambda e: yuzde(e["N"]["4"]["dogru"])), ("N6", n6), ("N7", lambda e: yuzde(e["N"]["7"]["dogru"])), ("N8", n8), ("O6", o6), ("yasam_N", yN), ("yasam_O", yO), ("TEST004", e4))},
                          "eski_en_dusuk": {k: {t: min(e1(M["A", g]["olc"][k + "@" + t]) for g in AGLAR) for t in ("1024", "4096")} for k in UZUN_KOL}, "hedef_tur": son})

    # II. seçici büyüme
    ac = lambda k, akis, kume: [[z["tur"] for z in M[kume, g]["kol"]["%s|%s" % (k, akis)]["cevrimici"]["olay"] if z["olay"] == "açıldı"] for g in AGLAR]
    acan = lambda k, akis, kume: sum(len(x) > 0 for x in ac(k, akis, kume))
    nf = {k: F("Y@N1", "G@N1", n6, k) for k in "AB"}
    for ad, akis in (("secici", "sabit"), ("gurultu", "gurultu")):
        t = {k: sum(acan(k, akis, z) for z in "AB") for k in ("G", "Y")}
        az, iyi = t["Y"] < t["G"], [nf[z]["fark"] >= -K["secici_puan"] for z in "AB"]
        H[ad] = bitir({"hukum": "BELIRSIZ" if not t["G"] and not t["Y"] else "OLUMSUZ" if not az or not any(iyi) else "OLUMLU" if all(iyi) else "BELIRSIZ", "acan_ag": {**{k: {z: acan(k, akis, z) for z in "AB"} for k in ("G", "Y")}, "YS": {"A": acan("YS", akis, "A")}}, "toplam_ag": len(AGLAR), "acilis": {k: {z: ac(k, akis, z) for z in "AB"} for k in ("G", "Y")}, "N_fark": nf})
    ilk = lambda k, kume: [next((z["tur"] - 256 for z in M[kume, g]["kol"][k]["cevrimici"]["olay"] if z["olay"] == "açıldı" and z["tur"] > 256), None) for g in AGLAR]
    H["secici"]["N_gecikme"] = {k: {z: ilk(k, z) for z in "AB" if k != "YS" or z == "A"} for k in ("G", "Y", "YS")}
    H["secici"]["golgesiz"] = F("YS@N1", "Y@N1", n6, "A")

    # III. budama
    bt = lambda k, g, z: M[z, g]["kol"][k]["cevrimici"]["butce"]["birim_tur"]
    ol = lambda k, g, z, a: [x for x in M[z, g]["kol"].get(k, {"cevrimici": {"olay": []}})["cevrimici"]["olay"] if x["olay"] == a]
    d = {z: {**{"%s_%s" % (n, e): F("YB@" + e, "Y@" + e, g, z) for n, g in (("N6", n6), ("O6", o6), ("yasam_N", yN), ("yasam_O", yO)) for e in ("N1", "O2", "N2")}, "oran": float(np.mean([bt("YB", g, z) for g in AGLAR]) / np.mean([bt("Y", g, z) for g in AGLAR]))} for z in "AB"}

    def bud(z):
        q = d[z]
        return bool(q["oran"] <= K["budama_oran"] and q["N6_N1"]["fark"] >= -K["budama_puan"] and q["N6_N2"]["fark"] >= -K["budama_puan"] and q["O6_O2"]["fark"] >= -K["budama_puan"] and q["yasam_N_N2"]["fark"] >= -K["budama_tur"] and q["yasam_O_O2"]["fark"] >= -K["budama_tur"])
    sil = {z: [len(ol("YB", g, z, "çıkarıldı")) for g in AGLAR] for z in "AB"}
    H["budama"] = bitir({"hukum": iki(bud) if sum(map(sum, sil.values())) else "SILME_YOK", "fark": d, "silinen": sil, "geri_alinan": {z: [len(ol("YB", g, z, "geri alındı")) for g in AGLAR] for z in "AB"}})
    kar = [k for z in "AB" for g in AGLAR for k in M[z, g]["kol"]["YB"].get("kardes", [])]
    iy = [(yuzde(k["kardes"][str(k["secilen"])]["N6"]) - np.mean([yuzde(v["N6"]) for v in k["kardes"].values()]), yuzde(k["kardes"][str(k["secilen"])]["O6"]) - np.mean([yuzde(v["O6"]) for v in k["kardes"].values()])) for k in kar if len(k["kardes"]) > 1]
    yr = [g for g in AGLAR if "YR" in M["A", g]["kol"]]
    rf = {n: float(np.mean([f(M["A", g]["olc"]["YB@N2"]) - f(M["A", g]["olc"]["YR@N2"]) for g in yr])) if yr else None for n, f in (("N6", n6), ("O6", o6), ("yasam_N", yN))}
    H["secim"] = bitir({"hukum": "GOSTERILMEDI" if not yr or rf["N6"] < K["secim_puan"] or sum(np.mean([n6(M["A", g]["olc"]["YB@N2"]) - n6(M["A", g]["olc"]["YR@N2"]) for g in yr if g.startswith("%d_" % t)] or [0]) > 0 for t in TOHUMLAR) < 2 else "OLUMLU", "rastgeleden_fark": rf, "ag": len(yr), "kardes_sayisi": len(iy), "kardes_N6": float(np.mean([x for x, _ in iy])) if iy else None, "kardes_O6": float(np.mean([x for _, x in iy])) if iy else None})

    # IV. kalıcı öğrenme
    def koruma(k, kumeler, once, sonra, f, y, oran=True):
        o = {}
        for z in kumeler:
            a, b = F("%s@%s" % (k, sonra), once if once == "D0" else "%s@%s" % (k, once), f, z), F("%s@%s" % (k, sonra), once if once == "D0" else "%s@%s" % (k, once), y, z)
            es = min(e1(M[z, g]["olc"]["%s@%s" % (k, sonra)]) for g in AGLAR)
            o[z] = {"puan": a, "tur": b, "eski_en_dusuk": es, "gecti": bool(a["fark"] >= -K["koruma_puan"] and b["fark"] >= -K["koruma_tur"] and es >= K["eski_en_az"])}
        return o
    say = lambda o: "OLUMLU" if all(x["gecti"] for x in o.values()) else "BELIRSIZ" if any(x["gecti"] for x in o.values()) else "OLUMSUZ"
    for ad, k in (("koruma", "HEPSI"), ("pay", "PAY")):
        a, b = koruma(k, "AB", "D0", "N1", o6, yO), koruma(k, "AB", "N1", "O2", n6, yN)
        H[ad + "_O" if ad == "koruma" else "pay_O"] = bitir({"hukum": say(a), "kume": a})
        H[ad + "_N" if ad == "koruma" else "pay_N"] = bitir({"hukum": say(b), "kume": b})
    ihlal = []
    for z in "AB":
        for g in AGLAR:
            L = M[z, g]["olc"]
            for k in ("HEPSI", "PAY"):
                ad = "%s %s %s" % (g.replace("_", "-"), z, k)
                for m, x, y_ in (("O 6 ara, N'den sonra", o6(L[k + "@N1"]) - o6(L["D0"]), -3), ("N 6 ara, O'dan sonra", n6(L[k + "@O2"]) - n6(L[k + "@N1"]), -3), ("O yaşamı, N'den sonra", yO(L[k + "@N1"]) - yO(L["D0"]), -5), ("N yaşamı, O'dan sonra", yN(L[k + "@O2"]) - yN(L[k + "@N1"]), -5), ("TEST004 6 ara, sonda", e4(L[k + "@N2"]) - e4(L["D0"]), -3)):
                    if x < y_:
                        ihlal.append("%s: %s %.1f" % (ad, m, x))
                for e in ("N1", "O2", "N2"):
                    if e1(L["%s@%s" % (k, e)]) < K["eski_en_az"]:
                        ihlal.append("%s: TEST001 %s sonunda %d/64" % (ad, e, e1(L["%s@%s" % (k, e)])))
    H["koruma_O"]["ihlaller"] = ihlal
    s1 = F("HEPSI@N2", "SONUC@N2", o6, "A")
    H["hedef"] = bitir({"hukum": "OLUMLU" if s1["fark"] >= K["koruma_puan"] and sum(v > 0 for v in s1["koken"].values()) >= min(2, len(TOHUMLAR)) else "OLUMSUZ", "O6": s1, "N6": F("HEPSI@N2", "SONUC@N2", n6, "A"), "kapali_O6": F("HEPSI@N2", "KAPALI@N2", o6, "A")})
    kay = {z: F("PAY@O2", "HEPSI@O2", n6, z) for z in "AB"}
    H["pay"] = bitir({"hukum": iki(lambda z: kay[z]["fark"] >= K["pay_puan"] and H["pay_O"]["kume"][z]["gecti"]), "N6_O2_fark": kay, "N6_N1_fark": {z: F("PAY@N1", "HEPSI@N1", n6, z) for z in "AB"}})

    def topar(k, g, z, bol):                                 # N'ye ikinci geçişte eski N1 düzeyinin 3 puan altına kaç turda dönülür?
        q = M[z, g]["kol"]
        e, ana = q[k]["egri"], q["HEPSI" if k.startswith("HEPSI") else k]["egri"]
        h = [x for x in ana if x["bolum"] == 1][-1]
        return next((x["tur"] for x in sorted((x for x in e if x["bolum"] == bol), key=lambda x: x["tur"]) if yuzde(x["N6"]) >= yuzde(h["N6"]) - K["koruma_puan"]), None)
    H["koruma_N"]["toparlanma"] = {"HEPSI": {z: [topar("HEPSI", g, z, 3) for g in AGLAR] for z in "AB"}, "PAY": {z: [topar("PAY", g, z, 3) for g in AGLAR] for z in "AB"}, **{k: {"A": [topar(k, g, "A", 0) for g in AGLAR]} for k in ("HEPSI_bos", "HEPSI_temiz")}}
    H["gecerli"] = gecerli
    return H


# ───────────────────────── 6. SALT OKUNUR KAYNAKLAR VE BAŞLANGIÇ ─────────────────────────
def kaynak_yolu7(kok, ad):
    return Path(kok) / ad / "gercek" / KAYNAKLAR[ad][0] / KAYNAKLAR[ad][1]


GOMULU = ("QHM_TEST006_CPU.py", "QHM_TEST005_CPU.py", "qhm_ortak.py")
UZUN_KAYNAK = {"KUCUK": "bag", "G": "bag", "BASTAN": "bag", "HEPSI": "ani"}


def baslangic_denetimi7(K):
    """1) TEST005'in 48 ağı kendi sayılarını yeniden verir (TEST006'nın denetimi). 2) TEST006'nın 1024. tur adayları TEST006.json'daki ham sayıları verir.
    3) Eski pay gerçekten 96 kayıt ve güncelleme başına 8 sunumdur; hedefleri başlangıç kopyasının karar farkıdır."""
    T6, n, burasi = K["TEST006"], [], Path(__file__).resolve().parent
    for a in GOMULU:
        if T6.oku("kod/" + a) != (burasi / a).read_bytes():
            raise Durdur("Gömülü %s, TEST006 arşivindeki kodla aynı değil." % a)
    if T6.ozet["TEST006.json"] != OZET["TEST006.json"] or T6.ozet["kod/QHM_TEST006_CPU.py"] != OZET["kod/QHM_TEST006_CPU.py"]:
        raise Durdur("TEST006 kod veya sonuç özeti beklenenden farklı.")
    b5 = q6.baslangic_denetimi6(K)
    n += ["TEST005 " + x for x in b5["uyusmazlik"]]
    t6, o, onceki = json.loads(T6.oku("TEST006.json"))["birimler"], {}, {}
    for t in TOHUMLAR:
        for d in DUNYALAR:
            u, O = "%d_%s" % (t, d), Olcer7(t, d, q6.OLCEK)
            a, z = npz_oku(T6.oku("ozel/adaylar_%s_Z1_bag.npz" % u)), npz_oku(T6.oku("ozel/durum_FIFO_%s_Z1_ani.npz" % u))
            j = json.loads(z["json"].tobytes().decode())
            if len(z["z/no"]) != 96 or j["say"]["eski_sunum"] != 8 * j["say"]["guncelleme"] or j["tur"] != 1024 or not (z["z/bagli"] == 1).all():
                n.append("%s: eski pay 96 kayıt ve 8 sunum değil" % u)
            kayit = eski_kayit(K, t, d, "S1", "Y1")
            m0 = q6.eski_yedek(t, kayit, npz_oku(K["TEST005"].oku("temiz_ag/%s_S1_Y1_C.npz" % u)), True).a["m0"]
            fark = float(np.abs(m0 - z["z/m0"]).max())
            if fark > 1e-3:
                n.append("%s: eski hedefler yeniden kurulamadı (%.2g)" % (u, fark))
            onceki[u] = {}
            for k in UZUN_KOL:
                p = {x: z["y/" + x] if k == "HEPSI" else a[k + "/" + x] for x in HEPSI}
                e = t6["%s_Z1_%s" % (u, UZUN_KAYNAK[k])]["kol"]["FIFO" if k == "HEPSI" else k]["olc"]
                m = json.loads(json.dumps(O.hepsi(p)))
                n += ["%s %s %s: TEST006 kaydından farklı" % (u, k, x) for x in ("N", "O", "t4", "yasam_N", "yasam_O") if m[x] != e[x]]
                onceki[u][k] = {x: e[x] for x in ("N", "O", "t4", "yasam_N", "yasam_O")}
                o["%s_%s" % (u, k)] = {"N6": m["N"]["6"]["dogru"], "O6": m["O"]["6"], "eski": m["t4"]["eski"], "yasam_N": m["yasam_N"]["ortalama_tur"], "birim": int(p["c"].size)}
    ac = [[x["tur"] for x in b["kol"]["G"]["cevrimici"]["acilis"]] for ad, b in sorted(t6.items()) if ad.endswith("_bag")]
    return {"test005": {"ag": len(b5["ag"]), "olay_eslemesi": b5["olay_eslemesi"]}, "aday_1024": o, "G_acilis_TEST006": ac, "uyusmazlik": n, "onceki": onceki,
            "not": "A kümesinin başlangıcı TEST005 S1/Y1 C, B kümesininki S2/Y2 C kopyasıdır. Uzun eğitim TEST006 Z1 (S1/Y1, birinci sıra) 1024. turundan sürer. Hepsi üç eğitim kökeninden gelir."}


def eski_kayit(K, t, d, S, Y):
    oku = lambda T, a: npz_oku(K[T].oku("ozel/%s.npz" % a))
    return {"eski": q5.eski_kayitlar(t, int(S[1:]), oku("TEST002", "eski_yasam_%d_%s" % (t, d)), oku("TEST002", "yasam_%d_%s" % (t, d)), oku("TEST004", "yasam_kaydi_%d_%s_%s" % (t, d, S))),
            "t5": {k[2:]: v for k, v in oku("TEST005", "yasam_kaydi_%d_%s_%s_%s" % (t, d, S, Y)).items() if k.startswith("C_")}, "sira": int(Y[1:])}


def akis_denetimi7(olcek):
    """Bütün akışlar yalnız eğitim öneklerinden; kapalı paneller kapalı öneklerden; ortam veya evre numarası gözlemde yok."""
    o, b = {}, bolme()
    for kume, (_, _, sira) in KUME7.items():
        for akis in AKIS:
            for i, (ortam, _) in enumerate(AKIS[akis]):
                x = bolum7(431, sira, akis, i)
                ad = "%s_%s_%d" % (kume, akis, i)
                o[ad + "_yalniz_egitim"] = bool(np.isin(x["no"] // 4 ** (x["L"] - 4), b["egitim"]).all())
                o[ad + "_gozlem"] = bool(np.isin(np.unique(x["D"]), np.arange(-1, 8)).all() and x["D"].shape[-1] == q5.GENIS)
                x2 = bolum7(431, sira, akis, i)
                o[ad + "_ayni_tohum"] = bool(np.array_equal(x["D"], x2["D"]) and np.array_equal(x["u"], x2["u"]))
    u = np.linspace(0, 1, 100001)[:-1]
    g = gurultu({"u": u})["u"]
    o["gurultu_0.65_0.35"] = bool(abs((g < .8).mean() - .65) < 1e-4 and abs((g < .2).mean() - .35) < 1e-4)
    o["olaylar_farkli"] = len({sha(bolum7(431, s, a, i)["D"].astype("<i8").tobytes()) for _, _, s in KUME7.values() for a in AKIS for i in range(len(AKIS[a]))}) == 2 * sum(map(len, AKIS.values()))
    if not all(o.values()):
        raise Durdur("Akış denetimi geçmedi: %s" % [k for k, v in o.items() if not v])
    return {"denetim": o, "test006_gorev": q6.cakisma_denetimi6(q6.OLCEK)["adet"], "akis": AKIS, "gorunen": "Öğrenci yalnız işaretleri, kendi eylemini, üç karar sonrasındaki tek stok sonucunu ve kendi geçmişini görür. Evre, dünya, gürültü düzeyi, doğru kapı ve kapalı panel verilmez."}


def kimlikler7(olcek):
    b = Path(__file__).resolve().parent
    d = sha(guzel({"kod": {a: sha((b / a).read_bytes()) for a in (Path(__file__).name,) + GOMULU}, "plan": sha(PLAN_METNI.encode()), "kaynak": KAYNAKLAR, "tohumlar": list(TOHUMLAR), "kume": KUME7, "akis": AKIS, "olcek": olcek, "ayar": AYAR7, "kol": KOL7, "kollar": KOLLAR7, "kural": KURAL7, "sema": SEMA}))[:16]
    return d, "K0001-" + sha(guzel({"deney": d, **ortak.ortam_ozeti()}))[:8]


# ───────────────────────── 7. TABLOLAR VE EĞRİLER ─────────────────────────
def tablolar7(s):
    y, a, e, c, o, bk, h = (lambda p: round(yuzde(p), 4) if p[1] else ""), [], [], [], [], [], []
    for ad, r in s["birimler"].items():
        u = ad.split("_")
        for k, x in r.get("olc", {}).items():
            z = u + k.split("@") + ([""] if "@" not in k else []) + [x["birim"]]
            a.append(z + [y(x["N"][l]["dogru"]) for l in "4678"] + [y(x["O"][l]) for l in "4678"] + [x["t4"]["eski"][0]] + [y(x["t4"][l]) for l in "45678"] + [y(x["aliskanlik"]["yanlis_kalan"]), y(x["aliskanlik"]["dogru_kalan"])])
            o += [z + [m, v["ortalama_tur"], *v["tamamlayan"], v["susuzluktan_olen"], v["acliktan_olen"], y(v["dusuk_stokta"])] for m in ("yasam_N", "yasam_O") for v in [x[m]]]
        for k, x in r["kol"].items():
            e += [u + [k, z["bolum"], z["tur"], y(z["N6"]), y(z["O6"])] for z in x["egri"]]
            v = x["cevrimici"]
            w = v["butce"]
            c.append(u + [k, w["tur"], 3 * w["tur"], w["guncelleme"], w["yeni_sunum"], w["eski_sunum"], w["ileri_dizi"], w["golge_ileri"], w["golge_guncelleme"], w["denetim_ileri"], w["birim_tur"], w["ogrenen_sayi"], w["son_birim"], w["gecici_sayi"], w["arsiv_en_cok"], w["arsiv_sayi_tur"], v["olum"], v["egitim_cpu_s"]])
            bk += [u + [k, z["tur"], z["olay"], " ".join(map(str, z.get("birim", []))), z.get("kanit", ""), z.get("hata", ""), z.get("duzensizlik", ""), z.get("neden", ""), z.get("degisen", ""), z.get("eski_donen", ""), z.get("karar_ayni", z.get("geri_takinca_ayni", ""))] for z in v["olay"]]
            for ev, q in x.get("kesim", {}).items():
                h += [u + [k, ev, b, v["birim"].get(b, {}).get("tur", ""), v["birim"].get(b, {}).get("neden", ""), round(yuzde(q["tam"]["N6"]) - yuzde(w_["N6"]), 4), round(yuzde(q["tam"]["O6"]) - yuzde(w_["O6"]), 4), w_["TEST001_degisen"]] for b, w_ in q["kesik"].items()]
    g = ["koken", "dunya", "kume", "asama"]
    return {"dogruluk.csv": csv_bayt(g + ["kol", "an", "birim"] + ["N%s" % l for l in "4678"] + ["O%s" % l for l in "4678"] + ["TEST001_64"] + ["TEST004_%s" % l for l in "45678"] + ["yanlis_kalan_O6", "dogru_kalan_O6"], a), "gelisim_egrisi.csv": csv_bayt(g + ["kol", "bolum", "tur", "N6", "O6"], e),
            "yasam.csv": csv_bayt(g + ["kol", "an", "birim", "cevre", "ortalama_tur", "tamamlayan", "bolum", "susuzluktan_olen", "acliktan_olen", "dusuk_stok_yuzde"], o),
            "butce.csv": csv_bayt(g + ["kol", "tur", "karar", "guncelleme", "yeni_sunum", "eski_sunum", "ileri_dizi", "golge_ileri_dizi", "golge_guncelleme", "denetim_ileri_dizi", "etkin_birim_x_tur", "ogrenen_sayi", "son_birim", "gecici_sayi", "yedek_en_cok_sayi", "yedek_sayi_x_tur", "olum", "egitim_cpu_s"], c),
            "birim_gunlugu.csv": csv_bayt(g + ["kol", "tur", "olay", "birim", "kanit", "hata", "duzensizlik", "neden", "degisen_karar", "eski_donen", "karar_ayni"], bk), "birim_katkisi.csv": csv_bayt(g + ["kol", "an", "birim", "acilis_tur", "neden", "kesilince_N6_kaybi", "kesilince_O6_kaybi", "TEST001_degisen_karar"], h)}


def _egri(M, kume, k, olcu):
    """Bütün bölümler uç uca: (yaşanan tur, ortalama)."""
    o, bas = [], 0
    e = [M[kume, g]["kol"][k]["egri"] for g in AGLAR]
    for i in sorted({x["bolum"] for x in e[0]}):
        t = sorted({x["tur"] for x in e[0] if x["bolum"] == i})
        for q in t:
            if q or not i:
                o.append((bas + q, float(np.mean([yuzde(next(x for x in z if x["bolum"] == i and x["tur"] == q)[olcu]) for z in e]))))
        bas += t[-1]
    return o


def _tur_kutu(x0, y0, G, YU, baslik, seri, son, dik=(), alt=40, ust=100):
    """seri: [(ad, [(tur, y)])]. Yatay eksen gerçek tur; dik: çevre değişimleri (tur, ad)."""
    R = q6.RENK
    px, py = lambda t: x0 + G * t / son, lambda v: y0 + 44 + YU * (1 - (min(max(v, alt), ust) - alt) / (ust - alt))
    o = ['<text x="%d" y="%d" font-size="12" font-weight="600" fill="#191919">%s</text>' % (x0, y0, baslik)]
    x = x0
    for i, (a, _) in enumerate(seri):
        o.append('<path d="M%.0f %dh14" stroke="%s" stroke-width="2"/><text x="%.0f" y="%d" font-size="10">%s</text>' % (x, y0 + 17, R[i], x + 18, y0 + 21, a))
        x += 30 + 5.6 * len(a)
    for v in range(alt, ust + 1, 20):
        o.append('<path d="M%d %.1fh%d" stroke="#e7e7e7"/><text x="%d" y="%.1f" text-anchor="end" font-size="10">%d</text>' % (x0, py(v), G, x0 - 6, py(v) + 4, v))
    for t, a in dik:
        o.append('<path d="M%.1f %dv%d" stroke="#b5b5b5" stroke-dasharray="3 3"/><text x="%.1f" y="%d" font-size="10">%s</text>' % (px(t), y0 + 36, YU + 8, px(t) + 4, y0 + 40, a))
    o += ['<text x="%.1f" y="%d" text-anchor="middle" font-size="10">%d</text>' % (px(t), y0 + YU + 60, t) for t in range(0, son + 1, 1024 if son > 2048 else max(son // 4, 1))]
    for i, (a, v) in enumerate(seri):
        o.append('<polyline fill="none" stroke="%s" stroke-width="2" stroke-linejoin="round" points="%s"/>' % (R[i], " ".join("%.1f,%.1f" % (px(t), py(q)) for t, q in v)))
        o += ['<circle cx="%.1f" cy="%.1f" r="2.5" fill="%s"><title>%s, %d. tur: %%%s</title></circle>' % (px(t), py(q), R[i], a, t, tr(q)) for t, q in v]
    return o


def gelisim_svg7(s):
    M = topla(s["birimler"])
    U = {k: v["uzun"] for k, v in M.items() if "uzun" in v}
    e = lambda k: [(1024 + t, v) for t, v in _egri(U, "A", k, "N6")]
    kk = [("KUCUK", "küçük"), ("G", "G"), ("BASTAN", "baştan büyük"), ("HEPSI", "bütün ağ")]
    son = e("G")[-1][0]
    ic = _tur_kutu(50, 60, 380, 170, "I. Uzun eğitim, N 6 ara % (1024. turdan sonra)", [(a, e(k)) for k, a in kk], son)
    ic += _tur_kutu(480, 60, 380, 170, "I. Aynı ağlar, eski O 6 ara %", [(a, [(1024 + t, v) for t, v in _egri(U, "A", k, "O6")]) for k, a in kk], son)
    sin = [z["son_tur"] for z in M["A", AGLAR[0]]["budama"]["kol"]["Y"]["cevrimici"]["bolum"]]
    dik = [(t, a) for t, a in zip([0] + sin[:-1], ("O", "N", "O", "N"))]
    ky = [("G", "G"), ("Y", "yeni kural"), ("YB", "yeni + budama"), ("BASTAN", "baştan büyük")]
    ic += _tur_kutu(50, 350, 380, 170, "II. Dönüşlü akış, N 6 ara %", [(a, _egri(M, "A", k, "N6")) for k, a in ky], sin[-1], dik)
    ic += _tur_kutu(480, 350, 380, 170, "III. Dönüşlü akış, N 6 ara %", [(a, _egri(M, "A", k, "N6")) for k, a in (("HEPSI", "96 eski kayıt"), ("PAY", "bölüşen pay"), ("SONUC", "yazılı sonuç"), ("KAPALI", "eski kapalı"))], sin[-1], dik)
    return q6._svg(900, 620, "Gelişim: kapalı 6 ara paneli, yaşanan tura göre", ic, "Altı öğrencinin ortalaması (A kümesi). Rastgele seçim %50 verir. Kesik çizgiler çevre değişimidir; öğrenciye bildirilmez. Sayılar: tablolar/gelisim_egrisi.csv")


def yasam_svg7(s):
    M, S = topla(s["birimler"]), s["olcek"]["en_cok"]
    x = list(range(0, S + 1, max(S // 8, 1)))
    f = lambda k, y: [100 * float(np.mean([np.mean(np.array(M["A", g]["olc"][k][y]["tur"]) >= t) for g in AGLAR])) for t in x]
    ic = q6._cizgi_kutu(50, 60, 380, 160, "N yaşamı, 4096. turda", x, [(a, f(k + "@4096", "yasam_N")) for k, a in (("KUCUK", "küçük"), ("G", "G"), ("BASTAN", "baştan büyük"), ("HEPSI", "bütün ağ"))], 0, 100)
    ic += q6._cizgi_kutu(470, 60, 380, 160, "N yaşamı, O'da 1024 tur kaldıktan sonra", x, [(a, f(k, "yasam_N")) for k, a in (("D0", "donmuş başlangıç"), ("HEPSI@O2", "96 eski kayıt"), ("PAY@O2", "bölüşen pay"), ("YB@O2", "yeni + budama"))], 0, 100)
    return q6._svg(880, 340, "Hayatta kalan yaşam bölümleri (%), tur ilerledikçe", ic, "Donmuş kopyada, öğrenme kapalı. Bütün kollar aynı ihtiyaç ve çevre rastgeleliğini görür. A kümesi, altı öğrenci. Sayılar: tablolar/yasam.csv")


# ───────────────────────── 8. RAPOR ─────────────────────────
yz = lambda x: "%" + tr(x)
pu = lambda x: ("+" if x > 0 else "") + tr(x)
SINIR7 = (
    "Üç bağımsız eğitim kökeni vardır; dünya, başlangıç ve sıra tekrarları yeni köken değildir. Aralıklar altı öğrenci arasındaki değişkenlikten hesaplanır ve geniştir. Uzun eğitim yalnız bir akışta ölçüldü; doğrulama kümesi yoktur.",
    "Tek öğrencinin sonucu oynaktır: yuvarlama düzeyindeki fark bile 6 ara sonucunu 10 puan değiştirebilir.",
    "G ile baştan büyük ağ 1024. turdan sonra aynı boydadır. Aralarındaki fark mimari değil eğitim tarihçesidir.",
    "Bağlam düzensizliği ölçüsü elle seçilmiş bağlamlara (ihtiyaç ve zemin işareti) dayanır. Yeni ilişki bu işaretlerle ilgisizse ölçü onu göremez. Eşikler de elle kondu; ağın bulduğu kurallar değildir.",
    "Gölge aday aynı eylemin gözlenmiş sonucunu öngörür; seçilmeyen kapının ne vereceğini bilmez. Tasarım ağlarında gölgenin ek yararı görülmedi (YS ile karşılaştırın).",
    "Budamanın küçültme baskısı YB'yi yalnız silmede değil öğrenmede de Y'den ayırır. Birimler O ve N'de ortak kullanıldığı için tek birimin değeri ötekilere bağlıdır.",
    "Eski pay, öğrencinin başlangıçtaki yanlış tercihlerini de korur; 'yanlış kalan' payı bunu gösterir. PAY kolunda korunan yeni tercihlerin bir bölümü henüz öğrenilmekteyken yazılmıştır.",
    "Yaşam 128 turda kesilir; iyi politikaların farkı bu tavanda sıkışır. N çevresi yapaydır.",
    "Qwen bu testte hiç çağrılmadı; projedeki donmuş amigdala rolü duruyor.")
YENILIK7 = (
    "**Mevcut yöntemin uygulaması:** GRU, sıfır çıkışla genişleme (Net2Net ailesi; Yoon ve ark. DEN, 1708.01547), eski çıktıya bağlı tekrar (dark experience replay, 2004.07211), Yd satırlarında grup küçültme (group lasso), rezervuar benzeri yer değiştirme.",
    "**Yeni bileşim:** arşive alınan birimin karar vermeden izlenip aynı kimlikle dönmesi; küçültme baskısının yalnız kararların %6'sından azını taşıyan birime uygulanması; eski payın bir bölümünün, olumlu sonuç almış yeni turların o anki karar farkına ayrılması.",
    "**Bu projeye özgü olabilecek kural:** büyüme tetiği U = (gᵀ(XᵀX)⁺g / s² - k) / √(2k). X, bir turda her gözlenen bağlamdan kaç karar verildiği (ortalanmış); g = Xᵀ(y - ȳ); y, turun tek gecikmiş sonucu; k serbestlik. Birim ancak ortalama hata ≥ 0,9 ve U ≥ 2 iken aday olur. Gerekçe: ödül gürültüsü her bağlamda hatayı eşit yükseltir (U ≈ 0), öğrenilmemiş ilişki bağlamlar arasında sistemli fark bırakır (U > 0).",
    "En yakın alternatifler: TEST006'nın birikimli hata eşiği (CUSUM) ve DEN'in kayıp eşiği; ikisi de gürültü ile yetersizliği ayırmaz. Ayıran deney bu koşudadır: aynı O çevresinde yalnız ödül gürültüsü yükseltilir. İstatistiğin kendisi klasik bir varyans çözümlemesidir; yeni olan, onu tek gecikmiş sonuçla kapasite kararına bağlamaktır.",
    "Literatür taranmadı, yalnız talimattaki üç okuma dikkate alındı. Öncelik iddiası yoktur.")


def cevaplar7(s):
    H, M, c = s["hukumler"], topla(s["birimler"]), {}
    ad = lambda k: HUKUM7[H[k]["hukum"]]
    if any("neden" in H[k] for k in ("yetisme", "budama")):
        return {i: ["**BELİRSİZ.** Eksik aşama var."] for i in range(1, 6)}
    ar = lambda f: "%s [%s; %s]" % (pu(f["fark"]), tr(f["aralik95"][0]), tr(f["aralik95"][1])) if f["aralik95"] else pu(f["fark"])
    D, y = H["yetisme"]["duzey"], H["yetisme"]
    hd = lambda k, h: (lambda v: "%d/6 öğrenci%s" % (sum(x is not None for x in v), (lambda m: ", ortanca %s%d karar" % ("en çok " if m == 0 else "", 3 * (1024 + m)))(np.median([x for x in v if x is not None])) if any(x is not None for x in v) else ""))(y["hedef_tur"][k][str(h)])
    c[1] = ["**Hüküm: %s.** 4096. turda N 6 ara: G %s, baştan büyük %s; fark %s puan, yaşam farkı %s tur (%%95 aralık). Ölçüt en çok 2 puan ve 5 tur geride kalmaktı; aralık ölçütü aşıyorsa eşdeğer denmez." % (ad("yetisme"), yz(D["N6"]["G"]["4096"]), yz(D["N6"]["BASTAN"]["4096"]), ar(y["fark"]["N6"]["4096"]), ar(y["fark"]["yasam_N"]["4096"])),
            "Farkın gidişi (G - baştan büyük): 1024'te %s, 2048'de %s, 4096'da %s puan." % tuple(pu(y["fark"]["N6"][t]["fark"]) for t in ("1024", "2048", "4096")),
            "Son 1024 turda (3072'den 4096'ya, eğri paneli) değişim: küçük %s, G %s, baştan büyük %s, bütün ağ %s puan." % tuple(pu(y["son_1024_degisim"][k]) for k in UZUN_KOL),
            "Güçlü taban: bütün ağ %s. Hedef %%75'e ulaşma: G %s; baştan büyük %s; bütün ağ %s." % (yz(D["N6"]["HEPSI"]["4096"]), hd("G", 75), hd("BASTAN", 75), hd("HEPSI", 75)),
            "Eski becerilere maliyet (1024 > 4096): O 6 ara G %s > %s, baştan büyük %s > %s, bütün ağ %s > %s. TEST001 en düşük: G %d, baştan büyük %d, bütün ağ %d / 64." % (*(yz(D["O6"][k][t]) for k in ("G", "BASTAN", "HEPSI") for t in ("1024", "4096")), *(y["eski_en_dusuk"][k]["4096"] for k in ("G", "BASTAN", "HEPSI"))),
            "Başlangıç biçimi: %s." % ("ilk 1024 tur bütün öğrencilerde aynı kararlarla yeniden kuruldu; eğitim tam durumdan kesintisiz sürdü" if y["devam"] == "kesintisiz" else "ağırlıktan devam. İlk 1024 tur birebir yeniden kurulamadı; bütün kollar kayıtlı ağırlıktan, boş iyileştirici ve boş yeni tur bankasıyla başladı. Kesintisiz eğitim değildir")]
    a, g = H["secici"], H["gurultu"]
    top = lambda q, k: sum(q["acan_ag"][k].values())
    gec = lambda v: tr(np.median([x for x in v if x is not None]), 0) if any(x is not None for x in v) else "-"
    c[2] = ["**Hüküm: değişmeyen O'da %s; gürültüsü artırılmış O'da %s.** Gereksiz birim açan öğrenci (12'de): değişmeyen O'da eski kural G %d, yeni kural Y %d; gürültülü O'da G %d, Y %d." % (ad("secici"), ad("gurultu"), top(a, "G"), top(a, "Y"), top(g, "G"), top(g, "Y")),
            "Bedeli: gerçekten değişen N'de Y - G farkı %s (tarama) ve %s puan (doğrulama)." % (pu(a["N_fark"]["A"]["fark"]), pu(a["N_fark"]["B"]["fark"])),
            "N başladıktan sonra ilk açılma (ortanca tur, A): G %s, Y %s, gölgesiz YS %s." % tuple(gec(a["N_gecikme"][k]["A"]) for k in ("G", "Y", "YS")),
            "Gölge gerekli miydi? Gölgesiz eş YS'nin N'deki farkı %s puan; gürültülü O'da açan öğrenci YS %d/6, Y %d/6." % (pu(a["golgesiz"]["fark"]), g["acan_ag"]["YS"]["A"], g["acan_ag"]["Y"]["A"])]
    b, z = H["budama"], H["secim"]
    kd = "" if z["kardes_N6"] is None else " Aynı anlık kopyadan bütün kardeşler ölçüldüğünde seçilen birimi çıkarmak, ortalama birimi çıkarmaya göre N'de %s, O'da %s puan fark verdi (%d silme)." % (pu(z["kardes_N6"]), pu(z["kardes_O6"]), z["kardes_sayisi"])
    c[3] = ["**Hüküm: budama %s; seçimin rastgele silmeye üstünlüğü: %s.** Etkin birim x tur, budamasız eşe oranla %%%s (tarama) ve %%%s (doğrulama); ölçüt en çok %%85." % (ad("budama"), ad("secim"), tr(100 * b["fark"]["A"]["oran"], 0), tr(100 * b["fark"]["B"]["oran"], 0)),
            "Silinen birim %d, geri alınan %d (12 öğrenci). İkinci N evresinin sonunda budamalı - budamasız: %s ve %s puan; yaşam %s ve %s tur." % (sum(map(sum, b["silinen"].values())), sum(map(sum, b["geri_alinan"].values())), *(pu(b["fark"][k][m]["fark"]) for m in ("N6_N2", "yasam_N_N2") for k in "AB")),
            ("Rastgele silen eşe göre son fark: N %s puan, yaşam %s tur (%d öğrenci)." % (pu(z["rastgeleden_fark"]["N6"]), pu(z["rastgeleden_fark"]["yasam_N"]), z["ag"]) if z["ag"] else "Rastgele eş koşulmadı, çünkü tarama kümesinde silme olmadı.") + kd,
            "Bedeli ayrı yazılır: gölge, denetim ve yedek hesapları tablolar/butce.csv içindedir; bölüm sonundaki tabloda özetlenir."]
    o, n, h, p = H["koruma_O"], H["koruma_N"], H["hedef"], H["pay"]
    tp = lambda v: "%d/%d hemen, %d/%d en geç son ölçümde" % (sum(x == 0 for x in v), len(v), sum(x is not None for x in v), len(v))
    c[4] = ["**Hüküm: O'yu koruma %s; O'dan sonra N'yi koruma %s.** 96 eski kayıtla, N yaşandıktan sonra O'da güncellemesiz fark %s ve %s puan; O'da 1024 tur kaldıktan sonra N'de %s ve %s puan (tarama, doğrulama)." % (ad("koruma_O"), ad("koruma_N"), *(pu(o["kume"][k]["puan"]["fark"]) for k in "AB"), *(pu(n["kume"][k]["puan"]["fark"]) for k in "AB")),
            "Hedefin önemi (%s): kendi eski karar farkı, aynı kayıtların yazılı sonucuna göre sonda O'da %s puan; eski tekrarı kapalı eşe göre %s puan." % (ad("hedef"), pu(h["O6"]["fark"]), pu(h["kapali_O6"]["fark"])),
            "Aynı 96 yeri eski ve yeni beceriler arasında bölüşmek (PAY): %s. N'yi koruma hükmü %s; O dönüşünde N farkı (PAY - ana) %s ve %s puan. İlk N öğreniminde bedeli %s ve %s puan." % (ad("pay"), HUKUM7[H["pay_N"]["hukum"]], *(pu(p["N6_O2_fark"][k]["fark"]) for k in "AB"), *(pu(p["N6_N1_fark"][k]["fark"]) for k in "AB")),
            "N'ye ikinci geçişte eski düzeyin 3 puan altına dönen öğrenci: banka açık %s; banka boş %s; yalnız ağırlık %s (son ikisi 256 tur izlendi); PAY %s." % (tp(n["toparlanma"]["HEPSI"]["A"]), tp(n["toparlanma"]["HEPSI_bos"]["A"]), tp(n["toparlanma"]["HEPSI_temiz"]["A"]), tp(n["toparlanma"]["PAY"]["A"])),
            "Yanlış alışkanlık: başlangıçta O'da yanlış olan kararlardan sonda hâlâ yanlış olanlar: ana %s, yazılı sonuç %s, eski kapalı %s. Başta doğru olup doğru kalanlar: %s, %s, %s." % tuple(yz(float(np.mean([yuzde(M["A", g_]["olc"][k + "@N2"]["aliskanlik"][q]) for g_ in AGLAR]))) for q in ("yanlis_kalan", "dogru_kalan") for k in ("HEPSI", "SONUC", "KAPALI"))]
    return c


SORULAR7 = ("Büyüyen ağ, uzun eğitimde baştan büyük ağa yetişti mi?", "Yeni kural, gerçek kapasite ihtiyacını gürültüden ayırdı mı?", "Birimler zarar vermeden kaldırılabildi mi?", "Eski ve yeni beceriler çevre değişince korundu mu?")


def rapor_metni7(s):
    li, H, M = lambda x: ["- " + z for z in x], s["hukumler"], topla(s["birimler"])
    T = lambda bas, k, r: ["**%s**" % bas, "", "| " + " | ".join(k) + " |", "|" + "---|" * len(k)] + ["| " + " | ".join(map(str, x)) + " |" for x in r] + [""]
    y = ["# QHM TEST007 raporu", "", "Deney `%s` · Koşu `%s`" % (s["deney_kimligi"], s["kosu_kimligi"]), "", "Kaynaklar: " + ", ".join("%s `%s/%s`" % (k, *v[:2]) for k, v in KAYNAKLAR.items()) + ".", ""]
    c = cevaplar7(s)
    for i, q in enumerate(SORULAR7, 1):
        y += ["## %d. %s" % (i, q), ""] + li(c[i]) + [""]
    adl = (("yetisme", "Uzun eğitimde yetişme"), ("secici", "Değişmeyen O'da seçici büyüme"), ("gurultu", "Gürültülü O'da seçici büyüme"), ("budama", "Budamanın verimi ve zararsızlığı"), ("secim", "Silinecek birimi seçmenin üstünlüğü"), ("koruma_O", "O'yu koruma (96 eski kayıt)"), ("koruma_N", "O'dan sonra N'yi koruma"), ("hedef", "Eski karar farkını hedeflemenin yararı"), ("pay", "Eski payı bölüşmenin ek yararı"), ("pay_O", "Bölüşen payda O'yu koruma"))
    y += ["## Hükümler", ""] + T("Her hüküm ayrıdır; eşikler koşudan önce kilitlendi", ["Soru", "Hüküm"], [[a, HUKUM7[H[k]["hukum"]]] for k, a in adl])
    if "duzey" not in H["yetisme"]:
        return "\n".join(y + ["Eksik aşama olduğu için ayrıntı yazılmadı.", ""])
    y += ["Eğriler: `gelisim_egrisi.svg`, `yasam_egrisi.svg`", "", "## Uzun eğitim", ""]
    D = H["yetisme"]["duzey"]
    y += T("1024 / 2048 / 4096. turda ortalamalar (altı öğrenci)", ["Kol", "N 4", "N 6", "N 7", "N 8", "N yaşam", "O 6", "O yaşam", "TEST004 6", "TEST001 en düşük"],
           [[KOL_ADI7[k]] + [" / ".join(tr(D[m][k][t]) for t in ("1024", "2048", "4096")) for m in ("N4", "N6", "N7", "N8", "yasam_N", "O6", "yasam_O", "TEST004")] + ["%d / %d" % tuple(H["yetisme"]["eski_en_dusuk"][k][t] for t in ("1024", "4096"))] for k in UZUN_KOL])
    y += T("4096. turda öğrenci başına N 6 ara %", ["Kol"] + [g.replace("_", "-") for g in AGLAR], [[KOL_ADI7[k]] + [tr(n6(M["A", g]["olc"][k + "@4096"])) for g in AGLAR] for k in UZUN_KOL])
    y += T("Hedefe ilk ulaşma (6 ara eğri paneli; karar sayısı = 3 x tur, ilk 1024 tur dahil; ≤: 1024. turda zaten ulaşılmıştı)", ["Kol", "%70", "%75"], [[KOL_ADI7[k]] + [", ".join("-" if x is None else ("≤" if x == 0 else "") + str(3 * (1024 + x)) for x in H["yetisme"]["hedef_tur"][k][str(h)]) for h in KURAL7["hedef"]] for k in UZUN_KOL])
    y += ["## Dönüşlü akış: O 256 > N 1024 > O 1024 > N 1024", ""]
    an, hu = ("O1", "N1", "O2", "N2"), lambda k, e, f, z: tr(ort(M, "%s@%s" % (k, e), f, z)) if all("%s@%s" % (k, e) in M[z, g]["olc"] for g in AGLAR) else "-"
    for z, b in (("A", "Tarama (A)"), ("B", "Doğrulama (B)")):
        kk = [k for k in ("KUCUK", "G", "BASTAN", "Y", "YS", "YB", "YR", "HEPSI", "SONUC", "KAPALI", "PAY") if any("%s@N1" % k in M[z, g]["olc"] for g in AGLAR)]
        for m, f in (("N 6 ara %", n6), ("O 6 ara %", o6), ("N yaşam turu", yN), ("O yaşam turu", yO)):
            y += T("%s: %s, bölüm sonlarında" % (b, m), ["Kol"] + list(an), [[KOL_ADI7[k]] + [hu(k, e, f, z) for e in an] for k in kk])
        y += T("%s: TEST001 en düşük /64 ve TEST004 6 ara %%" % b, ["Kol", "TEST001 (N1, O2, N2)", "TEST004 (N1, O2, N2)"], [[KOL_ADI7[k], ", ".join(str(min([e1(M[z, g]["olc"]["%s@%s" % (k, e)]) for g in AGLAR if "%s@%s" % (k, e) in M[z, g]["olc"]] or ["-"])) for e in an[1:]), ", ".join(hu(k, e, e4, z) for e in an[1:])] for k in kk])
    ol = lambda k, e, y_, q: tr(np.mean([M["A", g]["olc"]["%s@%s" % (k, e)][y_][q] for g in AGLAR]))
    y += T("Yaşam ayrıntısı, A kümesi, ikinci N sonunda N yaşamı (128 bölümde ortalama)", ["Kol", "susuzluktan ölen", "açlıktan ölen", "düşük stokta geçen tur %"], [[KOL_ADI7[k], ol(k, "N2", "yasam_N", "susuzluktan_olen"), ol(k, "N2", "yasam_N", "acliktan_olen"), tr(np.mean([yuzde(M["A", g]["olc"][k + "@N2"]["yasam_N"]["dusuk_stokta"]) for g in AGLAR]))] for k in ("G", "BASTAN", "Y", "YB", "HEPSI", "SONUC", "KAPALI", "PAY")])
    ih = {}
    for x in H["koruma_O"]["ihlaller"]:
        ih.setdefault(x.split(": ")[0], []).append(x.split(": ", 1)[1].replace(".", ",") if "/64" not in x else x.split(": ", 1)[1])
    y += T("Koruma ihlalleri, öğrenci bazında (sınır: 3 puan, 5 tur, 60 karar; HEPSI: 96 eski kayıt, PAY: bölüşen pay)", ["Öğrenci, küme, kol", "ihlaller"], [[k, "; ".join(v)] for k, v in ih.items()] or [["yok", "-"]])
    tp = H["koruma_N"]["toparlanma"]
    y += T("N'ye ikinci geçişte eski düzeyin 3 puan altına dönene kadar yaşanan tur (0: güncellemesiz; -: dönülmedi)", ["Durum", "Öğrenciler"], [["%s (%s)" % ({"HEPSI": "banka açık", "PAY": "bölüşen pay", "HEPSI_bos": "banka boş, 256 tur", "HEPSI_temiz": "yalnız ağırlık dosyası, 256 tur"}[k], z), ", ".join("-" if x is None else str(x) for x in v)] for k, q in tp.items() for z, v in q.items()])
    y += ["## Büyüme ve budama", ""]
    ac = lambda v: "; ".join(",".join(map(str, x)) or "-" for x in v)
    y += T("Birim açılma turları (öğrenci sırası: %s)" % ", ".join(g.replace("_", "-") for g in AGLAR), ["Çevre", "Kol", "A", "B"], [[ce, KOL_ADI7[k], ac(H[h]["acilis"][k]["A"]), ac(H[h]["acilis"][k]["B"])] for h, ce in (("secici", "değişmeyen O"), ("gurultu", "gürültülü O")) for k in ("G", "Y")])
    ev = lambda k, z, g: [x for x in M[z, g]["kol"][k]["cevrimici"]["olay"] if x["olay"] in ("açıldı", "çıkarıldı", "geri alındı", "arşivden kalıcı silindi")]
    y += T("YB'nin birim günlüğü", ["Öğrenci", "olaylar (tur: olay birim)"], [["%s %s" % (g.replace("_", "-"), z), "; ".join("%d: %s %s" % (x["tur"], x["olay"], "+".join(map(str, x["birim"]))) for x in ev("YB", z, g)) or "olay yok"] for z in "AB" for g in AGLAR])
    ks = []
    for z in "AB":
        for g in AGLAR:
            q = M[z, g]["kol"]["YB"]
            for b, w in q.get("kesim", {}).get("N2", {"kesik": {}})["kesik"].items():
                t = q["kesim"]["N2"]["tam"]
                ks.append(["%s %s" % (g.replace("_", "-"), z), b, q["cevrimici"]["birim"][b]["neden"], pu(yuzde(t["N6"]) - yuzde(w["N6"])), pu(yuzde(t["O6"]) - yuzde(w["O6"])), w["TEST001_degisen"]])
    y += T("YB'nin sonda kalan birimleri: neden açıldı, kesilince ne kaybolur (puan; TEST001'de değişen karar)", ["Öğrenci", "birim", "açan işaret", "N 6 ara", "O 6 ara", "TEST001"], ks)
    y += ["Bütün kolların bütün birimleri için aynı bilgi: `tablolar/birim_katkisi.csv`; bütün açılma, gölge, silme ve geri alma olayları: `tablolar/birim_gunlugu.csv` ve `gunluk/`.", ""]
    bz = [g for g in AGLAR if "BASTANB|sabit" in M["A", g]["kol"]]
    y += ["Baştan büyük ağ değişmeyen O'da budamayla yaşayınca: silinen birim %s; O 6 ara %s, budamasız eş %s." % (", ".join(str(sum(x["olay"] == "çıkarıldı" for x in M["A", g]["kol"]["BASTANB|sabit"]["cevrimici"]["olay"])) for g in bz), yz(ort(M, "BASTANB|sabit@son", o6, "A")), yz(ort(M, "BASTAN|sabit@son", o6, "A"))), ""]
    m = lambda k, f: tr(np.mean([f(M["A", g]["kol"][k]["cevrimici"]["butce"]) for g in AGLAR if k in M["A", g]["kol"]]), 0)
    y += T("Maliyet, dönüşlü akış, A kümesi (3328 tur ortalaması)", ["Kol", "sondaki öğrenen sayı", "etkin birim x tur", "eğitim dizisi", "gölge dizisi", "denetim dizisi", "yedek sayı (en çok)", "geçici sayı", "işlemci sn"], [[KOL_ADI7[k], m(k, lambda w: w["ogrenen_sayi"]), m(k, lambda w: w["birim_tur"]), m(k, lambda w: w["ileri_dizi"]), m(k, lambda w: w["golge_ileri"]), m(k, lambda w: w["denetim_ileri"]), m(k, lambda w: w["arsiv_en_cok"]), m(k, lambda w: w["gecici_sayi"]), tr(np.mean([M["A", g][z_]["kol"][k]["cevrimici"]["egitim_cpu_s"] for g in AGLAR for z_ in ("degisen", "budama", "kalici", "pay") if k in M["A", g][z_]["kol"]]))] for k in ("G", "BASTAN", "Y", "YB", "HEPSI", "SONUC", "KAPALI", "PAY")])
    B = s["birimler"]
    ku = [b["yeniden_kurma"] for a, b in B.items() if a.endswith("_kur")]
    y += ["## Kaynak ve devam", "", "İlk 1024 turun yeniden kurulması: %d öğrencide %d kol denendi, %d'i kabul edildi (bütün kararlar aynı, ağırlık farkı en çok 1e-12); bayt bayt aynı olan %d." % (len(ku), sum(map(len, ku)), sum(z["kabul"] for x in ku for z in x.values()), sum(z["bayt_ayni"] for x in ku for z in x.values())), ""]
    y += ["## Yenilik notu", ""] + li(YENILIK7) + ["", "## Sınırlar", ""] + li(SINIR7) + ["", "Hiçbir ağırlık Dibekgöz'e veya ana öğrenciye aktarılmadı.", ""]
    bel = [b["tepe_bellek_mb"] for b in B.values() if b.get("tepe_bellek_mb")]
    y += ["Süre %s sn (yalnız son oturum). Aşama başına en yüksek bellek %s MB. Python %s, NumPy %s." % (tr(s["sure_s"], 0), tr(max(bel), 0) if bel else "-", s["ortam"].get("python", "-"), s["ortam"].get("numpy", "-")), ""]
    return "\n".join(y)


def ozet_goster7(s, yer, dizin, hazir):
    H = s["hukumler"]
    print("\n" + ("Bu koşu daha önce tamamlanmış; yalnız özeti gösteriliyor." if hazir else "TEST007 tamamlandı."))
    for a, k in (("Uzun eğitimde yetişme   ", "yetisme"), ("Seçici büyüme, O        ", "secici"), ("Seçici büyüme, gürültü  ", "gurultu"), ("Budama                  ", "budama"), ("Eski beceriyi koruma    ", "koruma_O"), ("Yeni beceriyi koruma    ", "koruma_N"), ("Eski payı bölüşme       ", "pay")):
        print("%s: %s" % (a, HUKUM7[H[k]["hukum"]]))
    if "duzey" in H["yetisme"]:
        D = H["yetisme"]["duzey"]["N6"]
        print("N 6 ara, 4096. tur      : küçük %s, G %s, baştan büyük %s, bütün ağ %s" % tuple(yz(D[k]["4096"]) for k in UZUN_KOL))
    print("Kayıt (%s): %s" % (yer, dizin))
    print("Rapor   : rapor.md")


# ───────────────────────── 9. AKIŞ ─────────────────────────
def birimleri_calistir7(adlar, is_dizini, bitti, isci):
    """Aşamalar ayrı süreçlerde koşar; biten aşama hemen kaydedilir. Uzun eğitim, bütün öğrencilerin yeniden kurma sonucunu bekler.
    Kesilirse yalnız kaydedilmemiş aşama aynı tohumlarla baştan yapılır; devralınan öğrenci durumu kayıttan eksiksiz okunur."""
    kuyruk, acik, y = list(adlar), {}, Path(is_dizini)
    ortam = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    hazir = lambda a: not a.endswith("_uzun") or (y / "devam_yolu.json").exists()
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


ZIP_ADI = {**q6.ZIP_ADI, "TEST006": "QHM_TEST006_sonuc_%s.zip"}


def yerel_kaynak7(ad, gecici, icerik=Path("/content")):
    """H yolu: /content altındaki klasör veya kayıt ZIP'i, sonra zaten bağlı Drive. Yoksa None."""
    if (kaynak_yolu7(icerik / KOK_ADI, ad) / "TAMAM.json").is_file():
        return kaynak_yolu7(icerik / KOK_ADI, ad)
    z = icerik / (ZIP_ADI[ad] % KAYNAKLAR[ad][1])
    if z.is_file():
        h = Path(gecici) / ("kaynak_" + ad)
        with zipfile.ZipFile(z) as a:
            if any(n.startswith("/") or "\\" in n or ".." in n.split("/") for n in a.namelist()):
                raise Durdur("Kaynak ZIP güvenli değil.")
            a.extractall(h)
        return h
    if (kaynak_yolu7(icerik / "drive/MyDrive" / KOK_ADI, ad) / "TAMAM.json").is_file():
        return kaynak_yolu7(icerik / "drive/MyDrive" / KOK_ADI, ad)
    return None


def aktar7(kosu, eski, onay):
    # REV1 dizinine yazılmaz. Sabit özet yalnız incelenen koşu durumunu kabul eder.
    y = eski / "durum.json"
    if not y.is_file() or sha(y.read_bytes()) != onay:
        return []
    parcalar = json.loads(y.read_bytes())["durum"]["parcalar"]
    sonuc = []
    for ad in asama_adlari():
        k = "birim_" + ad
        if not ad.endswith(("_kur", "_uzun", "_degisen")) or k not in parcalar or kosu.parca_saglam(k):
            continue
        try:
            d = {a:(eski/a).read_bytes() for a in parcalar[k]}
        except OSError:
            continue
        if not d or any(sha(b)!=parcalar[k][a]["sha256"] or len(b)!=parcalar[k][a]["boyut"] for a,b in d.items()):
            continue
        kosu.parca_yaz(k, d)
        sonuc.append(ad)
    return sonuc


def deneyi_yap7(kosu, K, deney, olcek, gecici, isci):
    burasi, t0 = Path(__file__).resolve().parent, time.time()
    if not kosu.parca_saglam("baslangic"):                   # plan ve kurallar her ölçümden önce mühürlenir
        d = {"karar_belgesi.md": PLAN_METNI.encode(), "ortam.json": guzel(ortak.ortam_ozeti()), "yapilandirma.json": guzel({
            "surum": SURUM, "sema": SEMA, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik, "plan_sha256": sha(PLAN_METNI.encode()), "ayar": AYAR7, "test006_ayar": q6.AYAR, "kol": KOL7, "kol_adi": KOL_ADI7, "kollar": KOLLAR7, "kume": KUME7, "akis": AKIS,
            "kural": KURAL7, "olcek": olcek, "tohumlar": list(TOHUMLAR), "rng": "default_rng([2007, ...]); olay akışı TEST006 üreteci [2006, ...]"})}
        for ad in DOSYALAR:
            if (burasi / ad).exists():
                d["kod/" + ad] = (burasi / ad).read_bytes()
        kosu.parca_yaz("baslangic", d)
    if not kosu.parca_saglam("kaynak"):
        b = baslangic_denetimi7(K)
        if b["uyusmazlik"]:
            ortak.guvenli_yaz(kosu.d / "tani.json", guzel(b), True)
            raise Durdur("Başlangıç sayıları kayıtlarla uyuşmadı: %s. Öğrenme başlatılmadı; tani.json yazıldı." % "; ".join(b["uyusmazlik"][:4]))
        kosu.parca_yaz("kaynak", {"baslangic_denetimi.json": guzel(b), "akis_denetimi.json": guzel(akis_denetimi7(olcek))})
        print("Kaynak doğrulandı: TEST005'in %d ağı ve TEST006'nın %d adayı, kayıtlı sayılarını birebir verdi." % (b["test005"]["ag"], len(b["aday_1024"])))
    onceki, adlar = json.loads(kosu.oku("baslangic_denetimi.json"))["onceki"], asama_adlari()
    if olcek == OLCEK7 and not kosu.parca_saglam("rev2_aktarim"):
        eski = kosu.d.parent.parent / "1d5519a81f2163c1" / "K0001-0171cf4f"
        onay = "99abe4e5712a820a9cab5a0bed9f6387a9b13858fde10e2ca0f5948bca104d0e"
        uygun = ortak.ortam_ozeti() == {"python":"3.13", "numpy":"2.4.6", "makine":"x86_64"}
        alinan = aktar7(kosu, eski, onay) if uygun else []
        kosu.parca_yaz("rev2_aktarim", {"rev2_aktarim.json":guzel(dict(kaynak=eski.name, durum_sha256=onay, aktarilan=alinan, ortam_ayni=uygun))})
        print(f"REV2 · {len(alinan)} aşama doğrulanıp aktarıldı. Budama yeniden ölçülecek.", flush=True)
    eksik = [a for a in adlar if not kosu.parca_saglam("birim_" + a)]
    is_ = Path(gecici) / "is"
    is_.mkdir()
    yaz = lambda a, b: ortak.guvenli_yaz(is_ / a, b)
    yaz("ayar.json", guzel(olcek))
    for t in TOHUMLAR:                                       # devamda da bütün girdiler zincire girsin
        for d in DUNYALAR:
            u = "%s_%s" % (t, d)
            yaz("t1_%s.npz" % u, K["TEST002"].oku("ozel/eski_yasam_%s.npz" % u))
            yaz("t2_%s.npz" % u, K["TEST002"].oku("ozel/yasam_%s.npz" % u))
            yaz("aday_%s.npz" % u, K["TEST006"].oku("ozel/adaylar_%s_Z1_bag.npz" % u))
            yaz("yasam006_%s.npz" % u, K["TEST006"].oku("ozel/yasam_%s_Z1_bag.npz" % u))
            yaz("durum_%s.npz" % u, K["TEST006"].oku("ozel/durum_FIFO_%s_Z1_ani.npz" % u))
            yaz("onceki_%s.json" % u, guzel(onceki[u]))
            for S, Y, _ in KUME7.values():
                yaz("t4_%s_%s.npz" % (u, S), K["TEST004"].oku("ozel/yasam_kaydi_%s_%s.npz" % (u, S)))
                yaz("t5_%s_%s_%s.npz" % (u, S, Y), K["TEST005"].oku("ozel/yasam_kaydi_%s_%s_%s.npz" % (u, S, Y)))
                yaz("ag_%s_%s_%s.npz" % (u, S, Y), K["TEST005"].oku("temiz_ag/%s_%s_%s_C.npz" % (u, S, Y)))
    bitti_, asama = [len(adlar) - len(eksik)], {"kur": "ilk 1024 turu yeniden kurma", "uzun": "4096 tura kadar", "degisen": "dönüşlü akış", "budama": "büyüme ve budama", "sabit": "değişmeyen ve gürültülü O", "kalici": "kalıcı öğrenme", "pay": "eski pay kontrolleri"}
    kur = [a for a in adlar if a.endswith("_kur")]

    def yol_sec(ek=None):
        """Bütün öğrenciler yeniden kurulabildiyse eğitim kesintisiz sürer; biri bile tutmazsa hepsi ağırlıktan başlar."""
        J = {a: json.loads(ek[a]["birimler/%s.json" % a] if ek and a in ek else kosu.oku("birimler/%s.json" % a)) for a in kur}
        tam = all(len(j["yeniden_kurma"]) == 3 and all(z["kabul"] for z in j["yeniden_kurma"].values()) for j in J.values())
        if tam:
            for a in kur:
                for k in ("KUCUK", "G", "BASTAN"):
                    yaz("devam_%s_%s.npz" % (k, "_".join(a.split("_")[:2])), kosu.oku("ozel/devam_%s_%s.npz" % (k, a)))
        yaz("devam_yolu.json", guzel({"kesintisiz": tam}))
        print("Uzun eğitim %s." % ("tam durumdan kesintisiz sürüyor" if tam else "kayıtlı ağırlıktan başlıyor; bütün kollarda iyileştirici ve yeni tur bankası boş"), flush=True)

    def bitti(ad, dosyalar):
        kosu.parca_yaz("birim_" + ad, dosyalar)
        t, d, z, s = ad.split("_")
        bitti_[0] += 1
        print("Aşama %d/%d kaydedildi: %s-%s %s, %s (%d sn)" % (bitti_[0], len(adlar), t, d, z, asama[s], time.time() - t0), flush=True)
        if s == "kur" and all(kosu.parca_saglam("birim_" + a) for a in kur):
            yol_sec()
    if all(a not in eksik for a in kur) and any(a.endswith("_uzun") for a in eksik):
        yol_sec()
    birimleri_calistir7(eksik, is_, bitti, isci)
    for k in K.values():
        k.yeniden_denetle()
    if not kosu.parca_saglam("zincir"):
        for a in GOMULU:
            K["TEST006"].oku("kod/" + a)
        K["TEST006"].oku("TEST006.json")
        K["TEST005"].oku("TEST005.json")
        kosu.parca_yaz("zincir", {"kaynak_zinciri.json": guzel({**{a: {"deney": KAYNAKLAR[a][0], "kosu": KAYNAKLAR[a][1], "tamam_sha256": KAYNAKLAR[a][2], "okunan": k.okunan} for a, k in K.items()}, "once_sonra_ayni": True}),
                                  "sure.json": guzel({"sure_s": round(time.time() - t0, 1), "bitis": ortak.simdi()})})
    B = {a: json.loads(kosu.oku("birimler/%s.json" % a)) for a in adlar}
    bas = json.loads(kosu.oku("baslangic_denetimi.json"))
    bas.pop("onceki")
    s = json.loads(guzel({"surum": SURUM, "sema": SEMA, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik, "olcek": olcek, "ortam": json.loads(kosu.oku("ortam.json")), "baslangic": bas, "akis": json.loads(kosu.oku("akis_denetimi.json")), "birimler": B, "hukumler": hukumler7(B, adlar), **json.loads(kosu.oku("sure.json"))}))
    kosu.parca_yaz("sonuc", {"TEST007.json": guzel(s), "rapor.md": rapor_metni7(s).encode(), "gelisim_egrisi.svg": gelisim_svg7(s), "yasam_egrisi.svg": yasam_svg7(s), **{"tablolar/" + k: v for k, v in tablolar7(s).items()}})
    kosu.tamamla({"surum": SURUM, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik})
    return s


def ana(sor=input, kok=None, kaynak_kok=None, yerel=None, olcek=None, isci=None):
    """Tek kullanıcı sorusu burada sorulur. Öteki değişkenler yalnız sınamalarda verilir."""
    print("QHM TEST007 REV2 · uzun öğrenme, gerektiğinde büyüme, geri alınabilir budama · yalnız CPU")
    print("E: sonuç özel Drive'ınıza yazılır. H: Drive'a hiçbir şey yazılmaz, sonuç ZIP olarak iner; önceki özel kayıtlar /content altında yoksa yalnız okumak için Drive izni istenir.")
    try:
        c = str(sor(SORU)).strip().upper()
    except (EOFError, RuntimeError):
        c = ""
    if c not in ("E", "H"):
        print("Geçersiz yanıt. Hiçbir şey yazılmadı; hücreyi yeniden çalıştırıp E veya H yazın.")
        return None
    gecici = tempfile.mkdtemp(prefix="qhm7_")
    try:
        if c == "E":
            proje = Path(kok) if kok else q5.drive_bagla(False)
            yollar, hedef_kok, yer = {a: kaynak_yolu7(proje, a) for a in KAYNAKLAR}, proje / "TEST007" / "gercek", "özel Drive"
        else:
            yollar = {a: kaynak_yolu7(kaynak_kok, a) if kaynak_kok else yerel_kaynak7(a, gecici) for a in KAYNAKLAR}
            if None in yollar.values():
                proje = q5.drive_bagla(True)
                yollar = {a: y or kaynak_yolu7(proje, a) for a, y in yollar.items()}
            hedef_kok, yer = Path(yerel) if yerel else (Path("/content") if Path("/content").is_dir() else Path.cwd()) / "QHM_TEST007_yerel", "yerel"
        K = {a: Kaynak(a, y, KAYNAKLAR[a][2]) for a, y in yollar.items()}
        if c == "E":
            ortak.paylasim_denetle(hedef_kok)
        olcek = {**OLCEK7, **(olcek or {})}
        deney, kosu_id = kimlikler7(olcek)
        kilit = ortak.Kilit(hedef_kok.parent if c == "E" else hedef_kok).al()
        try:
            kosu = ortak.Kosu4(hedef_kok / deney / kosu_id, kilit)
            hazir = kosu.bitmis() is not None
            if hazir:
                s = json.loads(kosu.oku("TEST007.json"))
            else:
                if kosu.durum_oku():
                    print("Yarım koşu bulundu: sağlam aşamalar korunuyor, yalnız eksikler yapılacak.")
                s = deneyi_yap7(kosu, K, deney, olcek, gecici, isci or max(1, min(2, os.cpu_count() or 1)))
            ozet_goster7(s, yer, kosu.d, hazir)
            if c == "H":
                z = hedef_kok / ("QHM_TEST007_sonuc_%s.zip" % kosu.kimlik)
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


# ───────────────────────── 10. DEFTER ─────────────────────────
DOSYALAR = ("QHM_TEST007_CPU.py", "QHM_TEST006_CPU.py", "QHM_TEST005_CPU.py", "qhm_ortak.py", "test_qhm_007.py", "requirements.txt")


def defter_uret7(kaynaklar):
    """Tek hücre. Kaynaklar düz metin olarak gömülür ve özetleri denetlenir; ağırlık veya özel veri gömülmez."""
    U = "'" * 3
    k = ["#" + "@title QHM TEST007 | bu hücreyi çalıştırın", "_D = {}"]
    for ad in DOSYALAR:
        m = kaynaklar[ad]
        if U in m or not m.endswith("\n"):
            raise Durdur("Kaynak deftere gömülemedi: " + ad)
        k.append("_D[%r] = r%s" % (ad, U + m + U))
    k += ["_OZET = " + json.dumps({a: sha(kaynaklar[a].encode()) for a in DOSYALAR}), "import hashlib, importlib.util, pathlib, tempfile",
          "for _a, _m in _D.items():", "    assert hashlib.sha256(_m.encode()).hexdigest() == _OZET[_a], 'Gömülü kaynak değişmiş: ' + _a",
          "_y = pathlib.Path(tempfile.mkdtemp(prefix='qhm7_kod_'))", "for _a, _m in _D.items():", "    (_y / _a).write_bytes(_m.encode())",
          "_s = importlib.util.spec_from_file_location('qhm_test007', _y / 'QHM_TEST007_CPU.py')",
          "qhm7 = importlib.util.module_from_spec(_s); _s.loader.exec_module(qhm7)", "_r = qhm7.ana(input)"]
    c = lambda m: m.splitlines(True)
    return json.dumps({"cells": [
        {"cell_type": "markdown", "id": "aciklama", "metadata": {}, "source": c(
            "# QHM TEST007 REV2 · CPU — ne zaman büyümeli, neyi bırakmalı?\n\nTEST005 ve TEST006'da öğrenmiş ağların kopyaları uzun süre ve değişen çevrelerde yaşar; özgün ağlar değişmez. GPU, model indirme ve yayın yoktur. Hücreyi çalıştırın; tek soru gelir.\n\n"
            "**E**: sonuç özel Drive'ınıza yazılır. **H**: Drive'a yazılmaz, sonuç ZIP olarak iner.")},
        {"cell_type": "code", "execution_count": None, "id": "test007", "metadata": {"cellView": "form"}, "outputs": [], "source": c("\n".join(k))}],
        "metadata": {"colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
        "nbformat": 4, "nbformat_minor": 5}, ensure_ascii=False, indent=1) + "\n"


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--birim":
        birim_calis7(sys.argv[2], sys.argv[3])
    else:
        ana()

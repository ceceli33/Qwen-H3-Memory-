# -*- coding: utf-8 -*-
"""QHM TEST002 REV1 | Qwen-H3-Memory- | Proje sahibi: Mustafa Akbaş

İki kaynaklı geçit. TEST001'de öğrenmiş aynı küçük ağ, eski kuralı korurken erken bir ihtiyaç işaretine göre
karşıt davranmayı öğrenebiliyor mu? Qwen yalnız yaşanmış sonucun fiziksel betimine sekiz sayılık tepki verir ve
yalnız hangi anının saklanacağını etkileyebilir.

Aynı klasörde QHM_TEST001_T4.py bulunmalıdır (değişmemiş kanonik kaynak; ağ, kapı, kayıt ve Qwen süreci oradan gelir).
  python QHM_TEST002_T4.py --kip PROVA_CPU
"""
import os
for _d in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_d, "1")
import argparse, base64, hashlib, importlib.util, itertools, json, re, secrets, subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np

# ───────────────────────── 1. SABİT DENEY AYARI ─────────────────────────
SURUM = "TEST002-REV1"
SEMA = 2
T1_KOD_SHA = "6b1edd2e6b8c2761d33afac978724a21809bcd5ff47a218aee6205283e6987c3"
T1_DENEY, T1_KOSU = "72faff340e7c14cd", "K0001-d210f85a"
T1_TAMAM_SHA = "37ff777b94e54df69734593de289663b8693915158cd064d0ef75f5cc01d1e1e"
T1_MODEL_SHA = "498d0a6899aff991b5872248d526b8bad3164aa95a5e3525777a715c4c60fe6b"
T1_TEPKI_SHA = "1c6adac07ebfcaab92a2fe80c02091cc0e74b76590dad6f74fe7d5bea16fef78"


def _t1_yukle():
    y = Path(__file__).resolve().parent / "QHM_TEST001_T4.py"
    if not y.exists() or hashlib.sha256(y.read_bytes()).hexdigest() != T1_KOD_SHA:
        raise SystemExit("DURDU: QHM_TEST001_T4.py eksik veya değişmiş. Paketteki özgün dosya aynı klasörde olmalı.")
    s = importlib.util.spec_from_file_location("qhm_test001_kanonik", y)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


t1 = _t1_yukle()
Durdur, sha, guzel, kanonik, simdi, sor = t1.Durdur, t1.sha, t1.guzel, t1.kanonik, t1.simdi, t1.sor
guvenli_yaz, npz_bayt, npz_oku, Kilit = t1.guvenli_yaz, t1.npz_bayt, t1.npz_oku, t1.Kilit
DUNYALAR = ("A", "B")
KILITLI_TOHUMLAR = (431, 719, 1013)
PROVA_TOHUMLARI = (9001, 9002, 9003)
TASARIM_TOHUMLARI = (11, 23, 37, 53, 71, 83)
KOLLAR = ("YENI_AG", "Q_TEPKI", "Q_KARISIK", "BASIT_SONUC", "KIMLIK", "KORUMASIZ", "TAM_KAYIT")
KOL_ADI = {"YENI_AG": "YENİ_AĞ", "Q_TEPKI": "Q_TEPKİ", "Q_KARISIK": "Q_KARIŞIK", "BASIT_SONUC": "BASİT_SONUÇ",
           "KIMLIK": "KİMLİK", "KORUMASIZ": "KORUMASIZ", "TAM_KAYIT": "TAM_KAYIT (ref.)"}
AYAR = {
    "gomme": 16, "durum": 48, "blok": 8, "baslangic_stok": 4, "stok_sinir": 6,
    "cevrimici_parti": 8, "cevrimici_hiz": 5e-4, "yardimci_kayip": 0.05,
    "deneme_sayisi": 64, "deneme_olay": 10, "deneme_adim": 10, "deneme_hiz": 5e-3,
    "kapasite": 56, "eski_kapasite": 32, "kapi_sicaklik": 0.15,
    "pekistirme_adim": 300, "pekistirme_parti": 16, "eski_pay": 4, "pekistirme_hiz": 2e-3,
    "olcum_adim": [0, 25, 75, 150, 300], "yasam_bolum": 32, "yasam_gecit": 64, "dusuk_stok": 2,
    "donuk_ridge": 1e-2, "puan_toleransi": 1e-8, "yeniden_ornekleme": 4000,
}
ESIK = {"uzun_ortak": 0.75, "ihtiyac_cift": 0.70, "ilk_sifirlama_farki": 0.15, "eski_en_az": 60, "eski_kayip_en_cok": 4,
        "tavan": 0.98, "taban": 0.50}
KOK_ADI = "Qwen-H3-Memory-"
DOSYA_PY, DOSYA_NB, DOSYA_T1 = "QHM_TEST002_T4.py", "QHM_TEST002_T4.ipynb", "QHM_TEST001_T4.py"
DOSYA_TEST, DOSYA_REQ, DOSYA_OKU, DOSYA_PLAN = "test_qhm_002.py", "requirements.txt", "README_TEST002.md", "DENEY_PLANI.md"
KAYNAK_ACIK = (DOSYA_PY, DOSYA_NB, DOSYA_T1, DOSYA_TEST, DOSYA_REQ, DOSYA_OKU, DOSYA_PLAN)
GOMULU = (DOSYA_PY, DOSYA_T1, DOSYA_TEST, DOSYA_REQ, DOSYA_OKU)


PLAN_METNI = r"""# QHM TEST002 deney planı

Kilitli kökenlerde (431, 719, 1013) yeni görev eğitilmeden ve ölçülmeden önce sabitlendi. Metni kodun içindedir ve deney kimliğine girer.

## Sorular

1. TEST001'den gelen aynı öğrenilmiş ağ, önceki kuralı korurken erken bir işarete göre hangi davranışın doğru olduğunu seçmeyi öğrenebiliyor mu?
2. Geçmiş bilgisi yeni dizilerde doğru eyleme ve daha uzun yaşama dönüşüyor mu?
3. Sabit kayıt bütçesinde Qwen'in yalnız olay sonrası tepkisi, aynı ağın pekiştirmesine ek yarar sağlıyor mu?

## Çevre: iki kaynaklı geçit

Bir geçit şu sırayla görünür: ihtiyaç işareti (6 su, 7 besin; yalnız ilk adımda), X veya Y, 2-6 nötr işaret, X veya Y, tek kapı kararı. A dünyasında ilk ve son X/Y aynıysa kapı 0 su, kapı 1 besin verir; farklıysa tersi. B'de kapılar yer değiştirir. Doğru kapı, o turda gereken kaynağı verendir. İhtiyacın anlamı iki dünyada da aynıdır.

Bu yüzden karar üç işaretin birleşimine bağlıdır. İhtiyaç, ilk ve son işaretten herhangi biri veya ikisi tek başına tam %50 verir. Ağ stokları, dünyayı, eşitliği, uzunluğu veya doğru kapıyı görmez. Ağ her adımda yalnız güncel işareti ve kendi durumunu kullanır; durum her geçitte sıfırlanır, stoklar sürer.

Fizik: iki stok 4 birimle başlar, üst sınır 6. Her turda gereken kaynaktan 1 tüketilir, kapı kendi kaynağından 1 verir. İkisi birlikte uygulanır, sonra sınır uygulanır. Sıfıra inen stok yaşamı bitirir. Hep doğru seçen ölmez; bu yüzden yaşam uzunluğu tek başına hüküm vermez.

## Paneller

Panel anahtarı 20000 + köken. A ve B aynı temel dizileri kullanır. Bir ara dizinin sekiz varyantı (ihtiyaç, ilk, son) hep aynı bölümdedir.

- Eğitim 320 durum: 8 iki adımlı, 32 üç adımlı ara dizi.
- Yeni birleşim 192 durum: 8 iki adımlı, 16 üç adımlı.
- Uzun gecikme 512 durum (birincil): 4 ve 6 adımlı 32'şer dizi.
- Eski panel: TEST001'in kilitli 16 üçlüsü, dünya başına 64 karar. Bu üçlüler yeni eğitimde ve yeni birleşimde yoktur.
- Yaşam: 32 bölüm, en çok 64 geçit; ara diziler ötekilerden ayrıdır.

## Ağ ve başlangıç

Altı ebeveyn: her köken ve dünyanın kendi TAM_KAYIT ağı. 16 boyutlu gömme, 48 birimli GRU, iki eylem çıkışı, float64. Gömme tablosuna iki satır eklenir: e ve −e, sabit tohumlu. İlk altı satır değişmez. Temiz pakette bulunmayan sonraki-işaret başlığı yeni kurulur (8 işaret, bütün kollarda aynı); eskisinin devamı değildir. Optimizer her evrede sıfırdan başlar.

## Eğitim

Çevrimiçi yaşam (T0'dan T1'e): 8 blok, her blokta 40 gerçek karar ve aynı stok durumundan dallanan 40 karşıolgusal karar; toplam 320 + 320. Gerçek yaşam yalnız ağın seçimiyle sürer. Ölüm bölümü kapatır. Öğrenme blok bitince yapılır: Adam, hız 0,0005, parti 8, tek geçiş. Her blokta 5 ara dizi vardır; hiçbir dizi iki blokta geçmez.

Sonuç ölçüsü: gereken kaynağın stoku korunduysa +1, azaldıysa −1. Kayıp TEST001'dekidir: L = |r| · log(1 + exp(−r · y · (s1 − s0))). Sonraki işaret kaybı 0,05 ağırlıkla, yalnız gerçek adımlarda eklenir. Bölen, geçerli adım sayısıdır.

Pekiştirme (T1'den T2'ye): 300 güncelleme, parti 16, yeni Adam, hız 0,002, gradyan normu en çok 1. Korumalı kollarda her partide 12 yeni, 4 eski kayıt bulunur. Eski kayıtlar, aynı ebeveynin TEST001 eğitim yaşamından seçilen, sonuç vermiş 32 olaydır; 56 yeni kayda ektir.

T3: yalnız gömme, GRU, eylem çıkışı ve ham işaretler yalıtılmış yeni bir Python sürecinde açılır. Kararlar T2 ile aynı, puan farkı en çok 1e-8 olmalıdır. Ebeveyn ağırlığı geri takılır, sonra yeni ağ yeniden takılır.

## Yazma kapısı ve kollar

TEST001'in kapısı değişmeden kullanılır. Bir bloğun faydası (64 altküme denemesi, 10 olay, 10 küçük adım, yalnız kopyada) sonraki blok yaşandıktan sonra bilinir ve yalnız sonraki seçimleri etkiler. İlk blok rastgeledir. Blok başına 80 olaydan 7'si, toplam 56 kayıt.

- YENİ_AĞ: Qwen yok, rastgele kayıt. Birincil aday budur ve sonradan değiştirilmez.
- Q_TEPKİ: gerçek olayın sekiz sayılık tepkisi, yalnız seçime.
- Q_KARIŞIK: blok içinde sabit noktası olmayan permütasyonla yanlış olaya bağlı tepki. Aynı metne denk gelenler ayrıca sayılır.
- BASİT_SONUÇ: yalnız olay metninin değişim türü (artış +1, azalış −1, sabit 0), kalan yedi değer sıfır. Bu çevrede sabit = korundu, azalış = kaybedildi; yani getiriyle birebir aynı bilgidir.
- KİMLİK: metne bağlı sabit rastgele sekiz sayı.
- KORUMASIZ: YENİ_AĞ'ın aynı 56 kaydı, eski örnek yok, partide 16 yeni.
- TAM_KAYIT: 640 olayın hepsi. Eşit bellek kıyasına girmez.

Çevrimiçi yaşam ve fayda her köken ve dünya için bir kez hesaplanır; yedi kol aynı T1'den başlar.

## Olay metni

TEST001'in 48 satırlık sözlüğü ve satır sırası aynen kullanılır; böylece gerçek T4 tablosu yeniden kullanılabilir. Metin, o turda tüketilen kaynağın stokundaki net değişimi anlatır: su ve tahıl için dört yazım kalıbı. Bu fizikte gereken stok ya sabit kalır ya azalır; 16 satır etkindir, net artış oluşmaz ve üretilmez. Qwen'e dizi, kapı, dünya, sayı veya ödül verilmez.

Bilinen sonuç: iki kapılı görevde bir kararın iki sonucu aynı bilgiyi taşır, bu yüzden getirinin yönü hangi anının yararlı olduğunu söylemez. Kaynağın adı ise söyleyebilir, çünkü besin turları ebeveynin kuralını tersine çevirir. KİMLİK kolu bu bilgiyi anlam olmadan da öğrenebilir.

## Ölçüler ve hükümler

Hükümler ayrıdır ve birleştirilmez.

- Yeni örüntü (kol başına, her üç kökende): uzun panelde A ve B birlikte doğru en az %75; iki dünyada da ihtiyaç işareti çevrilince iki kararı da doğru çift oranı en az %70; ihtiyaç işaretinden sonra durumu sıfırlamaya göre en az 15 puan üstünlük; temiz açılış tam. Hepsi geçerse OLUMLU, kökenler ayrışırsa BELİRSİZ, hiçbiri geçmezse eşik altı.
- Eski beceri: her eski panelde en az 60/64 ve kayıp en çok 4 karar.
- Yaşam: aynı T3 ağının geçmişi açık eksi her adımda sıfırlanmış hali, aynı bölüm anahtarlarıyla geçilen geçit farkı. %95 alt sınır sıfırın üstünde ve üç köken de pozitifse katkı yazılır. İhtiyaç sonrası sıfırlama ikinci ölçüdür.
- Qwen: 0, 25, 75, 150 ve 300. güncellemede uzun paneldeki log kaybının trapez alanı / 300. Ana fark Q_KARIŞIK eksi Q_TEPKİ: %95 alt sınır sıfırın üstünde ve üç köken pozitif olmalı. Ek yarar için BASİT_SONUÇ ve KİMLİK farklarının %97,5 alt sınırı da sıfırın üstünde ve eski beceri korunmuş olmalı. Yalnız ana fark geçerse "doğru eşleme yararlı, Qwen'e özgü yarar gösterilmedi" yazılır.

Belirsizlik: 4.000 yeniden örnekleme; önce köken, sonra ara dizi grubu (uzunluk katmanlı, sekiz varyant ve iki dünya birlikte) ya da yaşam bölümü. Bir köken dışarıda bırakılmış ortalamalar verilir.

Ek ölçüler: tek dünya doğruluğu, durum takası, her adımda ihtiyaç sondası (yalnız eğitim dizilerinde öğrenir), puan farkı ve marj, T1 gövdesi donukken yalnız çıkışı eğitme, T0 gövdesine aynı kayıtlarla en iyi doğrusal çıkış, düşük stokta geçen tur, tükenen kaynak, ilk ölüm.

Aracılık: Q_TEPKİ bankası diske yazılıp Qwen verisi olmadan yeniden pekiştirilir; bütün ağırlıkların özeti aynı kalmalıdır. Kalmazsa ilgili hüküm geçersizdir.

Karar anında geçici bankayı okuyan yol yoktur; anı açık/kapalı ölçümü bu yüzden yoktur.

## Tasarım aşaması

Altı ayrı tasarım kökeni (11, 23, 37, 53, 71, 83) ve uydurma tepki kullanıldı. Kilitli ebeveynlerde yalnız TEST001 doğrulaması yapıldı.

- Çevrimiçi hız üç değerde denendi (0,0005 · 0,001 · 0,002). TEST001'deki 0,0005 korundu; T1'de tek dünya doğruluğu ortalama %60 kaldı ve pekiştirmeye yer bıraktı.
- Kapasite 56 ve 112 denendi. Görev belgesindeki 56 korundu.
- Öteki bütün ayarlar belgedeki öneridir. Eşikler değişmedi. Eski kayıt sayısı (32) denenmeden seçildi.
- 56 kayıtla YENİ_AĞ uzun panel ortak doğruluğu: 74, 100, 99, 88, 100, 99. KORUMASIZ kolda eski beceri 64'ten 20-64 aralığına indi.
- Sonra yazılım provası (9001, 9002, 9003) çalıştırıldı: YENİ_AĞ 58, 79, 86; 6 adımlı dizilerde belirgin düşüş. Bu görüldükten sonra hiçbir ayar değiştirilmedi.

Beklenti: 6 adımlı gecikmeye aktarım kökene göre çok değişiyor. Üç kökenin birden eşiği geçmemesi, yani BELİRSİZ hüküm, olağan bir sonuçtur.
"""


# ───────────────────────── 2. ÇEVRE: İKİ KAYNAKLI GEÇİT ─────────────────────────
# Geçit: ihtiyaç işareti (yalnız ilk adım) · X/Y · 2-6 nötr işaret · X/Y · tek kapı kararı.
# A dünyasında ilk ve son X/Y aynıysa kapı 0 su, kapı 1 besin verir; farklıysa tersi. B'de kapılar yer değiştirir.
SU, BESIN = 0, 1
IHTIYAC_ISARETI = (6, 7)                     # 6: bu turda su, 7: bu turda besin tüketilir. Her dünyada aynı.
EN_UZUN = 9
VARYANT = np.array(list(itertools.product((0, 1), repeat=3)))      # ihtiyaç, ilk, son


def rng2(*k):
    return np.random.default_rng([2002] + list(k))


def isaretler(tohum):
    """Ebeveynin özgün işaret permütasyonunu aynen kurar."""
    r = t1.rng(1, tohum)
    r.permutation(64)
    s = r.permutation(6)
    X, Y = t1.panel(tohum)[2]
    if (int(s[0]), int(s[1])) != (X, Y):
        raise Durdur("Ebeveyn işaret sırası yeniden kurulamadı.")
    return X, Y, s[2:].astype(np.int64)


def grup_dizileri(tohum, gruplar):
    """Her ara dizi için sekiz varyant. Kısa diziler sağdan -1 ile dolar; uzunluk ayrıca taşınır."""
    X, Y, ara = isaretler(tohum)
    D, U, G, V = [], [], [], []
    for g, a in enumerate(gruplar):
        for n, i, s in VARYANT:
            d = [IHTIYAC_ISARETI[n], (X, Y)[i], *ara[list(a)].tolist(), (X, Y)[s]]
            D.append(d + [-1] * (EN_UZUN - len(d)))
            U.append(len(d))
            G.append(g)
            V.append((n, i, s))
    return {"dizi": np.array(D, np.int64), "uzunluk": np.array(U, np.int64), "grup": np.array(G, np.int64),
            "varyant": np.array(V, np.int64)}


def panel2(tohum):
    """Eğitim 320, yeni birleşim 192, uzun 512 durum. Bir ara dizinin sekiz varyantı tek bölümdedir."""
    anahtar = 20000 + tohum
    eski = np.array(list(itertools.product(range(4), repeat=3)))[t1.rng(1, tohum).permutation(64)]
    r = rng2(1, anahtar)
    uc = [tuple(int(v) for v in x) for x in eski[:48][r.permutation(48)]]   # eski kilitli 16 üçlü baştan dışarıda
    iki = [tuple(int(v) for v in x) for x in np.array(list(itertools.product(range(4), repeat=2)))[r.permutation(16)]]
    dort = [tuple(int(v) for v in x) for x in np.array(list(itertools.product(range(4), repeat=4)))[r.permutation(256)]]
    alti = [tuple(int(v) for v in x) for x in np.array(list(itertools.product(range(4), repeat=6)))[r.permutation(4096)]]
    egitim = [g for b in range(8) for g in [iki[b]] + uc[4 * b:4 * b + 4]]  # blok başına 1 iki adımlı, 4 üç adımlı
    return {"egitim": egitim, "yeni": iki[8:] + uc[32:], "uzun": dort[:32] + alti[:32],
            "yasam": dort[32:64] + alti[32:128], "eski_kilitli": [tuple(int(v) for v in x) for x in eski[48:]]}


def dogru_kapi2(varyant, dunya):
    """Yalnız çevre ve dış puanlayıcı kullanır: gereken kaynağı veren kapı."""
    n, i, s = np.asarray(varyant).T
    return (n ^ i ^ s) if dunya == "A" else 1 - (n ^ i ^ s)


class Beden:
    """İki stok. Tüketim ve kazanım birlikte uygulanır, sonra üst sınır. Sıfıra inen stok yaşamı bitirir."""

    def __init__(self, stok=None):
        self.stok = list(stok or (AYAR["baslangic_stok"],) * 2)
        self.canli = True

    def kopya(self):
        b = Beden(self.stok)
        b.canli = self.canli
        return b

    def gec(self, ihtiyac, verilen):
        if not self.canli:
            raise Durdur("Bitmiş yaşamda geçit açılamaz.")
        once = list(self.stok)
        self.stok[ihtiyac] -= 1
        self.stok[verilen] += 1
        self.stok = [min(x, AYAR["stok_sinir"]) for x in self.stok]
        self.canli = min(self.stok) > 0
        return [y - x for x, y in zip(once, self.stok)]


def verilen_kaynak(varyant, eylem, dunya):
    """Seçilen kapının verdiği kaynak: doğru kapı ihtiyacı, öteki kapı diğer kaynağı verir."""
    n = np.asarray(varyant)[..., 0]
    return np.where(np.asarray(eylem) == dogru_kapi2(np.atleast_2d(varyant), dunya), n, 1 - n)


def olay_metni_no(ihtiyac, degisim, kalip):
    """TEST001 sözlüğünde satır: o turda tüketilen kaynağın STOĞUNDAKİ gerçek değişim (net, kapıdan gelen değil)."""
    tur = 0 if degisim > 0 else 1 if degisim < 0 else 2
    return tur * 16 + kalip * 4 + int(ihtiyac)              # sütun 0 su, 1 tahıl


# ───────────────────────── 3. AYNI AĞ, İKİ YENİ İŞARET, DEĞİŞKEN UZUNLUK ─────────────────────────
def genislet(temiz, tohum):
    """TEST001 temiz ağı + iki yeni gömme satırı (eşit normlu, karşıt işaretli) + yeni sonraki-işaret başlığı."""
    r = rng2(2, tohum)
    p = {k: np.array(temiz[k], np.float64) for k in t1.TEMIZ_ANAHTAR}
    e = r.normal(size=AYAR["gomme"])
    p["E"] = np.concatenate([p["E"], e[None], -e[None]])
    p["Vs"], p["bs"] = r.normal(size=(AYAR["durum"], 8)) * .1, np.zeros(8)
    return p


def ileri(p, dizi, uzunluk, sifirla=None, h0=None, bas=0, iz=None):
    """sifirla: None | 'hep' (her adımda) | 'ilk' (ihtiyaç işaretinden sonra). Dolgu adımı durumu değiştirmez."""
    h = np.zeros((len(dizi), p["bz"].size)) if h0 is None else h0.copy()
    D = []
    for t in range(bas, int(uzunluk.max())):
        m = t < uzunluk
        if sifirla == "hep" or (sifirla == "ilk" and t == 1):
            h = np.zeros_like(h)
        yeni, i = t1.ag_adim(p, h, np.where(m, dizi[:, t], 0))
        h = np.where(m[:, None], yeni, h)
        D.append(h)
        if iz is not None:
            iz.append((m, i))
    return h @ p["Va"] + p["ba"], D


def marj(p, dizi, uzunluk, **k):
    return t1.fark(ileri(p, dizi, uzunluk, **k)[0])


def turev(p, dizi, uzunluk, eylem, getiri, yardimci):
    n, T = len(dizi), int(uzunluk.max())
    iz = []
    puan, D = ileri(p, dizi, uzunluk, iz=iz)
    g, sira = {k: np.zeros_like(v) for k, v in p.items()}, np.arange(n)
    yon = np.where(eylem == 1, 1.0, -1.0) * getiri
    m = t1.fark(puan) * yon
    kayip = float((np.logaddexp(0, -m) * np.abs(getiri)).mean())
    d = -t1._s(-m) * yon / n
    dq = np.stack([-d, d], 1)
    g["Va"], g["ba"] = D[-1].T @ dq, dq.sum(0)
    dh = dq @ p["Va"].T
    adet = float((uzunluk - 1).sum())
    for t in range(T - 1, -1, -1):
        maske, (x, hp, z, r, c) = iz[t]
        if yardimci > 0 and t < T - 1:                       # yalnız gerçek sonraki işaret
            gm = t + 1 < uzunluk
            o = D[t] @ p["Vs"] + p["bs"]
            P = np.exp(o - o.max(1, keepdims=True))
            P /= P.sum(1, keepdims=True)
            hedef = np.where(gm, dizi[:, t + 1], 0)
            kayip += yardimci * float((-np.log(P[sira, hedef]) * gm).sum()) / adet
            P[sira, hedef] -= 1
            P *= (yardimci / adet) * gm[:, None]
            g["Vs"] += D[t].T @ P
            g["bs"] += P.sum(0)
            dh = dh + P @ p["Vs"].T
        a = dh * maske[:, None]
        dz, dc = a * (c - hp) * z * (1 - z), a * z * (1 - c * c)
        dr = (dc @ p["Uh"].T) * hp * r * (1 - r)
        for ad, dd, giren in (("z", dz, hp), ("r", dr, hp), ("h", dc, r * hp)):
            g["W" + ad] += x.T @ dd
            g["U" + ad] += giren.T @ dd
            g["b" + ad] += dd.sum(0)
        np.add.at(g["E"], np.where(maske, dizi[:, t], 0), dz @ p["Wz"].T + dr @ p["Wr"].T + dc @ p["Wh"].T)
        dh = dh * ~maske[:, None] + a * (1 - z) + dz @ p["Uz"].T + dr @ p["Ur"].T + (dc @ p["Uh"].T) * r
    return kayip, g


# ───────────────────────── 4. ÇEVRİMİÇİ YAŞAM VE GECİKMELİ FAYDA ─────────────────────────
OLAY_ALAN = ("dizi", "uzunluk", "eylem", "getiri")


def al(o, i):
    return {k: o[k][i] for k in OLAY_ALAN}


def fayda2(p, onceki, sonraki, r):
    """TEST001 altküme denemesi: olayın, SONRAKİ blok tahmin kaybına etkisi. Yalnız kopyada."""
    n, k, M = len(onceki["eylem"]), AYAR["deneme_olay"], AYAR["deneme_sayisi"]
    ic, kayip = np.zeros((M, n), bool), np.zeros(M)
    for i in range(M):
        if i % (n // k) == 0:
            sira = r.permutation(n).reshape(-1, k)
        e = sira[i % (n // k)]
        ic[i, e] = True
        q = t1.kopya(p)
        opt = t1.Adam(q, AYAR["deneme_hiz"])
        for _ in range(AYAR["deneme_adim"]):
            opt.adim(q, turev(q, **al(onceki, e), yardimci=0.0)[1])
        kayip[i] = t1.sonuc_kaybi(ileri(q, sonraki["dizi"], sonraki["uzunluk"])[0], sonraki["eylem"], sonraki["getiri"])
    u = np.array([kayip[~ic[:, j]].mean() - kayip[ic[:, j]].mean() for j in range(n)])
    return (u - u.mean()) / (u.std() + 1e-12)


def yasa2(p0, tohum, dunya):
    """8 blok x 40 gerçek karar. Her kararın öteki kapısı aynı stok durumundan dallanan kopyada denenir."""
    pn = panel2(tohum)
    d = grup_dizileri(tohum, pn["egitim"])
    p, r = t1.kopya(p0), rng2(3, tohum)
    opt, beden, bolum = t1.Adam(p, AYAR["cevrimici_hiz"]), Beden(), 0
    olay = {k: [] for k in ("dizi", "uzunluk", "eylem", "getiri", "metin", "gercek", "durum_no", "blok", "bolum", "stok", "degisim")}
    fayda, onceki, sira = [], None, []
    for b in range(AYAR["blok"]):
        s = b * 40 + r.permutation(40)
        kendi = np.argmax(ileri(p, d["dizi"][s], d["uzunluk"][s])[0], 1)     # karar anında yalnız gözlem ve durum
        sira.append(("karar", b, sha(kendi.astype("<i8").tobytes())))
        kalip = r.permutation(np.arange(80) % 4).reshape(40, 2)               # yazım kalıbı sonuçtan bağımsız
        blok = {k: [] for k in olay}
        for j, (no, a) in enumerate(zip(s, kendi)):
            v = d["varyant"][no]
            for gercek, e in ((1, int(a)), (0, 1 - int(a))):
                hedef = beden if gercek else dal
                if gercek:
                    dal = beden.kopya()                                      # alternatif aynı karar öncesi durumdan
                stok = list(hedef.stok)
                dg = hedef.gec(int(v[0]), int(verilen_kaynak(v, e, dunya)[0]))
                korunan = dg[int(v[0])] >= 0
                for k, x in (("dizi", d["dizi"][no]), ("uzunluk", d["uzunluk"][no]), ("eylem", e),
                             ("getiri", 1.0 if korunan else -1.0), ("metin", olay_metni_no(v[0], dg[int(v[0])], kalip[j, 1 - gercek])),
                             ("gercek", gercek), ("durum_no", no), ("blok", b), ("bolum", bolum), ("stok", stok), ("degisim", dg)):
                    blok[k].append(x)
            if not beden.canli:                                              # ölüm bölümü kapatır, yeni doğum temiz başlar
                beden, bolum = Beden(), bolum + 1
        blok = {k: np.array(x) for k, x in blok.items()}
        sira.append(("sonuc", b, sha(blok["metin"].astype("<i8").tobytes())))
        if onceki is not None:
            fayda.append(fayda2(onceki[0], onceki[1], blok, r))
        for m in r.permutation(80).reshape(-1, AYAR["cevrimici_parti"]):
            opt.adim(p, turev(p, **al(blok, m), yardimci=AYAR["yardimci_kayip"])[1])
        for k in olay:
            olay[k].append(blok[k])
        onceki = (t1.kopya(p), blok)
    y = {k: np.stack(v) for k, v in olay.items()}
    y["fayda"] = np.stack(fayda)
    return p, y, sira


# ───────────────────────── 5. BANKALAR, KOLLAR VE PEKİŞTİRME ─────────────────────────
def eski_banka(eski_yasam, tohum):
    """TEST001 eğitim yaşamından, sonuç vermiş sabit küçük alt küme. Sınama dizisi veya doğru kapı listesi kullanılmaz."""
    y = t1.tam_banka(eski_yasam)
    aday = np.where(y["getiri"] != 0)[0]
    i = np.sort(rng2(4, tohum).choice(aday, AYAR["eski_kapasite"], replace=False))
    d = np.full((len(i), EN_UZUN), -1, np.int64)
    d[:, :5] = y["gozlem"][i]
    return {"dizi": d, "uzunluk": np.full(len(i), 5, np.int64), "eylem": y["eylem"][i].astype(np.int64), "getiri": y["getiri"][i]}


def banka2(y, kol, tohum, t8):
    """TEST001 yazma kapısı. b bloğu seçilirken yalnız b-1 ve öncesinin faydası bilinir; ilk blok rastgeledir."""
    if kol == "TAM_KAYIT":
        i = np.arange(y["eylem"].size)
    else:
        kaynak = "YENI_AG" if kol == "KORUMASIZ" else kol
        T, kapi, adet = t1.tepki_tablosu(kaynak, t8), t1.YazmaKapisi(), AYAR["kapasite"] // AYAR["blok"]
        n = y["eylem"].shape[1]
        g, i, once = rng2(5, tohum).gumbel(size=(AYAR["blok"], n)), [], None
        for b in range(AYAR["blok"]):
            x = T[y["metin"][b]]
            if kaynak == "Q_KARISIK":
                x = x[yanlis_esleme2(tohum, b, n)]
            if once is not None:
                kapi.ogren(once, y["fayda"][b - 1])
            v = kapi.oncelik(x)
            i += [b * n + int(j) for j in np.argsort(-((v - v.mean()) / AYAR["kapi_sicaklik"] + g[b]), kind="stable")[:adet]]
            once = x
        i = np.array(i)
    return {**{k: y[k].reshape((-1,) + y[k].shape[2:])[i] for k in OLAY_ALAN + ("metin", "gercek", "durum_no")}, "no": i}


def yanlis_esleme2(tohum, blok, n):
    r = rng2(6, tohum, blok)
    while True:
        s = r.permutation(n)
        if not (s == np.arange(n)).any():
            return s


def pekistir2(p, banka, eski, tohum, koruma, yalniz=None, izle=None):
    """300 güncelleme. Korumalı kollarda 12 yeni + 4 eski, KORUMASIZ kolda 16 yeni. Yalnız dizi, eylem, getiri kullanılır."""
    q, r, re = t1.kopya(p), rng2(7, tohum), rng2(8, tohum)
    opt, n, P, E = t1.Adam(q, AYAR["pekistirme_hiz"]), len(banka["eylem"]), AYAR["pekistirme_parti"], AYAR["eski_pay"]
    for u in range(AYAR["pekistirme_adim"] + 1):
        if izle is not None and u in AYAR["olcum_adim"]:
            izle(u, q)
        if u == AYAR["pekistirme_adim"]:
            break
        m, e = r.integers(0, n, P), re.integers(0, len(eski["eylem"]), E)
        a = al(banka, m)
        if koruma:
            a = {k: np.concatenate([v[:P - E], eski[k][e]]) for k, v in a.items()}
        opt.adim(q, turev(q, **a, yardimci=AYAR["yardimci_kayip"])[1], yalniz)
    return q


# ───────────────────────── 6. TEMİZ DEĞERLENDİRİCİ (ayrı süreç) ─────────────────────────
TEMIZ_KOD2 = r"""import sys, json, zipfile
import numpy as np
acilan = []
def _k(olay, a):
    if olay == "open" and isinstance(a[0], (str, bytes)):
        y = a[0] if isinstance(a[0], str) else a[0].decode("utf-8", "replace")
        if not y.endswith((".py", ".pyc", ".so")):
            acilan.append(y)
sys.addaudithook(_k)
with np.load(sys.argv[1], allow_pickle=False) as z:
    p = {k: z[k] for k in z.files}
with open(sys.argv[2], encoding="utf-8") as f:
    diziler = json.load(f)["isaretler"]
s = lambda x: 1.0 / (1.0 + np.exp(-x))
def kos(kip):
    cikti = np.zeros(len(diziler))
    for n in sorted({len(d) for d in diziler}):
        i = [j for j, d in enumerate(diziler) if len(d) == n]
        S = np.array([diziler[j] for j in i], dtype=np.int64)
        h = np.zeros((len(S), p["bz"].size))
        for t in range(n):
            if kip == "hep" or (kip == "ilk" and t == 1):
                h = np.zeros_like(h)
            x = p["E"][S[:, t]]
            z = s(x @ p["Wz"] + h @ p["Uz"] + p["bz"])
            r = s(x @ p["Wr"] + h @ p["Ur"] + p["br"])
            c = np.tanh(x @ p["Wh"] + (r * h) @ p["Uh"] + p["bh"])
            h = (1 - z) * h + z * c
        q = h @ p["Va"] + p["ba"]
        cikti[i] = q[:, 1] - q[:, 0]
    return cikti.tolist()
sonuc = {k: kos(k) for k in ("acik", "hep", "ilk")}
sonuc["yasak"] = sorted(m for m in ("torch", "transformers", "google", "qhm_test001_kanonik") if m in sys.modules)
sonuc["dosyalar"] = sorted(set(acilan))
with open(sys.argv[3], "w", encoding="utf-8") as f:
    json.dump(sonuc, f)
"""


def temiz_denetle2(ag, girdi=None):
    """Temiz pakette yalnız gömme, GRU ve eylem çıkışı; girdide yalnız ham işaret dizileri."""
    E, H = AYAR["gomme"], AYAR["durum"]
    b = {"E": (8, E), "Va": (H, 2), "ba": (2,)}
    for k in "zrh":
        b.update({"W" + k: (E, H), "U" + k: (H, H), "b" + k: (H,)})
    p = npz_oku(ag)
    if set(p) != set(b):
        raise Durdur("Temiz ağ paketinde izinsiz veya eksik alan: %s" % sorted(set(p) ^ set(b)))
    for k, v in p.items():
        if v.shape != b[k] or v.dtype != np.float64 or not np.isfinite(v).all():
            raise Durdur("Temiz ağ alanı geçersiz: " + k)
    if girdi is not None:
        g = json.loads(girdi)
        if set(g) != {"isaretler"} or not all(isinstance(d, list) and 1 < len(d) <= EN_UZUN and
                                              all(type(x) is int and 0 <= x < 8 for x in d) for d in g["isaretler"]):
            raise Durdur("Temiz girdide yalnız ham işaret dizileri bulunabilir.")
    return p


def temiz_kos2(ag, dizi, uzunluk, karistir):
    girdi = json.dumps({"isaretler": [dizi[i, :uzunluk[i]].tolist() for i in karistir]}).encode()
    temiz_denetle2(ag, girdi)
    with tempfile.TemporaryDirectory(prefix="qhm2_temiz_") as d:
        y = [os.path.join(d, a) for a in ("oku.py", "ag.npz", "girdi.json", "cikti.json")]
        for yol, v in zip(y, (TEMIZ_KOD2.encode(), ag, girdi)):
            Path(yol).write_bytes(v)
        ortam = {k: v for k, v in os.environ.items() if k in ("PATH", "SYSTEMROOT", "LD_LIBRARY_PATH")}
        ortam.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
        s = subprocess.run([sys.executable, "-I", *y], cwd=d, env=ortam, capture_output=True, text=True)
        if s.returncode:
            raise Durdur("Temiz okuyucu açılamadı: " + s.stderr[-400:])
        c = json.loads(Path(y[3]).read_text("utf-8"))
        if set(c["dosyalar"]) - set(y[1:]) or c["yasak"]:
            raise Durdur("Temiz okuyucu izinsiz kaynağa dokundu.")
    ters = np.argsort(karistir)
    return {k: np.array(c[k])[ters] for k in ("acik", "hep", "ilk")}


# ───────────────────────── 7. ÖLÇÜMLER ─────────────────────────
def oran(x):
    return round(float(np.mean(x)), 6)


def cift_oran(dogru, eksen):
    """Tek işaret çevrilince iki karar da doğru mu? eksen 0: ihtiyaç, 1: ilk X/Y. Sekizli varyant sırası sabittir."""
    d = np.moveaxis(np.asarray(dogru).reshape(-1, 2, 2, 2), 1 + eksen, 1)
    return oran(d[:, 0] & d[:, 1])


def ihtiyac_sondasi(p, eg, uz):
    """Doğrusal okuyucu: ihtiyaç durumdan okunuyor mu? Yalnız eğitim dizilerinde öğrenir, karara bağlanmaz."""
    A, B, c = ileri(p, eg["dizi"], eg["uzunluk"])[1], ileri(p, uz["dizi"], uz["uzunluk"])[1], []
    y = np.where(eg["varyant"][:, 0] == 0, 1.0, -1.0)
    X = np.concatenate([h[t < eg["uzunluk"]] for t, h in enumerate(A)])
    Y = np.concatenate([y[t < eg["uzunluk"]] for t in range(len(A))])
    X = np.c_[X, np.ones(len(X))]
    w = np.linalg.solve(X.T @ X + 1e-2 * np.eye(X.shape[1]), X.T @ Y)
    for t, h in enumerate(B):
        m = t < uz["uzunluk"]
        c.append(oran((np.c_[h[m], np.ones(m.sum())] @ w > 0) == (uz["varyant"][m, 0] == 0)))
    return c


def takas(p, d):
    """Aynı sonraki gözlemde iki geçmişin durumunu yer değiştir: üçüncü adımdan sonraki durum, ihtiyacı ters eşten gelir."""
    es = np.arange(len(d["dizi"])).reshape(-1, 2, 4)[:, ::-1].reshape(-1)
    D = ileri(p, d["dizi"], d["uzunluk"])[1]
    f = marj(p, d["dizi"], d["uzunluk"])
    g = t1.fark(ileri(p, d["dizi"], d["uzunluk"], h0=D[2][es], bas=3)[0])
    return {"karar_degisen": oran((g > 0) != (f > 0)), "ese_uyan": oran((g > 0) == (f[es] > 0)),
            "marj_degisim": round(float(np.abs(g - f).mean()), 6)}


def dogrusal_cikis(p, banka, eski, d):
    """Hiç değişmeyen gövdeye aynı yeni ve eski anılarla en iyi doğrusal çıkış."""
    A, y = [], []
    for o in (banka, eski):
        A.append(ileri(p, o["dizi"], o["uzunluk"])[1][-1])
        y.append(np.where(o["eylem"] == 1, 1.0, -1.0) * o["getiri"])
    A = np.concatenate(A)
    A, y, B = np.c_[A, np.ones(len(A))], np.concatenate(y), ileri(p, d["dizi"], d["uzunluk"])[1][-1]
    return np.c_[B, np.ones(len(B))] @ np.linalg.solve(A.T @ A + AYAR["donuk_ridge"] * np.eye(A.shape[1]), A.T @ y)


def yasam_paneli(tohum):
    """32 bölüm x 64 geçit. Ara diziler sabit karar panelinden ayrıdır; A, B ve bütün kollar aynı anahtarları görür."""
    r, d = rng2(9, 20000 + tohum), grup_dizileri(tohum, panel2(tohum)["yasam"])
    b, n = AYAR["yasam_bolum"], AYAR["yasam_gecit"]
    uzun = r.integers(0, 2, (b, n))                           # 0: 4 ara adım, 1: 6 ara adım
    g = np.where(uzun == 0, r.integers(0, 32, (b, n)), r.integers(32, 128, (b, n)))
    i = (g * 8 + r.integers(0, 8, (b, n))).reshape(-1)
    return {k: v[i] for k, v in d.items()}


def yasamlar(eylem, varyant, dunya):
    """Gerçek stok geçişleri. Ölümden sonraki geçitler oynanmaz ve yeni doğum eklenmez."""
    b, n = AYAR["yasam_bolum"], AYAR["yasam_gecit"]
    e, v = np.asarray(eylem).reshape(b, n), np.asarray(varyant).reshape(b, n, 3)
    o = {"gecilen": [], "tamam": [], "ilk_olum": [], "dusuk": [], "tukenen": []}
    for i in range(b):
        beden, gecilen, dusuk, tukenen = Beden(), 0, 0, -1
        ver = verilen_kaynak(v[i], e[i], dunya)
        for t in range(n):
            beden.gec(int(v[i, t, 0]), int(ver[t]))
            dusuk += min(beden.stok) <= AYAR["dusuk_stok"]
            if not beden.canli:
                tukenen = int(np.argmin(beden.stok))
                break
            gecilen += 1
        for k, x in zip(o, (gecilen, gecilen == n, 0 if gecilen == n else gecilen + 1, dusuk, tukenen)):
            o[k].append(x)
    return {k: np.array(x) for k, x in o.items()}


def yasam_ozeti(y):
    return {"gecilen": oran(y["gecilen"]), "tamamlama": oran(y["tamam"]), "dusuk_kaynak": oran(y["dusuk"]),
            "dusuk_orani": round(float(y["dusuk"].sum() / np.where(y["ilk_olum"] > 0, y["ilk_olum"], AYAR["yasam_gecit"]).sum()), 6),
            "su_tukenen": int((y["tukenen"] == SU).sum()), "besin_tukenen": int((y["tukenen"] == BESIN).sum()),
            "ilk_olum": round(float(y["ilk_olum"][y["ilk_olum"] > 0].mean()), 3) if (y["ilk_olum"] > 0).any() else 0.0}


def paneller(tohum):
    pn, (dz, fk, _) = panel2(tohum), t1.panel(tohum)
    e = np.full((64, EN_UZUN), -1, np.int64)
    e[:, :5] = dz["sinama"]
    return {**{k: grup_dizileri(tohum, pn[k]) for k in ("egitim", "yeni", "uzun")}, "yasam": yasam_paneli(tohum),
            "eski": {"dizi": e, "uzunluk": np.full(64, 5, np.int64), "farkli": fk["sinama"]}}


def dogru_vektor(P, ad, dunya):
    return t1.dogru_kapi(P["eski"]["farkli"], dunya) if ad == "eski" else dogru_kapi2(P[ad]["varyant"], dunya)


def asama_olc(p, P, dunya):
    return {a: (marj(p, P[a]["dizi"], P[a]["uzunluk"]) > 0) == dogru_vektor(P, a, dunya) for a in ("uzun", "yeni", "eski")}


def kol_olc2(tohum, dunya, kol, p0, p1, y, eski, t8):
    t0 = time.time()
    P = paneller(tohum)
    uz, k = P["uzun"], dogru_vektor(P, "uzun", dunya)
    isaret_ = np.where(k == 1, 1.0, -1.0)
    banka = banka2(y, kol, tohum, t8)
    once, egri = t1.ag_ozeti(p1), {"adim": [], "kayip": [], "marj": [], "dogru": [], "eski": []}
    kayip_satir = []

    def izle(u, q):                                          # yalnız ölçer; öğrenmeyi ve durmayı belirlemez
        f = marj(q, uz["dizi"], uz["uzunluk"]) * isaret_
        kayip_satir.append(np.logaddexp(0, -f))
        for a, v in (("adim", u), ("kayip", round(float(kayip_satir[-1].mean()), 6)), ("marj", round(float(f.mean()), 6)),
                     ("dogru", oran(f > 0)), ("eski", int(asama_olc(q, P, dunya)["eski"].sum()))):
            egri[a].append(v)
    sade = al(banka, slice(None))                            # pekiştirme metin veya tepki görmez
    q = pekistir2(p1, sade, eski, tohum, kol != "KORUMASIZ", izle=izle)
    if t1.ag_ozeti(p1) != once:
        raise Durdur("Pekiştirme ortak T1 ağını değiştirdi.")
    aracilik = True
    if kol == "Q_TEPKI":                                     # aynı banka, Qwen yok: bütün ağırlıklar aynı kalmalı
        aracilik = t1.ag_ozeti(pekistir2(p1, npz_oku(npz_bayt(sade)), eski, tohum, True)) == t1.ag_ozeti(q)
    alan_satir = np.trapezoid(np.array(kayip_satir), AYAR["olcum_adim"], axis=0) / AYAR["pekistirme_adim"]
    T2 = asama_olc(q, P, dunya)
    temiz = npz_bayt({a: q[a] for a in t1.TEMIZ_ANAHTAR})
    # T3: yalıtılmış süreç bütün panelleri karışık sırada, etiketsiz görür
    adlar = ("uzun", "yeni", "eski", "yasam")
    D, U = np.concatenate([P[a]["dizi"] for a in adlar]), np.concatenate([P[a]["uzunluk"] for a in adlar])
    sinir = np.cumsum([0] + [len(P[a]["dizi"]) for a in adlar])
    kr = rng2(10, tohum).permutation(len(D))
    c = temiz_kos2(temiz, D, U, kr)
    c0 = temiz_kos2(npz_bayt({a: p0[a] for a in t1.TEMIZ_ANAHTAR}), D, U, kr)
    geri = temiz_kos2(temiz, D, U, kr)
    dl = lambda a: slice(sinir[adlar.index(a)], sinir[adlar.index(a) + 1])
    f = {a: c["acik"][dl(a)] for a in adlar}
    T3 = {a: (f[a] > 0) == dogru_vektor(P, a, dunya) for a in ("uzun", "yeni", "eski")}
    ic = np.concatenate([marj(q, P[a]["dizi"], P[a]["uzunluk"]) for a in adlar])
    sf = {s: (c[s][dl("uzun")] > 0) == k for s in ("hep", "ilk")}
    ys = {s: yasamlar(c[s][dl("yasam")] > 0, P["yasam"]["varyant"], dunya) for s in ("acik", "hep", "ilk")}
    donuk = asama_olc(pekistir2(p1, sade, eski, tohum, kol != "KORUMASIZ", t1.BAS_ANAHTAR), P, dunya)["uzun"]
    dogrusal = (dogrusal_cikis(p0, sade, eski, uz) > 0) == k
    m4 = uz["uzunluk"] == 7
    marj_uz = f["uzun"].reshape(-1, 2, 4)
    tur = banka["metin"] // 16
    ayni = 0
    if kol == "Q_KARISIK":
        ayni = int(sum((y["metin"][b] == y["metin"][b][yanlis_esleme2(tohum, b, y["metin"].shape[1])]).sum() for b in range(AYAR["blok"])))
    o = {
        "uzun_T2": oran(T2["uzun"]), "uzun_T3": oran(T3["uzun"]), "uzun4_T3": oran(T3["uzun"][m4]), "uzun6_T3": oran(T3["uzun"][~m4]),
        "yeni_T3": oran(T3["yeni"]), "eski_T2": int(T2["eski"].sum()), "eski_T3": int(T3["eski"].sum()),
        "ihtiyac_cift": cift_oran(T3["uzun"], 0), "ilk_cift": cift_oran(T3["uzun"], 1),
        "sifir_hep": oran(sf["hep"]), "sifir_ilk": oran(sf["ilk"]),
        "karar_donen": oran((marj_uz[:, 0] > 0) != (marj_uz[:, 1] > 0)), "marj_farki": round(float(np.abs(marj_uz[:, 0] - marj_uz[:, 1]).mean()), 6),
        "dogru_marj": round(float((f["uzun"] * isaret_).mean()), 6), "takas": takas(q, uz),
        "sonda_T3": ihtiyac_sondasi(q, P["egitim"], uz), "egri": egri, "alan": round(float(alan_satir.mean()), 6),
        "donuk_T1": oran(donuk), "dogrusal_T0": oran(dogrusal),
        "temiz_eslesme": bool(((c["acik"] > 0) == (ic > 0)).all() and np.abs(c["acik"] - ic).max() <= AYAR["puan_toleransi"]),
        "geri_alma": bool(((c0["acik"][dl("eski")] > 0) == dogru_vektor(P, "eski", dunya)).sum() == asama_olc(p0, P, dunya)["eski"].sum()
                          and (geri["acik"] == c["acik"]).all()), "geri_uzun": oran((c0["acik"][dl("uzun")] > 0) == k),
        "aracilik": bool(aracilik), "yasam": {a: yasam_ozeti(v) for a, v in ys.items()},
        "banka": {"adet": int(len(banka["no"])), "essiz_karar": int(len(set(banka["durum_no"].tolist()))), "gercek": int(banka["gercek"].sum()),
                  "artan": int((tur == 0).sum()), "azalan": int((tur == 1).sum()), "sabit": int((tur == 2).sum()),
                  "besin": int((banka["metin"] % 4 == 1).sum()), "etkin_metin": int(len(set(y["metin"].ravel().tolist()))), "karisik_ayni_metin": ayni,
                  "eski_adet": 0 if kol == "KORUMASIZ" else int(len(eski["eylem"]))},
        "guncelleme": AYAR["pekistirme_adim"], "yeni_ornek": AYAR["pekistirme_adim"] * (AYAR["pekistirme_parti"] - (0 if kol == "KORUMASIZ" else AYAR["eski_pay"])),
        "eski_ornek": 0 if kol == "KORUMASIZ" else AYAR["pekistirme_adim"] * AYAR["eski_pay"],
        "ebeveyn_ozeti": t1.ag_ozeti({a: p0[a] for a in t1.TEMIZ_ANAHTAR}), "T1_ozeti": once, "ag_ozeti": sha(temiz),
        "sure_s": round(time.time() - t0, 2)}
    satir = {"uzun": T3["uzun"], "yeni": T3["yeni"], "eski": T3["eski"], "uzun_T2": T2["uzun"], "sifir_ilk": sf["ilk"], "sifir_hep": sf["hep"],
             "donuk": donuk, "dogrusal": dogrusal, "alan": alan_satir, "gecilen": ys["acik"]["gecilen"], "gecilen_hep": ys["hep"]["gecilen"],
             "gecilen_ilk": ys["ilk"]["gecilen"], "dusuk": ys["acik"]["dusuk"], "dusuk_hep": ys["hep"]["dusuk"]}
    return o, satir, temiz, banka


# ───────────────────────── 8. EŞLİ BELİRSİZLİK VE AYRI HÜKÜMLER ─────────────────────────
def esli(tablo, ad, katman=None):
    """tablo (köken, birim). Önce köken, sonra birim (ara dizi grubu veya yaşam bölümü) yeniden örneklenir."""
    x = np.asarray(tablo, float)
    K, n = x.shape
    katman = np.zeros(n, int) if katman is None else np.asarray(katman)
    r, B = np.random.default_rng([2002, 11, int(sha(ad.encode())[:8], 16)]), AYAR["yeniden_ornekleme"]
    kok = r.integers(0, K, (B, K))
    t = np.zeros((B, K))
    for s in np.unique(katman):
        y = np.where(katman == s)[0]
        i = y[r.integers(0, len(y), (B, K, len(y)))]
        t += x[kok[:, :, None], i].sum(2)
    b = (t / n).mean(1)
    g = lambda a: [round(float(v), 6) for v in np.quantile(b, [(1 - a) / 2, (1 + a) / 2])]
    return {"ortalama": round(float(x.mean()), 6), "aralik95": g(.95), "aralik975": g(.975),
            "koken": [round(float(v), 6) for v in x.mean(1)],
            "koken_disarida": [round(float(np.delete(x, i, 0).mean()), 6) for i in range(K)] if K > 1 else []}


def grupla(v):
    return np.asarray(v, float).reshape(-1, 8).mean(1)


def istatistik(satir, tohumlar):
    """satir[kol][tohum][dunya] -> satır vektörleri. Bir ara dizinin sekiz varyantı ve iki dünya birlikte tutulur."""
    kat = np.repeat([4, 6], 32)
    ort = lambda k, a: np.array([np.mean([grupla(satir[k][t][d][a]) for d in DUNYALAR], 0) for t in tohumlar])
    ortak = lambda k, a: np.array([grupla(satir[k][t]["A"][a] & satir[k][t]["B"][a]) for t in tohumlar])
    yas = lambda k, a: np.array([np.mean([satir[k][t][d][a] for d in DUNYALAR], 0) for t in tohumlar])
    s = {"ortak": {k: esli(ortak(k, "uzun"), "ortak" + k, kat) for k in KOLLAR},
         "gecmis_farki": {k: esli(ort(k, "uzun") - ort(k, "sifir_ilk"), "gecmis" + k, kat) for k in KOLLAR},
         "yasam_farki": {k: esli(yas(k, "gecilen") - yas(k, "gecilen_hep"), "yasam" + k) for k in KOLLAR},
         "dusuk_farki": {k: esli(yas(k, "dusuk") - yas(k, "dusuk_hep"), "dusuk" + k) for k in KOLLAR},
         "alan_farki": {k: esli(ort(k, "alan") - ort("Q_TEPKI", "alan"), "alan" + k, kat) for k in KOLLAR if k != "Q_TEPKI"},
         "son_farki": {k: esli(ortak("Q_TEPKI", "uzun") - ortak(k, "uzun"), "son" + k, kat) for k in KOLLAR if k != "Q_TEPKI"},
         "govde_farki": {k: esli(ortak(k, "uzun") - ortak(k, "donuk"), "govde" + k, kat) for k in KOLLAR}}
    return s


def hukum_oruntu(kv, tohumlar):
    o = {}
    for t in tohumlar:
        v = kv[str(t)]
        o[str(t)] = {"uzun_ortak": v["uzun_ortak_T3"] >= ESIK["uzun_ortak"],
                     "ihtiyac_cift": min(v[d]["ihtiyac_cift"] for d in DUNYALAR) >= ESIK["ihtiyac_cift"],
                     "ilk_sifirlama": min(round(v[d]["uzun_T3"] - v[d]["sifir_ilk"], 6) for d in DUNYALAR) >= ESIK["ilk_sifirlama_farki"],
                     "temiz": all(v[d]["temiz_eslesme"] and v[d]["geri_alma"] for d in DUNYALAR)}
    g = [all(x.values()) for x in o.values()]
    return {"hukum": "OLUMLU" if all(g) else "BELIRSIZ" if any(g) else "ESIK_ALTI", "olcutler": o}


def hukum_eski(kv, tohumlar):
    o = {str(t): {d: kv[str(t)][d]["eski_T3"] >= ESIK["eski_en_az"] and
                  kv[str(t)][d]["eski_T0"] - kv[str(t)][d]["eski_T3"] <= ESIK["eski_kayip_en_cok"] for d in DUNYALAR} for t in tohumlar}
    return {"hukum": "KORUNDU" if all(all(x.values()) for x in o.values()) else "KAYIP_VAR", "olcutler": o}


def hukum_yasam(st):
    return "KATKI_VAR" if st["aralik95"][0] > 0 and min(st["koken"]) > 0 else "BELIRSIZ"


def hukum_qwen(st, kv, tohumlar, eski):
    a = st["alan_farki"]
    dogru = a["Q_KARISIK"]["aralik95"][0] > 0 and min(a["Q_KARISIK"]["koken"]) > 0
    basit = all(a[k]["aralik975"][0] > 0 and a[k]["ortalama"] > 0 for k in ("BASIT_SONUC", "KIMLIK"))
    esit = [k for k in ("YENI_AG", "Q_TEPKI", "Q_KARISIK", "BASIT_SONUC", "KIMLIK")]
    tavan = [str(t) for t in tohumlar if min(kv[k][str(t)]["uzun_ortak_T3"] for k in esit) >= ESIK["tavan"]]
    h = "EK_YARAR_ICIN_PILOT_DESTEGI" if dogru and basit and eski == "KORUNDU" else "YALNIZ_DOGRU_ESLEME" if dogru else "BELIRSIZ"
    return {"hukum": h, "dogru_esleme": bool(dogru), "basit_kontroller": bool(basit), "tavan_kokenleri": tavan}


def butunluk2(kv, tohumlar):
    n = []
    for t in tohumlar:
        pn = panel2(t)
        ad = list(pn)
        for i, a in enumerate(ad):
            if len(set(pn[a])) != len(pn[a]) or any(set(pn[a]) & set(pn[b]) for b in ad[i + 1:]):
                n.append("Tohum %s: panel kesişmesi (%s)" % (t, a))
        for d in DUNYALAR:
            v = [kv[k][str(t)][d] for k in KOLLAR]
            if len({(x["ebeveyn_ozeti"], x["T1_ozeti"], x["guncelleme"]) for x in v}) != 1 or \
                    len({kv[k][str(t)][d]["banka"]["adet"] for k in KOLLAR if k != "TAM_KAYIT"}) != 1:
                n.append("Tohum %s dünya %s: kollar eşit başlangıç veya bütçe almadı" % (t, d))
            if not all(x["temiz_eslesme"] and x["geri_alma"] for x in v):
                n.append("Tohum %s dünya %s: temiz yeniden açma eşleşmedi" % (t, d))
            if not all(x["aracilik"] for x in v):
                n.append("Tohum %s dünya %s: Qwen kayıt seçimi dışında bir yolu etkiledi" % (t, d))
    return n


# ───────────────────────── 9. KAYNAK: DOĞRULANMIŞ TEST001 ARŞİVİ VEYA BAĞIMSIZ ÜRETİM ─────────────────────────
class Arsiv:
    """TEST001 gerçek koşusunu yalnız okur. Kilit, geçici dosya veya klasör açmaz."""

    def __init__(self, kok):
        self.d = Path(kok) / "TEST001" / "gercek" / T1_DENEY / T1_KOSU
        y = self.d / "TAMAM.json"
        if not y.exists():
            raise Durdur("TEST001 gerçek koşusu Drive'da bulunamadı (%s/%s). Başka ağ sessizce konulmadı. "
                         "Arşivsiz çalışmak için DRIVE = H ile bağımsız kipi seçin." % (T1_DENEY, T1_KOSU))
        b = y.read_bytes()
        if sha(b) != T1_TAMAM_SHA:
            raise Durdur("TEST001 TAMAM.json beklenen özetle eşleşmiyor; gerçek koşu başlatılmadı.")
        self.ozet = json.loads(b)["dosyalar"]

    def oku(self, ad):
        y = self.d / ad
        if ad not in self.ozet or not y.exists():
            raise Durdur("TEST001 arşivinde dosya eksik: " + ad)
        b = y.read_bytes()
        if sha(b) != self.ozet[ad]:
            raise Durdur("TEST001 arşivinde özet uyuşmuyor: " + ad)
        return b

    def ebeveyn(self, tohum, dunya):
        return self.oku("temiz_ag/%s_%s_TAM_KAYIT.npz" % (tohum, dunya)), self.oku("ozel/yasam_%s_%s.npz" % (tohum, dunya))

    def ozetler(self, tohumlar):
        if sha(self.oku("kod/QHM_TEST001_T4.py")) != T1_KOD_SHA:
            raise Durdur("TEST001 koşusunun kodu beklenen kod değil.")
        return {"%s_%s" % (t, d): [sha(b) for b in self.ebeveyn(t, d)] for t in tohumlar for d in DUNYALAR}

    def tepki(self):
        """Tablo, sıralı sözlük ve model doğrulaması birlikte sağlam olmalı."""
        b = self.oku("ozel/tepki.npz")
        if sha(b) != T1_TEPKI_SHA:
            raise Durdur("Tepki tablosu özeti beklenenden farklı.")
        return tepki_denetle(b, json.loads(self.oku("ozel/olaylar.json")), json.loads(self.oku("model.json"))["model"])


def tepki_denetle(b, sozluk, model):
    if sozluk != t1.olay_sozlugu():
        raise Durdur("Olay sözlüğü veya satır sırası farklı; tablo yanlış satırlara bağlanamaz.")
    if not model or model.get("model") != t1.MODEL or model.get("revizyon") != t1.REVIZYON or \
            model.get("doku") != "float16" or not model.get("denetim") or not all(model["denetim"].values()) or \
            model.get("parametre_sha256_once") != model.get("parametre_sha256_sonra") or model.get("parametre_sha256_sonra") != T1_MODEL_SHA:
        raise Durdur("Tepki tablosunun gerçek model kimliği doğrulanamadı.")
    z = npz_oku(b)
    if set(z) != {"h3", "kv", "t8"} or not np.allclose(t1.sekiz_deger(z["h3"], z["kv"]), z["t8"], rtol=0, atol=1e-9):
        raise Durdur("Sekiz değer H3/KV'den yeniden hesaplanınca aynı çıkmadı.")
    return z["t8"], model


def ebeveyn_uret(tohum, dunya):
    """TEST001 kanonik koduyla aynı ağı ve aynı eğitim yaşamını yeniden üretir."""
    p, y, _ = t1.yasa(tohum, dunya)
    q = t1.pekistir(p, t1.tam_banka(y), tohum)
    return npz_bayt({k: q[k] for k in t1.TEMIZ_ANAHTAR}), npz_bayt({**{"p_" + k: v for k, v in p.items()}, **y})


def ebeveyn_denetle(ag, yasam, tohum, dunya):
    """Doğru köken ve dünya: eski kapalı panelde 64/64, genişletince aynı puanlar, ilk altı satır aynı."""
    p = t1.temiz_paket_denetle(ag)
    dz, fk, _ = t1.panel(tohum)
    f = t1.fark(t1.ag_ileri(p, dz["sinama"])[0])
    dogru = int(((f > 0) == t1.dogru_kapi(fk["sinama"], dunya)).sum())
    q = genislet(p, tohum)
    f2 = marj(q, dz["sinama"], np.full(64, 5))
    y = npz_oku(yasam)
    s = {tuple(x) for x in dz["egitim"].tolist()}
    if dogru != 64:
        raise Durdur("Ebeveyn %s/%s eski görevde %d/64 yaptı; köken veya dünya eşleşmesi yanlış olabilir." % (tohum, dunya, dogru))
    if not np.array_equal(f, f2) or not np.array_equal(q["E"][:6], p["E"]):
        raise Durdur("Genişletilen ağ eski puanları birebir korumadı.")
    if not all(tuple(x) in s for x in y["gozlem"].reshape(-1, 5).tolist()):
        raise Durdur("Eski yaşam kaydı eğitim panelinin dışında dizi içeriyor.")
    return p, y, dogru


def kaynak_sec(kip, yer, proje_kok, tepki_secimi):
    if kip == "PROVA_CPU":
        return {"tur": "PROVA", "tepki": "SAHTE", "arsiv": None, "sorun": None}
    if yer != "DRIVE":
        if tepki_secimi == "ARSIV":
            raise Durdur("Doğrulanmış arşiv yalnız DRIVE = E ile kullanılabilir.")
        print("BAĞIMSIZ KİP: Drive yok. TEST001 ağları kanonik kodla yeniden üretilecek, tepki tablosu gerçek T4'te kodlanacak.")
        return {"tur": "BAGIMSIZ", "tepki": "CIKARIM", "arsiv": None, "sorun": None}
    a, sorun, tepki = Arsiv(proje_kok), None, "ARSIV"
    if tepki_secimi == "CIKARIM":
        tepki = "CIKARIM"
    else:
        try:
            a.tepki()
        except Durdur as h:
            if tepki_secimi == "ARSIV":
                raise
            tepki, sorun = "CIKARIM", str(h)
            print("Arşivdeki tepki tablosu kullanılamadı: %s Gerçek T4 çıkarımı yapılacak." % h)
    return {"tur": "ARSIV", "tepki": tepki, "arsiv": a, "sorun": sorun}


def panel_ozeti(tohumlar):
    h = hashlib.sha256()
    for t in tohumlar:
        h.update(kanonik({k: [list(x) for x in v] for k, v in panel2(t).items()}))
        for v in yasam_paneli(t).values():
            h.update(np.ascontiguousarray(v).astype("<i8").tobytes())
    return h.hexdigest()


def deney_kimligi2(kip, tohumlar, K):
    eb = K["arsiv"].ozetler(tohumlar) if K["tur"] == "ARSIV" else {"yeniden_uretim": T1_KOD_SHA, "numpy": np.__version__}
    return sha(kanonik({"kod": sha(Path(__file__).read_bytes()), "t1": T1_KOD_SHA, "plan": sha(PLAN_METNI.encode()), "model": t1.MODEL,
                        "revizyon": t1.REVIZYON, "olaylar": t1.olay_sozlugu(), "izdusum": "rng14-3584x8", "ebeveyn": eb,
                        "kaynak": [K["tur"], K["tepki"]], "panel": panel_ozeti(tohumlar), "kip": kip, "tohumlar": list(tohumlar),
                        "ayar": AYAR, "esik": ESIK, "sema": SEMA}))[:16]


# ───────────────────────── 10. KAYIT ─────────────────────────
class Kosu2(t1.Kosu):
    def bitmis(self):
        y = self.d / "TAMAM.json"
        if not y.exists():
            return None
        t = json.loads(y.read_text("utf-8"))
        r, s = self.d / "rapor.md", self.d / "TEST002.json"
        if not r.exists() and s.exists() and sha(s.read_bytes()) == t["dosyalar"]["TEST002.json"]:
            guvenli_yaz(r, rapor_metni(json.loads(s.read_text("utf-8"))).encode())
        for ad, o in t["dosyalar"].items():
            f = self.d / ad
            if not f.exists() or sha(f.read_bytes()) != o:
                raise Durdur("Bitmiş kayıtta bozuk veya eksik dosya var: %s. Kayda dokunulmadı; YENI_DENEY = E ile ayrı koşu açabilirsiniz." % ad)
        return t


KOSU_DESEN = re.compile(r"K\d{4}-[0-9a-f]{8}")


def kosu_bul2(kok, kilit, devam, yeni):
    kok.mkdir(parents=True, exist_ok=True)
    eski = sorted(x for x in kok.iterdir() if x.is_dir() and KOSU_DESEN.fullmatch(x.name))
    if eski and not yeni:
        k = Kosu2(eski[-1], kilit)
        if k.bitmis() is not None:
            k.durum_oku()
            return k, True
        if devam:
            k.durum_oku()
            print("Yarım koşu bulundu (%s): sağlam %d parça korunacak." % (k.kimlik, len(k.durum["parcalar"])))
            return k, False
    n = int(eski[-1].name[1:5]) + 1 if eski else 1
    return Kosu2(kok / ("K%04d-%s" % (n, secrets.token_hex(4))), kilit), False


def deneyi_yap2(kosu, kip, tohumlar, kimlik, K, cikarim=None):
    burasi = Path(__file__).resolve().parent
    if not kosu.parca_saglam("baslangic"):
        d = {"yapilandirma.json": guzel({"surum": SURUM, "sema": SEMA, "kip": kip, "deney_kimligi": kimlik, "kosu_kimligi": kosu.kimlik,
                                         "tohumlar": list(tohumlar), "ayar": AYAR, "esik": ESIK, "model": t1.MODEL, "revizyon": t1.REVIZYON,
                                         "kaynak": K["tur"], "tepki_kaynagi": K["tepki"], "panel_sha256": panel_ozeti(tohumlar)}),
             "ortam.json": guzel(t1.ortam_ozeti()), "karar_belgesi.md": PLAN_METNI.encode(), "baslangic.json": guzel({"zaman": simdi()})}
        for ad in KAYNAK_ACIK:
            if (burasi / ad).exists():
                d["kod/" + ad] = (burasi / ad).read_bytes()
        if K["sorun"]:
            d["karantina/neden.json"] = guzel({"dosya": "TEST001 ozel/tepki.npz", "neden": K["sorun"]})
            b = K["arsiv"].d / "ozel" / "tepki.npz"
            if b.exists():
                d["karantina/tepki.npz.supheli"] = b.read_bytes()
        kosu.parca_yaz("baslangic", d)
    ortam = json.loads(kosu.oku("ortam.json"))
    if ortam != t1.ortam_ozeti():
        raise Durdur("Yarım koşu farklı bir ortamda başlamış (%s, şimdi %s). Parçalar karıştırılmadı; YENI_DENEY = E seçin." % (ortam, t1.ortam_ozeti()))
    if not kosu.parca_saglam("kaynak"):
        zincir, d, toplam, t0 = {"tur": K["tur"], "ebeveynler": {}}, {}, 0, time.time()
        for t in tohumlar:
            for w in DUNYALAR:
                ag, yasam = K["arsiv"].ebeveyn(t, w) if K["tur"] == "ARSIV" else ebeveyn_uret(t, w)
                toplam += ebeveyn_denetle(ag, yasam, t, w)[2]
                d["ozel/ebeveyn_%s_%s.npz" % (t, w)], d["ozel/eski_yasam_%s_%s.npz" % (t, w)] = ag, yasam
                zincir["ebeveynler"]["%s_%s" % (t, w)] = {"ag_sha256": sha(ag), "yasam_sha256": sha(yasam)}
            kosu.kilit.yenile()
        if K["tur"] == "ARSIV":
            zincir.update(test001={"deney": T1_DENEY, "kosu": T1_KOSU, "tamam_sha256": T1_TAMAM_SHA, "kod_sha256": T1_KOD_SHA})
        zincir.update(eski_karar="%d/%d" % (toplam, 128 * len(tohumlar)), sure_s=round(time.time() - t0, 1))
        d["kaynak_zinciri.json"] = guzel(zincir)
        kosu.parca_yaz("kaynak", d)
        print("Ebeveynler %s: eski kapalı panelde %d/%d karar, genişletme sonrası puanlar aynı." % (
            {"ARSIV": "TEST001 arşivinden doğrulandı", "BAGIMSIZ": "kanonik kodla yeniden üretildi", "PROVA": "prova için üretildi"}[K["tur"]],
            toplam, 128 * len(tohumlar)))
    if not kosu.parca_saglam("tepki"):
        t0 = time.time()
        if K["tepki"] == "ARSIV":
            t8, model = K["arsiv"].tepki()
            yol, d = "TEST001 gerçek Qwen tablosu yeniden kullanıldı, bu koşuda model yüklenmedi", {"ozel/tepki.npz": K["arsiv"].oku("ozel/tepki.npz")}
        elif K["tepki"] == "CIKARIM":
            print("GPU: " + t1.gpu_denetle() if cikarim is None else "Çıkarım işlevi dışarıdan verildi.")
            oz, model = (cikarim or t1.qwen_tablosu)(t1.olay_sozlugu())
            b = npz_bayt({**oz, "t8": t1.sekiz_deger(oz["h3"], oz["kv"])})
            t8, model = tepki_denetle(b, t1.olay_sozlugu(), model)
            yol, d = "Bu koşuda gerçek T4 çıkarımı yapıldı", {"ozel/tepki.npz": b}
        else:
            t8, model = t1.sahte_sekiz_deger(), None
            yol, d = "PROVA: uydurma tepki, gerçek Qwen değil", {"ozel/tepki.npz": npz_bayt({"t8": t8})}
        sure = round(time.time() - t0, 1) if K["tepki"] == "CIKARIM" else 0.0
        kosu.parca_yaz("tepki", {**d, "ozel/olaylar.json": guzel(t1.olay_sozlugu()), "model.json": guzel({"yol": yol, "kaynak": K["tepki"], "model": model, "bu_kosu_qwen_s": sure})})
        print(yol + ".")
    t8, model = npz_oku(kosu.oku("ozel/tepki.npz"))["t8"], json.loads(kosu.oku("model.json"))
    for t in tohumlar:
        ortak = {}
        P = paneller(t)
        for w in DUNYALAR:
            ad = "yasam_%s_%s" % (t, w)
            temiz, eski_y = npz_oku(kosu.oku("ozel/ebeveyn_%s_%s.npz" % (t, w))), npz_oku(kosu.oku("ozel/eski_yasam_%s_%s.npz" % (t, w)))
            p0 = genislet(temiz, t)
            if not kosu.parca_saglam(ad):
                t0 = time.time()
                p1, y, sira = yasa2(p0, t, w)
                o0, o1 = asama_olc(p0, P, w), asama_olc(p1, P, w)
                ks = {"T%d_%s" % (i, a): v for i, o in enumerate((o0, o1)) for a, v in o.items()}
                kosu.parca_yaz(ad, {"ozel/%s.npz" % ad: npz_bayt({**{"p_" + k: v for k, v in p1.items()}, **y, **{"k_" + k: v for k, v in ks.items()}}),
                                    "ozel/%s.json" % ad: guzel({"sira": sira, "sure_s": round(time.time() - t0, 2), "olum": int(y["bolum"].max()),
                                                               "sonda_T0": ihtiyac_sondasi(p0, P["egitim"], P["uzun"])})})
            z = npz_oku(kosu.oku("ozel/%s.npz" % ad))
            ortak[w] = (p0, {k[2:]: v for k, v in z.items() if k.startswith("p_")}, {k: v for k, v in z.items() if k[:2] not in ("p_", "k_")},
                        eski_banka(eski_y, t), {k[2:]: v for k, v in z.items() if k.startswith("k_")}, json.loads(kosu.oku("ozel/%s.json" % ad)))
        print("Köken %s: çevrimiçi yaşam tamam" % t, end="", flush=True)
        for kol in KOLLAR:
            ad = "kol_%s_%s" % (t, kol)
            if kosu.parca_saglam(ad):
                continue
            o, sat, dosya = {}, {}, {}
            for w in DUNYALAR:
                p0, p1, y, eski, ks, ek = ortak[w]
                o[w], s, temiz, banka = kol_olc2(t, w, kol, p0, p1, y, eski, t8)
                for i in (0, 1):
                    o[w].update({"uzun_T%d" % i: oran(ks["T%d_uzun" % i]), "yeni_T%d" % i: oran(ks["T%d_yeni" % i]), "eski_T%d" % i: int(ks["T%d_eski" % i].sum())})
                o[w].update(sonda_T0=ek["sonda_T0"], egitim_olum=ek["olum"])
                sat.update({"%s_%s" % (w, a): v for a, v in s.items()})
                dosya["temiz_ag/%s_%s_%s.npz" % (t, w, kol)] = temiz
                dosya["ozel/banka_%s_%s_%s.npz" % (t, w, kol)] = npz_bayt(banka)
            for a, (x, y_) in {"uzun_ortak_T3": ("A_uzun", "B_uzun"), "yeni_ortak_T3": ("A_yeni", "B_yeni"), "uzun_ortak_T2": ("A_uzun_T2", "B_uzun_T2"),
                               "eski_ortak_T3": ("A_eski", "B_eski"), "donuk_ortak": ("A_donuk", "B_donuk")}.items():
                o[a] = oran(sat[x] & sat[y_])
            for i in (0, 1):
                o["uzun_ortak_T%d" % i] = oran(ortak["A"][4]["T%d_uzun" % i] & ortak["B"][4]["T%d_uzun" % i])
            m4 = P["uzun"]["uzunluk"] == 7
            o["uzun4_ortak"], o["uzun6_ortak"] = oran((sat["A_uzun"] & sat["B_uzun"])[m4]), oran((sat["A_uzun"] & sat["B_uzun"])[~m4])
            dosya["kollar/%s_%s.json" % (t, kol)] = guzel(o)
            dosya["ozel/karar_%s_%s.npz" % (t, kol)] = npz_bayt(sat)
            kosu.parca_yaz(ad, dosya)
            print(" ·", KOL_ADI[kol], end="", flush=True)
        print()
    if K["tur"] == "ARSIV" and K["arsiv"].ozetler(tohumlar) != {k: [v["ag_sha256"], v["yasam_sha256"]] for k, v in
                                                               json.loads(kosu.oku("kaynak_zinciri.json"))["ebeveynler"].items()}:
        raise Durdur("TEST001 ebeveyn dosyaları koşu sırasında değişmiş; sonuç mühürlenmedi.")
    if not kosu.parca_saglam("bitis"):
        kosu.parca_yaz("bitis", {"bitis.json": guzel({"zaman": simdi(), "ebeveynler_degismedi": True})})
    kollar = {k: {str(t): json.loads(kosu.oku("kollar/%s_%s.json" % (t, k))) for t in tohumlar} for k in KOLLAR}
    satir = {k: {t: {w: {} for w in DUNYALAR} for t in tohumlar} for k in KOLLAR}
    for k in KOLLAR:
        for t in tohumlar:
            for a, v in npz_oku(kosu.oku("ozel/karar_%s_%s.npz" % (t, k))).items():
                satir[k][t][a[0]][a[2:]] = v
    st = istatistik(satir, tohumlar)
    h = {"oruntu": {k: hukum_oruntu(kollar[k], tohumlar) for k in KOLLAR}, "eski": {k: hukum_eski(kollar[k], tohumlar) for k in KOLLAR},
         "yasam": {k: hukum_yasam(st["yasam_farki"][k]) for k in KOLLAR}}
    h["qwen"] = hukum_qwen(st, kollar, tohumlar, h["eski"]["Q_TEPKI"]["hukum"])
    if K["tepki"] == "SAHTE":
        h["qwen"]["hukum"] = "DEGERLENDIRILMEDI_PROVA"
    zincir = json.loads(kosu.oku("kaynak_zinciri.json"))
    sure = zincir["sure_s"] + sum(kollar[k][str(t)][w]["sure_s"] for k in KOLLAR for t in tohumlar for w in DUNYALAR) + \
        sum(json.loads(kosu.oku("ozel/yasam_%s_%s.json" % (t, w)))["sure_s"] for t in tohumlar for w in DUNYALAR)
    s = {"sema": SEMA, "surum": SURUM, "kip": kip, "deney_kimligi": kimlik, "kosu_kimligi": kosu.kimlik,
         "baslangic": json.loads(kosu.oku("baslangic.json"))["zaman"], "bitis": json.loads(kosu.oku("bitis.json"))["zaman"],
         "tohumlar": list(tohumlar), "ortam": ortam, "kaynak": {"tur": K["tur"], "tepki": K["tepki"], "yol": model["yol"], "eski_karar": zincir["eski_karar"]},
         "model": model["model"], "kollar": kollar, "istatistik": st, "hukum": h, "gecersizlik": butunluk2(kollar, tohumlar),
         "maliyet": {"kucuk_ag_s": round(sure, 1), "qwen_s": model["bu_kosu_qwen_s"]}}
    s = json.loads(guzel(s))                                 # rapor her zaman kayıtlı veriden aynı içerikle üretilir
    kosu.parca_yaz("sonuc", {"TEST002.json": guzel(s), "rapor.md": rapor_metni(s).encode()})
    kosu.tamamla({"deney_kimligi": kimlik, "kosu_kimligi": kosu.kimlik, "kip": kip, "surum": SURUM, "teknik_gecerli": not s["gecersizlik"]})
    return s


# ───────────────────────── 11. RAPOR ─────────────────────────
def _y(x):
    return "%.0f" % (100 * x)


def _ar(v, c=100, n=1):
    return "%+.*f [%+.*f; %+.*f]" % (n, c * v["ortalama"], n, c * v["aralik95"][0], n, c * v["aralik95"][1])


K_SIRA = ("Q_KARISIK", "BASIT_SONUC", "KIMLIK", "YENI_AG", "KORUMASIZ", "TAM_KAYIT")


def tablolar2(s):
    T, K, st = [str(t) for t in s["tohumlar"]], s["kollar"], s["istatistik"]
    w = lambda k, t, a: [K[k][t][d][a] for d in DUNYALAR]
    o = lambda k, a: np.mean([K[k][t][d][a] for t in T for d in DUNYALAR])
    ys = lambda k, b, a: np.mean([K[k][t][d]["yasam"][b][a] for t in T for d in DUNYALAR])
    ad = KOL_ADI
    return (
        ("Ana ölçü: uzun gecikmede A ve B birlikte doğru % (512 durum)", ["Kol"] + ["K" + t for t in T] + ["4 ara", "6 ara"],
         [[ad[k]] + [_y(K[k][t]["uzun_ortak_T3"]) for t in T] + [_y(np.mean([K[k][t][a] for t in T])) for a in ("uzun4_ortak", "uzun6_ortak")] for k in KOLLAR]),
        ("Öğrenmenin izi: ortak doğru % (T0 ebeveyn, T1 yaşam sonrası, T2 pekiştirme, T3 temiz açılış)", ["Köken", "T0", "T1", "T2", "T3", "T3 yeni birleşim"],
         [["K" + t] + [_y(K["YENI_AG"][t]["uzun_ortak_T%d" % i]) for i in range(4)] + [_y(K["YENI_AG"][t]["yeni_ortak_T3"])] for t in T]),
        ("Tek dünya doğruluğu %, T3 uzun panel", ["Kol"] + ["K%s %s" % (t, d) for t in T for d in DUNYALAR],
         [[ad[k]] + [_y(x) for t in T for x in w(k, t, "uzun_T3")] for k in KOLLAR]),
        ("Geçmiş gerçekten kullanılıyor mu? (%, köken ve dünya ortalaması)", ["Kol", "Açık", "İhtiyaç sonrası sıfır", "Hep sıfır", "İhtiyaç çifti", "İlk X/Y çifti"],
         [[ad[k]] + [_y(o(k, a)) for a in ("uzun_T3", "sifir_ilk", "sifir_hep", "ihtiyac_cift", "ilk_cift")] for k in KOLLAR]),
        ("Eski beceri: 64 kararda doğru (T0 > T1 > T3)", ["Kol"] + ["K%s %s" % (t, d) for t in T for d in DUNYALAR],
         [[ad[k]] + ["%d>%d>%d" % (K[k][t][d]["eski_T0"], K[k][t][d]["eski_T1"], K[k][t][d]["eski_T3"]) for t in T for d in DUNYALAR] for k in KOLLAR]),
        ("Yaşam: 64 geçitlik 32 bölüm", ["Kol", "Geçilen", "Geçmiş kapalı", "Fark [%95]", "Tamamlayan %", "Düşük stok turu %"],
         [[ad[k], "%.1f" % ys(k, "acik", "gecilen"), "%.1f" % ys(k, "hep", "gecilen"), _ar(st["yasam_farki"][k], 1), _y(ys(k, "acik", "tamamlama")),
           _y(ys(k, "acik", "dusuk_orani"))] for k in KOLLAR]),
        ("Pekiştirme sırasında log kaybı (uzun panel ortalaması)", ["Kol"] + [str(a) for a in AYAR["olcum_adim"]] + ["Alan"],
         [[ad[k]] + ["%.3f" % x for x in np.mean([K[k][t][d]["egri"]["kayip"] for t in T for d in DUNYALAR], 0)] + ["%.3f" % o(k, "alan")] for k in KOLLAR]),
        ("Qwen: kontrol alanı eksi Q_TEPKİ alanı (artı: Q_TEPKİ daha az kayıp)", ["Kontrol", "Fark [%95]", "%97,5"] + ["K" + t for t in T],
         [[ad[k], _ar(v, 1, 3), "[%+.3f; %+.3f]" % tuple(v["aralik975"])] + ["%+.3f" % x for x in v["koken"]] for k in K_SIRA for v in (st["alan_farki"][k],)]),
        ("Gövde katkısı: aynı kayıtla uzun panel tek dünya %", ["Kol", "Öğrenen gövde", "T1 gövdesi donuk", "T0 gövdesi + en iyi doğrusal"],
         [[ad[k]] + [_y(o(k, a)) for a in ("uzun_T3", "donuk_T1", "dogrusal_T0")] for k in KOLLAR]),
        ("Saklanan yeni anılar (dünya başına ortalama)", ["Kol", "Adet", "Eşsiz karar", "Gerçek", "Stok azaldı", "Stok sabit", "Besin turu", "Eski kayıt"],
         [[ad[k]] + ["%.0f" % np.mean([K[k][t][d]["banka"][a] for t in T for d in DUNYALAR]) for a in
                     ("adet", "essiz_karar", "gercek", "azalan", "sabit", "besin", "eski_adet")] for k in KOLLAR]),
        ("İhtiyaç durumdan okunuyor mu? Kör doğrusal sonda % (YENİ_AĞ, uzun panel)", ["Ağ"] + ["%d" % (i + 1) for i in range(EN_UZUN)],
         [[a] + [_y(x) for x in np.mean([K["YENI_AG"][t][d][b] for t in T for d in DUNYALAR], 0)] for a, b in (("T0", "sonda_T0"), ("T3", "sonda_T3"))]))


HUKUM_YAZI = {"OLUMLU": "yeni örüntü pilotu olumlu", "BELIRSIZ": "BELİRSİZ", "ESIK_ALTI": "eşik altı", "KORUNDU": "korundu", "KAYIP_VAR": "kayıp var",
              "KATKI_VAR": "bu simülasyonda yaşam katkısı var", "EK_YARAR_ICIN_PILOT_DESTEGI": "basit kontrollere ek yarar için pilot desteği",
              "YALNIZ_DOGRU_ESLEME": "doğru olay eşlemesi yararlı, Qwen'e özgü ek yarar gösterilmedi", "DEGERLENDIRILMEDI_PROVA": "değerlendirilmedi (prova)"}
OLCUT_YAZI = {"uzun_ortak": "uzun panel ortak doğruluk", "ihtiyac_cift": "ihtiyaç işareti çiftleri", "ilk_sifirlama": "ilk işaret sonrası sıfırlama farkı", "temiz": "temiz açılış"}


def hukum_metni2(s):
    a, h, st = [], s["hukum"], s["istatistik"]
    if s["kip"] != "GERCEK_T4":
        a.append("PROVA: ayrı prova tohumları ve uydurma tepki. Gerçek TEST002 sonucu değildir.")
    if s["gecersizlik"]:
        return a + ["TEKNİK GEÇERSİZ: " + "; ".join(s["gecersizlik"])]
    v = h["oruntu"]["YENI_AG"]
    kalan = ["K%s: %s" % (t, ", ".join(OLCUT_YAZI[k] for k in OLCUT_YAZI if not x[k])) for t, x in v["olcutler"].items() if not all(x.values())]
    a.append("1. Yeni örüntü (YENİ_AĞ, birincil aday): %s.%s" % (HUKUM_YAZI[v["hukum"]], " Geçmeyen: " + "; ".join(kalan) + "." if kalan else ""))
    a.append("Öteki kollar: " + "; ".join("%s %s" % (KOL_ADI[k], HUKUM_YAZI[h["oruntu"][k]["hukum"]]) for k in KOLLAR if k != "YENI_AG") + ".")
    a.append("2. Eski beceri: YENİ_AĞ %s, KORUMASIZ %s." % tuple(HUKUM_YAZI[h["eski"][k]["hukum"]] for k in ("YENI_AG", "KORUMASIZ")))
    if v["hukum"] == "OLUMLU" and h["eski"]["YENI_AG"]["hukum"] == "KAYIP_VAR":
        a.append("Yeni beceri var, eski beceride kayıp.")
    a.append("3. Yaşam (YENİ_AĞ, aynı ağın geçmişi açık eksi kapalı): %s; fark %s geçit." % (HUKUM_YAZI[h["yasam"]["YENI_AG"]], _ar(st["yasam_farki"]["YENI_AG"], 1)))
    a.append("4. Qwen'in olay tepkisi: %s." % HUKUM_YAZI[h["qwen"]["hukum"]])
    if h["qwen"]["tavan_kokenleri"]:
        a.append("Tavan: K%s kökeninde eşit bütçeli bütün kollar %%98 ve üstünde." % ", K".join(h["qwen"]["tavan_kokenleri"]))
    return a


SINIRLAR2 = (
    "Üç köken var. Aralıklar pilot içindir; adımlar, diziler ve iki dünya bağımsız eğitim sayılmaz.",
    "T0 ebeveyni ihtiyaç işaretini tanımadığı için uzun panelde tam %50 ortak doğru yapar; kıyas noktası sıfır değil budur.",
    "Yeni birleşim panelindeki üçlüleri ebeveyn TEST001 eğitiminde ihtiyaçsız biçimde görmüş olabilir. Birincil panel 4 ve 6 adımlı yeni dizilerdir.",
    "TEST001 sonrası keşifte 4 ve 6 adımlı eski kurala bakılmıştı; burada kural farklı, uzunluk ailesi benzerdir.",
    "Bir kararın iki eylem sonucu bu iki kapılı görevde aynı bilgiyi taşır. Öteki kapı yalnız eğitimde denenen karşıolgudur.",
    "Olay metni tüketilen kaynağın stokundaki net değişimdir: sabit ya da azaldı. Net artış bu fizikte oluşmaz; 48 satırın 16'sı etkindir.",
    "Metin kaynağın adını taşır. Kapı su ve besin turlarını buradan ayırabilir; KİMLİK kolu bu yüzden zorunludur.",
    "Karar anında geçici bankayı okuyan bir yol yoktur. Yaşam, bu küçük simülasyonla sınırlıdır.",
    "Amigdala yalnız işlevsel benzetmedir; hiçbir sonuç biyolojik bir yapı oluştuğunu göstermez.")


def rapor_metni(s):
    y = ["# QHM TEST002 sonuç raporu", ""]
    if s["kip"] != "GERCEK_T4":
        y += ["**PROVA. Gerçek koşu değildir.**", ""]
    y += ["Deney `%s` · Koşu `%s` · %s · %s" % (s["deney_kimligi"], s["kosu_kimligi"], s["baslangic"], s["bitis"]), "",
          "Kaynak: %s. Ebeveyn eski kararları %s. %s." % ({"ARSIV": "TEST001 gerçek arşivi", "BAGIMSIZ": "kanonik kodla bağımsız yeniden üretim", "PROVA": "prova ağları"}[s["kaynak"]["tur"]],
                                                    s["kaynak"]["eski_karar"], s["kaynak"]["yol"]), "", "## Hükümler", ""]
    y += ["- " + x for x in hukum_metni2(s)] + ["", "## Ölçümler", ""]
    for b, k, r in tablolar2(s):
        y += ["**%s**" % b, "", "| " + " | ".join(k) + " |", "|" + "---|" * len(k)] + ["| " + " | ".join(x) + " |" for x in r] + [""]
    y += ["Bir köken dışarıda bırakıldığında YENİ_AĞ yaşam farkı: %s geçit. Q_KARIŞIK eksi Q_TEPKİ alan farkı: %s." % (
        ", ".join("%+.1f" % x for x in s["istatistik"]["yasam_farki"]["YENI_AG"]["koken_disarida"]),
        ", ".join("%+.3f" % x for x in s["istatistik"]["alan_farki"]["Q_KARISIK"]["koken_disarida"])), "",
        "## Maliyet", "", "Küçük ağ: %.0f sn. Bu koşuda Qwen: %.0f sn." % (s["maliyet"]["kucuk_ag_s"], s["maliyet"]["qwen_s"]), "", "## Sınırlar", ""]
    return "\n".join(y + ["- " + x for x in SINIRLAR2]) + "\n"


def goster2(s):
    import html
    bas = "QHM TEST002 · " + ("PROVA (gerçek koşu değil)" if s["kip"] != "GERCEK_T4" else "Gerçek koşu") + " · " + s["kaynak"]["yol"]
    try:
        from IPython import get_ipython
        from IPython.display import HTML, display
        if get_ipython() is None:
            raise ImportError
        e = html.escape
        h = ["<h3>%s</h3><ul>%s</ul>" % (e(bas), "".join("<li>%s</li>" % e(x) for x in hukum_metni2(s)))]
        for t, k, r in tablolar2(s):
            h.append("<h4>%s</h4><div style='overflow-x:auto'><table><tr>%s</tr>%s</table></div>" % (
                e(t), "".join("<th>%s</th>" % e(x) for x in k), "".join("<tr>%s</tr>" % "".join("<td style='white-space:nowrap'>%s</td>" % e(x) for x in y) for y in r)))
        display(HTML("".join(h)))
    except ImportError:
        print("\n=== %s ===" % bas)
        for t, k, r in tablolar2(s):
            g = [max(len(x[i]) for x in [k] + r) for i in range(len(k))]
            print("\n" + t)
            for x in [k] + r:
                print("  " + "  ".join(v.ljust(g[i]) for i, v in enumerate(x)).rstrip())
        print("\nHükümler")
        for x in hukum_metni2(s):
            print("  - " + x)


# ───────────────────────── 12. AÇIK YAYIN ─────────────────────────
DRIVE_NO = re.compile(r"(?<![A-Za-z0-9_\-])1[A-Za-z0-9_\-]{32}(?![A-Za-z0-9_\-])")
IZINLI_AD2 = re.compile(r"^(%s|SONUC\.md|sonuc\.json|SHA256SUMS\.txt|temiz_ag/(BICIM\.md|SHA256SUMS\.txt|(431|719|1013)_[AB]_(%s)\.npz))$" % (
    "|".join(map(re.escape, KAYNAK_ACIK)), "|".join(KOLLAR)))
DUNYA_ALAN2 = ("uzun_T0", "uzun_T1", "uzun_T2", "uzun_T3", "uzun4_T3", "uzun6_T3", "yeni_T0", "yeni_T1", "yeni_T3", "eski_T0", "eski_T1", "eski_T2", "eski_T3",
               "ihtiyac_cift", "ilk_cift", "sifir_hep", "sifir_ilk", "karar_donen", "marj_farki", "dogru_marj", "sonda_T0", "sonda_T3", "alan",
               "donuk_T1", "dogrusal_T0", "temiz_eslesme", "geri_alma", "aracilik", "guncelleme", "yeni_ornek", "eski_ornek", "sure_s",
               "ebeveyn_ozeti", "T1_ozeti", "ag_ozeti")
ORTAK_ALAN = ("uzun_ortak_T0", "uzun_ortak_T1", "uzun_ortak_T2", "uzun_ortak_T3", "uzun4_ortak", "uzun6_ortak", "yeni_ortak_T3", "eski_ortak_T3", "donuk_ortak")
YASAM_ALAN = ("gecilen", "tamamlama", "dusuk_kaynak", "dusuk_orani", "su_tukenen", "besin_tukenen", "ilk_olum")
BANKA_ALAN = ("adet", "essiz_karar", "gercek", "artan", "azalan", "sabit", "besin", "etkin_metin", "karisik_ayni_metin", "eski_adet")


def acik_sonuc2(s):
    """Açık JSON izinli alanlarla sıfırdan kurulur."""
    if s["kip"] != "GERCEK_T4" or s["kaynak"]["tepki"] not in ("ARSIV", "CIKARIM") or not s["model"] or s["gecersizlik"]:
        raise Durdur("Prova, eksik veya teknik geçersiz koşu yayımlanamaz.")
    if not all(s["model"]["denetim"].values()):
        raise Durdur("Gerçek model doğrulaması eksik; yayın durdu.")
    sade = lambda v: v if isinstance(v, (bool, int, float)) else [float(x) for x in v] if isinstance(v, list) else str(v)
    al_ = lambda d, alan: {a: sade(d[a]) for a in alan}
    est = lambda v: {**{a: sade(v[a]) for a in ("ortalama", "aralik95", "aralik975", "koken", "koken_disarida")}}
    T, h = [str(t) for t in s["tohumlar"]], s["hukum"]
    return {
        "sema": SEMA, "surum": SURUM, "kip": "GERCEK_T4", **{a: str(s[a]) for a in ("deney_kimligi", "kosu_kimligi", "baslangic", "bitis")},
        "tohumlar": [int(t) for t in s["tohumlar"]], "ayar": dict(AYAR), "esik": dict(ESIK), "ortam": {a: str(s["ortam"][a]) for a in ("python", "numpy", "makine")},
        "kaynak": {a: str(s["kaynak"][a]) for a in ("tur", "tepki", "yol", "eski_karar")},
        "model": {a: sade(s["model"][a]) for a in ("model", "revizyon", "doku", "parametre_sayisi", "parametre_sha256_sonra", "gpu")},
        "kollar": {k: {t: {**al_(s["kollar"][k][t], ORTAK_ALAN), **{d: {
            **al_(s["kollar"][k][t][d], DUNYA_ALAN2), "egri": al_(s["kollar"][k][t][d]["egri"], ("adim", "kayip", "marj", "dogru", "eski")),
            "takas": al_(s["kollar"][k][t][d]["takas"], ("karar_degisen", "ese_uyan", "marj_degisim")),
            "banka": al_(s["kollar"][k][t][d]["banka"], BANKA_ALAN),
            "yasam": {b: al_(s["kollar"][k][t][d]["yasam"][b], YASAM_ALAN) for b in ("acik", "hep", "ilk")}} for d in DUNYALAR}} for t in T} for k in KOLLAR},
        "istatistik": {a: {k: est(s["istatistik"][a][k]) for k in KOLLAR if k in s["istatistik"][a]} for a in
                       ("ortak", "gecmis_farki", "yasam_farki", "dusuk_farki", "alan_farki", "son_farki", "govde_farki")},
        "hukum": {**{a: {k: str(h[a][k]["hukum"]) for k in KOLLAR} for a in ("oruntu", "eski")}, "yasam": {k: str(h["yasam"][k]) for k in KOLLAR},
                  "qwen": {"hukum": str(h["qwen"]["hukum"]), "dogru_esleme": bool(h["qwen"]["dogru_esleme"]), "basit_kontroller": bool(h["qwen"]["basit_kontroller"]),
                           "tavan_kokenleri": [str(x) for x in h["qwen"]["tavan_kokenleri"]]}},
        "maliyet": {a: float(s["maliyet"][a]) for a in ("kucuk_ag_s", "qwen_s")}}


def tarama2(ad, b):
    if not IZINLI_AD2.match(ad):
        raise Durdur("Yayın izin listesinde olmayan dosya: " + ad)
    if ad.endswith(".npz"):
        temiz_denetle2(b)
        return
    try:
        m = b.decode("utf-8")
    except UnicodeDecodeError:
        raise Durdur("Metin dosyası çözülemedi: " + ad)
    if any(d.search(m) for d in t1.GIZLI_DESEN):
        raise Durdur("Yayın dosyasında gizli anahtara benzeyen dizi bulundu: " + ad)
    if any(d.search(m) for d in t1.KISISEL_DESEN) or DRIVE_NO.search(m):
        raise Durdur("Yayın dosyasında kişisel yol, adres veya Drive kimliği bulundu: " + ad)
    if ad in ("sonuc.json", "SONUC.md") and "/content/" in m:
        raise Durdur("Sonuç dosyasında oturum yolu bulundu: " + ad)
    if ad.endswith(".ipynb") and any(h.get("outputs") or h.get("execution_count") for h in json.loads(m)["cells"]):
        raise Durdur("Defterde temizlenmemiş çıktı var.")


def paket_oku2(hedef):
    d = {}
    for y in sorted(Path(hedef).rglob("*")):
        ad = str(y.relative_to(hedef)).replace(os.sep, "/")
        if y.is_symlink():
            raise Durdur("Yayın dizininde sembolik bağ var: " + ad)
        if y.is_file():
            d[ad] = y.read_bytes()
            tarama2(ad, d[ad])
    return d


def yayin_paketi2(kosu, temiz_ag, hedef):
    s = json.loads(kosu.oku("TEST002.json"))
    d = {"sonuc.json": guzel(acik_sonuc2(s)), "SONUC.md": rapor_metni(s).encode()}
    for ad in KAYNAK_ACIK:
        if not (kosu.d / "kod" / ad).exists():
            raise Durdur("Yayın için gerekli kaynak eksik: " + ad)
        d[ad] = kosu.oku("kod/" + ad)
    toplam = lambda x: "".join("%s  %s\n" % (sha(v), k.split("/")[-1]) for k, v in sorted(x.items())).encode()
    d["SHA256SUMS.txt"] = toplam(d)
    if temiz_ag:
        a = {"temiz_ag/%s_%s_%s.npz" % (t, w, k): kosu.oku("temiz_ag/%s_%s_%s.npz" % (t, w, k)) for t in s["tohumlar"] for w in DUNYALAR for k in KOLLAR}
        a["temiz_ag/BICIM.md"] = ("# Temiz ağ biçimi\n\nAd: köken_dünya_kol.npz. E gömme (8x16; 6 ve 7 ihtiyaç işaretleri), 48 birimli GRU, iki eylem çıkışı. "
                                  "Hiçbiri seçilmiş ana birey değildir. Qwen verisi, banka veya optimizer içermez.\n").encode()
        a["temiz_ag/SHA256SUMS.txt"] = toplam(a)
        d.update(a)
    for ad, v in d.items():
        guvenli_yaz(Path(hedef) / ad, v)
    return paket_oku2(hedef)


BAS2, SON2 = "<!-- QHM:TEST002:BASLA -->", "<!-- QHM:TEST002:BITIR -->"


def readme_guncelle2(eski, s, yol):
    eski = eski if eski is not None else "# Qwen-H3-Memory-\n"
    if (eski.count(BAS2), eski.count(SON2)) not in ((0, 0), (1, 1)) or (BAS2 in eski and eski.index(BAS2) > eski.index(SON2)):
        raise Durdur("Uzak README içindeki TEST002 işaretleri bozuk; üzerine yazılmadı.")
    h = s["hukum"]
    satir = "| %s | [`%s`](%s) | %s | %s | %s | %s |" % (
        s["bitis"][:10], s["kosu_kimligi"], yol, ", ".join(_y(s["kollar"]["YENI_AG"][str(t)]["uzun_ortak_T3"]) for t in s["tohumlar"]),
        HUKUM_YAZI[h["oruntu"]["YENI_AG"]["hukum"]], HUKUM_YAZI[h["eski"]["YENI_AG"]["hukum"]], HUKUM_YAZI[h["qwen"]["hukum"]])
    once = [x for x in eski[eski.index(BAS2):eski.index(SON2)].splitlines() if x.startswith("| 2") and "deneyler/TEST002/" in x and yol not in x] if BAS2 in eski else []
    b = "\n".join([BAS2, "## TEST002", "", "Görev: TEST001'de öğrenmiş küçük ağ, eski kuralı korurken erken bir ihtiyaç işaretine göre karşıt davranmayı öğrenebiliyor mu?", "",
                   "Durum: tamamlandı · " + s["bitis"][:10], ""] + ["- " + x for x in hukum_metni2(s)] +
                  ["", "| Tarih | Koşu | YENİ_AĞ uzun ortak % | Yeni örüntü | Eski beceri | Qwen |", "|---|---|---|---|---|---|"] + once + [satir] +
                  ["", "Kod: [%s](%s/%s) · Sonuç: [SONUC.md](%s/SONUC.md) · Sayılar: [sonuc.json](%s/sonuc.json)" % (DOSYA_PY, yol, DOSYA_PY, yol, yol), "",
                   "Kısıtlar: küçük sentetik simülasyon, üç köken, işletimsel eşikler. Biyolojik iddia yoktur.", SON2])
    return eski[:eski.index(BAS2)] + b + eski[eski.index(SON2) + len(SON2):] if BAS2 in eski else eski.rstrip("\n") + "\n\n" + b + "\n"


class GitHub2(t1.GitHub):
    """TEST001'in tek depolu, yönlendirmesiz, force kullanmayan istemcisi; yalnız TEST002 README bölümü ve iletisi farklıdır."""

    def yayimla(self, dosyalar, s, yol):
        b64 = lambda v: base64.b64encode(v).decode()
        d = self.istek("GET", "")[1]
        if d.get("full_name") != t1.DEPO_AD or d.get("private"):
            raise Durdur("Hedef depo beklenen açık depo değil; yayın durdu.")
        uc = self.uc()
        if uc is None:
            if d.get("size", 0) and d.get("default_branch") != t1.DAL:
                raise Durdur("Depoda %s dalı yok; yayın durdu." % t1.DAL)
            self.istek("PUT", "/contents/README.md", {"message": "Başlangıç", "branch": t1.DAL, "content": b64(b"# Qwen-H3-Memory-\n")})
            uc = self.uc()
        uzak, G = self.agac(uc), t1.git_kimligi
        eski = self.blob(uzak["README.md"]).decode("utf-8") if "README.md" in uzak else None
        tam = {yol + "/" + k: v for k, v in dosyalar.items()}
        for k, v in tam.items():
            if k in uzak and uzak[k] != G(v):
                raise t1.Cakisma("Uzakta aynı yolda farklı içerik var: " + k)
        tam["README.md"] = readme_guncelle2(eski, s, yol).encode()
        yeni, commit, durum = {k: v for k, v in tam.items() if uzak.get(k) != G(v)}, uc, "ZATEN_YAYINDA"
        if yeni:
            parca = []
            for k, v in sorted(yeni.items()):
                i = self.istek("POST", "/git/blobs", {"content": b64(v), "encoding": "base64"})[1]["sha"]
                if i != G(v):
                    raise Durdur("Gönderilen dosya özeti uyuşmadı: " + k)
                parca.append({"path": k, "mode": "100644", "type": "blob", "sha": i})
            taban = self.istek("GET", "/git/commits/" + uc)[1]["tree"]["sha"]
            a = self.istek("POST", "/git/trees", {"base_tree": taban, "tree": parca})[1]["sha"]
            commit = self.istek("POST", "/git/commits", {"message": "TEST002 sonucu: " + s["kosu_kimligi"], "tree": a, "parents": [uc]})[1]["sha"]
            if self.uc() != uc:
                raise t1.Cakisma("Uzak dal bu sırada değişti; üzerine yazılmadı.")
            try:
                kod, _ = self.istek("PATCH", "/git/refs/heads/" + t1.DAL, {"sha": commit, "force": False}, kabul=(422,))
            except t1.BaglantiKoptu:
                kod = 200
            if self.uc() != commit:
                raise t1.Cakisma("Uzak dal ilerledi; üzerine yazılmadı.") if kod == 422 else t1.BaglantiKoptu("Dal güncellemesi doğrulanamadı.")
            durum = "YAYIMLANDI"
        son = self.agac(commit)
        for k, v in tam.items():
            if son.get(k) != G(v) or self.blob(son[k]) != v:
                raise Durdur("Yayımlanan dosya geri okumada uyuşmadı: " + k)
        return {"durum": durum, "commit": commit, "commit_url": t1.DEPO_URL + "/commit/" + commit,
                "url": "%s/tree/%s/%s" % (t1.DEPO_URL, commit, yol), "dosyalar": {k: sha(v) for k, v in sorted(tam.items())}}


def github_bagla2():
    g = t1.github_bagla()                                    # yalnız Colab Secrets: QHM_GITHUB_TOKEN
    return GitHub2(g._a) if g else None


def yayinla2(kosu, temiz_ag, sec, baglayici=github_bagla2):
    if kosu.bitmis() is None:
        raise Durdur("Yayın için bitmiş ve doğrulanmış koşu gerekir.")
    s = json.loads(kosu.oku("TEST002.json"))
    yol = "deneyler/TEST002/%s/%s" % (s["deney_kimligi"], s["kosu_kimligi"])
    if not re.fullmatch(r"deneyler/TEST002/[0-9a-f]{16}/K\d{4}-[0-9a-f]{8}", yol):
        raise Durdur("Yayın yolu güvenli değil.")
    with tempfile.TemporaryDirectory(prefix="qhm2_yayin_") as g:
        d = yayin_paketi2(kosu, temiz_ag, g)
    guvenli_yaz(kosu.d / "yayin" / ("QHM_TEST002_acik%s.zip" % ("_temiz_ag" if temiz_ag else "")), t1.zip_bayt(d), True)
    print("\nGitHub hedefi: %s (herkese açık, dal %s), klasör %s" % (t1.DEPO_URL, t1.DAL, yol))
    ag = [k for k in d if k.endswith(".npz")]
    for k, v in sorted(d.items()):
        if k not in ag:
            print("  %s (%d bayt)" % (k, len(v)))
    if ag:
        print("  temiz_ag/: %d ağ (%d bayt): %s" % (len(ag), sum(len(d[k]) for k in ag), ", ".join(k[9:-4] for k in ag)))
    print("  README.md (yalnız TEST002 bölümü)")
    m = {"durum": "KAPALI", "zaman": simdi()}
    if sec == "SOR":
        sec = sor("Bu dosyalar yukarıdaki açık depoya yayımlansın mı? (E/H) ")
    if sec == "E":
        try:
            git = baglayici()
            if git is None:
                m["durum"] = "GITHUB_BEKLIYOR"
                print("GITHUB_BEKLIYOR: Colab Secrets içinde %s yok. Ekleyip SADECE_GITHUB = E ile çalıştırın." % t1.ANAHTAR_ADI)
            else:
                m.update(git.yayimla(d, s, yol))
        except Durdur as h:
            m.update(durum="CAKISMA" if isinstance(h, t1.Cakisma) else "GITHUB_HATA", neden=str(h))
            print("Yayın tamamlanmadı: %s Deney kaydı sağlam." % h)
    y, bitti = kosu.d / "yayin" / "github_TEST002.json", ("YAYIMLANDI", "ZATEN_YAYINDA")
    if m["durum"] in bitti or not y.exists() or json.loads(y.read_text("utf-8")).get("durum") not in bitti:
        guvenli_yaz(y, guzel(m), True)
    return m


# ───────────────────────── 13. AKIŞ ─────────────────────────
def kok_sec2(drive):
    """(proje kökü, yer). TEST002 yazılır; TEST001 yalnız okunur."""
    if drive == "SOR":
        drive = sor("Drive bağlansın mı? E: TEST001 arşivinizden devam ve özel kayıt. H: bağımsız yerel kip. (E/H) ")
    if drive != "E":
        return (Path("/content") if Path("/content").is_dir() else Path.cwd()) / KOK_ADI, "YEREL"
    try:
        from google.colab import drive as surucu
        surucu.mount("/content/drive")
    except Exception:
        raise Durdur("Google Drive bağlanamadı. Yerel kayda sessizce geçilmedi.") from None
    if not Path("/content/drive/MyDrive").is_dir():
        raise Durdur("Drive bağlı görünüyor ama Drive'ım klasörü açılamadı.")
    y = Path("/content/drive/MyDrive") / KOK_ADI
    t1.paylasim_denetle(y / "TEST002")
    print("Drive bağlı. Paylaşım listesi bu koddan okunamıyor; klasörün özel kaldığını Drive'dan denetleyebilirsiniz.")
    return y, "DRIVE"


def bitmis_ara(kok, kilit):
    a = []
    for y in kok.glob("gercek/*/K*/TAMAM.json"):
        k = Kosu2(y.parent, kilit)
        if KOSU_DESEN.fullmatch(k.kimlik) and json.loads(y.read_text("utf-8")).get("surum") == SURUM:
            a.append((json.loads(k.oku("bitis.json"))["zaman"], str(k.d), k))
    if not a:
        raise Durdur("Yayımlanacak bitmiş koşu bulunamadı. Bu seçenek yeni deney başlatmaz.")
    k = max(a, key=lambda x: x[:2])[2]
    k.bitmis()
    return k


def indir2(kosu):
    d = {**{k: y.read_bytes() for k, y in kosu.degismezler().items()}, "TAMAM.json": kosu.oku("TAMAM.json")}
    y = kosu.d.parent / ("QHM_TEST002_kayit_%s.zip" % kosu.kimlik)
    guvenli_yaz(y, t1.zip_bayt(d), True)
    try:
        from google.colab import files
        files.download(str(y))
    except Exception:
        pass
    print("Tam kayıt ZIP: %s" % y)


def ana(KIP="GERCEK_T4", DRIVE="SOR", GITHUB_YAYIN="SOR", SADECE_GITHUB="H", DEVAM="E", YENI_DENEY="H", TEMIZ_AG_YAYIN="H",
        TEPKI_KAYNAGI="OTOMATIK", proje_kok=None, yer=None, tohumlar=None, cikarim=None, baglayici=github_bagla2):
    for ad, v, ok in (("KIP", KIP, "GERCEK_T4 PROVA_CPU"), ("DRIVE", DRIVE, "SOR E H"), ("GITHUB_YAYIN", GITHUB_YAYIN, "SOR E H"),
                      ("SADECE_GITHUB", SADECE_GITHUB, "E H"), ("DEVAM", DEVAM, "E H"), ("YENI_DENEY", YENI_DENEY, "E H"),
                      ("TEMIZ_AG_YAYIN", TEMIZ_AG_YAYIN, "E H"), ("TEPKI_KAYNAGI", TEPKI_KAYNAGI, "OTOMATIK ARSIV CIKARIM")):
        if v not in ok.split():
            raise Durdur("%s ayarı şunlardan biri olmalı: %s" % (ad, ok))
    gercek = KIP == "GERCEK_T4"
    tohumlar = tuple(tohumlar or (KILITLI_TOHUMLAR if gercek else PROVA_TOHUMLARI))
    if gercek and tohumlar != KILITLI_TOHUMLAR or not gercek and set(tohumlar) & set(KILITLI_TOHUMLAR):
        raise Durdur("Kilitli kökenler yalnız gerçek koşuda ve eksiksiz kullanılabilir.")
    if SADECE_GITHUB == "E" and not gercek:
        raise Durdur("Prova yayımlanamaz.")
    proje_kok, yer = (Path(proje_kok), yer or "YEREL") if proje_kok else kok_sec2(DRIVE)
    kok = proje_kok / "TEST002"
    K = kimlik = None
    if SADECE_GITHUB != "E":
        K = kaynak_sec(KIP, yer, proje_kok, TEPKI_KAYNAGI)
        kimlik = deney_kimligi2(KIP, tohumlar, K)
    kilit = Kilit(kok).al()
    try:
        if SADECE_GITHUB == "E":
            kosu, bitti = bitmis_ara(kok, kilit), True
        else:
            kosu, bitti = kosu_bul2(kok / ("gercek" if gercek else "prova") / kimlik, kilit, DEVAM == "E", YENI_DENEY == "E")
            if not bitti and K["tepki"] == "CIKARIM" and cikarim is None and "tepki" not in kosu.durum["parcalar"]:
                t1.gpu_denetle()                             # T4 yoksa klasör açılmadan dur
        y = kosu.d / "oturum.json"
        guvenli_yaz(y, guzel((json.loads(y.read_text("utf-8")) if y.exists() else []) + [{"zaman": simdi(), "pid": os.getpid(), "bitmis": bitti}]), True)
        if bitti:
            print("Bitmiş koşu doğrulandı (%s). Model indirilmedi, eğitim tekrarlanmadı." % kosu.kimlik)
            s = json.loads(kosu.oku("TEST002.json"))
        else:
            s = deneyi_yap2(kosu, KIP, tohumlar, kimlik, K, cikarim)
        if SADECE_GITHUB != "E":
            goster2(s)
        m = {"durum": "YAYIN_YOK (prova)" if s["kip"] != "GERCEK_T4" else "YAYIN_YOK (teknik geçersiz)"}
        if s["kip"] == "GERCEK_T4" and not s["gecersizlik"]:
            try:
                m = yayinla2(kosu, TEMIZ_AG_YAYIN == "E", "E" if SADECE_GITHUB == "E" else GITHUB_YAYIN, baglayici)
            except Durdur as h:
                m = {"durum": "PAKET_HATASI"}
                print("Açık paket hazırlanamadı: %s Deney kaydı sağlam." % h)
        h = s["hukum"]
        print("\nHüküm  : " + ("TEKNİK GEÇERSİZ" if s["gecersizlik"] else "yeni örüntü %s · eski beceri %s · yaşam %s · Qwen %s" % tuple(HUKUM_YAZI[x] for x in (
            h["oruntu"]["YENI_AG"]["hukum"], h["eski"]["YENI_AG"]["hukum"], h["yasam"]["YENI_AG"], h["qwen"]["hukum"]))))
        print("Kayıt  : %s · %s" % ("Drive" if yer == "DRIVE" else "yerel", kosu.d))
        print("GitHub : " + m["durum"] + (" · " + m["url"] if m.get("url") else ""))
        if yer == "YEREL" and SADECE_GITHUB != "E":
            indir2(kosu)
        return {"sonuc": s, "makbuz": m, "dizin": str(kosu.d)}
    finally:
        kilit.birak()


# ───────────────────────── 14. DEFTER ÜRETİMİ ─────────────────────────
def defter_uret2(dosyalar):
    P, U = "#" + "@param ", "'" * 3
    ayar = [("KIP", ["GERCEK_T4", "PROVA_CPU"]), ("DRIVE", ["SOR", "E", "H"]), ("GITHUB_YAYIN", ["SOR", "E", "H"]), ("SADECE_GITHUB", ["H", "E"]),
            ("DEVAM", ["E", "H"]), ("YENI_DENEY", ["H", "E"]), ("TEMIZ_AG_YAYIN", ["H", "E"]), ("TEPKI_KAYNAGI", ["OTOMATIK", "ARSIV", "CIKARIM"])]
    k = ["#" + "@title QHM TEST002 | İki kaynaklı geçit | bu hücreyi çalıştırın"] + ['%s = "%s" %s%s' % (a, v[0], P, json.dumps(v)) for a, v in ayar]
    k += ["", "# Aşağısı deneyin tam kaynağıdır; elle değiştirmeyin.", "_D = {}"]
    for ad in GOMULU:
        if U in dosyalar[ad] or not dosyalar[ad].endswith("\n"):
            raise Durdur("Kaynak deftere gömülemedi: " + ad)
        k.append("_D[%r] = r%s" % (ad, U + dosyalar[ad] + U))
    k += ["_OZET = " + json.dumps({ad: sha(dosyalar[ad].encode()) for ad in GOMULU}), "import hashlib, importlib.util, pathlib", "for _a, _m in _D.items():",
          "    assert hashlib.sha256(_m.encode()).hexdigest() == _OZET[_a], 'Gömülü kaynak değişmiş: ' + _a",
          "_y = pathlib.Path('/content' if pathlib.Path('/content').is_dir() else '.').resolve() / ('qhm2_kod_' + _OZET['%s'][:12])" % DOSYA_PY,
          "_y.mkdir(exist_ok=True)", "for _a, _m in _D.items():", "    (_y / _a).write_bytes(_m.encode())",
          "_s = importlib.util.spec_from_file_location('qhm_test002', _y / '%s')" % DOSYA_PY, "qhm = importlib.util.module_from_spec(_s); _s.loader.exec_module(qhm)",
          "(_y / qhm.DOSYA_PLAN).write_bytes(qhm.PLAN_METNI.encode())", "(_y / qhm.DOSYA_NB).write_bytes(qhm.defter_uret2(_D).encode())", "try:",
          "    _r = qhm.ana(KIP, DRIVE, GITHUB_YAYIN, SADECE_GITHUB, DEVAM, YENI_DENEY, TEMIZ_AG_YAYIN, TEPKI_KAYNAGI)",
          "except qhm.Durdur as _h:", "    print('\\nDURDU:', _h)"]
    c = lambda m: m.splitlines(True)
    return json.dumps({"cells": [
        {"cell_type": "markdown", "id": "aciklama", "metadata": {}, "source": c(
            "# QHM TEST002: iki kaynaklı geçit\n\nTEST001'de öğrenmiş küçük ağ, eski kuralı korurken erken bir ihtiyaç işaretine göre karşıt davranmayı öğrenebiliyor mu?\n\n"
            "Tek hücreyi çalıştırın. **Drive E**: doğrulanmış TEST001 arşivinizden devam; GPU gerekmez. **Drive H**: bağımsız kip; T4 GPU gerekir.")},
        {"cell_type": "code", "execution_count": None, "id": "test002", "metadata": {"cellView": "form"}, "outputs": [], "source": c("\n".join(k))}],
        "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4", "provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"},
                     "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}, ensure_ascii=False, indent=1) + "\n"


def komut():
    a = argparse.ArgumentParser(description="QHM TEST002")
    a.add_argument("--kip", default="GERCEK_T4", choices=["GERCEK_T4", "PROVA_CPU"])
    for ad, v in (("drive", "SOR"), ("github", "SOR"), ("sadece-github", "H"), ("devam", "E"), ("yeni-deney", "H"), ("temiz-ag-yayin", "H"), ("tepki-kaynagi", "OTOMATIK")):
        a.add_argument("--" + ad, default=v)
    a.add_argument("--kok", default=None, help="proje kökü (isteğe bağlı)")
    o = a.parse_args()
    ana(o.kip, o.drive, o.github, o.sadece_github, o.devam, o.yeni_deney, o.temiz_ag_yayin, o.tepki_kaynagi, proje_kok=o.kok)


if __name__ == "__main__":
    try:
        komut()
    except Durdur as _h:
        print("\nDURDU: %s" % _h)
        sys.exit(2)

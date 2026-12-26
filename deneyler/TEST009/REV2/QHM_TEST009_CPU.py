# -*- coding: utf-8 -*-
"""QHM TEST009 REV1 | Qwen-H3-Memory- | Proje sahibi: Mustafa Akbaş

Öğrenci ne zaman, nerede ve ne kadar değişeceğine kendi deneyiminin hangi bilgisiyle karar verebilir? Yalnız CPU ve NumPy; Qwen çağrılmaz.
TEST001, 002, 004-008 kodları bayt bayt aynıdır; koşuda arşiv özetiyle denetlenir. Bu dosya onların üstüne eklenir, onları değiştirmez.
"""
import os
for _d in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_d, "1")
import copy, importlib.util, io, json, shutil, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
import numpy as np


def modul(ad, dosya):
    s = importlib.util.spec_from_file_location(ad, Path(__file__).resolve().parent / dosya)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


q8 = modul("qhm_test008", "QHM_TEST008_CPU.py")
q7, q6, q5, ortak = q8.q7, q8.q6, q8.q5, q8.ortak
Durdur, sha, guzel, npz_bayt, npz_oku, ag_ozeti, Kaynak = (getattr(ortak, a) for a in ("Durdur", "sha", "guzel", "npz_bayt", "npz_oku", "ag_ozeti", "Kaynak"))
bolme, pay, yuzde, csv_bayt, tr = (getattr(ortak, a) for a in ("bolme", "pay", "yuzde", "csv_bayt", "tr"))
HEPSI, EVRE = q6.HEPSI, q7.EVRE


def rng9(*k):
    return np.random.default_rng([2009] + [int(x) for x in k])


# ───────────────────────── 1. SABİTLER ─────────────────────────
SURUM, SEMA, KOK_ADI = "TEST009-REV1", 9, "Qwen-H3-Memory-"
KAYNAKLAR = {**{k: q8.KAYNAKLAR[k] for k in ("TEST002", "TEST004", "TEST005")}, "TEST008": ("4447c3997a871db5", "K0001-af7b0f6c", "8ceb87151d511434cc1961d926803e54208c514d4830754189e36e57e58e8da0")}
OZET = {"TEST008.json": "c573e0bab8427f07060ced6f6b476e7b8ad59357f8e6502fa3e9b6b95b800936"}
TOHUMLAR, YENI_TOHUM, DUNYALAR = (431, 719, 1013), (2203, 2411, 2633), ("A", "B")
AGLAR = ["%d_%s" % (t, d) for t in TOHUMLAR for d in DUNYALAR]
YENI = ["%d_%s" % (t, d) for t in YENI_TOHUM for d in DUNYALAR]
# Akışlar: başlangıç kopyası, daha önce hiç kullanılmamış olay sırası, bölüm uzunlukları (None: rastgele geçiş zamanı). Y: baştan üretilen yeni kökenler.
KUME9 = {"D1": ("S2", "Y2", 51, (256, 1024, 1024, 1024)), "D2": ("S1", "Y1", 52, None), "Y": ("S1", "Y1", 53, (256, 1024, 1024, 1024))}
ORTAM = ("O", "N", "O", "N")
NOKTA9, FAZ0_NOKTA = (0, 16, 32, 64, 128, 256, 512, 1024), (0, 1, 4, 16, 64, 256, 1024)
# Kapı: son 8 devrenin (128 tur) kendi kararları; çekirdek genişliği 10; açılma eşiği; son kanıttan sonra 768 tur açık kalma.
AYAR9 = {"pencere": 8, "en_az": 4, "genislik": 10.0, "esik": .85, "surme": 768, "hata_esik": 1.0, "mandal_esik": .75, "onem_ort": .998, "koruma": 4.0, "iki": {"sonme": 1 / 2048, "devir": 1 / 64, "iz": .99, "tutarlilik": .25},
         "mandal": {"mandal": 44, "iz": 24, "okuma": 56}, "damitma": {"guncelleme": 3000, "parti": 256, "eski": 32, "hiz": 3e-3, "kirp": 6.0}, "dunya": {"on": (128, 384), "tur": 768}}
_H = {**q8.KOL8["HEPSI"], "kapi": None, "secici": None, "iki": None, "maske": None}
KOL9 = {**{k: {**_H, **q8.KOL8[k]} for k in ("HEPSI", "OLG", "P", "YARIM", "DONUK")}, "KAPI": {**_H, "kapi": "celiski"}, "HATA": {**_H, "kapi": "hata"}, "KARIS": {**_H, "kapi": "karisik"}, "RAST": {**_H, "kapi": "sira"},
        "SEC": {**_H, "secici": "sec"}, "SECONCE": {**_H, "secici": "once"}, "ESNORM": {**_H, "secici": "esnorm"}, "SECRAST": {**_H, "secici": "rast"}, "CEKDON": {**_H, "secici": "cekdon"},
        "IKI": {**_H, "iki": "tutarli"}, "IKIDUZ": {**_H, "iki": "duz"}, "IKIKAPALI": {**_H, "iki": "kapali"}, "MELEZ": {**_H, "kapi": "celiski", "secici": "sec"}}
KOL_ADI9 = {"HEPSI": "HEPSI: her tur öğrenir", "OLG": "OLG: TEST008'in olgunlaşan belleği", "P": "P: hataya bağlı hız (basit rakip)", "KAPI": "KAPI: çelişki kanıtıyla açılan öğrenme", "YARIM": "sabit yarım hız", "HATA": "kapı, ham hatayla", "KARIS": "kapı, karıştırılmış kanıtla", "RAST": "aynı sayıda güncelleme, rastgele zamanda",
            "SEC": "seçici: duyarlılıkla frenlenen adım", "SECONCE": "seçici, fren gradyana", "ESNORM": "aynı adım boyu, tek hız", "SECRAST": "aynı frenler, rastgele bağlantıda", "CEKDON": "çekirdek hep donuk", "IKI": "çift hızlı: tutarlılıkla devir", "IKIDUZ": "çift hızlı: koşulsuz devir", "IKIKAPALI": "çift hızlı: devir kapalı",
            "MELEZ": "kapı + seçici", "MANDAL": "yeni çekirdek (mandal)", "GRU0": "sıfırdan GRU, aynı hazırlık", "MANDALKAPI": "yeni çekirdek + kapı", "D0": "hiç öğrenmeyen kopya"}
ADAY, DOGRULAMA = "KAPI", ("HEPSI", "OLG", "P", "KAPI")
PROTOTIP = ("RAST", "KARIS", "HATA", "YARIM", "SEC", "SECONCE", "ESNORM", "SECRAST", "CEKDON", "IKI", "IKIDUZ", "IKIKAPALI", "MELEZ")
DUNYA = {"O": "sabit bilinen dünya", "g": "ödül gürültüsü artmış", "s": "gözlem sıklığı değişmiş", "k": "kural gerçekten değişmiş"}
OLCEK9 = {**{k: q6.OLCEK[k] for k in ("grup", "devam", "uzak", "bolum", "en_cok")}, "oran": 1}
KURAL9 = {"unutma": -3, "unutma_fark": 3, "O2_fark": 3, "N1_geri": -2, "O6_geri": -3, "yasam_geri": -5, "eski_en_az": 60, "uyum_geri": -3, "uyum_firsat": 5, "mekanizma": 3, "ustunluk": 1, "ekonomi": .7, "yeniden_kurma": 1e-12, "sure_dk": 50, "alan_mb": 400}
SORU = "Drive’a kaydedilsin mi? (E/H) "
PLAN_METNI = r"""# QHM TEST009 deney planı ve karar sözleşmesi (REV1)

Kod, akışlar, ayarlar, eşikler ve sınanacak aday, resmî kökenlerde (431, 719, 1013) ve yeni kökenlerde (2203, 2411, 2633) hiçbir aday sonucu görülmeden kilitlendi. Aday 12 tasarım kökeninin 24 ağında seçildi; sonradan 6 ayrı kökenin 12 ağında ve üç prova kökeninde sınandı. Resmî kökenlerde önceden yalnız TEST008'in kayıtlı durumları okundu ve Faz 0 teşhisi denendi; bunlar aday veya eşik seçiminde kullanılmadı. Doğrulama akışlarının olay sıraları (51, 52, 53) hiçbir provada çalıştırılmadı.

## Soru

Öğrenci ne zaman, nerede ve ne kadar değişeceğine kendi deneyiminin hangi bilgisiyle karar verebilir? Üç şey birlikte istenir: yeni ilişkiyi ilk karşılaşmada güçlü öğrenmek, bilinen ortamda gereksiz yere bozulmamak, gerçekten yeni kural gelince yeniden öğrenebilmek.

## Kilitli aday: KAPI

Son 128 turun (8 devre, en az 4) her kararı i için a_i = seçilen yön x (tek sonuç - sonuç ortalaması) x gecikme izi. Üç karar tek sonucu paylaşır; aynı turun kararları birbirine kanıt sayılmaz. Kararlar, ağın son iç durumunun benzerliğiyle tartılır: K_ij = exp(-10 (1 - cos)). z_i = -sign(m_i) sum_j K_ij a_j / sqrt(sum_j K_ij^2 a_j^2). Kanıt = ortalama(max(z_i, 0)^2). Yani: benzer durumda yaşananlar şimdiki kararın tersini mi destekliyor?

- Kanıt 0,85'e ulaşınca öğrenme açılır; HEPSI'nin aynısı uygulanır. Son yeterli kanıttan 768 tur sonra kapanır.
- Kapanınca hızlı ağırlık bırakılır, kalıcı ağırlık okunur, iyileştirici sıfırlanır. Kapalıyken ileri, geri, moment ve ortalama hesabı yapılmaz.
- Karar bütün devre bittikten sonra verilir ve bir sonraki devrede geçerlidir. Tohum, dünya, evre, geçiş takvimi, mutlak zaman, doğru kapı veya panel sonucu kullanılmaz.

Durum: başlangıçta kapalı. Aynı 96 kayıt (64 yakın tur, 96 yerlik eski pay TEST006-008 ile aynıdır).

## Kilitlemeden önce bilinenler

36 tasarım ağında KAPI - HEPSI ortalaması: N1 -0,7, O2 sonu +6,1 puan; KAPI'nın kendi kaybı -0,9. Tek öğrencinin sonucu 10 puandan fazla oynar. Altı öğrencilik uçtan uca provada (102, 107, 113) aynı aday bütün kapılardan geçemedi: D1'de kayıp -5,6 ve yaşam farkı -6,0 tur, D2'de N1 farkı -4,3. Yani resmî koşunun olumsuz çıkması gerçek bir olasılıktır. Kapılar ve ayarlar bu provadan sonra değiştirilmedi.

Açılıştan sonra kapıyı iyileştirmek için denenen iki ek kural seçilmedi. Deneme aşaması (kalıcı ağırlık, geçici öğrenen kararlarda daha iyi çıkana kadar donuk) gürültüde açılmaları reddetti ama N1'i 2,5-10 puan geriletti. Soğuyarak kapanma ilk 12 ağda iyi, sonraki 24 ağda KAPI'dan kötüydü.

## Aşamalar

1. **Doğrulama (kilitli).** D1: S2/Y2 kopyaları, 256-1024-1024-1024 tur. D2: S1/Y1 kopyaları, rastgele geçiş zamanları. Sıra O1, N1, O2, N2; TEST008'deki tanımın aynısı. Kollar: HEPSI, OLG (TEST008 adayı), P (hataya bağlı hız, tasarımdaki en güçlü basit rakip), KAPI; D0 hiç öğrenmez. N1 sonundaki aynı tam durumdan ayrıca kural değişimi dallanır: gözlem aynı kalır, zemin işareti kapıyı etkilemez olur, bağlamların yarısında doğru kapı ters döner.
2. **Yeni kökenler.** Üç köken x iki dünya TEST001'den TEST005'e kadar baştan üretilir (Qwen seçimi yok) ve D1 düzeninde ayrı raporlanır.
3. **Faz 0.** TEST008'in kayıtlı N1 tam durumundan: tam dondurma, yalnız ortalama (analitik sonuçla karşılaştırılır), yalnız moment, ikisi; ayrıca gerçek eğitim, moment sıfır. 0, 1, 4, 16, 64, 256, 1024 güncellemede hızlı ve kalıcı ağırlık ayrı. Çekirdek tensör aileleri tek tek ve birlikte, iki yönde; özdeş takma, aynı sayıda rastgele koordinat, aynı boyda rastgele değişim, hareketin yarısı. Yalnız bir ailenin hareket ettiği 128 tur, hem HEPSI'nin aynı geçmişinde hem kapalı döngüde.
4. **Eş dünyalar.** HEPSI'nin aynı N1 durumundan 128-384 tur rastgele uzunlukta bilinen O, sonra 768 tur: aynı O; ödül olasılığı 0,65/0,35; olayların çoğu tek zemin ve kısa araya kaymış aynı kural; değişmiş kural. Uzun geçişsiz kontrol ayrıca. Kollar: HEPSI, P, HATA, KAPI, RAST, YARIM. Dış tanı: iki açıklamayı bilen ideal gözlemcinin 20'ye 1 emin olduğu tur.
5. **Dört yönün eşleri (D1 akışı, O2 sonuna kadar).** I: SEC (Adam adımı, onaylanmış kararların karar farkına duyarlılıkla frenlenir), SECONCE (fren gradyana), ESNORM (aynı adım boyu, tek hız), SECRAST (aynı frenler rastgele bağlantıda), CEKDON (çekirdek hep donuk). II: IKI (geçici iz f, kalıcı k; okuma k+f; aynı yönde yinelenen değişim kalıcıya devredilir), IKIDUZ (koşulsuz devir), IKIKAPALI (devir yok). III: KARIS (durum-sonuç bağı karıştırılmış kanıt), RAST (aynı öğrencide aynı sayıda güncelleme, rastgele devrede), HATA (kapı ham hatayla), YARIM. Melez: KAPI + SEC.
6. **Yeni çekirdek (IV).** Bir kez yazılan mandallar (MIMARI_DENKLEMLER.md). Mandal ve rastgele başlayan GRU, aynı kökenin D0 kararlarından aynı dizilerle, 3000'er güncellemeyle hazırlanır; doğru kapı verilmez. Sonra O1, N1, O2 ve kural değişimi. Doluluk çıkarma, bozma, sıfırlama, durum silme, geri takma.

Prototipler ve yeni çekirdek açıklayıcıdır; hükmü değiştiremez ve aday değiştirmez. Tasarımda elenenler: melez (N'yi yavaş öğrendi), ham hata kapısı (gürültüde hep açık), karışık kanıt, mandal + kapı (değişen kurala uyumu ve TEST001'i zayıf).

## Kapılar (altı öğrencinin ortalaması, yüzde puan, yalnız kalıcı ağırlıkla, ayrı süreçte)

1. N6(O2) - N6(N1) ≥ -3.
2. Bu değişim HEPSI'ninkinden en az 3 puan iyi.
3. O2 sonunda N6, HEPSI'den en az 3 puan yüksek.
4. N1 sonunda N6, HEPSI'den en çok 2 puan geri.
5. N1 ve O2 sonunda O6, D0'dan en çok 3 puan geri.
6. N1 ve O2 sonunda O6, HEPSI'den en çok 3 puan geri.
7. N1 ve O2 sonunda iki dünyada yaşam, HEPSI'den en çok 5 tur geri.
8. TEST001 her öğrencide, N1, O2 ve N2 sonunda en az 60/64.
9. Kural değişince ilk 256 turun ortalaması (16, 32, 64, 128, 256. tur) ve son doğruluk HEPSI'den en çok 3 puan geri. HEPSI'nin kendisi 5 puandan az öğreniyorsa sınama ayırt edici değildir; bu kapı BELİRSİZ sayılır ve geçilmiş olmaz.

TEST004 ve düşük stok ayrıca bildirilir.

## Hükümler (ayrı)

**Genel başarı**
- **GEÇERSİZ:** eksik aşama veya tutmayan bütünlük denetimi.
- **DURDUR:** aday D1 veya D2'de 5, 7 veya 8. kapıyı geçemezse (ciddi zarar).
- **DESTEKLENDİ:** D1 ve D2'nin ikisinde bütün kapılar geçer ve yön kararlıdır: D1'de üç kökenin üçünde O2 farkı ve kayıp farkı artı; D2'de iki fark da artı.
- **BELİRSİZ:** yalnız biri geçerse; ikisi geçip yön kararsızsa; ya da tek eksik uyum sınamasının ayırt edici olmamasıysa.
- **OLUMSUZ:** hiçbiri geçmezse.

**Mekanizma desteği.** Dört ölçüt: karışık kanıt N1'de en az 3 puan geri; rastgele zamanda aynı sayıda güncelleme N1'de en az 3 puan geri; açık kalma payı kural değişiminde gürültüdekinden en az 0,25 fazla; gürültüde ham hata kapısınınkinden en az 0,25 az. Dördü tutarsa DESTEKLENDİ, iki veya üçü tutarsa BELİRSİZ, değilse DESTEKLENMEDİ.

**Basit rakibe üstünlük.** O2 sonunda N6 iki akışta da P'den en az 1 puan yüksekse DESTEKLENDİ. Değilse üstünlük gösterilmemiştir.

**Hesap ekonomisi.** Güncelleme HEPSI'nin en çok %70'i ve eğitim işlemci süresi daha az.

**Yeni kökenler.** Aynı dokuz kapı; yalnız iki fark da artıysa BELİRSİZ. Genel hükmü değiştirmez, ayrı yazılır.

Köken çıkarma, en kötü öğrenci ve aralıklar bildirilir, hükmü değiştirmez. Üç kökenle kesin genelleme yapılmaz.

## Süre

Kısa bir pilot bütün süreyi kestirir. 50 dakika aşılacaksa ikincil aşamalar sırayla (yeni çekirdek, prototipler, Faz 0, eş dünyalar) altı yerine üç öğrenciyle koşulur. Doğrulama ve yeni köken örnekleri küçültülmez, hiçbir yön düşmez. Kesilen koşu aynı hücreyle kaldığı aşamadan sürer.
"""


# ───────────────────────── 2. AKIŞLAR, EŞ DÜNYALAR, YENİ SAKLI ÖRNEKLER ─────────────────────────
def uzunluklar(kume):
    """D2'de geçiş zamanı 16'nın katı olarak rastgeledir; hiçbir kola bildirilmez."""
    if KUME9[kume][3] is not None:
        return KUME9[kume][3]
    r = rng9(1, KUME9[kume][2])
    return tuple(int(16 * r.integers(a // 16, b // 16 + 1)) for a, b in ((128, 384), (768, 1280), (768, 1280), (768, 1280)))


def oran9(n, olcek):
    return max(16, n // olcek["oran"] // 16 * 16)


def kes(b, n):
    return {k: v[:n // 16] for k, v in b.items()}


def bolum9(tohum, kume, i, olcek=OLCEK9):
    """TEST006 olay üreteci, yeni sıra numaraları. Kol ve ölçüm sonucu girmez."""
    n = uzunluklar(kume)[i]
    return kes(q6.bolum_kur(tohum, KUME9[kume][2], 60 + i, ORTAM[i], n), oran9(n, olcek))


def kural_degis(b):
    """Gerçek kural değişimi: gözlem aynı kalır, zemin işareti artık kapıyı etkilemez. Bağlamların yarısında doğru kapı ters döner."""
    v = b["v"].copy()
    v[..., 1] = 0
    return {**b, "v": v}


def siklik(tohum, sira, evre, tur):
    """Kural aynı, gözlem sıklığı değişik: olayların çoğu tek zemin ve kısa araya kayar. Yaşam ve ihtiyaç düzeni korunur."""
    a, R, r = q6.bolum_kur(tohum, sira, evre, "O", tur * 4), tur // 16, rng9(2, sira, evre)
    N = a["v"].shape[0] * 48
    v, L = a["v"].reshape(N, -1), a["L"].reshape(N)
    w, o = np.where(v[:, 1] == 1, .85, .15) * np.where(L == 4, .85, .15), {k: x[:R].copy() for k, x in a.items()}
    iht = o["v"][..., 0].copy()
    for n in (0, 1):
        c, m = np.flatnonzero(v[:, 0] == n), iht == n
        s = r.choice(c, int(m.sum()), replace=False, p=w[c] / w[c].sum())
        for k in ("no", "L", "v", "D", "S", "U"):
            o[k][m] = a[k].reshape((N,) + a[k].shape[3:])[s]
    U = o["U"]
    o["iz"] = q6.AYAR["iz_sonum"] ** np.concatenate([np.cumsum(U[:, :, ::-1], 2)[:, :, ::-1][:, :, 1:], np.zeros(U.shape[:2] + (1,), np.int64)], 2)
    return o


def dunyalar(tohum, kume, olcek):
    """Aynı N1 kopyasından: önce rastgele uzunlukta bilinen O, sonra dört eş dünya. Hiçbiri öğrenciye bildirilmez."""
    s, (a, b) = KUME9[kume][2], AYAR9["dunya"]["on"]
    on = oran9(int(16 * rng9(3, s, tohum).integers(a // 16, b // 16 + 1)), olcek)
    n = oran9(AYAR9["dunya"]["tur"], olcek)
    x = q6.bolum_kur(tohum, s, 71, "O", n)
    return q6.bolum_kur(tohum, s, 70, "O", on), {"O": x, "g": q7.gurultu(x), "s": siklik(tohum, s, 71, n), "k": kural_degis(x)}, on, n


def panel9(olcek):
    """Kapalı öneklerin TEST001-008'de ölçülmemiş 6 aralı devamları."""
    g, n = bolme()[olcek["grup"]], {}
    P8, n6, o6_ = q8.panel8(olcek), q6.panel6(olcek)[6], q5.panel5(q8.o5_olcek(olcek))[6]
    eski = np.concatenate([n6, o6_, P8["N"], P8["O"], q6.panel6(q6.OLCEK)[6], q5.panel5(q5.OLCEK)[6]] + ([] if olcek["grup"] != "sinama" else [q8.panel8(q8.OLCEK8)[k] for k in "NO"]))
    for ad, e, no in (("N", n6, 1), ("O", o6_, 2)):
        n[ad] = np.concatenate([rng9(4, no, a).choice([x for x in a * 16 + np.arange(16) if x not in eski], len(e) // len(g), replace=False) for a in g])
    return n


class Olcer9(q8.Olcer8):
    """TEST007 ölçeri, 6 aralı N ve O dizileri yeni devamlardan. Öğrenciye hiçbir şey dönmez."""

    def __init__(self, tohum, dunya, olcek):
        super().__init__(tohum, dunya, olcek)
        P, t = panel9(olcek), self.T[6]
        t["ara"] = np.repeat(P["N"], 32)
        self.D[t["yer"]] = q6.genis6(q6.dizi6(tohum, t["ara"], 6, t["v"]))
        t = self.To[6]
        t["ara"] = np.repeat(P["O"], 16)
        self.Do[t["yer"]] = q5.genis(q5.dizi5(tohum, t["ara"], 6, t["v"]))
        v = t["v"].copy()
        v[:, 1] = 0
        self.kural_y = q5.hedef5(v, dunya) == 1

    def kural(self, p):
        """Değişen kuralla doğru kapı oranı, saklı O dizilerinde. Eski kuralın tam bilgisi burada %50 verir."""
        return pay((self.o6_fark(p) > 0) == self.kural_y)

    def yeni(self, p):
        """N panelinin bütün uzunlukları: karar farkı."""
        return ortak.tara(p, self.D, self.U)


def akis_denetimi9(olcek):
    """Sızıntı: akışlar yalnız eğitim önekleri; panel yalnız kapalı önekler ve ölçülmemiş diziler; akışlar önceki koşulardan farklı."""
    o, b, P, kim = {}, bolme(), panel9(olcek), {}
    for ad, n in P.items():
        o["panel_%s_kapali_onek" % ad] = bool(np.isin(n // 16, b[olcek["grup"]]).all() and not np.isin(n // 16, b["egitim"]).any())
        e = np.concatenate([q8.panel8(q8.OLCEK8)[ad], q6.panel6(q6.OLCEK)[6] if ad == "N" else q5.panel5(q5.OLCEK)[6]])
        o["panel_%s_yeni" % ad] = bool(not np.isin(n, e).any() and len(set(n.tolist())) == len(n))
    kimlik = lambda x: sha(np.c_[x["no"].ravel(), x["L"].ravel(), x["v"].reshape(-1, x["v"].shape[-1])].astype("<i8").tobytes())
    eski = {kimlik(q7.bolum7(431, s, a, i)) for _, _, s in q7.KUME7.values() for a in q7.AKIS for i in range(len(q7.AKIS[a]))} | {kimlik(q8.bolum8(431, z, i)) for z in q8.KUME8 for i in range(4)}
    for z in KUME9:
        for i in range(4):
            x = bolum9(431, z, i)
            kim["%s_%s" % (z, EVRE[i])] = kimlik(x)
            o["%s_%s_yalniz_egitim" % (z, EVRE[i])] = bool(np.isin(x["no"] // 4 ** (x["L"] - 4), b["egitim"]).all())
    on, W, _, _ = dunyalar(431, "D1", OLCEK9)
    o["dunyalar_yalniz_egitim"] = bool(all(np.isin(x["no"] // 4 ** (x["L"] - 4), b["egitim"]).all() for x in [on, *W.values()]))
    o["kural_degisiminde_gozlem_ayni"] = bool(np.array_equal(W["k"]["D"], W["O"]["D"]) and np.array_equal(W["k"]["u"], W["O"]["u"]))
    o["akislar_yeni"] = len(set(kim.values())) == 12 and not set(kim.values()) & eski
    o["kokenler_ayrik"] = not set(TOHUMLAR) & set(YENI_TOHUM)
    if not all(o.values()):
        raise Durdur("Akış veya panel denetimi geçmedi: %s" % [k for k, v in o.items() if not v])
    return {"denetim": o, "ozet": kim, "uzunluk": {z: uzunluklar(z) for z in KUME9}, "kural_ters_donen_baglam": float((W["k"]["v"] != W["O"]["v"]).any(-1).mean()), "siklik_zemin1_pay": float(W["s"]["v"][..., 1].mean())}


# ───────────────────────── 3. YENİ ÇEKİRDEK: BİR KEZ YAZILAN MANDALLAR ─────────────────────────
# g = sig(gW[x] + o A + gb);  o' = o + (1 - o) g;  h' = h + (1 - o) g tanh(iV[x] + ic);  l' = l + r (tanh(lV[x] + lc) - l);  m = Yd tanh([h, o, l] K + c) + ba
# Durumdan duruma ağırlık matrisi, unutma kapısı ve silme yoktur: dolan mandal bir daha yazılamaz. Kapıyı yalnız gözlem ve doluluk açar.
MAN = ("gW", "gA", "gb", "iV", "ic", "lV", "lc", "lr", "K", "c", "Yd", "ba")
CEKIRDEK = q8.KATMAN["tekrarlayan çekirdek"]


def sig(x):
    return 1 / (1 + np.exp(-x))


def mandal_kur(r):
    a = AYAR9["mandal"]
    H, L, Q, n = a["mandal"], a["iz"], a["okuma"], lambda *s: r.normal(size=s)
    return {"gW": 2 * n(8, H), "gA": 2 * n(H, H) / np.sqrt(H), "gb": n(H) - 1.5, "iV": 1.5 * n(8, H), "ic": .3 * n(H), "lV": 1.5 * n(8, L), "lc": .3 * n(L), "lr": np.linspace(-1, 4, L), "K": n(2 * H + L, Q) / np.sqrt(H), "c": .5 * n(Q), "Yd": .1 * n(Q, 1), "ba": np.zeros(1)}


def gru_kur(r, p):
    """Kontrol: TEST005 ağının biçiminde, rastgele başlayan GRU."""
    w = {k: r.normal(size=v.shape) * (1. if k == "E" else 1 / np.sqrt(v.shape[0]) if v.ndim == 2 else 0.) for k, v in p.items()}
    w["bz"], w["Yd"] = w["bz"] - 1., w["Yd"] * .3
    return w


def ileri_m(p, B, f=np.float32):
    P = {k: p[k].astype(f) for k in MAN}
    H, L, N = P["gb"].size, P["lc"].size, int(B.bas[-1])
    r, V, V2 = sig(P["lr"]), np.tanh(P["iV"] + P["ic"]), np.tanh(P["lV"] + P["lc"])
    S, OP, G, LP, I = np.empty((N, 2 * H + L), f), np.empty((N, H), f), np.empty((N, H), f), np.empty((N, L), f), np.empty(N, np.int64)
    o, h, l = np.zeros((1, H), f), np.zeros((1, H), f), np.zeros((1, L), f)
    for t in range(B.T):
        s, i, a = slice(B.bas[t], B.bas[t + 1]), B.isaret[t], B.ana[t]
        op, lp = o[a], l[a]
        g = sig(P["gW"][i] + op @ P["gA"] + P["gb"])
        u = g * (1 - op)
        o, h, l = op + u, h[a] + u * V[i], lp + r * (V2[i] - lp)
        S[s, :H], S[s, H:2 * H], S[s, 2 * H:], OP[s], G[s], LP[s], I[s] = h, o, l, op, g, lp, i
    son = S[B.son]
    q = np.tanh(son @ P["K"] + P["c"])
    return (q @ P["Yd"][:, 0] + P["ba"][0]).astype(np.float64), (P, OP, G, LP, I, V, V2, r, son, q)


def geri_m(p, B, on, dm):
    P, OP, G, LP, I, V, V2, r, son, q = on
    f, H, L, N = son.dtype, P["gb"].size, P["lc"].size, len(OP)
    dm = dm.astype(f)
    dq = dm[:, None] * P["Yd"][:, 0] * (1 - q * q)
    D, DA, DV, DL, dr = np.zeros((N, 2 * H + L), f), np.empty((N, H), f), np.empty((N, H), f), np.empty((N, L), f), np.zeros(L, f)
    np.add.at(D, B.son, dq @ P["K"].T)
    for t in range(B.T - 1, -1, -1):
        s = slice(B.bas[t], B.bas[t + 1])
        dh, do, dl, g, op, i = D[s, :H], D[s, H:2 * H], D[s, 2 * H:], G[s], OP[s], I[s]
        du = do + dh * V[i]
        da = du * (1 - op) * g * (1 - g)
        DV[s], DA[s], DL[s] = dh * g * (1 - op), da, dl * r
        dr += (dl * (V2[i] - LP[s])).sum(0)
        if t:
            D[B.bas[t - 1] + B.kes_ana[t]] += np.add.reduceat(np.concatenate([dh, do - du * g + da @ P["gA"].T, dl * (1 - r)], 1), B.kes[t], 0)
    O = np.zeros((8, N), f)
    O[I, np.arange(N)] = 1
    v, v2 = (O @ DV) * (1 - V * V), (O @ DL) * (1 - V2 * V2)
    g = {"gW": O @ DA, "gA": OP.T @ DA, "gb": DA.sum(0), "iV": v, "ic": v.sum(0), "lV": v2, "lc": v2.sum(0), "lr": dr * r * (1 - r), "K": son.T @ dq, "c": dq.sum(0), "Yd": (q.T @ dm)[:, None], "ba": np.array([dm.sum()])}
    return {k: x.astype(np.float64) for k, x in g.items()}


def tara_m(p, D, U, kip="acik"):
    """Okuyucu, float64. kip: acik | mandalsiz (doluluk hep sıfır: mandal üzerine yazılır) | sil (2. işaretten sonra durum sıfırlanır)."""
    c, H, L, r = np.zeros(len(D)), p["gb"].size, p["lc"].size, sig(p["lr"])
    for n in np.unique(U):
        i = np.where(U == n)[0]
        d, o, h, l = np.zeros(len(i), np.int64), np.zeros((1, H)), np.zeros((1, H)), np.zeros((1, L))
        for t in range(n):
            u, d = np.unique(d * 8 + D[i, t], return_inverse=True)
            a, x = u // 8, u % 8
            if kip == "sil" and t == 2:
                o, h, l = o * 0, h * 0, l * 0
            o_ = o[a] * 0 if kip == "mandalsiz" else o[a]
            w = sig(p["gW"][x] + o_ @ p["gA"] + p["gb"]) * (1 - o_)
            v = np.tanh(p["iV"][x] + p["ic"])
            h = (1 - w) * h[a] + w * v if kip == "mandalsiz" else h[a] + w * v
            o, l = o_ + w, l[a] + r * (np.tanh(p["lV"][x] + p["lc"]) - l[a])
        c[i] = (np.tanh(np.concatenate([h, o, l], 1) @ p["K"] + p["c"]) @ p["Yd"][:, 0] + p["ba"][0])[d]
    return c


# Çekirdek seçimi yalnız ağın anahtarlarına bakar; GRU ağlarında özgün fonksiyonlar aynen çalışır (sınanır).
_ileri6, _geri6, _tara = q6.ileri6, q6.geri6, ortak.tara


def ileri9(p, B):
    return ileri_m(p, B) if "gW" in p else _ileri6(p, B)


def geri9(p, B, on, dm, hepsi=True):
    return geri_m(p, B, on, dm) if "gW" in p else _geri6(p, B, on, dm, hepsi)


def tara(p, D, U, *a, **k):
    return tara_m(p, np.asarray(D), np.asarray(U)) if "gW" in p else _tara(p, D, U, *a, **k)


q6.ileri6, q6.geri6 = ileri9, geri9
for _m in (ortak, q5, q6, q7, q8):
    _m.tara = tara


# ───────────────────────── 4. ÖĞRENCİ ─────────────────────────
def celiski_kaniti(a, x, m, t):
    """Yaşanmış kararlardan: benzer iç durumdaki öteki turların sonucu, şimdiki kararın tersini mi destekliyor?
    a: seçilen eylemin yönü x (tek sonuç - beklenen ortalama) x gecikme izi. Üç karar tek sonucu paylaşır; aynı turun kararları birbirine kanıt sayılmaz.
    Dönen: karar başına ters yöndeki kanıtın (z puanı) artı kısmının karesinin ortalaması. Gürültüde küçük, kararın yanlış olduğu bağlamlar varsa büyüktür."""
    x = x - x.mean(0)
    x = x / (np.linalg.norm(x, axis=1, keepdims=True) + 1e-12)
    K = np.exp(-(1 - x @ x.T) * AYAR9["genislik"])
    K[t[:, None] == t[None]] = 0
    z = -np.sign(m) * (K @ a) / np.sqrt((K ** 2) @ (a ** 2) + 1e-9)
    return float((np.clip(z, 0, None) ** 2).mean())


class Ogrenci9(q8.Ogrenci8):
    """HEPSI, OLG, P, YARIM ve DONUK ayarlarında TEST008 öğrencisiyle bayt bayt aynıdır.
    kapi  : kapalıyken güncelleme hesabı yapılmaz (ileri, geri, moment, ortalama yok) ve kararlar kalıcı ağırlıkla verilir. Açılışı kendi kanıtı belirler.
    secici: Adam adımı, onaylanmış kendi kararlarının duyarlılığıyla frenlenir.
    iki   : kalıcı ağırlık k ile sönen geçici iz f ayrı tutulur; okuma k+f, temiz okuma yalnız k."""

    def __init__(self, p0, kol, *a, ag0=None, acik_sira=None, esik=None, **k):
        super().__init__(p0, {**_H, **kol}, *a, **k)
        if ag0 is not None:
            self.p = {x: v.astype(np.float64).copy() for x, v in ag0.items()}
            self.og = MAN if "gW" in ag0 else HEPSI
            self.yavas = {x: self.p[x].copy() for x in self.og}
            self.opt = q6.Adam6(self.opt.hiz, self.p, self.og)
        n = self.opt.m.size
        self.esik = esik or (AYAR9["hata_esik"] if self.c["kapi"] == "hata" else AYAR9["esik"])
        self.acik, self.son_kanit, self.pencere9, self.kapi_iz, self.acik_sira = self.c["kapi"] is None, -10 ** 9, [], [], acik_sira
        self.mal["geri_dizi"] = 0
        self.r["secici"] = rng9(10, self.sira)
        self.onem, self.onem_n, self.fren, self.adim_orani = np.zeros(n), 0, np.ones(n), []
        self.karis9 = rng9(11, self.sira).permutation(n)
        self.sabit = np.ones(n)
        if self.c["secici"] == "cekdon" or self.c["maske"]:
            acik = [x for x in self.og if x not in CEKIRDEK] if self.c["secici"] == "cekdon" else self.c["maske"]
            for x, d, _ in self.opt.bicim:
                self.sabit[d] = float(x in acik)
        self.iki = {"k": self.opt.duz(self.p), "f": np.zeros(n), "s": np.zeros(n)} if self.c["iki"] else None

    # ── kapı ──
    def kapat(self):
        """Kapanış: geçici hızlı ağırlık bırakılır, kalıcı ağırlık okunur, iyileştirici sıfırlanır."""
        self.acik = False
        for k in self.og:
            self.p[k] = self.yavas[k].copy()
        self.opt.m[:], self.opt.v[:], self.opt.n[:], self.opt.t = 0, 0, 0, 0

    def _kapi_isle(self, a, x, m, taze):
        """Bütün devre bittikten sonra çalışır; karar bir sonraki devreye uygulanır."""
        k = self.c["kapi"]
        if k == "sira":
            i = self.tur // 16
            self.acik = bool(self.acik_sira[i]) if i < len(self.acik_sira) else self.acik
            self.kapi_iz.append([self.tur, 0.0, int(self.acik)])
            return
        self.pencere9 = (self.pencere9 + [np.c_[a, m, np.repeat(np.arange(16), 3) + self.tur, np.full(48, taze), x]])[-AYAR9["pencere"]:]
        kanit = 0.0
        if len(self.pencere9) >= AYAR9["en_az"]:
            z = np.concatenate(self.pencere9)
            if k == "hata":
                kanit = float(z[:, 3].mean())
            else:
                g = z[:, 4:]
                if k == "karisik":                           # aynı sonuçlar ve durumlar, bağları kopuk
                    g = g[rng9(12, self.sira, self.tur).permutation(len(g))]
                kanit = celiski_kaniti(z[:, 0], g, z[:, 1], z[:, 2])
        if kanit >= self.esik:
            self.son_kanit, self.acik = self.tur, True
        elif self.acik and self.tur - self.son_kanit >= AYAR9["surme"]:
            self.kapat()
        self.kapi_iz.append([self.tur, round(kanit, 6), int(self.acik)])

    # ── bağlantı duyarlılığı: onaylanmış kendi kararlarının farkını en çok oynatan ağırlıklar ──
    def _onem_isle(self, S, U, y):
        P = q6.Agac(S.reshape(-1, q5.GENIS), U.ravel())
        _, on = q6.ileri6(self.p, P)
        dm = self.r["secici"].choice([-1., 1.], 48) * np.repeat(y > 0, 3)
        g, c = self.opt.duz(q6.geri6(self.p, P, on, dm, True)), AYAR9["onem_ort"]
        self.mal["geri_dizi"] += P.n
        self.onem_n += 1
        self.onem = c * self.onem + (1 - c) * g * g / max(1, 3 * int((y > 0).sum()))
        o = self.onem / (self.onem.mean() + 1e-12)
        self.fren = 1 / (1 + AYAR9["koruma"] * (o[self.karis9] if self.c["secici"] == "rast" else o))

    def _adim(self, z, m, g, agirlik, P, on):
        s, i, o = self.c["secici"], self.c["iki"], self.opt
        if self.c["adimsiz"] or not (s or i or self.c["maske"]):
            self.mal["geri_dizi"] += 0 if self.c["adimsiz"] else P.n
            return super()._adim(z, m, g, agirlik, P, on)
        self.mal["geri_dizi"] += P.n
        G, c = q6.geri6(self.p, P, on, (g * agirlik[:, None]).ravel(), True), q6.AYAR["yavas"]
        if s == "once":
            G = o.ac(o.duz(G) * self.fren)
        w, p = o.duz(self.p), dict(self.p)
        o.adim(p, {x: self.yavas[x] for x in self.og}, G)     # momentler ilerler; yavaş ortalama aşağıda gerçek ağırlıktan hesaplanır
        d = o.duz(p) - w
        if s in ("sec", "rast"):
            e = d * self.fren
        elif s == "esnorm":
            e = d * (np.linalg.norm(d * self.fren) / (np.linalg.norm(d) + 1e-12))
        else:
            e = d * self.sabit
        self.adim_orani.append(float(np.linalg.norm(e) / (np.linalg.norm(d) + 1e-12)))
        if not i:
            w = w + e
            self.p.update(o.ac(w))
            self.yavas.update(o.ac(np.where(self.sabit > 0, c * o.duz(self.yavas) + (1 - c) * w, o.duz(self.yavas))))
            return
        a, q = AYAR9["iki"], self.iki
        q["f"] = (1 - a["sonme"]) * q["f"] + d                # geçici iz: yazma ve sönme
        q["s"] = a["iz"] * q["s"] + (1 - a["iz"]) * np.sign(d)       # aynı yönde yinelenen değişim kanıtı
        u = {"tutarli": np.clip(np.abs(q["s"]) / a["tutarlilik"], 0, 1) ** 2, "duz": 1.0, "kapali": 0.0}[i]
        t = a["devir"] * u * q["f"]
        q["k"], q["f"] = q["k"] + t, q["f"] - t               # devir: toplam okuma değişmez, geçiciden kalıcıya geçer
        self.p.update(o.ac(q["k"] + q["f"]))
        self.yavas.update({x: v.copy() for x, v in o.ac(q["k"]).items()})

    def _devre_yasa(self, x, r, kayit, zorla):
        """TEST008 devresi. Fark: kapı kapalıyken eğitim döngüsü kayıt yazmaktan ibarettir; hesap gerçekten atlanır."""
        V, K, c, A = 16, 3, self.c, q6.AYAR
        S, U, v, iz = x["S"][r], x["U"][r], x["v"][r], x["iz"][r]
        P, m, on = self._ileri(S, U)
        q = x["kesif"][r]
        eyl = np.where(q[..., 0] < A["kesif"], q[..., 1] < .5, m > 0).astype(np.int64)
        if kayit is None:
            cv = self.cevre
            cv.tur_ac(x["D"][r], U, v, self.d, x["u"][r])
            for j in range(K):
                for _ in cv.gozlemler(j):
                    pass
                cv.karar(j, eyl[:, j])
            cv.bekle(0)
            fark, once, stok, olen = cv.sonuc()
            en_az, dogru = stok.min(1), cv.denetci()[0]
            self.say["olum"] += len(olen)
        else:
            eyl, fark, once, en_az = (kayit[a][self.tur // V].astype(np.int64) for a in ("eylem", "fark", "once", "en_az"))
            dogru = q6.hedef6(v, self.d)
        self.say["karar"] += V * K
        e, y = np.where(eyl == 1, 1.0, -1.0), np.where(fark >= 0, 1.0, -1.0)
        yeni = {"S": S, "U": U, "e": e, "w": iz, "y": y, "o": np.full(V, self.ort), "tip": np.zeros(V, np.int64), "bagli": np.zeros(V, np.int64), "m0": np.zeros((V, 3))}
        _, h0 = q6.tur_turevi(m, yeni)
        taze = float((h0 ** 2).mean())
        if c["hiz"] == "hata":
            a_, b_, t_ = q8.AYAR8["hata"]
            self.hata_ort = q8.AYAR8["hata_ort"] * self.hata_ort + (1 - q8.AYAR8["hata_ort"]) * taze
            self.carp = float(np.clip((self.hata_ort - a_) / (b_ - a_), t_, 1))
        a, no0, sinir, acik = self.B.a, self.tur, np.cumsum((0,) + A["yedek"]), self.acik
        kanit = (((y - self.ort)[:, None] * e * iz).ravel(), np.asarray(on[9] if len(on) == 10 else on[6], float), m.ravel()) if c["kapi"] not in (None, "sira") else None
        for i in range(V):
            if acik:
                tek = {k: z[i:i + 1] for k, z in yeni.items()}
                if self.B.k == 0:
                    bi, z = None, [tek] * c["sunum"]
                else:
                    bi = self.r["banka"].integers(0, self.B.k, c["sunum"] - 1)
                    z = [tek, self.B.al(bi)]
                nb = c["sunum"]
                if self.Z is not None:
                    z = z + [self.Z.al(np.concatenate([self.r["yedek"].integers(sinir[j], sinir[j + 1], n) for j, n in enumerate(A["yedek_sunum"])]))]
                z = {k: np.concatenate([b[k] for b in z]) for k in q6.ALAN}
                P, m, on = self._ileri(z["S"], z["U"])
                g, h = q6.tur_turevi(m, z)
                if bi is not None:
                    np.add.at(a["sunum"], bi, 1)
                    a["hata"][bi] = np.abs(h[1:nb])
                w = np.full(len(g), 1 / 16)
                w[:nb] *= c["taze"]
                w[nb:] *= c["eski"]
                self._adim(z, m, g, w, P, on)
                self.say["guncelleme"] += 1
                self.say["yeni_sunum"] += nb
                self.say["eski_sunum"] += 0 if self.Z is None else sum(A["yedek_sunum"])
            else:
                self.mal["atlanan_adim"] += 1
            self.tur += 1
            self.r["cikar"].random()
            j = self.B.k if self.B.k < self.B.kap else int(np.argmin(a["no"]))
            self.B.k = max(self.B.k, j + 1)
            self.B.koy(j, {**{k: b[i] for k, b in yeni.items()}, "no": no0 + i, "sunum": 0, "hata": abs(h0[i]), "dusuk": en_az[i] <= q5.AYAR5["dusuk"]})
        if c["canli"]:
            self._canli(no0, yeni)
        if c["secici"] in ("sec", "once", "esnorm", "rast"):
            self._onem_isle(S, U, y)
        self.ort = A["ortalama"] * self.ort + (1 - A["ortalama"]) * float(y.mean())
        self.birim_tur += self.p["c"].size * V
        for k, b in (("eylem", eyl), ("fark", fark), ("once", once), ("en_az", en_az), ("dogru", eyl == dogru)):
            self.kay.setdefault(k, []).append(np.asarray(b).astype(np.int8))
        self.olcu.append([taze, self.carp])
        if c["kapi"]:
            self._kapi_isle(*(kanit or (None,) * 3), taze)

    def durum(self):
        d = super().durum()
        d.update({"9/onem": self.onem.copy(), "9/fren": self.fren.copy(), "9/kapi_iz": np.array(self.kapi_iz, float).reshape(-1, 3), "9/pencere": np.array(self.pencere9, float) if self.pencere9 else np.zeros((0, 48, 4)), "9/oran": np.array(self.adim_orani, float)})
        if self.iki:
            d.update({"9/iki_" + k: v.copy() for k, v in self.iki.items()})
        d["json9"] = np.frombuffer(json.dumps([bool(self.acik), int(self.son_kanit), int(self.onem_n)]).encode(), np.uint8).copy()
        return d

    def yukle(self, d):
        """TEST008 durum dosyası da açılır; o zaman yeni parçalar sıfırdan başlar ve kapılı kol kalıcı ağırlıkla kapalı başlar."""
        g = self.r["secici"].bit_generator.state
        super().yukle(d)
        self.mal.setdefault("geri_dizi", 0)
        if "json9" not in d:
            self.r["secici"].bit_generator.state = g
            if self.iki:
                self.iki.update(k=self.opt.duz(self.yavas), f=self.opt.duz(self.p) - self.opt.duz(self.yavas))
            if self.c["kapi"] and self.c["kapi"] != "sira":
                self.kapat()
            return self
        self.onem, self.fren, self.kapi_iz, self.pencere9, self.adim_orani = d["9/onem"].copy(), d["9/fren"].copy(), [[int(a), float(b), int(c)] for a, b, c in d["9/kapi_iz"]], [z.copy() for z in d["9/pencere"]], d["9/oran"].tolist()
        if self.iki:
            self.iki = {k: d["9/iki_" + k].copy() for k in "kfs"}
        self.acik, self.son_kanit, self.onem_n = json.loads(d["json9"].tobytes().decode())
        return self


def ek_bayt9(a):
    """Temiz ağırlık dosyası dışında öğrenirken tutulan her şey."""
    b = q8.ek_durum_bayt(a)
    b["yeni_parca"] = int((a.onem.nbytes * 2 if a.c["secici"] in ("sec", "once", "esnorm", "rast") else 0) + (sum(v.nbytes for v in a.iki.values()) if a.iki else 0) + (sum(z.nbytes for z in a.pencere9) + 24 if a.c["kapi"] in ("celiski", "hata", "karisik") else 0))
    return b


# ───────────────────────── 5. AŞAMALAR ─────────────────────────
IKINCIL = ("cekirdek", "prototip", "faz0", "dunya")


def asama_adlari9(yarim=()):
    """Dalga 1: kilitli adayın doğrulaması. Dalga 2: yeni kökenler, teşhis, eş dünyalar, prototipler, yeni çekirdek.
    yarim: süre aşılacaksa yalnız A dünyasındaki üç öğrenciyle koşulan ikincil aşamalar. Hiçbir yön ve hiçbir doğrulama örneği düşmez."""
    a = lambda L, k, s: ["%s_%s_%s" % (g, k, s) for g in L if s not in yarim or g.endswith("A")]
    return [a(AGLAR, "D1", "dogrulama") + a(AGLAR, "D2", "dogrulama"), a(YENI, "Y", "dogrulama") + a(AGLAR, "A", "faz0") + a(AGLAR, "D1", "dunya") + a(AGLAR, "D1", "prototip") + a(AGLAR, "D1", "cekirdek")]


def ogrenci9(g, t, d, kume, kol, c=None, **k):
    """Aynı doğrulanmış TEST005 C kopyası (Y'de baştan üretilen köken); eski hedefler o kopyada bir defa yazılır."""
    S, Y, sira = (KUME9 if kume in KUME9 else q7.KUME7)[kume][:3]
    kayit = {"eski": q5.eski_kayitlar(t, int(S[1:]), g["t1"], g["t2"], g["t4"]), "t5": {x[2:]: v for x, v in g["t5"].items() if x.startswith("C_")}, "sira": int(Y[1:])}
    return Ogrenci9(g["ag_C"], c or KOL9[kol], t, d, sira, yedek=q6.eski_yedek(t, kayit, g["ag_C"], True), kol_ad=kol, **k)


_YENI = {}


def koken_uret(t, d):
    """Yeni köken baştan: TEST001 yaşamı ve pekiştirmesi, TEST002 yaşamı, TEST004 D, TEST005 C. Her adım o testin kendi değişmemiş kodudur.
    Fark: TEST002'nin seçim aşamasında Qwen puanı hesaplanmaz (zaten 'YENI_AG' kolu onu kullanmaz); model çağrısı yoktur."""
    if not _YENI:
        _YENI["t2"], b = modul("qhm_test002", "QHM_TEST002_T4.py"), Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory(prefix="qhm9_t4_") as y:            # TEST004 kendi ortak dosyasını ister; o sürüm sonrakilerden farklıdır
            shutil.copy(b / "QHM_TEST004_CPU.py", y)
            shutil.copy(b / "qhm_ortak_t4.py", Path(y) / "qhm_ortak.py")
            _YENI["t4"] = modul("qhm_test004", Path(y) / "QHM_TEST004_CPU.py")
        _YENI["t2"].fayda2 = lambda *a: np.zeros(80)
    t2, t4 = _YENI["t2"], _YENI["t4"]
    t1 = t2.t1
    p, y1, _ = t1.yasa(t, d)
    w = t1.pekistir(p, t1.tam_banka(y1), t)
    p, y2, _ = t2.yasa2(t2.genislet({k: w[k] for k in t1.TEMIZ_ANAHTAR}, t), t, d)
    eski = t2.eski_banka(y1, t)
    w = t2.pekistir2(p, t2.al(t2.banka2(y2, "YENI_AG", t, None), slice(None)), eski, t, True)
    w4, k4 = t4.yasa4({k: w[k] for k in t1.TEMIZ_ANAHTAR}, eski, t, d, 1, "D", 1536)
    k4 = {"D_" + k: k4[k] for k in ("eylem", "sonuc")}
    w5, k5 = q5.yasa5(w4, q5.eski_kayitlar(t, 1, y1, y2, k4), t, d, 1, "C", 1024)
    al = lambda z: {k: v for k, v in z.items() if isinstance(v, np.ndarray)}
    return {"ag_C": w5, "t1": al(y1), "t2": al(y2), "t4": k4, "t5": {"C_" + k: k5[k] for k in ("eylem", "verilen", "ihtiyac", "stok_once", "stok_farki")}}


def temiz_olc9(aglar, O):
    """GRU ağları TEST006'nın yalıtılmış okuyucusunda; yeni çekirdek ayrı süreçte yalnız ağırlık dosyasıyla okunur."""
    gru, man = ({k: p for k, p in aglar.items() if ("gW" in p) == m} for m in (False, True))
    o, ayni = q8.temiz_olc(gru, O) if gru else ({}, {})
    if man:
        n = len(O.D)
        D, U = np.concatenate([O.D, q6.genis6(O.Do)]), np.concatenate([O.U, O.Uo])
        with tempfile.TemporaryDirectory(prefix="qhm9_temiz_") as y:
            (Path(y) / "girdi.npz").write_bytes(npz_bayt({"D": D, "U": U, **{"%d/%s" % (i, k): p[k] for i, p in enumerate(man.values()) for k in MAN}}))
            s = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--oku", y], capture_output=True, text=True)
            if s.returncode:
                raise Durdur("Temiz okuyucu açılamadı: " + s.stderr[-300:])
            f = npz_oku((Path(y) / "cikti.npz").read_bytes())
        for i, (k, p) in enumerate(man.items()):
            j = O.egri_yer
            ayni[k] = bool(np.array_equal(tara(p, O.D[j], O.U[j]) > 0, f[str(i)][j] > 0))
            o[k] = {**O.puanla(f[str(i)][:n], f[str(i)][n:]), "ag_sha256": sha(npz_bayt({x: p[x] for x in MAN}))}
    return o, ayni


def yasat9(a, B, O, noktalar, evre, aglar, isim, kural=False, gecis=None):
    """0 noktası her bölümde hiçbir güncelleme yapılmadan alınır. kural: değişen kuralın doğruluğu da ölçülür. gecis: bölüm adı -> N kararlarının izi."""
    e, c, t0, dis = [], [], time.process_time(), [0.0]
    for i, b in enumerate(B):
        n, bas = len(b["no"]) * 16, a.tur

        def izle(m, w, i=i):
            q = time.process_time()
            e.append({"bolum": evre[i], "tur": m, **O.kisa(w), **({"K": O.kural(w)} if kural else {})})
            if gecis is not None and evre[i] in gecis:
                gecis[evre[i]].append((m, O.yeni(w)))
            dis[0] += time.process_time() - q
        a.yasa(b, tuple(x for x in noktalar if x < n) + (n,), izle)
        c.append({"bolum": evre[i], **q8.canli_ozet(a, bas, a.tur)})
        aglar["%s@%s" % (isim, evre[i])] = a.ag()
    return {"egri": e, "canli": c, "olum": int(a.say["olum"]), "kapi_izi": a.kapi_iz[-sum(len(b["no"]) for b in B):] if a.c["kapi"] else [], "butce": {**a.say, **{k: v for k, v in a.mal.items() if v}, "egitim_cpu_s": round(time.process_time() - t0 - dis[0], 3), **ek_bayt9(a)}}


def birlestir9(x, y):
    """Aynı öğrencinin ardışık iki yaşam parçası."""
    return {**y, "egri": x["egri"] + y["egri"], "canli": x["canli"] + y["canli"], "kapi_izi": x["kapi_izi"] + y["kapi_izi"], "butce": {**y["butce"], "egitim_cpu_s": round(x["butce"]["egitim_cpu_s"] + y["butce"]["egitim_cpu_s"], 3)}}


def kritik9(a, b, u):
    """Yaşarken verilen kararlar [b, u): düşük stokta ve ihtiyaca göre doğruluk."""
    k = {x: np.stack(v[b // 16:u // 16]) for x, v in a.kay.items()}
    az = np.repeat((k["once"] <= q5.AYAR5["dusuk"])[..., None], 3, -1)
    return {"dusuk_stokta": pay(k["dogru"][az]), "stok_yeterken": pay(k["dogru"][~az])}


def gecis_ozeti(iz, O):
    """N1 sonunda doğru veya yanlış olan her N kararının O2 boyunca akıbeti; ayrı paydalar. Güven dilimi, ara sayısı ve ihtiyaç ayrıca."""
    y, v, L = np.empty(len(O.D), bool), np.empty((len(O.D), 5), np.int64), np.empty(len(O.D), np.int64)
    for l, t in O.T.items():
        y[t["yer"]], v[t["yer"]], L[t["yer"]] = t["y"], t["v"], l
    D = np.stack([(f > 0) == y for _, f in iz])
    g, bas = np.abs(iz[0][1]), D[0]
    dilim = np.searchsorted(np.quantile(g, [.25, .5, .75]), g)
    bozuk = lambda x, s: pay(~x[s & bas])
    return {"nokta": [m for m, _ in iz], "sayi": int(len(bas)), "surekli_yanlis": pay((~D).all(0)[~bas]), "yanlistan_duzelen": pay(D[-1][~bas]), "dogrudan_bozulan": pay(~D[-1][bas]), "hic_bozulmayan": pay(D.all(0)[bas]), "o_anda_yanlis": [pay(~x[bas]) for x in D],
            "guven_dilimi": [[bozuk(x, dilim == q) for q in range(4)] for x in D], "ara": {str(l): [bozuk(x, L == l) for x in D] for l in np.unique(L)}, "ihtiyac": {n: [bozuk(x, v[:, 0] == i) for x in D] for i, n in enumerate(("su", "tahil"))}}


def dogrulama9(g, ad, olcek):
    """Aynı akış, aynı başlangıç kopyası, dört bölüm. N1 sonundaki tam durumdan ayrıca gerçek kural değişimi dallanır. Akış: aynı O2 olayları, değişmiş kural."""
    t_, d, kume, _ = ad.split("_")
    t, oz, cik = int(t_), {}, {"kol": {}, "kural": {}, "gecis": {}, "kritik": {}}
    if kume == "Y":
        t0 = time.process_time()
        g = koken_uret(t, d)
        cik["koken_cpu_s"] = round(time.process_time() - t0, 1)
        oz["koken_" + ad] = {"ag/" + k: v for k, v in g["ag_C"].items()}
    O, aglar, once, ilk = Olcer9(t, d, olcek), {"D0": g["ag_C"]}, ag_ozeti(g["ag_C"]), set()
    B = [bolum9(t, kume, i, olcek) for i in range(4)]
    for k in DOGRULAMA:
        a, gec = ogrenci9(g, t, d, kume, k), {"O2": []}
        x = yasat9(a, B[:2], O, NOKTA9, EVRE[:2], aglar, k)
        b = copy.deepcopy(a)
        if k != "OLG":
            cik["kural"][k] = yasat9(b, [kural_degis(B[2])], O, NOKTA9, ("K",), {}, k, kural=True)
        if kume == "D1" and k == "HEPSI":
            oz["durum_N1_" + ad] = a.durum()
        n = a.tur
        y = yasat9(a, B[2:3], O, NOKTA9, EVRE[2:3], aglar, k, gecis=gec)
        cik["gecis"][k], cik["kritik"][k] = gecis_ozeti(gec["O2"], O), kritik9(a, n, n + min(128, a.tur - n))
        cik["kol"][k] = birlestir9(birlestir9(x, y), yasat9(a, B[3:], O, NOKTA9, EVRE[3:], aglar, k))
        ilk.add(np.stack(a.kay["eylem"])[0].tobytes())
        oz["yasam_%s_%s" % (k, ad)] = {z: np.stack(v) for z, v in a.kay.items()}
        if k == ADAY:
            oz["son_durum_%s_%s" % (k, ad)] = a.durum()
    if ag_ozeti(g["ag_C"]) != once:
        raise Durdur("Öğrenme ana kopyayı değiştirdi.")
    cik["ilk_devre_ayni"] = len(ilk) == 1
    cik["olc"], cik["temiz_karar_ayni"] = temiz_olc9(aglar, O)
    oz["aglar_" + ad] = {"%s/%s" % (k, x): v for k, w in aglar.items() if k.endswith(("@N1", "@O2", "@N2")) for x, v in w.items()}
    return cik, oz


# ── Faz 0 ──
AILE = {"giriş→güncelleme kapısı (Wz)": ("Wz",), "giriş→sıfırlama kapısı (Wr)": ("Wr",), "giriş→aday durum (Wh)": ("Wh",), "durum→güncelleme kapısı (Uz)": ("Uz",), "durum→sıfırlama kapısı (Ur)": ("Ur",), "durum→aday durum (Uh)": ("Uh",), "eşikler (b)": ("bz", "br", "bh"),
        "bütün giriş (W)": ("Wz", "Wr", "Wh"), "bütün durum (U)": ("Uz", "Ur", "Uh"), "aday durum yolu (Wh+Uh)": ("Wh", "Uh"), "iki kapı yolu (Wz+Uz+Wr+Ur)": ("Wz", "Uz", "Wr", "Ur"), "çekirdeğin tamamı": CEKIRDEK}


def faz0(g, ad, olcek):
    """TEST008 arşivindeki N1 tam durumu. Yeni gradyansız dört dal, gerçek eğitim kontrolleri, tensör ailesi müdahaleleri ve aynı geçmişte sınırlı güncelleme."""
    t_, d, _, _ = ad.split("_")
    t, O, cik = int(t_), Olcer9(int(t_), d, olcek), {}
    ac = lambda k="HEPSI", c=None: ogrenci9(g, t, d, "A", k, c).yukle(g["durum_N1"])
    ol, c = O.kisa, q6.AYAR["yavas"]
    a = ac()
    H, W, S = {k: v.copy() for k, v in a.p.items()}, a.ag(), g["durum_O2"]
    O2 = {k: S["y/" + k] for k in HEPSI}
    nokta = tuple(sorted({min(x, oran9(1024, olcek)) for x in FAZ0_NOKTA}))
    cik["dal"] = {}
    for ad_, moment, ort in (("dondur", 0, 0), ("ortalama", 0, 1), ("moment", 1, 0), ("ikisi", 1, 1)):
        p, y, o, sifir, iz = {k: v.copy() for k, v in H.items()}, {k: v.copy() for k, v in W.items()}, copy.deepcopy(a.opt), {k: np.zeros_like(H[k]) for k in HEPSI}, []
        for n in range(nokta[-1] + 1):
            if n in nokta:
                iz.append({"tur": n, "hizli": ol(p), "yavas": ol(y)})
                if ad_ == "ortalama":                        # analitik sonuç: y_n = c^n y_0 + (1 - c^n) p
                    iz[-1]["analitik_fark"] = max(float(np.abs(c ** n * W[k] + (1 - c ** n) * H[k] - y[k]).max()) for k in HEPSI)
            if moment:                                       # sıfır gradyanla Adam; ortalama isteğe bağlı
                z = {k: y[k] for k in HEPSI}
                o.adim(p, z, sifir)
                if ort:
                    y.update(z)
            elif ort:
                y = {k: c * y[k] + (1 - c) * p[k] for k in y}
        cik["dal"][ad_] = iz
    b = kes(q7.bolum7(t, q7.KUME7["A"][2], "donus", 2), oran9(1024, olcek))
    kay = None
    for k in ("HEPSI", "MOMENT0", "DONUK"):
        x, iz = ac(k if k in KOL9 else "HEPSI"), []
        if k == "MOMENT0":
            x.opt.m[:], x.opt.v[:], x.opt.n[:], x.opt.t = 0, 0, 0, 0
        x.yasa(b, tuple(n for n in nokta if n % 16 == 0), lambda n, w: iz.append({"tur": n, "hizli": ol(x.p), "yavas": ol(w)}))
        cik["dal"]["eğitim: " + k] = iz
        if k == "HEPSI":
            kay, son = {z: np.stack(v) for z, v in x.kay.items()}, x.ag()
    cik["teshisle_ayni"] = bool(all(np.array_equal(son[k], O2[k]) for k in HEPSI)) if olcek["oran"] == 1 else True
    # çekirdek aileleri
    al, r = (lambda x, z, s: {**x, **{k: z[k] for k in s}}), rng9(20)
    A = {"N1": ol(W), "O2": ol(O2), "N1, çekirdeği kendisiyle (kontrol)": ol(al(W, {k: v.copy() for k, v in W.items()}, CEKIRDEK))}
    boy = {}
    for x, s in AILE.items():
        A["O2 içine N1: " + x], A["N1 içine O2: " + x] = ol(al(O2, W, s)), ol(al(W, O2, s))
        boy[x] = {"sayi": int(sum(W[k].size for k in s)), "hareket": round(float(np.sqrt(sum(((W[k] - O2[k]) ** 2).sum() for k in s))), 4)}
    n = sum(W[k].size for k in CEKIRDEK)
    for x in ("bütün giriş (W)", "bütün durum (U)", "durum→aday durum (Uh)"):       # aynı sayıda rastgele koordinat
        m, z, i = np.zeros(n, bool), {}, 0
        m[r.permutation(n)[:boy[x]["sayi"]]] = True
        for k in CEKIRDEK:
            z[k] = np.where(m[i:i + W[k].size].reshape(W[k].shape), W[k], O2[k])
            i += W[k].size
        A["O2 içine N1: rastgele %d çekirdek sayısı (%s eşi)" % (boy[x]["sayi"], x.split("(")[1][:-1])] = ol({**O2, **z})
    for x in ("bütün giriş (W)", "bütün durum (U)", "durum→aday durum (Uh)", "çekirdeğin tamamı"):           # aynı boyda rastgele değişim
        z = {k: r.normal(size=W[k].shape) for k in AILE[x]}
        q = boy[x]["hareket"] / np.sqrt(sum((v ** 2).sum() for v in z.values()))
        A["N1 + aynı boyda rastgele değişim: " + x] = ol({**W, **{k: W[k] + q * v for k, v in z.items()}})
    A["O2, çekirdek hareketinin yarısı geri"] = ol({**O2, **{k: (W[k] + O2[k]) / 2 for k in CEKIRDEK}})
    cik["aile"], cik["aile_boy"] = A, boy
    # aynı geçmişte sınırlı güncelleme: yalnız bir aile hareket eder. Kararlar ve sonuçlar HEPSI'nin yaşadığıdır; seçilmeyen eyleme sonuç uydurulmaz.
    F = {"hepsi": HEPSI, "yalnız çekirdek": CEKIRDEK, "çekirdek dışı": tuple(k for k in HEPSI if k not in CEKIRDEK), "yalnız durum (U)": ("Uz", "Ur", "Uh"), "yalnız giriş (W)": ("Wz", "Wr", "Wh")}
    cik["tek_gecmis"], cik["kapali_dongu"] = {}, {}
    m = tuple(x for x in (0, 16, 32, 64, 128) if x <= len(b["no"]) * 16)
    for x, s in F.items():
        for yer, kk in (("tek_gecmis", kay), ("kapali_dongu", None)):
            z, iz = ac("HEPSI", {**KOL9["HEPSI"], "maske": s}), []
            z.yasa(kes(b, m[-1]), m, lambda n, w: iz.append([n, ol(w)["N6"], ol(z.p)["N6"]]), kayit=kk)
            cik[yer][x] = {"iz": iz, "farkli_karar": pay(np.stack(z.kay["eylem"])[-m[-1] // 16:] != kay["eylem"][-(len(b["no"])):][:m[-1] // 16])}
    return cik, {}


# ── eş dünyalar ──
def ayrim_noktasi(kay, v0, d, gurultulu):
    """Dış tanı: iki açıklamayı (eski kural + gürültü, yeni kural + eski olasılık) bilen ideal gözlemci, aynı yaşanmış kararlardan kaçıncı turda 20'ye 1 emin olur? Öğrenciye verilmez."""
    v1 = v0.copy()
    v1[..., 1] = 0
    e, y = kay["eylem"], kay["fark"] >= 0
    say = lambda v: (e == q6.hedef6(v, d)).sum(-1)
    eski = q5.AYAR5["basari"]
    try:
        q5.AYAR5["basari"] = (.65, .35)
        G = np.array(q5.toplu_olasilik())
    finally:
        q5.AYAR5["basari"] = eski
    N = np.array(q5.toplu_olasilik())
    pg, pk = G[say(v0)], N[say(v1)]
    s = np.cumsum(np.log(np.where(y, pk, 1 - pk) / np.where(y, pg, 1 - pg)).sum(1)) * (-1 if gurultulu else 1)
    return int(16 * (np.argmax(s >= np.log(20)) + 1)) if (s >= np.log(20)).any() else None


def dunya9(g, ad, olcek):
    """Bütün kollar HEPSI'nin aynı N1 tam durumundan başlar. Rastgele uzunlukta bilinen O yaşanır, sonra dört eş dünya. Geçiş bildirilmez."""
    t_, d, kume, _ = ad.split("_")
    t, O, cik = int(t_), Olcer9(int(t_), d, olcek), {"kol": {}}
    on, W, n0, n = dunyalar(t, kume, olcek)
    cik["on_tur"], cik["tur"] = n0, n
    uzun = q6.bolum_kur(t, KUME9[kume][2], 72, "O", n)
    nk = tuple(x for x in NOKTA9 if x < n)
    acik = {}
    for k in ("HEPSI", "P", "HATA", "KAPI", "RAST", "YARIM"):
        dn = ("O", "g", "s", "k") if k != "YARIM" else ("g", "k")
        cik["kol"][k] = {}
        for w in dn:
            a = ogrenci9(g, t, d, kume, k, acik_sira=acik.get(w)).yukle(g["durum_N1"])
            bas = a.tur
            x = yasat9(a, [on, W[w]], O, nk, ("on", w), {}, k, kural=True)
            if w == "O" and k in ("HEPSI", "KAPI"):         # hiç geçiş olmayan uzun kontrol
                z = yasat9(a, [uzun], O, (), ("uzun",), {}, k, kural=True)
                x = {**birlestir9(x, z)}
            if k == "KAPI":                                  # aynı sayıda güncelleme, aynı dünyada, rastgele devrelerde
                q = np.array([z[2] for z in x["kapi_izi"][:(n0 + n) // 16]])
                acik[w] = np.r_[np.zeros(bas // 16 + 1, bool), rng9(21, t, "Ogsk".index(w)).permutation(q > 0)]
            if k in ("HEPSI", "KAPI") and w in "gk":
                kay = {q_: np.stack(v[(bas + n0) // 16:]) for q_, v in a.kay.items()}
                x["ideal_ayrim_tur"] = ayrim_noktasi(kay, W["O"]["v"], d, w == "g")
                x["dogru_degil"] = float(np.mean(kay["dogru"] == 0))
            x["taze_hata_ilk128"] = round(float(np.mean([z[0] for z in a.olcu[(bas + n0) // 16:(bas + n0) // 16 + 8]])), 4)
            x["kritik"] = kritik9(a, bas + n0, bas + n0 + min(128, n))
            cik["kol"][k][w] = x
    return cik, {}


# ── prototipler ──
def prototip9(g, ad, olcek):
    """Doğrulama 1 ile aynı akışta, O2 sonuna kadar, ayırıcı eşler. RAST, aynı öğrencide KAPI'nin gerçekten yaptığı sayıda güncelleme yapar."""
    t_, d, kume, _ = ad.split("_")
    t, O, aglar, cik = int(t_), Olcer9(int(t_), d, olcek), {}, {"kol": {}}
    B = [bolum9(t, kume, i, olcek) for i in range(3)]
    n = sum(len(b["no"]) for b in B)
    iz = [z[2] for z in g["kapi_izi"][:n]]
    sira = np.r_[False, rng9(22, t, DUNYALAR.index(d)).permutation(np.array(iz) > 0)]
    for k in PROTOTIP:
        a = ogrenci9(g, t, d, kume, k, acik_sira=sira)
        if k == "CEKDON":
            z = [a.p[x].copy() for x in CEKIRDEK]
        cik["kol"][k] = yasat9(a, B, O, (0,), EVRE[:3], aglar, k)
        if k == "CEKDON":
            cik["donuk_cekirdek_kimildamadi"] = bool(all(np.array_equal(v, a.p[x]) and np.array_equal(v, a.yavas[x]) for v, x in zip(z, CEKIRDEK)))
        if a.adim_orani:
            cik["kol"][k]["adim_orani"] = round(float(np.mean(a.adim_orani)), 4)
        if a.iki:                                            # aynı eğitim, üç okuma: tam, geçici iz silinmiş (= kalıcı), 
            for e, w in (("tam", a.opt.ac(a.iki["k"] + a.iki["f"])), ("yalnız kalıcı", a.opt.ac(a.iki["k"]))):
                cik["kol"][k].setdefault("okuma", {})[e] = O.kisa({**a.p, **w})
            cik["kol"][k]["gecici_iz_boyu"] = round(float(np.linalg.norm(a.iki["f"]) / np.linalg.norm(a.iki["k"])), 5)
        if k == "SEC":                                       # koruma yer değiştirebiliyor mu: O1 sonunda en korunan %10'un kaçı N1 ve O2'de çözüldü?
            cik["kol"][k]["fren_ozeti"] = [round(float(np.quantile(a.fren, q)), 4) for q in (.01, .1, .5, .9)]
    a, f = ogrenci9(g, t, d, kume, "SEC"), []
    for b in B[:2]:
        a.yasa(b)
        f.append(a.fren.copy())
    m = f[0] <= np.quantile(f[0], .1)
    cik["koruma_devri"] = {"O1_en_korunan_N1de_hala": float((f[1][m] <= np.quantile(f[1], .1)).mean()), "cozulen_ortalama_fren": [float(f[0][m].mean()), float(f[1][m].mean())]}
    cik["olc"], cik["temiz_karar_ayni"] = temiz_olc9(aglar, O)
    return cik, {}


# ── yeni çekirdek ──
def damit9(g, t, d, tur, olcek=OLCEK9):
    """Ortak başlangıç: öğretmen, öğrencinin kendi D0 kararlarıdır; doğru kapı verilmez. İki çekirdek aynı dizileri, aynı sayıda güncellemeyi görür."""
    q, p0, r = AYAR9["damitma"], g["ag_C"], rng9(30, t, DUNYALAR.index(d))
    w = mandal_kur(r) if tur == "mandal" else gru_kur(r, p0)
    og, X = MAN if tur == "mandal" else HEPSI, [q6.bolum_kur(t, 900 + j, 60, "O", 2048) for j in range(4)]
    S, U = np.concatenate([x["S"].reshape(-1, q5.GENIS) for x in X]), np.concatenate([x["U"].ravel() for x in X])
    ogret = lambda s, u: q6.ileri6(p0, q6.Agac(s, u))[0]
    E = [(s, u, ogret(s, u)) for s, u, _ in q5.eski_kayitlar(t, 1, g["t1"], g["t2"], g["t4"])]
    f0, o, y, t0 = ogret(S, U), q6.Adam6(q["hiz"], w, og), {k: w[k].copy() for k in og}, time.process_time()
    N = max(40, q["guncelleme"] // olcek["oran"])
    for n in range(N):
        o.hiz = q["hiz"] * min(1, 2 * (1 - n / N))
        i = r.integers(0, len(U), q["parti"])
        s, u, f = [S[i]], [U[i]], [f0[i]]
        for a in E:
            j = r.integers(0, len(a[1]), q["eski"])
            s, u, f = s + [a[0][j]], u + [a[1][j]], f + [a[2][j]]
        B, h = q6.Agac(np.concatenate(s), np.concatenate(u)), np.clip(np.concatenate(f), -q["kirp"], q["kirp"])
        m, on = q6.ileri6(w, B)
        G = q6.geri6(w, B, on, 2 * (m - h) / len(m) / q["kirp"], True)
        o.adim(w, y, {k: G[k] for k in og})
    return {**w, **y}, round(time.process_time() - t0, 2)


def cekirdek9(g, ad, olcek):
    t_, d, kume, _ = ad.split("_")
    t, O, cik = int(t_), Olcer9(int(t_), d, olcek), {"kol": {}, "kural": {}, "hazirlik": {}}
    B = [bolum9(t, kume, i, olcek) for i in range(3)]
    A, aglar = {}, {}
    for k, tur in (("MANDAL", "mandal"), ("GRU0", "gru")):
        A[k], s = damit9(g, t, d, tur, olcek)
        cik["hazirlik"][k] = {"cpu_s": s, "sayi": int(sum(v.size for v in A[k].values())), "guncelleme": AYAR9["damitma"]["guncelleme"], "sunum": AYAR9["damitma"]["guncelleme"] * (AYAR9["damitma"]["parti"] + 3 * AYAR9["damitma"]["eski"]), "D0_ile_ayni_karar": pay((O.o6_fark(A[k]) > 0) == (O.o6_fark(g["ag_C"]) > 0))}
        aglar[k + "@D"] = A[k]
    for k, bas, kol in (("MANDAL", "MANDAL", "HEPSI"), ("GRU0", "GRU0", "HEPSI"), ("MANDALKAPI", "MANDAL", "KAPI")):
        a = ogrenci9(g, t, d, kume, kol, ag0=A[bas], esik=AYAR9["mandal_esik"] if kol == "KAPI" else None)
        x = yasat9(a, B[:2], O, (0,), EVRE[:2], aglar, k)
        if k != "MANDALKAPI":
            cik["kural"][k] = yasat9(copy.deepcopy(a), [kural_degis(B[2])], O, NOKTA9, ("K",), {}, k, kural=True)
        cik["kol"][k] = birlestir9(x, yasat9(a, B[2:], O, NOKTA9, EVRE[2:3], aglar, k))
    w, r = aglar["MANDAL@N1"], rng9(31, t)                    # yeni durum denklemi karar yoluna gerçekten giriyor mu?
    D, U = O.D[O.T[6]["yer"]], O.U[O.T[6]["yer"]]
    f0, y = tara_m(w, D, U), O.T[6]["y"]
    boz = {**w, "gA": r.permutation(w["gA"].ravel()).reshape(w["gA"].shape)}
    X = {"özgün": f0, "doluluk çıkarıldı (üzerine yazan iz)": tara_m(w, D, U, "mandalsiz"), "2. işaretten sonra durum silindi": tara_m(w, D, U, "sil"), "doluluk→kapı ağırlıkları karıştırıldı": tara_m(boz, D, U), "doluluk→kapı ağırlıkları sıfır": tara_m({**w, "gA": w["gA"] * 0}, D, U), "geri takıldı": tara_m({**boz, "gA": w["gA"].copy()}, D, U)}
    cik["mudahale"] = {k: {"N6": pay((f > 0) == y), "degisen_karar": pay((f > 0) != (f0 > 0))} for k, f in X.items()}
    cik["olc"], cik["temiz_karar_ayni"] = temiz_olc9(aglar, O)
    return cik, {"mandal_" + ad: {"%s/%s" % (k, x): v for k, z in aglar.items() if k.startswith("MANDAL@") for x, v in z.items()}}


def asama_olc9(g, ad, olcek):
    cik, oz = {"dogrulama": dogrulama9, "faz0": faz0, "dunya": dunya9, "prototip": prototip9, "cekirdek": cekirdek9}[ad.split("_")[3]](g, ad, olcek)
    try:
        import resource
        cik["tepe_bellek_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    except ImportError:
        cik["tepe_bellek_mb"] = None
    return {"birimler/%s.json" % ad: guzel(cik), **{"ozel/%s.npz" % k: npz_bayt(v) for k, v in oz.items()}}


def birim_calis9(is_dizini, ad):
    """Ayrı süreç: yalnız doğrulanmış girdi kopyalarını okur, çıktıyı geçici klasöre yazar. Drive'ı görmez."""
    y = Path(is_dizini)
    t, d, kume, s = ad.split("_")
    oku, js, u, g = lambda a: npz_oku((y / (a + ".npz")).read_bytes()), lambda a: json.loads((y / (a + ".json")).read_text("utf-8")), t + "_" + d, {}
    KUME9.update({k: tuple(tuple(x) if isinstance(x, list) else x for x in v) for k, v in js("kume").items()})      # ana süreçle aynı akış tanımı
    if kume != "Y":
        S, Y = (KUME9 if kume in KUME9 else q7.KUME7)[kume][:2]
        g = {"ag_C": oku("ag_%s_%s_%s" % (u, S, Y)), "t1": oku("t1_" + u), "t2": oku("t2_" + u), "t4": oku("t4_%s_%s" % (u, S)), "t5": oku("t5_%s_%s_%s" % (u, S, Y))}
    if s == "faz0":
        g.update(durum_N1=oku("durum008_N1_" + u), durum_O2=oku("durum008_O2_" + u))
    if s == "dunya":
        g["durum_N1"] = oku("durum_N1_%s_D1_dogrulama" % u)
    if s == "prototip":
        g["kapi_izi"] = js("kapi_izi_" + u)
    c = io.BytesIO()
    np.savez(c, **{k: np.frombuffer(v, np.uint8) for k, v in asama_olc9(g, ad, js("ayar")).items()})
    ortak.guvenli_yaz(y / (ad + ".cikti"), c.getvalue(), True)


# ───────────────────────── 6. ÖNCEDEN KİLİTLENEN KARAR SÖZLEŞMESİ ─────────────────────────
n6, o6, yN, yO, e1, e4 = q8.n6, q8.o6, q8.yN, q8.yO, q8.e1, q8.e4
ORT = lambda f, L: float(np.mean([f(x) for x in L]))
HUKUM9 = {"DESTEKLENDI": "DESTEKLENDİ", "BELIRSIZ": "BELİRSİZ", "OLUMSUZ": "OLUMSUZ", "DURDUR": "DURDUR (ciddi zarar)", "GECERSIZ": "GEÇERSİZ", "DESTEKLENMEDI": "DESTEKLENMEDİ"}
KAPI_ADI = {"unutma": "O2'de N kaybı en çok 3 puan", "unutma_fark": "kayıp HEPSI'den en az 3 puan az", "O2_fark": "O2 sonunda N, HEPSI'den en az 3 puan yüksek", "N1_geri": "N'yi öğrenmede en çok 2 puan geri", "O6_D0": "O, başlangıçtan en çok 3 puan geri", "O6_HEPSI": "O, HEPSI'den en çok 3 puan geri", "yasam": "yaşam, HEPSI'den en çok 5 tur geri", "TEST001": "TEST001 her öğrencide en az 60/64",
            "uyum": "yeni kurala uyum, HEPSI'den en çok 3 puan geri"}
ZARAR = ("O6_D0", "yasam", "TEST001")
UYUM_NOKTA = (16, 32, 64, 128, 256)


def olc9(B, g, kume, k):
    return B.get("%s_%s_dogrulama" % (g, kume), {}).get("olc", {}).get(k)


def uyum9(B, g, kume, k):
    """Kural değişince: başlangıç (sıfır atım), ilk 256 turun ortalaması, son. Yalnız kalıcı ağırlık."""
    e = B.get("%s_%s_dogrulama" % (g, kume), {}).get("kural", {}).get(k)
    if e is None:
        return None
    p = {x["tur"]: yuzde(x["K"]) for x in e["egri"]}
    s = max(p)
    return {"bas": p[0], "ilk256": float(np.mean([p[t] for t in UYUM_NOKTA if t in p])), "son": p[s]}


def kiyas9(B, kume, k, aglar=None):
    """Kol k ile HEPSI, aynı akış: öğrenci farkları, köken ortalamaları ve dokuz kapı."""
    aglar, K, r = aglar or (YENI if kume == "Y" else AGLAR), KURAL9, []
    for g in aglar:
        a, h = ({e: olc9(B, g, kume, "%s@%s" % (x, e)) for e in ("N1", "O2", "N2")} for x in (k, "HEPSI"))
        d0, u, uh = olc9(B, g, kume, "D0"), uyum9(B, g, kume, k), uyum9(B, g, kume, "HEPSI")
        if d0 is None or None in a.values() or None in h.values():
            return None
        r.append({"ag": g, "N1": n6(a["N1"]), "O2": n6(a["O2"]), "N2": n6(a["N2"]), "unutma": n6(a["O2"]) - n6(a["N1"]), "h_N1": n6(h["N1"]), "h_O2": n6(h["O2"]), "h_N2": n6(h["N2"]), "h_unutma": n6(h["O2"]) - n6(h["N1"]),
                  **{"O6_D0_" + e: o6(a[e]) - o6(d0) for e in ("N1", "O2")}, **{"O6_H_" + e: o6(a[e]) - o6(h[e]) for e in ("N1", "O2")}, **{"yN_" + e: yN(a[e]) - yN(h[e]) for e in ("N1", "O2")}, **{"yO_" + e: yO(a[e]) - yO(h[e]) for e in ("N1", "O2")},
                  "TEST001": min(e1(a[e]) for e in a), "TEST001_HEPSI": min(e1(h[e]) for e in h), "TEST004": min(e4(a[e]) for e in a), "TEST004_HEPSI": min(e4(h[e]) for e in h),
                  "uyum_ilk": u["ilk256"] if u else None, "uyum_son": u["son"] if u else None, "uyum_ilk_fark": u["ilk256"] - uh["ilk256"] if u else None, "uyum_son_fark": u["son"] - uh["son"] if u else None, "HEPSI_uyum_kazanci": uh["son"] - uh["bas"]})
    m = lambda x: ORT(lambda z: z[x], r)
    o = {x: m(x) for x in ("N1", "O2", "N2", "h_N1", "h_O2", "h_N2", "unutma", "h_unutma", "TEST004", "HEPSI_uyum_kazanci")}
    o.update(O2_fark=o["O2"] - o["h_O2"], N1_fark=o["N1"] - o["h_N1"], unutma_fark=o["unutma"] - o["h_unutma"], O6_D0=min(m("O6_D0_" + e) for e in ("N1", "O2")), O6_HEPSI=min(m("O6_H_" + e) for e in ("N1", "O2")), yasam=min(m(x) for x in ("yN_N1", "yN_O2", "yO_N1", "yO_O2")), TEST001=min(x["TEST001"] for x in r), TEST001_HEPSI=min(x["TEST001_HEPSI"] for x in r))
    o["kapi"] = {"unutma": o["unutma"] >= K["unutma"], "unutma_fark": o["unutma_fark"] >= K["unutma_fark"], "O2_fark": o["O2_fark"] >= K["O2_fark"], "N1_geri": o["N1_fark"] >= K["N1_geri"], "O6_D0": o["O6_D0"] >= K["O6_geri"], "O6_HEPSI": o["O6_HEPSI"] >= K["O6_geri"], "yasam": o["yasam"] >= K["yasam_geri"], "TEST001": o["TEST001"] >= K["eski_en_az"]}
    if r[0]["uyum_ilk"] is not None:
        o["uyum"] = min(m("uyum_ilk_fark"), m("uyum_son_fark"))
        o["uyum_ilk_fark"], o["uyum_son_fark"], o["uyum_ayirt_edici"] = m("uyum_ilk_fark"), m("uyum_son_fark"), o["HEPSI_uyum_kazanci"] >= K["uyum_firsat"]
        o["kapi"]["uyum"] = bool(o["uyum"] >= K["uyum_geri"]) if o["uyum_ayirt_edici"] else None      # HEPSI de öğrenemiyorsa sınama ayırt edici değildir
    o["gecti"], o["ogrenci"], o["en_kotu_kayip"] = all(v is True for v in o["kapi"].values()), r, min(x["unutma"] for x in r)
    v = np.array([x["O2"] - x["h_O2"] for x in r])
    if len(v) > 1:
        t = q7.T_KRITIK[len(v) - 1] * v.std(ddof=1) / len(v) ** .5
        o["O2_fark_aralik95"] = [float(v.mean() - t), float(v.mean() + t)]
    kok = sorted({x["ag"].split("_")[0] for x in r}, key=int)
    o["koken"] = {t: {y: ORT(f, [x for x in r if x["ag"].startswith(t + "_")]) for y, f in (("O2_fark", lambda x: x["O2"] - x["h_O2"]), ("unutma", lambda x: x["unutma"]), ("unutma_fark", lambda x: x["unutma"] - x["h_unutma"]), ("N1_fark", lambda x: x["N1"] - x["h_N1"]))} for t in kok}
    return o


def ozet9(B, kume, k):
    """Bir kolun N1 ve O2 değerleri, adı hangi aşamada olursa olsun aynı akışta HEPSI ile eşlenerek."""
    L = [g for g in AGLAR if "%s_%s_%s" % (g, kume, k[0]) in B]
    if not L:
        return None
    al = lambda g, e: B["%s_%s_%s" % (g, kume, k[0])]["olc"]["%s@%s" % (k[1], e)]
    h = lambda g, e: olc9(B, g, kume, "HEPSI@" + e)
    return {"sayi": len(L), "N1": ORT(lambda g: n6(al(g, "N1")), L), "O2": ORT(lambda g: n6(al(g, "O2")), L), "O6_O2": ORT(lambda g: o6(al(g, "O2")), L), "N1_fark": ORT(lambda g: n6(al(g, "N1")) - n6(h(g, "N1")), L), "O2_fark": ORT(lambda g: n6(al(g, "O2")) - n6(h(g, "O2")), L), "unutma": ORT(lambda g: n6(al(g, "O2")) - n6(al(g, "N1")), L),
            "kapiya_gore": {e: ORT(lambda g: n6(al(g, e)) - n6(olc9(B, g, kume, ADAY + "@" + e)), L) for e in ("N1", "O2")}, "TEST001": min(e1(al(g, "O2")) for g in L)}


def dunya_ozet(B, k, w):
    """Eş dünyalarda bir kol: değişimden sonraki açık kalma payı, güncelleme, N ve o dünyanın kuralında sonuç."""
    R = [B[a]["kol"][k][w] for g in AGLAR for a in ["%s_D1_dunya" % g] if a in B and w in B[a]["kol"].get(k, {})]
    if not R:
        return None
    ilk, son = (lambda r, x: yuzde(next(z for z in r["egri"] if z["bolum"] == w)[x])), (lambda r, x: yuzde([z for z in r["egri"] if z["bolum"] == w][-1][x]))
    n = B[next(a for a in B if a.endswith("_dunya"))]
    iz = lambda r: r["kapi_izi"][n["on_tur"] // 16:(n["on_tur"] + n["tur"]) // 16]
    acil = [next((16 * (i + 1) for i, z in enumerate(iz(r)) if z[2]), None) for r in R] if R[0]["kapi_izi"] else None
    orta = lambda r: float(np.mean([yuzde(z["K"]) for z in r["egri"] if z["bolum"] == w and 0 < z["tur"] <= 256]))
    return {"N6_bas": ORT(lambda r: ilk(r, "N6"), R), "N6": ORT(lambda r: son(r, "N6"), R), "O6": ORT(lambda r: son(r, "O6"), R), "K": ORT(lambda r: son(r, "K"), R), "K_ilk256": ORT(orta, R), "K_128": ORT(lambda r: yuzde([z for z in r["egri"] if z["bolum"] == w and z["tur"] <= 128][-1]["K"]), R), "taze_hata": ORT(lambda r: r["taze_hata_ilk128"], R),
            "acik": ORT(lambda r: float(np.mean([z[2] for z in iz(r)])), R) if acil is not None else 1.0, "acilma": acil, "acilan": sum(x is not None for x in acil) if acil is not None else None, "ideal": [r.get("ideal_ayrim_tur") for r in R], "atlanan": ORT(lambda r: r["butce"].get("atlanan_adim", 0), R), "sayi": len(R)}


def hukum9(B, adlar):
    eksik = [a for a in adlar if a not in B]
    o = {"aday": ADAY, "eksik": eksik, **{z: {k: kiyas9(B, z, k) for k in DOGRULAMA if k != "HEPSI"} for z in KUME9}}
    o["gecerli"] = not eksik and all(all(b.get("temiz_karar_ayni", {"x": True}).values()) and b.get("ilk_devre_ayni", True) and b.get("teshisle_ayni", True) and b.get("donuk_cekirdek_kimildamadi", True) for b in B.values())
    if not o["gecerli"] or any(o[z][ADAY] is None for z in KUME9):
        return {**o, "gecerli": False, "hukum": "GECERSIZ", "neden": "Eksik aşama veya tutmayan bütünlük denetimi var."}
    D1, D2, Y = (o[z][ADAY] for z in ("D1", "D2", "Y"))
    o["zarar"] = ["%s: %s" % (b, KAPI_ADI[k]) for b, x in (("doğrulama 1", D1), ("doğrulama 2", D2)) for k in ZARAR if not x["kapi"][k]]
    o["yon"] = {"D1'de her köken O2'de HEPSI'nin üstünde": all(x["O2_fark"] > 0 for x in D1["koken"].values()), "D1'de her kökende kayıp daha az": all(x["unutma_fark"] > 0 for x in D1["koken"].values()), "D2'de O2 farkı ve kayıp aynı yönde": D2["O2_fark"] > 0 and D2["unutma_fark"] > 0}
    kisi = lambda x: all(v is not False for v in x["kapi"].values())                       # yalnız uyum ayırt edici değilse None kalır
    if o["zarar"]:
        h = "DURDUR"
    elif D1["gecti"] and D2["gecti"]:
        h = "DESTEKLENDI" if all(o["yon"].values()) else "BELIRSIZ"
    elif D1["gecti"] or D2["gecti"] or (kisi(D1) and kisi(D2)):
        h = "BELIRSIZ"
    else:
        h = "OLUMSUZ"
    o["koken_cikarma"] = {str(t): {k: x[k] for k in ("gecti", "O2_fark", "unutma", "unutma_fark", "N1_fark")} for t in TOHUMLAR for x in [kiyas9(B, "D1", ADAY, [g for g in AGLAR if not g.startswith("%d_" % t)])]} if len(TOHUMLAR) > 1 else {}
    # ayrı hükümler
    pr, K = {k: ozet9(B, "D1", ("prototip", k)) for k in PROTOTIP}, KURAL9["mekanizma"]
    W = {k: {w: dunya_ozet(B, k, w) for w in DUNYA} for k in ("HEPSI", "P", "HATA", "KAPI", "RAST", "YARIM")}
    m = {"yeni beceri kanıtın içeriğine bağlı (karışık kanıt N1'de en az 3 puan geri)": pr["KARIS"]["kapiya_gore"]["N1"] <= -K, "zamanlama önemli (rastgele zamanda aynı sayıda güncelleme N1'de en az 3 puan geri)": pr["RAST"]["kapiya_gore"]["N1"] <= -K,
         "kural değişiminde, gürültü artışından daha çok açılıyor (en az 0,25 pay)": W["KAPI"]["k"]["acik"] - W["KAPI"]["g"]["acik"] >= .25, "gürültüde ham hata kapısından daha az açılıyor (en az 0,25 pay)": W["HATA"]["g"]["acik"] - W["KAPI"]["g"]["acik"] >= .25}
    o["prototip"], o["dunya"] = pr, W
    o["mekanizma"] = {"olcut": m, "hukum": "DESTEKLENDI" if all(m.values()) else "BELIRSIZ" if sum(m.values()) >= 2 else "DESTEKLENMEDI"}
    P = {z: {"O2": o[z][ADAY]["O2"] - o[z]["P"]["O2"], "N1": o[z][ADAY]["N1"] - o[z]["P"]["N1"], "P_gecti": o[z]["P"]["gecti"]} for z in KUME9}
    gur = {"N6": W["KAPI"]["g"]["N6"] - W["P"]["g"]["N6"], "O6": W["KAPI"]["g"]["O6"] - W["P"]["g"]["O6"]}
    o["basit_rakip"] = {"P'ye fark": P, "gurultulu_dunyada_P'ye_fark": gur, "hukum": "DESTEKLENDI" if all(P[z]["O2"] >= KURAL9["ustunluk"] for z in ("D1", "D2")) else "DESTEKLENMEDI"}
    but = lambda k, x: ORT(lambda a: a["kol"][k]["butce"].get(x, 0), [B["%s_%s_dogrulama" % (g, z)] for g in AGLAR for z in ("D1", "D2")])
    e = {x: but(ADAY, x) / but("HEPSI", x) for x in ("guncelleme", "egitim_cpu_s", "geri_dizi", "ileri_dizi")}
    o["ekonomi"] = {"HEPSIye_oran": e, "hukum": "DESTEKLENDI" if e["guncelleme"] <= KURAL9["ekonomi"] and e["egitim_cpu_s"] < 1 else "DESTEKLENMEDI"}
    o["yeni_koken"] = {"gecti": Y["gecti"], "hukum": "DESTEKLENDI" if Y["gecti"] else "BELIRSIZ" if Y["O2_fark"] > 0 and Y["unutma_fark"] > 0 else "DESTEKLENMEDI", "gecmeyen": [KAPI_ADI[k] for k, v in Y["kapi"].items() if v is not True]}
    return {**o, "hukum": h}


# ───────────────────────── 7. SALT OKUNUR KAYNAKLAR ─────────────────────────
def kaynak_yolu9(kok, ad):
    return Path(kok) / ad / "gercek" / KAYNAKLAR[ad][0] / KAYNAKLAR[ad][1]


GOMULU = {"TEST008": ("QHM_TEST008_CPU.py", "QHM_TEST007_CPU.py", "QHM_TEST006_CPU.py", "QHM_TEST005_CPU.py", "qhm_ortak.py"), "TEST002": ("QHM_TEST001_T4.py", "QHM_TEST002_T4.py"), "TEST004": ("QHM_TEST004_CPU.py", "qhm_ortak_t4.py")}


def baslangic_denetimi9(K):
    """Kod özdeşliği, TEST008.json özeti, 48 birim, kaynak zinciri; TEST008 hükmünün öğrenci çiftlerinden yeniden hesabı."""
    T8, burasi = K["TEST008"], Path(__file__).resolve().parent
    for t, L in GOMULU.items():
        for a in L:
            if K[t].oku("kod/" + a.replace("_t4.py", ".py")) != (burasi / a).read_bytes():
                raise Durdur("Gömülü %s, %s arşivindeki kodla aynı değil." % (a, t))
    if T8.ozet["TEST008.json"] != OZET["TEST008.json"]:
        raise Durdur("TEST008.json özeti beklenenden farklı.")
    s, birim = json.loads(T8.oku("TEST008.json")), sorted(a[9:-5] for a in T8.ozet if a.startswith("birimler/"))
    if len(birim) != 8 * len(AGLAR) or set(birim) != set(s["birimler"]):
        raise Durdur("TEST008 kaydında beklenen %d birim yok (%d bulundu)." % (8 * len(AGLAR), len(birim)))
    for a in ("TEST002", "TEST004", "TEST005"):
        z = json.loads(T8.oku("kaynak_zinciri.json"))[a]
        if (z["deney"], z["kosu"], z["tamam_sha256"]) != tuple(KAYNAKLAR[a]):
            raise Durdur("%s yolu TEST008 kaynak zinciriyle aynı değil." % a)
    B, o, sat = s["birimler"], {}, []
    for z in ("T", "D1", "D2"):
        for k in ("OLG", "OLGP"):
            x = q8.kiyas(B, z, k, AGLAR) if q8.olc8(B, AGLAR[0], z, k + "@N1") else None
            if x:
                o["%s_%s" % (k, z)] = {y: x[y] for y in ("N1", "O2", "h_N1", "h_O2", "N1_fark", "O2_fark", "unutma", "h_unutma", "gecti")}
                sat += [[*r["ag"].split("_"), z, k] + [round(r[y], 4) for y in ("N1", "O2", "h_N1", "h_O2", "unutma", "h_unutma")] for r in x["ogrenci"]]
    E = [b for a, b in B.items() if a.endswith("teshis")]
    f = lambda b, a, x="N6": yuzde(b["agirlik"][a][x])
    m = lambda a, x="N6": ORT(lambda b: f(b, a, x), E)
    c1, c2 = "O2 <- N1 tekrarlayan çekirdek", "N1 <- O2 tekrarlayan çekirdek"
    o["cekirdek"] = {"kopya": len(E), "N1": m("N1"), "O2": m("O2"), "O2_N1cekirdek": m(c1), "N1_O2cekirdek": m(c2), "iyilesen": sum(f(b, c1) > f(b, "O2") for b in E), "O6": [m("O2", "O6"), m(c1, "O6")], "hizli_N1": m("N1_hizli"), "hizli_O2": m("O2_hizli")}
    o["geri_gelen_pay"] = (m(c1) - m("O2")) / (m("N1") - m("O2")) if m("N1") != m("O2") else None
    return {"birim": len(birim), "hukum008": s["hukum"]["hukum"], "yeniden_hesap": o}, csv_bayt(["koken", "dunya", "kume", "kol", "N1", "O2", "HEPSI_N1", "HEPSI_O2", "kayip", "HEPSI_kayip"], sat)


def kimlikler9(olcek):
    b = Path(__file__).resolve().parent
    kod = (Path(__file__).name,) + tuple(a for L in GOMULU.values() for a in L)
    d = sha(guzel({"kod": {a: sha((b / a).read_bytes()) for a in kod}, "plan": sha(PLAN_METNI.encode()), "kaynak": KAYNAKLAR, "tohumlar": [list(TOHUMLAR), list(YENI_TOHUM)], "kume": KUME9, "olcek": olcek, "ayar": AYAR9, "kol": KOL9, "kural": KURAL9, "sema": SEMA}))[:16]
    return d, "K0001-" + sha(guzel({"deney": d, **ortak.ortam_ozeti()}))[:8]


# ───────────────────────── 8. TABLOLAR, EĞRİLER, RAPOR ─────────────────────────
def tablolar9(s):
    y, B, H, g = (lambda p: round(yuzde(p), 4) if p and p[1] else ""), s["birimler"], s["hukum"], ["koken", "dunya", "akis", "asama"]
    a, e, pl, b, ge, f0, du, cek = [], [], [], [], [], [], [], []
    for ad, r in B.items():
        u = ad.split("_")
        for k, x in r.get("olc", {}).items():
            a.append(u + (k.split("@") if "@" in k else [k, ""]) + [y(x["N"][l]["dogru"]) for l in "4678"] + [y(x["O"][l]) for l in "4678"] + [x["t4"]["eski"][0], y(x["t4"]["6"])] + [w for v in ("yasam_N", "yasam_O") for w in (x[v]["ortalama_tur"], x[v]["susuzluktan_olen"], x[v]["acliktan_olen"], y(x[v]["dusuk_stokta"]))])
        L = [(k, "", x) for k, x in r.get("kol", {}).items()] if u[3] != "dunya" else [(k, w, x) for k, z in r["kol"].items() for w, x in z.items()]
        L += [(k, "kural", x) for k, x in r.get("kural", {}).items()]
        for k, w, x in L:
            e += [u + [k, w, z["bolum"], z["tur"], y(z["N6"]), y(z["O6"]), y(z.get("K"))] for z in x["egri"]]
            if x["kapi_izi"]:
                pl += [u + [k, w] + z for z in x["kapi_izi"]]
            q = x["butce"]
            b.append(u + [k, w] + [q.get(z, 0) for z in ("karar", "guncelleme", "atlanan_adim", "yeni_sunum", "eski_sunum", "ileri_dizi", "geri_dizi", "ogrenen_sayi", "eski_pay", "gecici_banka", "iyilestirici", "hizli_agirlik", "olgunluk_sayaclari", "yeni_parca", "temiz_dosya", "egitim_cpu_s")] + [r["tepe_bellek_mb"], x["olum"]])
        for k, x in r.get("gecis", {}).items():
            q = r["kritik"][k]
            for i, n in enumerate(x["nokta"]):
                ge.append(u + [k, n, y(x["o_anda_yanlis"][i])] + [y(z) for z in x["guven_dilimi"][i]] + [y(x["ara"][l][i]) for l in ("4", "6", "7", "8")] + [y(x["ihtiyac"][l][i]) for l in ("su", "tahil")] + ([y(x[z]) for z in ("surekli_yanlis", "yanlistan_duzelen", "dogrudan_bozulan", "hic_bozulmayan")] + [y(q["dusuk_stokta"]), y(q["stok_yeterken"])] if i == 0 else [""] * 6))
        for k, x in r.get("dal", {}).items():
            f0 += [u + ["dal", k, z["tur"], y(z["hizli"]["N6"]), y(z["yavas"]["N6"]), y(z["hizli"]["O6"]), y(z["yavas"]["O6"])] for z in x]
        f0 += [u + ["aile", k, "", "", y(x["N6"]), "", y(x["O6"])] for k, x in r.get("aile", {}).items()]
        for w in ("tek_gecmis", "kapali_dongu"):
            f0 += [u + [w, k, n, y(h), y(z), "", ""] for k, x in r.get(w, {}).items() for n, z, h in x["iz"]]
        if u[3] == "dunya":
            for k, z in r["kol"].items():
                for w, x in z.items():
                    iz = x["kapi_izi"][r["on_tur"] // 16:(r["on_tur"] + r["tur"]) // 16]
                    v = [q for q in x["egri"] if q["bolum"] == w]
                    du.append(u[:2] + [k, w, r["on_tur"], x["taze_hata_ilk128"], next((16 * (i + 1) for i, q in enumerate(iz) if q[2]), "") if iz else 0, round(float(np.mean([q[2] for q in iz])), 4) if iz else 1, x.get("ideal_ayrim_tur", ""), x["butce"].get("guncelleme", 0), x["butce"].get("atlanan_adim", 0), y(v[0]["N6"]), y(v[-1]["N6"]), y(v[-1]["O6"]), y(v[0]["K"]), y([q for q in v if q["tur"] <= 128][-1]["K"]), y(v[-1]["K"])])
        cek += [u + [k, y(x["N6"]), y(x["degisen_karar"])] for k, x in r.get("mudahale", {}).items()]
    kk, uy = [], []
    for z in KUME9:
        for k, x in H.get(z, {}).items():
            if x:
                kk += [[*o["ag"].split("_"), z, k] + [round(o[q], 4) for q in ("N1", "O2", "N2", "unutma", "h_N1", "h_O2", "h_N2", "h_unutma", "O6_D0_N1", "O6_D0_O2", "O6_H_N1", "O6_H_O2", "yN_N1", "yN_O2", "yO_N1", "yO_O2", "TEST001", "TEST001_HEPSI", "TEST004", "TEST004_HEPSI")] for o in x["ogrenci"]]
                uy += [[*o["ag"].split("_"), z, k] + [round(o[q], 4) for q in ("uyum_ilk", "uyum_son", "uyum_ilk_fark", "uyum_son_fark", "HEPSI_uyum_kazanci")] for o in x["ogrenci"] if o["uyum_ilk"] is not None]
    return {"ogrenci_ciftleri.csv": csv_bayt(["koken", "dunya", "akis", "kol", "N1", "O2", "N2", "kayip", "HEPSI_N1", "HEPSI_O2", "HEPSI_N2", "HEPSI_kayip", "O6_D0_N1", "O6_D0_O2", "O6_HEPSI_N1", "O6_HEPSI_O2", "yasam_N_N1", "yasam_N_O2", "yasam_O_N1", "yasam_O_O2", "TEST001_en_dusuk", "TEST001_HEPSI", "TEST004_en_dusuk", "TEST004_HEPSI"], kk),
            "uyum_gecikmesi.csv": csv_bayt(["koken", "dunya", "akis", "kol", "ilk_256_tur_ortalama", "son", "ilk_fark", "son_fark", "HEPSI_kazanci"], uy), "es_dunyalar.csv": csv_bayt(["koken", "dunya", "kol", "es_dunya", "on_tur", "ham_hata_ilk128", "acilma_turu", "acik_pay", "ideal_gozlemci_turu", "guncelleme", "atlanan", "N6_bas", "N6_son", "O6_son", "K_bas", "K_128", "K_son"], du),
            "erken_unutma.csv": csv_bayt(g + ["kol", "O2_turu", "o_anda_yanlis"] + ["guven_dilim%d" % i for i in (1, 2, 3, 4)] + ["ara%s" % l for l in "4678"] + ["ihtiyac_su", "ihtiyac_tahil", "surekli_yanlis_kalan", "yanlistan_duzelen", "dogrudan_bozulan", "hic_bozulmayan", "ilk128_dusuk_stokta_dogru", "ilk128_stok_yeterken_dogru"], ge),
            "plastiklik.csv": csv_bayt(g + ["kol", "dal", "tur", "kanit", "acik"], pl), "maliyet.csv": csv_bayt(g + ["kol", "dal", "karar", "guncelleme", "atlanan_guncelleme", "taze_sunum", "eski_sunum", "ileri_dizi", "geri_dizi", "ogrenen_sayi", "eski_pay_bayt", "gecici_banka_bayt", "iyilestirici_bayt", "hizli_agirlik_bayt", "sayac_bayt", "yeni_parca_bayt", "temiz_dosya_bayt", "egitim_cpu_s", "tepe_bellek_mb", "olum"], b),
            "dogruluk_yasam.csv": csv_bayt(g + ["kol", "an"] + ["N%s" % l for l in "4678"] + ["O%s" % l for l in "4678"] + ["TEST001_64", "TEST004_6"] + ["%s_%s" % (v, w) for v in ("yasam_N", "yasam_O") for w in ("tur", "susuzluk", "aclik", "dusuk_stok_yuzde")], a), "ogrenme_egrisi.csv": csv_bayt(g + ["kol", "dal", "bolum", "tur", "N6", "O6", "K"], e),
            "faz0.csv": csv_bayt(g + ["tur_", "ad", "tur", "N6_hizli", "N6_yavas", "O6_hizli", "O6_yavas"], f0), "mandal_mudahale.csv": csv_bayt(g + ["mudahale", "N6", "degisen_karar"], cek)}


def _egri9(s, kume, kollar, o):
    L, r = YENI if kume == "Y" else AGLAR, []
    for k in kollar:
        e, bas, q = [s["birimler"]["%s_%s_dogrulama" % (g, kume)]["kol"][k]["egri"] for g in L], 0, []
        for b in EVRE:
            t = [x["tur"] for x in e[0] if x["bolum"] == b]
            q += [(bas + n, ORT(lambda z: yuzde(next(x for x in z if x["bolum"] == b and x["tur"] == n)[o]), e)) for n in t if n or b == "O1"]
            bas += t[-1]
        r.append((k, q))
    return r


def egriler9(s):
    ic = []
    for i, (z, b) in enumerate((("D1", "Doğrulama 1"), ("D2", "Doğrulama 2 (rastgele geçiş)"), ("Y", "Yeni kökenler"))):
        dik, bas = [], 0
        for v, n in zip(EVRE, [max(x["tur"] for x in s["birimler"]["%s_%s_dogrulama" % ((YENI if z == "Y" else AGLAR)[0], z)]["kol"]["HEPSI"]["egri"] if x["bolum"] == v) for v in EVRE]):
            dik.append((bas, v[0]))
            bas += n
        for j, o in enumerate(("N6", "O6")):
            ic += q7._tur_kutu(50 + 430 * j, 60 + 270 * i, 380, 160, "%s: %s 6 ara %%" % (b, o[0]), _egri9(s, z, ("HEPSI", "P", "KAPI"), o), bas, dik)
    a = q6._svg(900, 880, "Öğrenme ve unutma", ic, "Öğrenci ortalaması, yalnız kalıcı ağırlık. Rastgele seçim %50. Kesik çizgi çevre değişimidir; öğrenciye bildirilmez. Sayılar: tablolar/ogrenme_egrisi.csv")
    B, L = s["birimler"], ["%s_D1_dunya" % g for g in AGLAR if "%s_D1_dunya" % g in s["birimler"]]
    ic = []
    for i, w in enumerate("gk"):
        n = [z["tur"] for z in B[L[0]]["kol"]["KAPI"][w]["egri"] if z["bolum"] == w]
        f = lambda k, o: [(m, ORT(lambda a: yuzde(next(z for z in B[a]["kol"][k][w]["egri"] if z["bolum"] == w and z["tur"] == m)[o]), L)) for m in n]
        o = "O6" if w == "g" else "K"
        ic += q7._tur_kutu(50 + 430 * i, 60, 380, 170, "Gürültü arttı, kural aynı: O %" if w == "g" else "Kural değişti: yeni kural %", [(k, f(k, o)) for k in ("HEPSI", "P", "KAPI", "HATA")], n[-1])
    return a, q6._svg(900, 330, "Aynı N1 kopyasından iki dünya", ic, "Öğrenci ortalaması. Solda korunması, sağda değişmesi gerekir. Sayılar: tablolar/ogrenme_egrisi.csv")


yz, pu = (lambda x: "%" + tr(x)), (lambda x: ("+" if x > 0 else "") + tr(x))
SINIR9 = ("Resmî kökenler (431, 719, 1013) önceki testlerde görüldü; D1 ve D2 yalnız yeni akış doğrulamasıdır. Yeni kökenler Qwen seçimi olmadan, aynı eğitim zinciriyle bu koşuda üretildi ve ayrı raporlanır.",
          "Açılma eşiği (0,85), 128 turluk pencere, çekirdek genişliği (10) ve 768 turluk açık kalma süresi 24 tasarım ağında elle seçildi. 768 tur, bir bölümün dörtte üçüdür; çok daha kısa veya uzun bölümlerde uygun olduğu gösterilmedi.",
          "Kapı 'öğrenmeyi bitirdim' bilgisini ölçmüyor; son çelişki kanıtından sonra sabit süre bekliyor.",
          "Çelişki kanıtı ağın kendi iç durumuna dayanır. İç durum iki bağlamı ayırmıyorsa kural değişimi kaçabilir.",
          "Kapı kapalıyken öğrenci küçük iyileştirmeleri de kaçırır; O'daki kazanç bu yüzden HEPSI'den geç gelir.",
          "Değiştirilmiş ağ okumaları (tensör ailesi takma) tek başına neden kanıtı değildir.")


def rapor9(s):
    li, H, B = lambda x: ["- " + z for z in x], s["hukum"], s["birimler"]
    T = lambda bas, k, r: ["**%s**" % bas, "", "| " + " | ".join(k) + " |", "|" + "---|" * len(k)] + ["| " + " | ".join(map(str, x)) + " |" for x in r] + [""]
    y = ["# QHM TEST009 raporu", "", "Deney `%s` · Koşu `%s` · Kaynak TEST008 `%s/%s`" % (s["deney_kimligi"], s["kosu_kimligi"], *KAYNAKLAR["TEST008"][:2]), "", "## Karar: %s" % HUKUM9[H["hukum"]], ""]
    if H["hukum"] == "GECERSIZ":
        return "\n".join(y + [H["neden"] + " Eksik: %s" % (", ".join(H["eksik"]) or "yok"), ""])
    AD = {"D1": "Doğrulama 1", "D2": "Doğrulama 2 (rastgele geçiş)", "Y": "Yeni kökenler"}
    X, W, e = {z: H[z][ADAY] for z in KUME9}, H["dunya"], H["ekonomi"]["HEPSIye_oran"]
    y += ["Sınanan kural: **öğrenci yalnız kendi sonuçları kendi kararlarıyla tutarlı biçimde çeliştiğinde öğrenir.** Kapalıyken hiçbir ağırlık değişmez.", ""]
    y += T("Hangi beceri ne kadar korundu?", ["Akış", "N, ilk öğrenim sonu (HEPSI)", "N, eski dünyada yaşadıktan sonra (HEPSI)", "kayıp (HEPSI)", "O'da en kötü fark, HEPSI'ye", "yeni kurala uyum farkı, ilk 256 tur / son"], [[AD[z], "%s (%s)" % (yz(x["N1"]), yz(x["h_N1"])), "%s (%s)" % (yz(x["O2"]), yz(x["h_O2"])), "%s (%s)" % (pu(x["unutma"]), pu(x["h_unutma"])), pu(x["O6_HEPSI"]), "%s / %s%s" % (pu(x["uyum_ilk_fark"]), pu(x["uyum_son_fark"]), "" if x["uyum_ayirt_edici"] else " (ayırt edici değil)")] for z, x in X.items()])
    y += li(["Bedeli: güncellemelerin %s kadarı, eğitim işlemci süresinin %s kadarı yapıldı (HEPSI 100). N'nin ilk öğreniminde fark %s ve %s puan." % (yz(100 * e["guncelleme"]), yz(100 * e["egitim_cpu_s"]), pu(X["D1"]["N1_fark"]), pu(X["D2"]["N1_fark"])),
             "Ölçümler yeniden eğitim olmadan, yalnız kalıcı ağırlığı gören ayrı süreçte alındı. Puanlar yüzde puandır; rastgele seçim %50'dir.",
             "Mekanizma: %s. Hesap ekonomisi: %s. Yeni kökenler: %s%s. Basit rakip P'ye üstünlük: %s. Ciddi zarar: %s." % (HUKUM9[H["mekanizma"]["hukum"]], HUKUM9[H["ekonomi"]["hukum"]], HUKUM9[H["yeni_koken"]["hukum"]], " (geçmeyen: %s)" % "; ".join(H["yeni_koken"]["gecmeyen"]) if H["yeni_koken"]["gecmeyen"] else "", HUKUM9[H["basit_rakip"]["hukum"]], "; ".join(H["zarar"]) or "yok")]) + [""]
    fk = {"N1_geri": "N1_fark"}
    d_ = lambda x, k: "%s (%s)" % ("**belirsiz**" if x["kapi"].get(k) is None else "geçti" if x["kapi"][k] else "**geçmedi**", x["TEST001"] if k == "TEST001" else pu(x[fk.get(k, k)]))
    y += T("Kilitli kapılar", ["Kapı"] + [AD[z] for z in KUME9], [[KAPI_ADI[k]] + [d_(X[z], k) for z in KUME9] for k in KAPI_ADI])
    y += li(["%s: %s" % (a, "evet" if v else "**hayır**") for a, v in H["yon"].items()] + ["Bir köken çıkarılınca doğrulama 1: " + "; ".join("%s çıkınca %s (O2 farkı %s, kayıp %s)" % (t, "geçer" if x["gecti"] else "geçmez", pu(x["O2_fark"]), pu(x["unutma"])) for t, x in H["koken_cikarma"].items()) + ".",
             "TEST001 en düşük: KAPI %s, HEPSI %s (D1); KAPI %s, HEPSI %s (yeni kökenler)." % (X["D1"]["TEST001"], X["D1"]["TEST001_HEPSI"], X["Y"]["TEST001"], X["Y"]["TEST001_HEPSI"])]) + [""]
    y += T("Öğrenci çiftleri (KAPI - HEPSI, puan)", ["Akış", "Öğrenci", "N1 farkı", "O2 farkı", "kayıp", "HEPSI kaybı"], [[z, o["ag"].replace("_", "-"), pu(o["N1"] - o["h_N1"]), pu(o["O2"] - o["h_O2"]), pu(o["unutma"]), pu(o["h_unutma"])] for z in KUME9 for o in X[z]["ogrenci"]])
    y += T("Köken ortalamaları", ["Akış", "köken: N1 farkı / O2 farkı / kayıp", "O2 farkı, %95 betimleyici aralık", "en kötü kayıp"], [[AD[z], "; ".join("%s: %s / %s / %s" % (t, pu(v["N1_fark"]), pu(v["O2_fark"]), pu(v["unutma"])) for t, v in X[z]["koken"].items()), "%s; %s" % tuple(tr(v) for v in X[z].get("O2_fark_aralik95", (0, 0))), pu(X[z]["en_kotu_kayip"])] for z in KUME9])
    y += T("Doğrulamadaki öteki kollar", ["Akış", "Kol", "N1", "O2", "N2", "kayıp", "O2 farkı", "bütün kapılar"], [[z, KOL_ADI9[k], tr(x["N1"]), tr(x["O2"]), tr(x["N2"]), pu(x["unutma"]), pu(x["O2_fark"]), "geçti" if x["gecti"] else "geçmedi"] for z in KUME9 for k, x in H[z].items() if x])
    # iki dünya
    y += ["## Aynı kopyadan iki dünya: gürültü mü, yeni kural mı?", ""] + T("HEPSI'nin aynı N1 tam durumundan, geçiş bildirilmeden (D1, %d öğrenci)" % W["KAPI"]["k"]["sayi"], ["Eş dünya", "Kol", "ilk 128 tur ham hata", "açık kalma payı", "açılan öğrenci", "N 6 ara son", "O 6 ara son", "yeni kural: ilk 256 tur ort.", "128. tur", "son"], [[DUNYA[w], KOL_ADI9[k], tr(x["taze_hata"], 2), tr(x["acik"], 2), "-" if x["acilan"] is None else "%d/%d" % (x["acilan"], x["sayi"]), tr(x["N6"]), tr(x["O6"])] + ([tr(x["K_ilk256"]), tr(x["K_128"]), tr(x["K"])] if w == "k" else ["", "", ""]) for w in DUNYA for k in ("HEPSI", "P", "HATA", "RAST", "YARIM", "KAPI") for x in [W[k].get(w)] if x])
    gec = lambda v: ", ".join("-" if a is None else str(a) for a in v)
    y += li(["KAPI'nın açıldığı tur (öğrenci sırasıyla): kural değişiminde %s; gürültüde %s." % (gec(W["KAPI"]["k"]["acilma"]), gec(W["KAPI"]["g"]["acilma"])), "İki açıklamayı baştan bilen ideal gözlemci aynı yaşantıdan şu turda 20'ye 1 emin olurdu: kural değişiminde %s; gürültüde %s. Bundan önce ayrım bilgi bakımından güvenilir değildir." % (gec(W["KAPI"]["k"]["ideal"]), gec(W["KAPI"]["g"]["ideal"])),
             "İlk karar (0. tur) hiçbir kolda güncelleme içermez. Kapı kapalıyken kararlar gözlemle değişmez; davranış ancak açılıştan sonraki eğitimle değişir.", "Uzun geçişsiz kontrolde KAPI'nın açık kalma payı: %s." % tr(ORT(lambda a: float(np.mean([z[2] for z in B[a]["kol"]["KAPI"]["O"]["kapi_izi"]])), [a for a in B if a.endswith("_dunya")]), 2)]) + [""]
    y += T("Mekanizma ölçütleri", ["Ölçüt", "Sonuç"], [[a, "evet" if v else "**hayır**"] for a, v in H["mekanizma"]["olcut"].items()])
    # erken unutma
    y += ["## İlk turlarda ne bozuluyor?", ""]
    Lg = ["%s_%s_dogrulama" % (g, z) for g in AGLAR for z in ("D1", "D2")]
    G = lambda k, f: ORT(lambda a: f(B[a]["gecis"][k]), Lg)
    nk = [x for x in (16, 32, 64, 128, 256) if all(x in B[a]["gecis"]["HEPSI"]["nokta"] for a in Lg)]
    y += T("N1'de doğruyken o anda yanlış olan N kararları, % (D1 ve D2)", ["Kol"] + ["%d. tur" % x for x in nk] + ["O2 sonu"], [[KOL_ADI9[k]] + [tr(G(k, lambda r, n=n: yuzde(r["o_anda_yanlis"][r["nokta"].index(n)]))) for n in nk] + [tr(G(k, lambda r: yuzde(r["o_anda_yanlis"][-1])))] for k in DOGRULAMA])
    y += T("O2 boyunca ayrı paydalar, %", ["Kol", "yanlış başlayıp hep yanlış kalan", "yanlışken düzelen", "doğruyken sonda bozulan", "hiç bozulmayan"], [[KOL_ADI9[k]] + [tr(G(k, lambda r, q=q: yuzde(r[q]))) for q in ("surekli_yanlis", "yanlistan_duzelen", "dogrudan_bozulan", "hic_bozulmayan")] for k in DOGRULAMA])
    i8 = lambda r: r["nokta"].index(max(x for x in r["nokta"] if x <= 128))
    y += T("128. turda bozulanlar, nerede? (%)", ["Kol", "güven dilimi 1 / 2 / 3 / 4", "ara 4 / 6 / 7 / 8", "su / tahıl", "yaşarken doğru: düşük stokta / yeterken"], [[KOL_ADI9[k], " / ".join(tr(G(k, lambda r, q=q: yuzde(r["guven_dilimi"][i8(r)][q]))) for q in range(4)), " / ".join(tr(G(k, lambda r, l=l: yuzde(r["ara"][l][i8(r)]))) for l in "4678"), " / ".join(tr(G(k, lambda r, l=l: yuzde(r["ihtiyac"][l][i8(r)]))) for l in ("su", "tahil")), " / ".join(tr(ORT(lambda a: yuzde(B[a]["kritik"][k][q]) if B[a]["kritik"][k][q][1] else 0.0, Lg)) for q in ("dusuk_stokta", "stok_yeterken"))] for k in ("HEPSI", ADAY)])
    # faz 0
    F = [b for a, b in B.items() if a.endswith("_faz0")]
    m = lambda f: ORT(f, F)
    y += ["## Faz 0: kayıp nereden geliyor?", ""] + T("Aynı N1 tam durumundan, N 6 ara %% (hızlı ağırlık / kalıcı ağırlık, %d öğrenci)" % len(F), ["Dal"] + ["%d" % z["tur"] for z in F[0]["dal"]["dondur"]], [[{"dondur": "a) tam dondurma", "ortalama": "b) yalnız ortalama", "moment": "c) yalnız moment", "ikisi": "d) moment + ortalama"}.get(k, k)] + [("%s / %s" % tuple(tr(m(lambda b, h=h, n=n: yuzde(next(z for z in b["dal"][k] if z["tur"] == n)[h]["N6"]))) for h in ("hizli", "yavas")) if any(z["tur"] == n for z in F[0]["dal"][k]) else "") for n in [z["tur"] for z in F[0]["dal"]["dondur"]]] for k in ("dondur", "ortalama", "moment", "ikisi", "eğitim: HEPSI", "eğitim: MOMENT0", "eğitim: DONUK")])
    son = lambda k, h="yavas": m(lambda b: yuzde(b["dal"][k][-1][h]["N6"]))
    n1 = son("dondur")
    y += li(["Hiç yeni bilgi gelmeden, yalnız ortalamanın hızlı ağırlığa yaklaşması %s puan; moment ve ortalama birlikte %s puan; gerçek eğitim %s puan değiştirdi. Etkileşim (birlikte - ayrı ayrı toplam): %s puan." % (pu(son("ortalama") - n1), pu(son("ikisi") - n1), pu(son("eğitim: HEPSI") - n1), pu(son("ikisi") - n1 - (son("ortalama") - n1) - (son("moment") - n1))), "Ortalamanın analitik sonucu (0,99'un kuvvetleri) ile hesap arasındaki en büyük fark %.1e." % max(z["analitik_fark"] for b in F for z in b["dal"]["ortalama"]), "Dal c'de kalıcı ağırlık tanım gereği kımıldamaz; momentin etkisi hızlı ağırlıkta okunur (%s puan)." % pu(son("moment", "hizli") - son("dondur", "hizli"))]) + [""]
    y += T("Çekirdeğin parçaları (%d öğrenci)" % len(F), ["Aile", "sayı", "hareket boyu", "O2 ağına N1'inki: N / O", "N1 ağına O2'ninki: N / O"], [[k, F[0]["aile_boy"][k]["sayi"], tr(m(lambda b: b["aile_boy"][k]["hareket"]), 2)] + ["%s / %s" % tuple(tr(m(lambda b, x=x, o=o: yuzde(b["aile"][x + k][o]))) for o in ("N6", "O6")) for x in ("O2 içine N1: ", "N1 içine O2: ")] for k in AILE])
    y += T("Eşler", ["Ağ", "N 6 ara", "O 6 ara"], [[k, tr(m(lambda b: yuzde(b["aile"][k]["N6"]))), tr(m(lambda b: yuzde(b["aile"][k]["O6"])))] for k in F[0]["aile"] if not k.startswith("N1 içine") and not (k.startswith("O2 içine") and "rastgele" not in k)])
    y += T("Yalnız bir aile hareket ederse, 128 tur sonra N 6 ara %", ["Hareket eden", "aynı geçmişte (kararlar HEPSI'nin)", "kapalı döngüde (kendi kararları)", "kapalı döngüde farklı karar %"], [[k, tr(m(lambda b: yuzde(b["tek_gecmis"][k]["iz"][-1][1]))), tr(m(lambda b: yuzde(b["kapali_dongu"][k]["iz"][-1][1]))), tr(m(lambda b: yuzde(b["kapali_dongu"][k]["farkli_karar"])))] for k in F[0]["tek_gecmis"]])
    # prototipler
    P = H["prototip"]
    y += ["## Dört yön, eşleriyle (D1 akışı)", ""] + T("N 6 ara %", ["Yön", "Kol", "N1", "O2", "kayıp", "O2 farkı, HEPSI'ye", "KAPI'ya fark: N1 / O2", "TEST001 en düşük"], [[a, KOL_ADI9[k], tr(P[k]["N1"]), tr(P[k]["O2"]), pu(P[k]["unutma"]), pu(P[k]["O2_fark"]), "%s / %s" % (pu(P[k]["kapiya_gore"]["N1"]), pu(P[k]["kapiya_gore"]["O2"])), P[k]["TEST001"]] for a, L in (("I", ("SEC", "SECONCE", "ESNORM", "SECRAST", "CEKDON")), ("II", ("IKI", "IKIDUZ", "IKIKAPALI")), ("III", ("KARIS", "RAST", "HATA", "YARIM")), ("melez", ("MELEZ",))) for k in L])
    Q = [b for a, b in B.items() if a.endswith("_prototip")]
    q = lambda f: ORT(f, Q)
    y += li(["Seçici adım (I): aynı toplam adım boyundaki tek hıza göre O2 farkı %s, aynı frenler rastgele bağlantılara dağıtılınca %s puan. Bu farklar küçükse yarar seçicilikten değil küçük adımdan gelir." % (pu(P["SEC"]["O2"] - P["ESNORM"]["O2"]), pu(P["SEC"]["O2"] - P["SECRAST"]["O2"])), "O1 sonunda en çok korunan %%10 bağlantının N1 sonunda hâlâ en korunanlar arasında kalan payı %s; donuk çekirdek kımıldamadı: %s." % (yz(100 * q(lambda b: b["koruma_devri"]["O1_en_korunan_N1de_hala"])), "evet" if all(b["donuk_cekirdek_kimildamadi"] for b in Q) else "hayır"),
             "Çift hız (II), O2 sonunda okuma: geçici izle %s, geçici iz silinince %s; aradaki fark geçici uyumdur. Devir kapalıyken kalıcı ağırlığın N1 sonundaki N'si %s." % (yz(q(lambda b: yuzde(b["kol"]["IKI"]["okuma"]["tam"]["N6"]))), yz(q(lambda b: yuzde(b["kol"]["IKI"]["okuma"]["yalnız kalıcı"]["N6"]))), yz(P["IKIKAPALI"]["N1"])), "Melez, parçaları olan KAPI ve SEC'ten iyi değilse ayrı bir kazanç sayılmaz: O2'de KAPI'ya fark %s, SEC'e fark %s." % (pu(P["MELEZ"]["kapiya_gore"]["O2"]), pu(P["MELEZ"]["O2"] - P["SEC"]["O2"]))]) + [""]
    C = [(a, b) for a, b in B.items() if a.endswith("_cekirdek")]
    c = lambda f: ORT(lambda z: f(z[1]), C)
    y += ["## Yeni durum denklemi (IV)", "", "Bir kez yazılan mandallar: dolan iz bir daha yazılamaz, silinemez; durumdan duruma matris ve unutma kapısı yoktur. İki çekirdek de aynı kökenin D0 kararlarından, aynı dizilerle ve aynı sayıda güncellemeyle hazırlandı; doğru kapı verilmedi. Bu yüzden başlangıçları KAPI ve HEPSI ile değil, birbirleriyle denktir.", ""]
    kc = lambda k, e, f=n6: c(lambda b: f(b["olc"]["%s@%s" % (k, e)]))
    ku = lambda k: c(lambda b: yuzde(b["kural"][k]["egri"][-1]["K"])) if k in C[0][1]["kural"] else None
    y += T("%d öğrenci" % len(C), ["Çekirdek", "sayı", "hazırlık O 6 ara", "N1", "O2", "kayıp", "O2'de O", "yeni kural, son", "TEST001 en düşük"], [[KOL_ADI9[k], C[0][1]["hazirlik"].get(k, C[0][1]["hazirlik"]["MANDAL"])["sayi"], tr(kc(k if k != "MANDALKAPI" else "MANDAL", "D", o6)), tr(kc(k, "N1")), tr(kc(k, "O2")), pu(kc(k, "O2") - kc(k, "N1")), tr(kc(k, "O2", o6)), "-" if ku(k) is None else tr(ku(k)), min(e1(b["olc"][k + "@O2"]) for _, b in C)] for k in ("MANDAL", "GRU0", "MANDALKAPI")])
    y += T("Yeni denklem karar yolunda mı? (N1 sonu)", ["Müdahale", "N 6 ara", "değişen karar %"], [[k, tr(c(lambda b: yuzde(b["mudahale"][k]["N6"]))), tr(c(lambda b: yuzde(b["mudahale"][k]["degisen_karar"])))] for k in C[0][1]["mudahale"]])
    # maliyet, yaşam
    w = lambda k, a: ORT(lambda x: B[x]["kol"][k]["butce"].get(a, 0), Lg)
    y += ["## Bedel", ""] + T("Doğrulama, öğrenci başına", ["Kol", "güncelleme", "atlanan", "ileri / geri dizi", "eğitim işlemci sn", "eski pay", "geçici banka", "iyileştirici", "hızlı ağırlık", "yeni parça", "kalıcı dosya (bayt)"], [[KOL_ADI9[k], tr(w(k, "guncelleme"), 0), tr(w(k, "atlanan_adim"), 0), "%s / %s" % (tr(w(k, "ileri_dizi"), 0), tr(w(k, "geri_dizi"), 0)), tr(w(k, "egitim_cpu_s"))] + [tr(w(k, a), 0) for a in ("eski_pay", "gecici_banka", "iyilestirici", "hizli_agirlik")] + [tr(w(k, "yeni_parca") + w(k, "olgunluk_sayaclari"), 0), tr(w(k, "temiz_dosya"), 0)] for k in DOGRULAMA])
    oy = lambda z, k, f: ORT(lambda g: f(olc9(B, g, z, k + "@O2")), YENI if z == "Y" else AGLAR)
    y += T("O2 sonunda yaşam", ["Akış", "Kol", "N yaşam turu", "O yaşam turu", "N düşük stok %", "TEST004 6 ara %"], [[z, KOL_ADI9[k], tr(oy(z, k, yN)), tr(oy(z, k, yO)), tr(oy(z, k, lambda e: yuzde(e["yasam_N"]["dusuk_stokta"]))), tr(oy(z, k, e4))] for z in KUME9 for k in DOGRULAMA])
    ca = lambda z, k, a: ORT(lambda g: yuzde(next(q for q in B["%s_%s_dogrulama" % (g, z)]["kol"][k]["canli"] if q["bolum"] == "N2")[a]), YENI if z == "Y" else AGLAR)
    e2 = lambda z, k, t: ORT(lambda g: yuzde(next(q for q in B["%s_%s_dogrulama" % (g, z)]["kol"][k]["egri"] if q["bolum"] == "N2" and q["tur"] == t)["N6"]), YENI if z == "Y" else AGLAR)
    ort_ = [t for t in (0, 16, 32, 64, 128, 256) if all(any(q["bolum"] == "N2" and q["tur"] == t for q in B["%s_%s_dogrulama" % ((YENI if z == "Y" else AGLAR)[0], z)]["kol"]["HEPSI"]["egri"]) for z in KUME9)]
    y += T("N'ye dönüş (ilk karar güncellemesizdir)", ["Akış", "Kol", "yaşarken ilk 48", "ilk 192"] + ["%d. tur" % t for t in ort_], [[z, KOL_ADI9[k], tr(ca(z, k, "ilk_48")), tr(ca(z, k, "ilk_192"))] + [tr(e2(z, k, t)) for t in ort_] for z in KUME9 for k in ("HEPSI", "P", ADAY)])
    R = s["baslangic"]["yeniden_hesap"]
    y += ["## TEST008'in yeniden hesabı", ""] + li(["%d birim doğrulandı. OLG'nin HEPSI'ye farkı: D1'de N1 %s, O2 %s; D2'de N1 %s, O2 %s. Taramada OLGP'nin N1 farkı %s." % (s["baslangic"]["birim"], pu(R["OLG_D1"]["N1_fark"]), pu(R["OLG_D1"]["O2_fark"]), pu(R["OLG_D2"]["N1_fark"]), pu(R["OLG_D2"]["O2_fark"]), pu(R["OLGP_T"]["N1_fark"])) if "OLG_D1" in R else "%d birim doğrulandı." % s["baslangic"]["birim"],
        "Çekirdek geri takma %d/%d kopyada N'yi yükseltti (%s → %s); ters müdahale %s. O'da %s → %s." % (R["cekirdek"]["iyilesen"], R["cekirdek"]["kopya"], yz(R["cekirdek"]["O2"]), yz(R["cekirdek"]["O2_N1cekirdek"]), yz(R["cekirdek"]["N1_O2cekirdek"]), *(yz(v) for v in R["cekirdek"]["O6"]))]) + [""]
    y += ["## Sınırlar", ""] + li(SINIR9) + [""]
    y += ["Eğriler: `ogrenme_unutma.svg`, `iki_dunya.svg`. Süre %s sn (yalnız son oturum), aşama başına en yüksek bellek %s MB. Yalnız üç öğrenciyle koşulan ikincil aşamalar: %s. Python %s, NumPy %s. Qwen çağrılmadı; hiçbir ağırlık ana öğrenciye aktarılmadı." % (tr(s["sure_s"], 0), tr(max(b["tepe_bellek_mb"] or 0 for b in B.values()), 0), ", ".join(s["pilot"]["yarim"]) or "yok", s["ortam"].get("python", "-"), s["ortam"].get("numpy", "-")), ""]
    return "\n".join(y)


def ozet_goster9(s, yer, dizin, hazir):
    H = s["hukum"]
    print("\n" + ("Bu koşu daha önce tamamlanmış; yalnız özeti gösteriliyor." if hazir else "TEST009 tamamlandı."))
    print("Karar   : %s" % HUKUM9[H["hukum"]])
    if H["hukum"] != "GECERSIZ":
        for z, b in (("D1", "Doğrulama 1  "), ("D2", "Doğrulama 2  "), ("Y", "Yeni kökenler")):
            x = H[z][ADAY]
            print("%s: N ilk öğrenim %s (HEPSI %s); O2 sonunda %s (HEPSI %s)" % (b, yz(x["N1"]), yz(x["h_N1"]), yz(x["O2"]), yz(x["h_O2"])))
        print("Güncelleme: HEPSI'nin %s kadarı" % yz(100 * H["ekonomi"]["HEPSIye_oran"]["guncelleme"]))
    print("Kayıt (%s): %s" % (yer, dizin))
    print("Rapor   : rapor.md")


# ───────────────────────── 9. AKIŞ ─────────────────────────
def birimleri_calistir9(adlar, is_dizini, bitti, isci):
    """Aşamalar ayrı süreçlerde koşar; biten aşama hemen kaydedilir.
    Kesilirse yalnız kaydedilmemiş aşama aynı tohumlarla baştan yapılır; devralınan öğrenci durumu kayıttan eksiksiz okunur."""
    kuyruk, acik, y = list(adlar), {}, Path(is_dizini)
    ortam = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        while kuyruk or acik:
            while len(acik) < isci:
                a = next(iter(kuyruk), None)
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


ZIP_ADI = {**q8.ZIP_ADI, "TEST008": "QHM_TEST008_sonuc_%s.zip"}


def yerel_kaynak9(ad, gecici, icerik=Path("/content")):
    """H yolu: /content altındaki klasör veya kayıt ZIP'i, sonra zaten bağlı Drive. Yoksa None."""
    if (kaynak_yolu9(icerik / KOK_ADI, ad) / "TAMAM.json").is_file():
        return kaynak_yolu9(icerik / KOK_ADI, ad)
    z = icerik / (ZIP_ADI[ad] % KAYNAKLAR[ad][1])
    if z.is_file():
        h = Path(gecici) / ("kaynak_" + ad)
        with zipfile.ZipFile(z) as a:
            if any(n.startswith("/") or "\\" in n or ".." in n.split("/") for n in a.namelist()):
                raise Durdur("Kaynak ZIP güvenli değil.")
            a.extractall(h)
        return h
    if (kaynak_yolu9(icerik / "drive/MyDrive" / KOK_ADI, ad) / "TAMAM.json").is_file():
        return kaynak_yolu9(icerik / "drive/MyDrive" / KOK_ADI, ad)
    return None


PILOT_YUK = {"D": 190.0, "Y": 228.0, "faz0": 68.0, "dunya": 245.0, "prototip": 381.0, "cekirdek": 240.0}      # bir aşamanın işlemci yükü, 128 turluk pilot cinsinden


def deneyi_yap9(kosu, K, deney, olcek, gecici, isci):
    burasi, t0 = Path(__file__).resolve().parent, time.time()
    if not kosu.parca_saglam("baslangic"):                   # plan ve sözleşme her ölçümden önce mühürlenir
        d = {"karar_sozlesmesi.md": PLAN_METNI.encode(), "ortam.json": guzel(ortak.ortam_ozeti()), "yapilandirma.json": guzel({
            "surum": SURUM, "sema": SEMA, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik, "plan_sha256": sha(PLAN_METNI.encode()), "ayar": AYAR9, "test006_ayar": q6.AYAR, "kol": KOL9, "kol_adi": KOL_ADI9, "kume": KUME9, "kural": KURAL9, "olcek": olcek, "tohumlar": list(TOHUMLAR), "yeni_tohumlar": list(YENI_TOHUM)})}
        d.update({"kod/" + ad: (burasi / ad).read_bytes() for ad in DOSYALAR if (burasi / ad).exists()})
        kosu.parca_yaz("baslangic", d)
    b, csv8 = baslangic_denetimi9(K)                         # devamda da kaynak yeniden doğrulanır
    if not kosu.parca_saglam("kaynak"):
        kosu.parca_yaz("kaynak", {"baslangic_denetimi.json": guzel(b), "test008_yeniden_hesap.csv": csv8, "akis_denetimi.json": guzel(akis_denetimi9(olcek))})
        print("Kaynak doğrulandı: TEST008 REV1, %d birim." % b["birim"], flush=True)
    is_ = Path(gecici) / "is"
    is_.mkdir()
    yaz = lambda a, c: ortak.guvenli_yaz(is_ / a, c)
    yaz("ayar.json", guzel(olcek))
    yaz("kume.json", guzel(KUME9))
    for u in AGLAR:
        yaz("t1_%s.npz" % u, K["TEST002"].oku("ozel/eski_yasam_%s.npz" % u))
        yaz("t2_%s.npz" % u, K["TEST002"].oku("ozel/yasam_%s.npz" % u))
        for S, Y in (("S1", "Y1"), ("S2", "Y2")):
            yaz("t4_%s_%s.npz" % (u, S), K["TEST004"].oku("ozel/yasam_kaydi_%s_%s.npz" % (u, S)))
            yaz("t5_%s_%s_%s.npz" % (u, S, Y), K["TEST005"].oku("ozel/yasam_kaydi_%s_%s_%s.npz" % (u, S, Y)))
            yaz("ag_%s_%s_%s.npz" % (u, S, Y), K["TEST005"].oku("temiz_ag/%s_%s_%s_C.npz" % (u, S, Y)))
        for e in ("N1", "O2"):
            yaz("durum008_%s_%s.npz" % (e, u), K["TEST008"].oku("ozel/durum_%s_%s_A_teshis.npz" % (e, u)))
    if not kosu.parca_saglam("pilot"):
        kosu.parca_yaz("pilot", {"pilot.json": guzel(pilot9(is_, olcek, isci))})
    pilot = json.loads(kosu.oku("pilot.json"))
    print("Tahmini süre %d dakika.%s" % (round(pilot["kestirim_dk"]), " Üç öğrenciyle koşulacak ikincil aşamalar: %s." % ", ".join(pilot["yarim"]) if pilot["yarim"] else ""), flush=True)
    dalgalar = asama_adlari9(pilot["yarim"])
    adlar = [a for z in dalgalar for a in z]
    say = [sum(kosu.parca_saglam("birim_" + a) for a in adlar)]
    isim = {"dogrulama": "doğrulama", "faz0": "kaybın parçaları", "dunya": "eş dünyalar", "prototip": "dört yönün eşleri", "cekirdek": "yeni çekirdek"}

    def bitti(ad, dosyalar):
        kosu.parca_yaz("birim_" + ad, dosyalar)
        t, d, z, s = ad.split("_")
        say[0] += 1
        print("Aşama %d/%d kaydedildi: %s-%s %s, %s (%d sn)" % (say[0], len(adlar), t, d, z, "yeni köken" if z == "Y" else isim[s], time.time() - t0), flush=True)
    for no, dalga in enumerate(dalgalar):
        if no == 1:                                          # eş dünyalar aynı N1 durumundan, RAST aynı güncelleme sayısından başlar
            for u in AGLAR:
                a = u + "_D1_dogrulama"
                yaz("durum_N1_%s.npz" % a, kosu.oku("ozel/durum_N1_%s.npz" % a))
                yaz("kapi_izi_%s.json" % u, guzel(json.loads(kosu.oku("birimler/%s.json" % a))["kol"][ADAY]["kapi_izi"]))
        birimleri_calistir9([a for a in dalga if not kosu.parca_saglam("birim_" + a)], is_, bitti, isci)
    for k in K.values():
        k.yeniden_denetle()
    if not kosu.parca_saglam("zincir"):
        kosu.parca_yaz("zincir", {"kaynak_zinciri.json": guzel({**{a: {"deney": KAYNAKLAR[a][0], "kosu": KAYNAKLAR[a][1], "tamam_sha256": KAYNAKLAR[a][2], "okunan": k.okunan} for a, k in K.items()}, "once_sonra_ayni": True}), "sure.json": guzel({"sure_s": round(time.time() - t0, 1), "bitis": ortak.simdi()})})
    B = {a: json.loads(kosu.oku("birimler/%s.json" % a)) for a in adlar}
    s = json.loads(guzel({"surum": SURUM, "sema": SEMA, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik, "olcek": olcek, "ortam": json.loads(kosu.oku("ortam.json")), "baslangic": json.loads(kosu.oku("baslangic_denetimi.json")), "akis": json.loads(kosu.oku("akis_denetimi.json")), "pilot": pilot, "birimler": B, "hukum": hukum9(B, adlar), **json.loads(kosu.oku("sure.json"))}))
    g1, g2 = egriler9(s) if s["hukum"]["hukum"] != "GECERSIZ" else (b"<svg xmlns='http://www.w3.org/2000/svg'/>",) * 2
    kosu.parca_yaz("sonuc", {"TEST009.json": guzel(s), "rapor.md": rapor9(s).encode(), "ogrenme_unutma.svg": g1, "iki_dunya.svg": g2, **{"tablolar/" + k: v for k, v in tablolar9(s).items()}})
    kosu.tamamla({"surum": SURUM, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik})
    return s


def pilot9(is_, olcek, isci):
    """Bir öğrencinin 128 turu: bütün koşunun süresi buradan kestirilir. Aşarsa ikincil aşamalar sabit sırayla üç öğrenciye iner; sonuçlara bakılmaz."""
    ad = AGLAR[0]
    t, d = ad.split("_")
    oku = lambda a: npz_oku((is_ / (a + ".npz")).read_bytes())
    g = {"ag_C": oku("ag_%s_S2_Y2" % ad), "t1": oku("t1_" + ad), "t2": oku("t2_" + ad), "t4": oku("t4_%s_S2" % ad), "t5": oku("t5_%s_S2_Y2" % ad)}
    a, b, s = ogrenci9(g, int(t), d, "D1", "HEPSI"), bolum9(int(t), "D1", 0), []
    for i in range(3):                                       # en hızlı 64 tur: açılış ve başka yük karışmasın
        t0 = time.time()
        a.yasa({k: v[4 * i:4 * i + 4] for k, v in b.items()})
        s.append(time.time() - t0)
    p, n = 2 * min(s), {"D": 2 * len(AGLAR), "Y": len(YENI)}
    sure = lambda y: p * sum(v * n.get(k, len(AGLAR) // 2 if k in y else len(AGLAR)) for k, v in PILOT_YUK.items()) / isci / 60 / olcek["oran"]
    y = []
    for x in IKINCIL:
        if sure(y) <= KURAL9["sure_dk"]:
            break
        y.append(x)
    return {"pilot_128_tur_s": round(p, 4), "isci": isci, "kestirim_dk": round(sure(y), 2), "tam_kapsam_dk": round(sure([]), 2), "yarim": y}


def ana(sor=input, kok=None, kaynak_kok=None, yerel=None, olcek=None, isci=None):
    """Tek kullanıcı sorusu burada sorulur. Öteki değişkenler yalnız sınamalarda verilir."""
    print("QHM TEST009 · ne zaman öğrenmeli, ne zaman durmalı? · yalnız CPU")
    print("E: sonuç özel Drive'ınıza yazılır. H: Drive'a hiçbir şey yazılmaz, sonuç ZIP olarak iner; önceki özel kayıtlar /content altında yoksa yalnız okumak için Drive izni istenir.")
    try:
        c = str(sor(SORU)).strip().upper()
    except (EOFError, RuntimeError):
        c = ""
    if c not in ("E", "H"):
        print("Geçersiz yanıt. Hiçbir şey yazılmadı; hücreyi yeniden çalıştırıp E veya H yazın.")
        return None
    gecici = tempfile.mkdtemp(prefix="qhm9_")
    try:
        if c == "E":
            proje = Path(kok) if kok else q5.drive_bagla(False)
            yollar, hedef_kok, yer = {a: kaynak_yolu9(proje, a) for a in KAYNAKLAR}, proje / "TEST009" / "gercek", "özel Drive"
        else:
            yollar = {a: kaynak_yolu9(kaynak_kok, a) if kaynak_kok else yerel_kaynak9(a, gecici) for a in KAYNAKLAR}
            if None in yollar.values():
                proje = q5.drive_bagla(True)
                yollar = {a: y or kaynak_yolu9(proje, a) for a, y in yollar.items()}
            hedef_kok, yer = Path(yerel) if yerel else (Path("/content") if Path("/content").is_dir() else Path.cwd()) / "QHM_TEST009_yerel", "yerel"
        K = {a: Kaynak(a, y, KAYNAKLAR[a][2]) for a, y in yollar.items()}
        if c == "E":
            ortak.paylasim_denetle(hedef_kok)
        hedef_kok.mkdir(parents=True, exist_ok=True)
        if shutil.disk_usage(hedef_kok).free < KURAL9["alan_mb"] * 2 ** 20 or shutil.disk_usage(gecici).free < KURAL9["alan_mb"] * 2 ** 20:
            raise Durdur("Boş alan yetmiyor; en az %d MB gerekir." % KURAL9["alan_mb"])
        olcek = {**OLCEK9, **(olcek or {})}
        deney, kosu_id = kimlikler9(olcek)
        kilit = ortak.Kilit(hedef_kok.parent if c == "E" else hedef_kok).al()
        try:
            kosu = ortak.Kosu4(hedef_kok / deney / kosu_id, kilit)
            hazir = kosu.bitmis() is not None
            if hazir:
                s = json.loads(kosu.oku("TEST009.json"))
            else:
                if kosu.durum_oku():
                    print("Yarım koşu bulundu: sağlam aşamalar korunuyor, yalnız eksikler yapılacak.")
                s = deneyi_yap9(kosu, K, deney, olcek, gecici, isci or max(1, min(2, os.cpu_count() or 1)))
            ozet_goster9(s, yer, kosu.d, hazir)
            if c == "H":
                z = hedef_kok / ("QHM_TEST009_sonuc_%s.zip" % kosu.kimlik)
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
DOSYALAR = ("QHM_TEST009_CPU.py", "QHM_TEST008_CPU.py", "QHM_TEST007_CPU.py", "QHM_TEST006_CPU.py", "QHM_TEST005_CPU.py", "qhm_ortak.py", "QHM_TEST004_CPU.py", "qhm_ortak_t4.py", "QHM_TEST002_T4.py", "QHM_TEST001_T4.py", "test_qhm_009.py", "requirements.txt")


def defter_uret9(kaynaklar):
    """Tek hücre. Kaynaklar düz metin olarak gömülür ve özetleri denetlenir; ağırlık veya özel veri gömülmez."""
    U = "'" * 3
    k = ["#" + "@title QHM TEST009 | bu hücreyi çalıştırın", "_D = {}"]
    for ad in DOSYALAR:
        m = kaynaklar[ad]
        if U in m or not m.endswith("\n"):
            raise Durdur("Kaynak deftere gömülemedi: " + ad)
        k.append("_D[%r] = r%s" % (ad, U + m + U))
    k += ["_OZET = " + json.dumps({a: sha(kaynaklar[a].encode()) for a in DOSYALAR}), "import hashlib, importlib.util, pathlib, tempfile",
          "for _a, _m in _D.items():", "    assert hashlib.sha256(_m.encode()).hexdigest() == _OZET[_a], 'Gömülü kaynak değişmiş: ' + _a",
          "_y = pathlib.Path(tempfile.mkdtemp(prefix='qhm9_kod_'))", "for _a, _m in _D.items():", "    (_y / _a).write_bytes(_m.encode())",
          "_s = importlib.util.spec_from_file_location('qhm_test009', _y / 'QHM_TEST009_CPU.py')",
          "qhm9 = importlib.util.module_from_spec(_s); _s.loader.exec_module(qhm9)", "_r = qhm9.ana(input)"]
    c = lambda m: m.splitlines(True)
    return json.dumps({"cells": [
        {"cell_type": "markdown", "id": "aciklama", "metadata": {}, "source": c(
            "# QHM TEST009 · öğrenci ne zaman öğrenmeli, ne zaman durmalı?\n\nTEST005'te öğrenmiş ağların kopyaları iki dünya arasında gidip gelir; özgün ağlar değişmez. Üç yeni köken de baştan üretilir. GPU, model indirme ve yayın yoktur. Hücreyi çalıştırın; tek soru gelir.\n\n"
            "**E**: sonuç özel Drive'ınıza yazılır. **H**: Drive'a yazılmaz, sonuç ZIP olarak iner.")},
        {"cell_type": "code", "execution_count": None, "id": "test009", "metadata": {"cellView": "form"}, "outputs": [], "source": c("\n".join(k))}],
        "metadata": {"colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
        "nbformat": 4, "nbformat_minor": 5}, ensure_ascii=False, indent=1) + "\n"


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--birim":
        birim_calis9(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 3 and sys.argv[1] == "--oku":       # yeni çekirdeğin temiz okuyucusu: yalnız ağırlıklar ve ham işaretler
        _z = npz_oku((Path(sys.argv[2]) / "girdi.npz").read_bytes())
        _n = sorted({int(k.split("/")[0]) for k in _z if "/" in k})
        (Path(sys.argv[2]) / "cikti.npz").write_bytes(npz_bayt({str(i): tara_m({k: _z["%d/%s" % (i, k)] for k in MAN}, _z["D"], _z["U"]) for i in _n}))
    else:
        ana()

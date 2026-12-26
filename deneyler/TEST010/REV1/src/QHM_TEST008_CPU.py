# -*- coding: utf-8 -*-
"""QHM TEST008 REV1 | Qwen-H3-Memory- | Proje sahibi: Mustafa Akbaş

Sonradan öğrenilen beceri eski dünyaya dönünce neden kayboluyor, aynı bütçede nasıl kalıcı olur? Yalnız CPU ve NumPy; Qwen çağrılmaz.
TEST007 REV2, TEST006, TEST005 ve ortak kod bayt bayt aynıdır; koşuda arşiv özetiyle denetlenir.
"""
import os
for _d in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_d, "1")
import copy, importlib.util, io, json, shutil, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
import numpy as np
_o = importlib.util.spec_from_file_location("qhm_test007", Path(__file__).resolve().parent / "QHM_TEST007_CPU.py")
q7 = importlib.util.module_from_spec(_o)
_o.loader.exec_module(q7)
q6, q5, ortak = q7.q6, q7.q5, q7.ortak
Durdur, sha, guzel, npz_bayt, npz_oku, ag_ozeti, Kaynak = (getattr(ortak, a) for a in ("Durdur", "sha", "guzel", "npz_bayt", "npz_oku", "ag_ozeti", "Kaynak"))
tara, bolme, pay, yuzde, csv_bayt, tr = (getattr(ortak, a) for a in ("tara", "bolme", "pay", "yuzde", "csv_bayt", "tr"))
HEPSI, EVRE = q6.HEPSI, q7.EVRE


def rng8(*k):
    return np.random.default_rng([2008] + [int(x) for x in k])


# ───────────────────────── 1. SABİTLER ─────────────────────────
SURUM, SEMA, KOK_ADI = "TEST008-REV1", 8, "Qwen-H3-Memory-"
KAYNAKLAR = {**{k: q7.KAYNAKLAR[k] for k in ("TEST002", "TEST004", "TEST005")}, "TEST007": ("f7ba2596fc417f30", "K0001-4e4e4bed", "f867a560e9c1d0d0ff7230915f53d55029f7615e7a26fb3fcad433564e47252c")}
OZET = {"TEST007.json": "b15479fcf59ac9541c53c5859c32e098d4d59ff6bcc609fe73c214d709c7a8bb"}
TOHUMLAR, DUNYALAR = (431, 719, 1013), ("A", "B")
AGLAR = ["%d_%s" % (t, d) for t in TOHUMLAR for d in DUNYALAR]
# Yeni akış kümeleri: başlangıç kopyası (TEST005 C), daha önce kullanılmamış olay sırası, bölüm uzunlukları (None: rastgele geçiş zamanı).
KUME8 = {"T": ("S1", "Y1", 6, (256, 1024, 1024, 1024)), "D1": ("S2", "Y2", 7, (256, 1024, 1024, 1024)), "D2": ("S1", "Y1", 8, None)}
ORTAM = ("O", "N", "O", "N")
NOKTA8, KISA_NOKTA = (0, 16, 32, 64, 128, 256, 512, 1024), (0, 16, 32, 64, 128, 256)
AYAR8 = {"canli": 64, "olgunluk": 512, "ilk_sayac": 64, "hata": (.6, 1.0, .1), "hata_ort": .9}
_H = {**q7.KOL7["HEPSI"], "canli": None, "hiz": "sabit", "carpan": 1.0, "taze": 1.0, "eski": 1.0, "adimsiz": False}
KOL8 = {"HEPSI": _H, "RES": {**_H, "canli": "RES"}, "OLG": {**_H, "canli": "OLG"}, "OLGP": {**_H, "canli": "OLG", "hiz": "hata"}, "SAB": {**_H, "canli": "OLG", "carpan": .5}, "TERS": {**_H, "canli": "TERS", "hiz": "hata"}, "P": {**_H, "hiz": "hata"},
        "DONUK": {**_H, "adimsiz": True}, "TAZE": {**_H, "eski": 0.0}, "ESKI": {**_H, "taze": 0.0}, "SIFIR": {**_H, "taze": 0.0, "eski": 0.0}, "YARIM": {**_H, "carpan": .5}}
KOL_ADI8 = {"HEPSI": "HEPSI, TEST007 kuralı", "RES": "kontrol: rastgele akış örneklemesi", "OLG": "aday 1: olgunlaşan bellek", "OLGP": "aday 2: olgunlaşan bellek + hataya bağlı hız", "SAB": "aday 1 + sabit yarım hız", "TERS": "aday 2, yanlış eşlenmiş hedef", "P": "yalnız hataya bağlı hız",
            "DONUK": "adım atılmadı", "TAZE": "yalnız taze öğrenme", "ESKI": "yalnız eski tekrar", "SIFIR": "sıfır gradyan (yalnız moment)", "MOMENT0": "HEPSI, momentler sıfır", "BANKA0": "HEPSI, geçici banka boş", "YARIM": "HEPSI, yarım hız"}
TARAMA, ADAY, AYIRMA = ("HEPSI", "RES", "OLG", "OLGP"), ("OLG", "OLGP"), ("SAB", "TERS", "P")
NEDEN = ("DONUK", "HEPSI", "TAZE", "ESKI", "SIFIR", "MOMENT0", "BANKA0", "YARIM")
OLCEK8 = {**{k: q6.OLCEK[k] for k in ("grup", "devam", "uzak", "bolum", "en_cok")}, "oran": 1}
KURAL8 = {"unutma": -3, "unutma_fark": 3, "O2_fark": 3, "N1_geri": -2, "O6_geri": -3, "yasam_geri": -5, "eski_en_az": 60, "yalin_puan": 1, "yeniden_kurma": 1e-12, "sure_dk": 50, "alan_mb": 400, "pilot_carpan": 1.0}
SORU = "Drive’a kaydedilsin mi? (E/H) "


PLAN_METNI = r"""# QHM TEST008 deney planı ve karar sözleşmesi (REV1)

Kod, akışlar, ayarlar ve eşikler gerçek ağlarda (431, 719, 1013) hiçbir aday kolun sonucu görülmeden kilitlendi. Adaylar 12 ayrı tasarım kökeninin 24 ağında seçildi (MIMARI_GEREKCELER.md). Gerçek kökenlerde önceden yalnız şunlar çalıştırıldı: kayıtlı HEPSI kolunun yeniden kurulması ve teşhisi, 431-A'da neden ve dönüş dalları, TEST007'nin 431-B budama kolu. Aday kollar gerçek ağlarda yalnız küçük ölçekte, sonucu gösterilmeden, çalışıyor mu diye denendi. Bunların hiçbiri aday veya eşik seçiminde kullanılmadı.

## Soru

Öğrenci N'yi öğrendikten sonra eski dünyası O'ya dönünce N becerisini neden kaybediyor? Aynı 96 kayıt ve aynı güncelleme sayısıyla N, kendi deneyiminden kalıcılaşabilir mi? Kanıt, N'ye dönüşün ilk anında, yeniden eğitim olmadan alınır. Yeniden öğrenme hızı ayrı sonuçtur.

## Aşama 1: öğrenmesiz teşhis (6 öğrenci x TEST007'nin A ve B kümeleri)

HEPSI'nin N1 ve O2 tam durumları deterministik yeniden kurulur. Bütün kararlar, N1 ağırlıkları (fark en çok 1e-12) ve O1, N1, O2 panellerinin ham sayıları arşivle aynı olmazsa koşu durur. Float32 iç hesap ile float64 temiz okuyucu arasında yalnız kararların işareti karşılaştırılır; işaret değişirse koşu geçersizdir.

Sonra: doğru-yanlış geçişleri, güven, katman değiştirme (iki yönde, kendine takma kontrolüyle), N1-O2 ara ağları, hızlı ağırlık, durum sıfırlama, 0-1024. turda ilk bozulma ve O ile N'nin gözlemden ayrılıp ayrılmadığı.

## Aşama 2: aynı N1 tam durumundan dallar (A kümesi)

Adım atılmayan kopya, HEPSI, yalnız taze, yalnız eski, sıfır gradyan (moment sürer), moment sıfır, banka boş, yarım hız: 1024 tur canlı. HEPSI, yalnız taze ve yalnız eski ayrıca HEPSI'nin yaşadığı kararlarla çevrimdışı. İlk 64 güncellemede gradyan boyları, açı ve kırpma ölçülür. Kayıp ölçeği: her sunum 1/16; taze pay 16, eski pay 8 sunum; toplam türev boyu 1'e kırpılır.

İkincil (dönüş): O2 durumundan N'ye, banka ve iyileştirici bağımsız açık/kapalı, 0-256 tur. Banka boşken kapasite 64, sunum 16+8, eski pay, stok ve rastgelelik değişmez.

## Aşama 3: adaylar

Rakip açıklamalar: (1) eski payda N'yi temsil eden kayıt yok; (2) taze O gürültüsü ve moment, sabit hızla ağırlığı sürüklüyor; (3) O ve N aynı gözlemde çelişiyor; (4) kapasite yetmiyor. En basit çözüm: aynı yerlerde rastgele akış örneklemesi.

- **RES (kontrol).** 96 yerin TEST005 turlarına ait 64'ü, yaşanan bütün turlardan rastgele örneklenir. Hedef yazıldığı andaki kendi karar farkıdır. Eski görevlerin 32 kaydı (TEST001, 002, 004) değişmez.
- **OLG (aday 1).** Yalnız olumlu sonuç almış turlar örneklenir. Hedef 512 tur boyunca öğrencinin güncel karar farkını izler, sonra donar.
- **OLGP (aday 2).** OLG + adım büyüklüğü x kırp((h - 0,6) / 0,4; 0,1; 1). h, taze turların eğitim öncesi hatasının 0,9'luk ortalamasıdır.
- **Ayırma kolları (aday değildir):** SAB (OLG + sabit yarım hız), TERS (OLGP, kaydırılmış hedefler), P (yalnız hataya bağlı hız).

Dünya, evre, geçiş zamanı, sayaç, tohum, doğru kapı veya panel sonucu hiçbir kurala girmez.

**Akışlar.** Hepsi yeni olay sırasıdır. T (tarama): S1/Y1 kopyaları, 256-1024-1024-1024. D1 (doğrulama): S2/Y2 kopyaları, aynı uzunluklar. D2 (doğrulama): S1/Y1 kopyaları, rastgele geçiş zamanları. Köken sayısı üçtür; yeni akış yeni köken değildir. Ölçüm 6 arada yeni saklı dizilerle ve yeni yaşam tohumlarıyla yapılır; 4, 7, 8 ara ve eski görevler TEST007 panelidir.

**Seçim.** Taramada iki aday da bütün kapılardan geçerse, O2'deki N farkı 1 puandan azsa OLG, değilse OLGP seçilir. Biri geçerse o seçilir. Hiçbiri geçmezse O2'de N'si yüksek olan yine gözlenir ama hüküm OLUMSUZ kalır (ağır zarar varsa DURDUR). D1 ve D2'de yalnız HEPSI, RES ve seçilen aday koşar.

## Kapılar (altı öğrencinin ortalaması, yüzde puan, yalnız ağırlıkla)

1. N6(O2) - N6(N1) ≥ -3.
2. Bu değişim HEPSI'ninkinden en az 3 puan iyi.
3. O2 sonunda N6, HEPSI'den en az 3 puan yüksek.
4. N1 sonunda N6, HEPSI'den en çok 2 puan geri.
5. N1 ve O2 sonunda O6, D0'dan en çok 3 puan geri.
6. N1 ve O2 sonunda O6, HEPSI'den en çok 3 puan geri.
7. N1 ve O2 sonunda iki dünyada yaşam, HEPSI'den en çok 5 tur geri.
8. TEST001 her öğrencide, N1, O2 ve N2 sonunda en az 60/64.

TEST004 ve düşük stok ayrıca bildirilir.

## Hüküm sırası

- **GEÇERSİZ:** eksik aşama veya tutmayan bütünlük denetimi.
- **DURDUR:** seçilen aday herhangi bir akışta 5, 7 veya 8. kapıyı geçemezse (eski becerinin, yaşamın veya TEST001'in gerçek kaybı: ağır zarar). 6. kapı yalnız göreli bir geri kalmadır.
- **OLUMSUZ:** taramada geçemezse.
- **ADAY:** taramada geçer, D1'de geçemezse.
- **BELİRSİZ:** D1'de geçer ama yön kararsızsa. Yön kararlı sayılır: D1'de üç kökenin üçünde de O2 farkı ve kayıp farkı artı; D2'de iki fark da artı.
- **DESTEKLENDİ:** hepsi.

Köken çıkarma, en kötü öğrenci ve aralıklar bildirilir, hükmü değiştirmez. Üç kökenle hassas güven iddiası kurulmaz.

## Dört araştırma yönü

1. Dinamik hafıza: uygulandı (RES, OLG).
2. Uyku: ertelendi. Tasarım ağlarında 256 turda bir 128 ek iç güncelleme O2'de N'ye katkı vermedi (75,8'e karşı 75,9); aynı eki dağıtmak da vermedi (75,0).
3. Bağlam ayrımı: ayrı yol kurulmadı. O ve N üçüncü işarette gözlemden ayrılıyor ve iki beceri tek ağırlık kümesinde birlikte durabiliyor.
4. Gecikmeli budama: bu koşuda silme yok. TEST007 kayıtları ve kapasite hatası sınamayla incelendi.

## Süre

Hedef 30-45 dakika. Başta kısa pilot süreyi kestirir. Kestirim 50 dakikayı aşarsa önce ayırma kolları, sonra dönüş dalı ertelenir; karar koşuya mühürlenir ve raporda yazılır. Doğrulama küçültülmez.
"""


# ───────────────────────── 2. YENİ AKIŞLAR VE YENİ SAKLI ÖRNEKLER ─────────────────────────
def uzunluklar(kume):
    """D2'de geçiş zamanı 16'nın katı olarak rastgeledir; hiçbir kola bildirilmez."""
    u = KUME8[kume][3]
    if u is not None:
        return u
    r = rng8(1, KUME8[kume][2])
    return tuple(int(16 * r.integers(a // 16, b // 16 + 1)) for a, b in ((128, 384), (768, 1280), (768, 1280), (768, 1280)))


def oran8(n, olcek):
    return max(16, n // olcek["oran"] // 16 * 16)


def bolum8(tohum, kume, i, olcek=OLCEK8):
    """TEST006 olay üreteci; sıra ve evre numaraları hiçbir önceki koşuda kullanılmadı. Kol ve ölçüm sonucu girmez."""
    b = q6.bolum_kur(tohum, KUME8[kume][2], 60 + i, ORTAM[i], uzunluklar(kume)[i])
    return b if olcek["oran"] == 1 else {k: v[:oran8(len(b["no"]) * 16, olcek) // 16] for k, v in b.items()}


def panel8(olcek):
    """Kapalı öneklerin daha önce ölçülmemiş 6 aralı devamları. 4 ara bütün önekleri zaten tüketir; 7-8 ara ve eski görevler TEST007 panelidir."""
    g, n = bolme()[olcek["grup"]], {}
    n6, o6_ = q6.panel6(olcek)[6], q5.panel5(o5_olcek(olcek))[6]
    eski = np.concatenate([n6, o6_, q6.panel6(q6.OLCEK)[6], q5.panel5(q5.OLCEK)[6]])
    for ad, e, no in (("N", n6, 1), ("O", o6_, 2)):
        k = len(e) // len(g)
        n[ad] = np.concatenate([rng8(2, no, a).choice([x for x in a * 16 + np.arange(16) if x not in eski], k, replace=False) for a in g])
    return n


def o5_olcek(olcek):
    return {**q5.OLCEK, **({} if olcek["grup"] == "sinama" else {k: olcek[k] for k in ("grup", "devam", "uzak", "bolum", "en_cok")})}


class Olcer8(q7.Olcer7):
    """TEST007 ölçeri. yeni=True: 6 aralı N ve O dizileri yeni devamlardan, N yaşamının ihtiyaç ve şansı yeni tohumdan. Öğrenciye hiçbir şey dönmez."""

    def __init__(self, tohum, dunya, olcek, yeni=True):
        super().__init__(tohum, dunya, olcek)
        if yeni:
            P = panel8(olcek)
            t = self.T[6]
            t["ara"] = np.repeat(P["N"], 32)
            self.D[t["yer"]] = q6.genis6(q6.dizi6(tohum, t["ara"], 6, t["v"]))
            t = self.To[6]
            t["ara"] = np.repeat(P["O"], 16)
            self.Do[t["yer"]] = q5.genis(q5.dizi5(tohum, t["ara"], 6, t["v"]))
            r, s = rng8(3), self.yn["satir"].shape
            n4, n6 = len(q6.panel6(olcek)[4]), len(P["N"])
            iht, uz = r.integers(0, 2, s[:2]), r.integers(0, 2, s)
            sat = np.where(uz == 0, r.integers(0, n4, s), n4 + r.integers(0, n6, s))
            self.yn = {"satir": sat * 32 + iht[:, :, None] * 16 + r.integers(0, 16, s), "ihtiyac": iht, "u": r.random(s)}
            r, s = rng8(4), self.yo["satir"].shape
            n4, n6 = len(q5.panel5(self.o5)[4]), len(P["O"])
            iht, uz = r.integers(0, 2, s[:2]), r.integers(0, 2, s)
            sat = np.where(uz == 0, r.integers(0, n4, s), n4 + r.integers(0, n6, s))
            self.yo = {"satir": sat * 16 + iht[:, :, None] * 8 + r.integers(0, 8, s), "ihtiyac": iht, "u": r.random(s)}

    def n6_fark(self, p):
        return tara(p, self.D[self.T[6]["yer"]], self.U[self.T[6]["yer"]])

    def o6_fark(self, p):
        return tara(p, self.Do[self.To[6]["yer"]], self.Uo[self.To[6]["yer"]])

    def kisa(self, p):
        return {k: v for k, v in self.egri(p, True).items() if k != "onek"}


def akis_denetimi8(olcek):
    """Sızıntı: akışlar yalnız eğitim önekleri; yeni panel yalnız kapalı önekler ve hiç ölçülmemiş diziler; akışlar önceki koşularınkinden farklı."""
    o, b, P, kim = {}, bolme(), panel8(olcek), {}
    for ad, n in P.items():
        o["panel_%s_kapali_onek" % ad] = bool(np.isin(n // 16, b[olcek["grup"]]).all() and not np.isin(n // 16, b["egitim"]).any())
        e = q6.panel6(q6.OLCEK)[6] if ad == "N" else q5.panel5(q5.OLCEK)[6]
        o["panel_%s_yeni" % ad] = bool(not np.isin(n, e).any() and len(set(n.tolist())) == len(n))
    kimlik = lambda x: sha(np.c_[x["no"].ravel(), x["L"].ravel(), x["v"].reshape(-1, x["v"].shape[-1])].astype("<i8").tobytes())
    eski = {kimlik(q7.bolum7(431, s, a, i)) for _, _, s in q7.KUME7.values() for a in q7.AKIS for i in range(len(q7.AKIS[a]))}
    for z in KUME8:
        for i in range(4):
            x = bolum8(431, z, i)
            kim["%s_%s" % (z, EVRE[i])] = kimlik(x)
            o["%s_%s_yalniz_egitim" % (z, EVRE[i])] = bool(np.isin(x["no"] // 4 ** (x["L"] - 4), b["egitim"]).all())
            o["%s_%s_gozlem" % (z, EVRE[i])] = bool(np.isin(np.unique(x["D"]), np.arange(-1, 8)).all() and x["D"].shape[-1] == q5.GENIS)
    o["akislar_yeni"] = len(set(kim.values())) == 12 and not set(kim.values()) & eski
    if not all(o.values()):
        raise Durdur("Akış veya panel denetimi geçmedi: %s" % [k for k, v in o.items() if not v])
    return {"denetim": o, "ozet": kim, "uzunluk": {z: uzunluklar(z) for z in KUME8}, "yeni_dizi": {"N6": 32 * len(P["N"]), "O6": 16 * len(P["O"])}}


def gorunen_celiski(tohum=431):
    """Aynı gözlem geçmişi iki dünyada farklı karar ister mi? İlk k işareti aynı olan O ve N dizileri aranır; ayrıca N'nin gözlemden çözülebilirliği."""
    D, _, T = q5.panel_dizileri5(tohum, q5.OLCEK)
    O, N = D[T[4]["yer"]], np.concatenate([q6.dizi6(tohum, np.repeat(q6.panel6(q6.OLCEK)[4], 32), 4, np.tile(q6.V32, (len(q6.panel6(q6.OLCEK)[4]), 1)))])
    o = {"ortak_onek_payi": {str(k): float(np.isin(np.unique(N[:, :k] @ 9 ** np.arange(k)), O[:, :k] @ 9 ** np.arange(k)).mean()) for k in (1, 2, 3)}}
    X, Y, _ = ortak.isaretler(tohum)
    o["ucuncu_isaret"] = {"O": sorted(set(np.unique(O[:, 2]).tolist())), "N": sorted(set(np.unique(N[:, 2]).tolist())), "X_Y": [int(X), int(Y)]}
    o["ayirt_edilir"] = not set(o["ucuncu_isaret"]["O"]) & set(o["ucuncu_isaret"]["N"])
    o["ulasilabilir_sinir"] = 100.0                          # beş gözlenen işaret kapıyı tam belirler; TEST006 denetçisi bunu ayrıca sınar
    return o


# ───────────────────────── 3. ÖĞRENCİ: OLGUNLAŞAN BELLEK VE HATAYA BAĞLI HIZ ─────────────────────────
class Ogrenci8(q7.Ogrenci7):
    """HEPSI ayarında TEST007 öğrencisiyle bayt bayt aynıdır. Eklenenler, 96 yerin 64'ünde (TEST005 turlarının yeri):
    RES : yaşanan bütün turlardan rastgele örnekleme; hedef yazıldığı anda kendi karar farkı.
    OLG : yalnız olumlu sonuçlu turlardan rastgele örnekleme; hedef 512 tur boyunca öğrenciyi izler, sonra donar.
    TERS: OLG, ama olgunlaşan hedefler kayıtlar arasında kaydırılır (içerik kontrolü).
    hiz='hata': adım büyüklüğü, taze turların eğitim öncesi ortalama hatasıyla ölçeklenir; hata düşükse ağ az değişir."""

    def __init__(self, p0, kol, *a, **k):
        super().__init__(p0, {**_H, **kol}, *a, **k)
        self.r["canli"] = rng8(10, self.sira)
        self.gor, self.hata_ort, self.carp = AYAR8["ilk_sayac"], 1.0, 1.0
        self.yazim = np.full(q6.AYAR["yedek"][0], -10 ** 6, np.int64)
        self.mal.update(olgun_ileri=0, yazilan=0, atlanan_adim=0)
        self.olcu, self.gradyan = [], None

    def _marj(self, S, U):
        self.mal["olgun_ileri"] += 3 * len(S)
        return q6.ileri6(self.ag(), q6.Agac(S.reshape(-1, q5.GENIS), U.ravel()))[0].reshape(-1, 3)

    def _canli(self, no0, yeni):
        """Turlar eğitime girdikten sonra çalışır. Dünya, evre veya doğru kapı kullanmaz; yalnız gözlenen sonuç ve kendi karar farkı."""
        kip, Z, n, yaz = self.c["canli"], self.Z.a, AYAR8["canli"], {}
        for i in range(16):
            if kip != "RES" and yeni["y"][i] < 0:
                continue
            self.gor += 1
            j = int(self.r["canli"].random() * self.gor)
            if j < n:
                yaz[j] = i
        if yaz:
            j, i = np.array(list(yaz)), np.array(list(yaz.values()))
            for k in ("S", "U", "e", "w", "y", "o"):
                Z[k][j] = yeni[k][i]
            Z["no"][j], Z["bagli"][j], Z["tip"][j], self.yazim[j] = no0 + i, 1, 0, self.tur
            self.mal["yazilan"] += len(j)
            if kip == "RES":
                Z["m0"][j] = self._marj(Z["S"][j], Z["U"][j])
        if kip != "RES":
            j = np.flatnonzero(self.tur - self.yazim <= AYAR8["olgunluk"])
            if len(j):
                m = self._marj(Z["S"][j], Z["U"][j])
                Z["m0"][j] = np.roll(m, 1, 0) if kip == "TERS" else m

    def _adim(self, z, m, g, agirlik, P, on):
        if self.c["adimsiz"] and self.gradyan is None:       # gerçek dondurma: sıfır gradyanla adım atmak momentler yüzünden ağı oynatırdı
            self.mal["atlanan_adim"] += 1
            return
        G = q6.geri6(self.p, P, on, (g * agirlik[:, None]).ravel(), self.c["kume"] == "hepsi")
        if self.gradyan is not None and len(self.gradyan) < 512:
            f, d = self.opt.duz, lambda a: q6.geri6(self.p, P, on, (g * (agirlik * a)[:, None]).ravel(), True)
            t = np.arange(len(g)) < self.c["sunum"]
            a, b, v = f(d(t)), f(d(~t)), f(G)
            na, nb, nt = (float(np.linalg.norm(x)) for x in (a, b, v))
            self.grad_top = [x + y for x, y in zip(getattr(self, "grad_top", (0, 0)), (a, b))]
            self.gradyan.append([na, nb, nt, float(a @ b / (na * nb + 1e-12)), min(1.0, 1 / (nt + 1e-9))])
        if self.c["adimsiz"]:
            return
        h, self.opt.hiz = self.opt.hiz, self.opt.hiz * self.c["carpan"] * self.carp
        self.opt.adim(self.p, self.yavas, G)
        self.opt.hiz = h

    def _devre_yasa(self, x, r, kayit, zorla):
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
        else:                                                # çevrimdışı: başka bir kolun kararları ve gözlenmiş sonuçları; seçilmeyen eyleme sonuç uydurulmaz
            eyl, fark, once, en_az = (kayit[a][self.tur // V].astype(np.int64) for a in ("eylem", "fark", "once", "en_az"))
            dogru = q6.hedef6(v, self.d)
        self.say["karar"] += V * K
        e, y = np.where(eyl == 1, 1.0, -1.0), np.where(fark >= 0, 1.0, -1.0)
        yeni = {"S": S, "U": U, "e": e, "w": iz, "y": y, "o": np.full(V, self.ort), "tip": np.zeros(V, np.int64), "bagli": np.zeros(V, np.int64), "m0": np.zeros((V, 3))}
        _, h0 = q6.tur_turevi(m, yeni)                       # taze hata: turlar eğitime girmeden önce
        taze = float((h0 ** 2).mean())
        if c["hiz"] == "hata":
            a_, b_, t_ = AYAR8["hata"]
            self.hata_ort = AYAR8["hata_ort"] * self.hata_ort + (1 - AYAR8["hata_ort"]) * taze
            self.carp = float(np.clip((self.hata_ort - a_) / (b_ - a_), t_, 1))
        a, no0, sinir = self.B.a, self.tur, np.cumsum((0,) + A["yedek"])
        for i in range(V):
            no, tek = no0 + i, {k: z[i:i + 1] for k, z in yeni.items()}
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
            self.tur += 1
            self.r["cikar"].random()
            j = self.B.k if self.B.k < self.B.kap else int(np.argmin(a["no"]))
            self.B.k = max(self.B.k, j + 1)
            self.B.koy(j, {**{k: b[i] for k, b in yeni.items()}, "no": no, "sunum": 0, "hata": abs(h0[i]), "dusuk": en_az[i] <= q5.AYAR5["dusuk"]})
        if c["canli"]:
            self._canli(no0, yeni)
        self.ort = A["ortalama"] * self.ort + (1 - A["ortalama"]) * float(y.mean())
        self.birim_tur += self.p["c"].size * V
        for k, b in (("eylem", eyl), ("fark", fark), ("once", once), ("en_az", en_az), ("dogru", eyl == dogru)):
            self.kay.setdefault(k, []).append(np.asarray(b).astype(np.int8))
        self.olcu.append([taze, self.carp])

    def durum(self):
        d = super().durum()
        d["8/yazim"], d["8/olcu"] = self.yazim.copy(), np.array(self.olcu, float).reshape(-1, 2)
        d["json8"] = np.frombuffer(json.dumps([self.gor, self.hata_ort, self.carp]).encode(), np.uint8).copy()
        return d

    def yukle(self, d):
        super().yukle(d)
        self.yazim, self.olcu = d["8/yazim"].copy(), [list(z) for z in d["8/olcu"]]
        self.gor, self.hata_ort, self.carp = json.loads(d["json8"].tobytes().decode())
        return self


def yapi_denetle(a):
    """Her yapısal işlemden sonra tutması gerekenler: etkin ve yavaş ağırlık, moment, kimlik, rampa, gölge ve arşiv birbirini tutar."""
    n, H = a.p["c"].size, a.p["bz"].size
    o = {"boy": all(z["K"].shape == (H, n) and z["c"].shape == (n,) and z["Yd"].shape == (n, H) for z in (a.p, a.yavas)), "moment": all(getattr(a.opt, m).size == sum(a.p[k].size for k in a.og) for m in "mvn"), "sinir": 2 <= n <= a.c["tavan"],
         "kimlik": len(a.kimlik) == n == len(set(a.kimlik)), "rampa": all(z["kimlik"] in a.kimlik and z["kalan"] > 0 for z in a.rampa), "arsiv": not {z["kimlik"] for z in a.arsiv} & set(a.kimlik) and len({z["kimlik"] for z in a.arsiv}) == len(a.arsiv), "golge": a.golge is None or n + a.golge["p"]["c"].size <= a.c["tavan"],
         "sayi": all(np.isfinite(z[k]).all() for z in (a.p, a.yavas) for k in ("K", "c", "Yd"))}
    if not all(o.values()):
        raise Durdur("Yapı tutarsız: %s" % [k for k, v in o.items() if not v])
    return o


def ek_durum_bayt(a):
    """Temiz ağırlık dosyası dışında öğrenirken tutulan her şey. Kalıcılık hükmü bunların hiçbiri olmadan verilir."""
    b = lambda B, alan: int(sum(B.a[k].nbytes for k in alan))
    alan = tuple(q6.ALAN) + ("no",)
    return {"eski_pay": b(a.Z, alan) if a.Z else 0, "gecici_banka": b(a.B, alan), "iyilestirici": int(a.opt.m.nbytes * 3), "hizli_agirlik": int(sum(v.nbytes for v in a.p.values())), "olgunluk_sayaclari": int(a.yazim.nbytes + 24) if a.c["canli"] or a.c["hiz"] == "hata" else 0,
            "ogrenen_sayi": int(a.opt.m.size), "temiz_dosya": int(sum(v.nbytes for v in a.yavas.values()))}


# ───────────────────────── 4. AŞAMALAR ─────────────────────────
KATMAN = {"giriş": ("E",), "tekrarlayan çekirdek": tuple(a + k for a in ("W", "U", "b") for k in "zrh"), "düzeltici yol": ("K", "c", "Yd"), "çıkış": ("Va", "ba")}


def asama_adlari8(ertelenen=()):
    """Dalga 1: teşhis. Dalga 2: neden, tarama ve ikincil dallar. Dalga 3: seçilen adayın bağımsız doğrulaması."""
    a = lambda k, s: ["%s_%s_%s" % (g, k, s) for g in AGLAR]
    d2 = a("A", "neden") + a("T", "tarama") + [x for s, k in (("ayir", "T"), ("donus", "A")) if s not in ertelenen for x in a(k, s)]
    return [a("A", "teshis") + a("B", "teshis"), d2, a("D1", "dogrulama") + a("D2", "dogrulama")]


def ogrenci8(g, t, d, kume, kol, c=None):
    """Aynı doğrulanmış TEST005 C kopyası; eski hedefler o kopyada bir defa yazılır."""
    S, Y, sira = (KUME8 if kume in KUME8 else q7.KUME7)[kume][:3]
    kayit = {"eski": q5.eski_kayitlar(t, int(S[1:]), g["t1"], g["t2"], g["t4"]), "t5": {k[2:]: v for k, v in g["t5"].items() if k.startswith("C_")}, "sira": int(Y[1:])}
    return Ogrenci8(g["ag_C"], c or KOL8[kol], t, d, sira, yedek=q6.eski_yedek(t, kayit, g["ag_C"], True), kol_ad=kol)


def yeniden_ac(g, t, d, kume, kol, durum):
    return ogrenci8(g, t, d, kume, kol).yukle(durum)


def canli_ozet(a, b, u):
    """[b, u) turlarında yaşarken: seçim, düşük stok, hız çarpanı. İlk karar: bölümün ilk 48 ve ilk 192 kararı, hızlı ağırlıklarla."""
    K = {k: np.stack(v[b // 16:u // 16]) for k, v in a.kay.items()}
    o = np.array(a.olcu)[b // 16:u // 16] if len(a.olcu) * 16 >= u else np.zeros((1, 2))
    return {"son_tur": int(u), "secim_dogru": pay(K["dogru"]), "ilk_48": pay(K["dogru"][:1]), "ilk_192": pay(K["dogru"][:4]), "dusuk_stok": pay(K["en_az"] <= q5.AYAR5["dusuk"]), "taze_hata": round(float(o[:, 0].mean()), 5), "hiz_carpani": round(float(o[:, 1].mean()), 5)}


def yasat8(a, B, O, noktalar, evre, aglar, isim, w0=None):
    """Bölümleri sırayla yaşatır. 0 noktası her bölümde hiçbir güncelleme yapılmadan alınır."""
    e, c, t0, dis = [], [], time.process_time(), [0.0]
    for i, b in enumerate(B):
        n, bas = len(b["no"]) * 16, a.tur

        def izle(m, w, i=i):
            q = time.process_time()
            e.append({"bolum": evre[i], "tur": m, **O.kisa(w)})
            dis[0] += time.process_time() - q
        a.yasa(b, tuple(x for x in noktalar if x < n) + (n,), izle)
        c.append({"bolum": evre[i], **canli_ozet(a, bas, a.tur)})
        aglar["%s@%s" % (isim, evre[i])] = a.ag()
    return {"egri": e, "canli": c, "olum": int(a.say["olum"]), "butce": {**a.say, **{k: v for k, v in a.mal.items() if v}, "birim_tur": int(a.birim_tur), "egitim_cpu_s": round(time.process_time() - t0 - dis[0], 3), **ek_durum_bayt(a)}}


def temiz_olc(aglar, O):
    """Ana ölçüm: yalnız ağırlık dosyası gören yeni süreç. Banka, eski pay, iyileştirici, hızlı ağırlık ve sayaçlar yoktur."""
    n = len(O.D)
    D, U = np.concatenate([O.D, q6.genis6(O.Do)]), np.concatenate([O.U, O.Uo])
    f, o, ayni = q6.temiz_kos6(aglar, D, U), {}, {}
    j = np.r_[O.egri_yer, n + O.egri_o]
    for k, p in aglar.items():
        ic = np.concatenate([tara(p, O.D[O.egri_yer], O.U[O.egri_yer]), tara(p, O.Do[O.egri_o], O.Uo[O.egri_o])])
        ayni[k] = bool(np.array_equal(ic > 0, f[k][j] > 0))
        o[k] = {**O.puanla(f[k][:n], f[k][n:]), "ag_sha256": ag_ozeti(p)}
    return o, ayni


def esle(a, b, y):
    """Aynı örneklerde a -> b: doğru/yanlış geçişi, karar farkı ve güven."""
    x, z, g = (a > 0) == y, (b > 0) == y, np.abs(a)
    m = lambda s, v: round(float(np.median(v[s])), 4) if s.any() else None
    dy, yd = x & ~z, ~x & z
    dilim = np.searchsorted(np.quantile(g, [.25, .5, .75]), g)
    return {"dogru_yanlis": pay(dy), "yanlis_dogru": pay(yd), "once": pay(x), "sonra": pay(z), "guven_once": m(np.ones(len(a), bool), g), "guven_sonra": m(np.ones(len(a), bool), np.abs(b)), "kaybedilenin_guveni": m(dy, g), "korunanin_guveni": m(x & z, g),
            "guven_diliminde_kayip": [pay(dy[x & (dilim == q)]) for q in range(4)], "isaret_yonunde_fark_kaybi": round(float(np.mean(((a - b) * np.sign(a))[x])), 4)}


def teshis8(g, ad, olcek):
    """Öğrenme yok; HEPSI'nin N1 ve O2 durumları yeniden kurulur, arşivle bire bir karşılaştırılır, sonra ağırlıklar okunur."""
    t_, d, kume, _ = ad.split("_")
    t, sira = int(t_), q7.KUME7[kume][2]
    a, eski, O = ogrenci8(g, t, d, kume, "HEPSI"), Olcer8(t, d, olcek, False), Olcer8(t, d, olcek)
    B = [q7.bolum7(t, sira, "donus", i) for i in range(3)]
    if olcek["oran"] > 1:
        B = [{k: v[:oran8(len(b["no"]) * 16, olcek) // 16] for k, v in b.items()} for b in B]
    durum, W, H, iz = {}, {}, {}, []
    for i in range(3):
        if i == 2:
            a.yasa(B[i], NOKTA8 + (len(B[i]["no"]) * 16,), lambda n, w: iz.append((n, O.n6_fark(w), O.kisa(w))))
        else:
            a.yasa(B[i])
        W[EVRE[i]], H[EVRE[i]], durum[EVRE[i]] = a.ag(), {k: v.copy() for k, v in a.p.items()}, a.durum()
    n, k7 = a.tur // 16, g["yasam007"]
    kur = {"karar_ayni": all(np.array_equal(np.stack(a.kay[k]), k7["HEPSI/" + k][:n]) for k in ("eylem", "fark", "once", "en_az")), "N1_en_buyuk_fark": max(float(np.abs(W["N1"][k] - g["aday007"]["HEPSI@N1/" + k]).max()) for k in HEPSI),
           "ozet_ayni": {e: ag_ozeti(W[e]) == g["olc007"]["HEPSI@" + e]["ag_sha256"] for e in ("O1", "N1", "O2")}}
    p = {e: json.loads(json.dumps(eski.hepsi(W[e]))) for e in ("O1", "N1", "O2")}
    kur["panel_ayni"] = {e: all(p[e][x] == g["olc007"]["HEPSI@" + e][x] for x in ("N", "O", "t4", "yasam_N", "yasam_O")) for e in p}
    if olcek["oran"] == 1 and all(olcek[k] == q6.OLCEK[k] for k in ("grup", "devam", "uzak", "bolum", "en_cok")):
        kur["kabul"] = bool(kur["karar_ayni"] and kur["N1_en_buyuk_fark"] <= KURAL8["yeniden_kurma"] and all(kur["panel_ayni"].values()))
    else:
        kur["kabul"], kur["kucuk_olcek"] = True, True        # yalnız kısa sınamada: arşivle eşitlik aranmaz ve bu alan rapora yazılır
    if not kur["kabul"]:
        raise Durdur("%s: TEST007 HEPSI kolu yeniden kurulamadı; teşhis bu durumla sürdürülmedi. %s" % (ad, json.dumps(kur, ensure_ascii=False)))
    y, yo, V = O.T[6]["y"], q5.hedef5(O.To[6]["v"], d) == 1, O.T[6]["v"]
    f = {e: O.n6_fark(W[e]) for e in W}
    fo = {e: O.o6_fark(W[e]) for e in W}
    fark = V[:, 1] != V[:, 2]
    cik = {"yeniden_kurma": kur, "esleme": {"N6": esle(f["N1"], f["O2"], y), "N6_zemin_ayni": esle(f["N1"][~fark], f["O2"][~fark], y[~fark]), "N6_zemin_degisen": esle(f["N1"][fark], f["O2"][fark], y[fark]), "O6": esle(fo["N1"], fo["O2"], yo), "O6_D0_N1": esle(O.o6_fark(g["ag_C"]), fo["N1"], yo)}}
    ol = lambda w: O.kisa(w)
    cik["agirlik"] = {"N1": ol(W["N1"]), "O2": ol(W["O2"]), "N1_hizli": ol(H["N1"]), "O2_hizli": ol(H["O2"])}
    for k, s in KATMAN.items():
        al = lambda x, z, s=s: {**x, **{q: z[q] for q in s}}
        cik["agirlik"]["N1 <- O2 " + k], cik["agirlik"]["O2 <- N1 " + k] = ol(al(W["N1"], W["O2"])), ol(al(W["O2"], W["N1"]))
    cik["agirlik"]["N1 <- N1 (kontrol)"] = ol({**W["N1"], **{q: W["N1"][q].copy() for s in KATMAN.values() for q in s}})
    for x in (.25, .5, .75):
        cik["agirlik"]["%.2f N1 + %.2f O2" % (x, 1 - x)] = ol({k: x * W["N1"][k] + (1 - x) * W["O2"][k] for k in HEPSI})
    cik["uzaklik"] = {k: round(float(np.sqrt(sum(((W["N1"][q] - W["O2"][q]) ** 2).sum() for q in s) / sum((W["N1"][q] ** 2).sum() for q in s))), 5) for k, s in KATMAN.items()}
    r = O.egri_yer                                           # durum sıfırlama: ilk k işaret okunduktan sonra tekrarlayan durum silinir
    cik["durum_sifirlama"] = {e: {str(k): pay((tara(W[e], q6.genis6(O.D[r][:, k:], q6.GEN), O.U[r] - k) > 0) == O.egri_y) for k in range(5)} for e in ("N1", "O2")}
    dogru = np.stack([(z[1] > 0) == y for z in iz])          # ilk bozulma: N1'de doğru olan her karar O2 boyunca ilk ne zaman yanlışa dönüyor?
    ilk = np.where((~dogru).any(0), np.argmax(~dogru, 0), len(iz))
    nk, son = [z[0] for z in iz], dogru[0]
    cik["bozulma"] = {"nokta": nk, "N6": [z[2]["N6"] for z in iz], "O6": [z[2]["O6"] for z in iz], "o_anda_yanlis": [pay(~x[son]) for x in dogru], "ilk_bozulma": [int(((ilk == i) & son).sum()) for i in range(len(iz))], "hic_bozulmayan": pay(ilk[son] == len(iz)), "sonra_duzelen": pay(dogru[-1][son & (ilk < len(iz))])}
    cik["canli"] = [{"bolum": e, **canli_ozet(a, b, u)} for e, b, u in zip(EVRE, np.cumsum([0] + [len(x["no"]) * 16 for x in B]), np.cumsum([len(x["no"]) * 16 for x in B]))]
    return cik, {"durum_N1_" + ad: durum["N1"], "durum_O2_" + ad: durum["O2"], "aglar_" + ad: {"%s/%s" % (e, k): v for e in ("N1", "O2") for k, v in W[e].items()}}


def neden8(g, ad, olcek):
    """Aynı N1 tam durumundan dallar. Canlı: kendi kararlarıyla. Çevrimdışı: HEPSI'nin yaşadığı kararlar ve sonuçlarla."""
    t_, d, kume, _ = ad.split("_")
    t, O, aglar, cik = int(t_), Olcer8(int(t_), d, olcek), {}, {"kol": {}}
    b = q7.bolum7(t, q7.KUME7[kume][2], "donus", 2)
    n = oran8(1024, olcek) // 16
    b = {k: v[:n] for k, v in b.items()}
    ac = lambda k: yeniden_ac(g, t, d, kume, k, g["durum_N1"])
    for k in NEDEN:
        a = ac(k if k in KOL8 else "HEPSI")
        if k == "MOMENT0":
            a.opt.m[:], a.opt.v[:], a.opt.n[:], a.opt.t = 0, 0, 0, 0
        if k == "BANKA0":                                    # yalnız içerik: kapasite 64, sunum 16+8, eski pay, moment, stok ve rastgelelik aynı kalır
            a.B = q6.Banka(a.B.kap)
        aglar.setdefault("N1", a.ag())
        cik["kol"][k] = yasat8(a, [b], O, NOKTA8, ("O2",), aglar, k)
        if k == "HEPSI":
            tam = {x: np.stack(v) for x, v in a.kay.items()}
    for k in ("HEPSI", "TAZE", "ESKI"):
        a = ac(k)
        t0 = time.process_time()
        a.yasa(b, kayit=tam)
        aglar["%s|kayit@O2" % k] = a.ag()
        cik["kol"][k + "|kayit"] = {"egitim_cpu_s": round(time.process_time() - t0, 3)}
    cik["kayit_ayni"] = ag_ozeti(aglar["HEPSI@O2"]) == ag_ozeti(aglar["HEPSI|kayit@O2"])
    cik["teshisle_ayni"] = bool(all(np.array_equal(aglar["HEPSI@O2"][k], g["durum_O2"]["y/" + k]) for k in HEPSI))
    a = ac("DONUK")                                          # aynı minibatch, adım atılmadan: iki payın gradyanı ayrı ayrı
    a.gradyan = []
    a.yasa({k: v[:4] for k, v in b.items()})
    G = np.array(a.gradyan)
    w, T = a.p, O.T[6]
    j = O.egri_yer
    P = q6.Agac(q5.saga_yasla(O.D[j][:, :q5.GENIS], O.U[j]), O.U[j])          # dış tanı: N kararlarını doğru yönde koruyacak türev (etiketli; öğrenciye verilmez)
    m, on = q6.ileri6(w, P)
    isaret = np.where(O.egri_y, 1.0, -1.0)
    gn = a.opt.duz(q6.geri6(w, P, on, -isaret / (1 + np.exp(np.clip(m * isaret, -60, 60))) / len(j), True))
    cos = lambda x, y: float(x @ y / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-12))
    cik["gradyan"] = {"sayi": len(G), "taze_boy": float(np.median(G[:, 0])), "eski_boy": float(np.median(G[:, 1])), "toplam_boy": float(np.median(G[:, 2])), "taze_eski_kosinus": float(np.median(G[:, 3])), "kirpilan_pay": float((G[:, 4] < 1).mean()), "kirpma_ortanca": float(np.median(G[:, 4])),
                      "taze_N_kosinus": cos(a.grad_top[0], gn), "eski_N_kosinus": cos(a.grad_top[1], gn), "taze_tutarlilik": float(np.linalg.norm(a.grad_top[0]) / G[:, 0].sum()), "eski_tutarlilik": float(np.linalg.norm(a.grad_top[1]) / G[:, 1].sum())}
    cik["olc"], cik["temiz_karar_ayni"] = temiz_olc(aglar, O)
    return cik, {}


def donus8(g, ad, olcek):
    """N'ye dönüş: geçici banka ve iyileştirici bağımsız açılıp kapanır. Öteki bütün durumlar O2 sonundaki kayıtla aynıdır."""
    t_, d, kume, _ = ad.split("_")
    t, O, aglar, cik = int(t_), Olcer8(int(t_), d, olcek), {}, {"kol": {}}
    b = {k: v[:oran8(256, olcek) // 16] for k, v in q7.bolum7(t, q7.KUME7[kume][2], "donus", 3).items()}
    for k, (banka, opt, hizli) in {"tam": (1, 1, 1), "banka boş": (0, 1, 1), "moment sıfır": (1, 0, 1), "ikisi de": (0, 0, 1), "hızlı ağırlık = temiz ağırlık": (1, 1, 0)}.items():
        a = yeniden_ac(g, t, d, kume, "HEPSI", g["durum_O2"])
        if not banka:
            a.B = q6.Banka(a.B.kap)
        if not opt:
            a.opt.m[:], a.opt.v[:], a.opt.n[:], a.opt.t = 0, 0, 0, 0
        if not hizli:
            a.p = {x: v.copy() for x, v in a.ag().items()}
        cik["kol"][k] = yasat8(a, [b], O, KISA_NOKTA, ("N2",), aglar, k)
    cik["olc"], cik["temiz_karar_ayni"] = temiz_olc(aglar, O)
    return cik, {}


def yasam8(g, ad, olcek, kollar):
    """Aynı yeni akışta, aynı başlangıç kopyasından dört bölüm."""
    t_, d, kume, _ = ad.split("_")
    t, O, aglar, cik, oz = int(t_), Olcer8(int(t_), d, olcek), {"D0": g["ag_C"]}, {"kol": {}}, {}
    B, once = [bolum8(t, kume, i, olcek) for i in range(4)], ag_ozeti(g["ag_C"])
    ilk = set()
    for k in kollar:
        a = ogrenci8(g, t, d, kume, k)
        cik["kol"][k] = yasat8(a, B, O, NOKTA8, EVRE, aglar, k)
        ilk.add(np.stack(a.kay["eylem"])[0].tobytes())
        oz["yasam_%s_%s" % (k, ad)] = {x: np.stack(v) for x, v in a.kay.items()}
        if k in ("HEPSI",) + ADAY:                           # N2 sonundaki tam durum; N1 ve O2 tam durumları teşhis dosyalarındadır
            oz["son_durum_%s_%s" % (k, ad)] = a.durum()
    if ag_ozeti(g["ag_C"]) != once:
        raise Durdur("Öğrenme ana kopyayı değiştirdi.")
    cik["ilk_devre_ayni"] = len(ilk) == 1
    cik["olc"], cik["temiz_karar_ayni"] = temiz_olc(aglar, O)
    oz["aglar_" + ad] = {"%s/%s" % (k, x): v for k, w in aglar.items() if k.endswith(("@N1", "@O2", "@N2")) for x, v in w.items()}
    return cik, oz


def asama_olc8(g, ad, olcek):
    s = ad.split("_")[3]
    if s == "teshis":
        cik, oz = teshis8(g, ad, olcek)
    elif s in ("neden", "donus"):
        cik, oz = (neden8 if s == "neden" else donus8)(g, ad, olcek)
    else:
        cik, oz = yasam8(g, ad, olcek, {"tarama": TARAMA, "ayir": AYIRMA}.get(s) or g["kollar"])
    try:
        import resource
        cik["tepe_bellek_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    except ImportError:
        cik["tepe_bellek_mb"] = None
    return {"birimler/%s.json" % ad: guzel(cik), **{"ozel/%s.npz" % k: npz_bayt(v) for k, v in oz.items()}}


def birim_calis8(is_dizini, ad):
    """Ayrı süreç: yalnız doğrulanmış girdi kopyalarını okur, çıktıyı geçici klasöre yazar. Drive'ı görmez."""
    y = Path(is_dizini)
    t, d, kume, s = ad.split("_")
    S, Y = (KUME8 if kume in KUME8 else q7.KUME7)[kume][:2]
    oku, js = lambda a: npz_oku((y / (a + ".npz")).read_bytes()), lambda a: json.loads((y / (a + ".json")).read_text("utf-8"))
    u = t + "_" + d
    g = {"ag_C": oku("ag_%s_%s_%s" % (u, S, Y)), "t1": oku("t1_" + u), "t2": oku("t2_" + u), "t4": oku("t4_%s_%s" % (u, S)), "t5": oku("t5_%s_%s_%s" % (u, S, Y))}
    if s == "teshis":
        g.update(yasam007=oku("yasam007_%s_%s" % (u, kume)), aday007=oku("aday007_%s_%s" % (u, kume)), olc007=js("olc007_%s_%s" % (u, kume)))
    if s in ("neden", "donus"):
        g["durum_O2"] = oku("durum_O2_%s_%s_teshis" % (u, kume))
        if s == "neden":
            g["durum_N1"] = oku("durum_N1_%s_%s_teshis" % (u, kume))
    if s == "dogrulama":
        g["kollar"] = js("secim")["kollar"]
    c = io.BytesIO()
    np.savez(c, **{k: np.frombuffer(v, np.uint8) for k, v in asama_olc8(g, ad, js("ayar")).items()})
    ortak.guvenli_yaz(y / (ad + ".cikti"), c.getvalue(), True)


# ───────────────────────── 5. ÖNCEDEN KİLİTLENEN KARAR SÖZLEŞMESİ ─────────────────────────
n6, o6 = (lambda e: yuzde(e["N"]["6"]["dogru"])), (lambda e: yuzde(e["O"]["6"]))
yN, yO, e1, e4 = (lambda e: e["yasam_N"]["ortalama_tur"]), (lambda e: e["yasam_O"]["ortalama_tur"]), (lambda e: e["t4"]["eski"][0]), (lambda e: yuzde(e["t4"]["6"]))
HUKUM8 = {"DESTEKLENDI": "DESTEKLENDİ", "ADAY": "ADAY (yalnız taramada geçti)", "BELIRSIZ": "BELİRSİZ", "OLUMSUZ": "OLUMSUZ", "DURDUR": "DURDUR (ağır zarar)", "GECERSIZ": "GEÇERSİZ"}
KAPI_ADI = {"unutma": "O2'de N kaybı en çok 3 puan", "unutma_fark": "kayıp HEPSI'den en az 3 puan az", "O2_fark": "O2 sonunda N, HEPSI'den en az 3 puan yüksek", "N1_geri": "N'yi öğrenmede en çok 2 puan geri", "O6_D0": "O, başlangıçtan en çok 3 puan geri", "O6_HEPSI": "O, HEPSI'den en çok 3 puan geri", "yasam": "yaşam, HEPSI'den en çok 5 tur geri", "TEST001": "TEST001 her öğrencide en az 60/64"}
ZARAR = ("O6_D0", "yasam", "TEST001")                    # becerinin gerçek kaybı; HEPSI'den geri kalmak kapıdır, zarar değildir


def olc8(B, g, kume, k):
    """İkincil kollar ayrı aşamadadır; HEPSI ve D0 her zaman aynı kümenin ana aşamasından okunur."""
    for s in ("tarama", "dogrulama", "ayir"):
        o = B.get("%s_%s_%s" % (g, kume, s), {}).get("olc", {})
        if k in o:
            return o[k]
    return None


def kiyas(B, kume, k, aglar=None):
    """Aday k ile HEPSI, aynı akış. Öğrenci farkları, köken ortalamaları ve sekiz kapı."""
    aglar, K, r = aglar or AGLAR, KURAL8, []
    for g in aglar:
        a, h = ({e: olc8(B, g, kume, "%s@%s" % (x, e)) for e in ("N1", "O2", "N2")} for x in (k, "HEPSI"))
        d0 = olc8(B, g, kume, "D0")
        if d0 is None or None in a.values() or None in h.values():
            return None
        r.append({"ag": g, "N1": n6(a["N1"]), "O2": n6(a["O2"]), "N2": n6(a["N2"]), "unutma": n6(a["O2"]) - n6(a["N1"]), "h_N1": n6(h["N1"]), "h_O2": n6(h["O2"]), "h_N2": n6(h["N2"]), "h_unutma": n6(h["O2"]) - n6(h["N1"]),
                  "O6_D0": min(o6(a[e]) - o6(d0) for e in ("N1", "O2")), **{"O6_D0_" + e: o6(a[e]) - o6(d0) for e in ("N1", "O2")}, **{"O6_H_" + e: o6(a[e]) - o6(h[e]) for e in ("N1", "O2")},
                  **{"yN_" + e: yN(a[e]) - yN(h[e]) for e in ("N1", "O2")}, **{"yO_" + e: yO(a[e]) - yO(h[e]) for e in ("N1", "O2")}, "TEST001": min(e1(a[e]) for e in a), "TEST004": min(e4(a[e]) for e in a)})
    m = lambda f: float(np.mean([f(x) for x in r]))
    o = {"N1": m(lambda x: x["N1"]), "O2": m(lambda x: x["O2"]), "N2": m(lambda x: x["N2"]), "h_N1": m(lambda x: x["h_N1"]), "h_O2": m(lambda x: x["h_O2"]), "h_N2": m(lambda x: x["h_N2"]), "unutma": m(lambda x: x["unutma"]), "h_unutma": m(lambda x: x["h_unutma"]), "O2_fark": m(lambda x: x["O2"] - x["h_O2"]), "N1_fark": m(lambda x: x["N1"] - x["h_N1"]),
         "O6_D0": min(m(lambda x, e=e: x["O6_D0_" + e]) for e in ("N1", "O2")), "O6_HEPSI": min(m(lambda x, e=e: x["O6_H_" + e]) for e in ("N1", "O2")), "yasam": min(m(lambda x, e=e: x[e]) for e in ("yN_N1", "yN_O2", "yO_N1", "yO_O2")), "TEST001": min(x["TEST001"] for x in r), "TEST004": min(x["TEST004"] for x in r)}
    o["unutma_fark"] = o["unutma"] - o["h_unutma"]
    o["kapi"] = {"unutma": o["unutma"] >= K["unutma"], "unutma_fark": o["unutma_fark"] >= K["unutma_fark"], "O2_fark": o["O2_fark"] >= K["O2_fark"], "N1_geri": o["N1_fark"] >= K["N1_geri"], "O6_D0": o["O6_D0"] >= K["O6_geri"], "O6_HEPSI": o["O6_HEPSI"] >= K["O6_geri"], "yasam": o["yasam"] >= K["yasam_geri"], "TEST001": o["TEST001"] >= K["eski_en_az"]}
    o["gecti"], o["ogrenci"], o["en_kotu_kayip"] = all(o["kapi"].values()), r, min(x["unutma"] for x in r)
    v = np.array([x["O2"] - x["h_O2"] for x in r])
    if len(v) > 1:
        t = q7.T_KRITIK[len(v) - 1] * v.std(ddof=1) / len(v) ** .5
        o["O2_fark_aralik95"] = [float(v.mean() - t), float(v.mean() + t)]
    o["koken"] = {str(t): {y: float(np.mean([f(x) for x in r if x["ag"].startswith("%d_" % t)])) for y, f in (("O2_fark", lambda x: x["O2"] - x["h_O2"]), ("unutma", lambda x: x["unutma"]), ("unutma_fark", lambda x: x["unutma"] - x["h_unutma"]))} for t in TOHUMLAR if any(x["ag"].startswith("%d_" % t) for x in r)}
    return o


def secim8(B):
    """Taramadan yalnız bir aday geçer. İkisi de bütün kapılardan geçerse O2 farkı 1 puandan küçükken yalın olan (aday 1) seçilir.
    Hiçbiri geçmezse sonuç OLUMSUZ kalır; O2'de N'si yüksek olan yine de doğrulama akışlarında gözlenir, hükmü değiştirmez."""
    K = {k: kiyas(B, "T", k) for k in ADAY}
    gec = [k for k in ADAY if K[k]["gecti"]]
    if len(gec) == 2:
        s = "OLGP" if K["OLGP"]["O2"] - K["OLG"]["O2"] >= KURAL8["yalin_puan"] else "OLG"
    else:
        s = gec[0] if gec else max(ADAY, key=lambda k: K[k]["O2"])
    return {"secilen": s, "taramada_gecen": gec, "O2": {k: K[k]["O2"] for k in ADAY}, "kollar": ["HEPSI", "RES", s]}


def hukum8(B, adlar, secim):
    s, eksik = secim["secilen"], [a for a in adlar if a not in B]
    T, D1, D2 = (kiyas(B, z, s) for z in ("T", "D1", "D2"))
    o = {"secilen": s, "secim": secim, "T": {k: kiyas(B, "T", k) for k in ("RES",) + ADAY + AYIRMA}, "D1": {"RES": kiyas(B, "D1", "RES"), s: D1}, "D2": {"RES": kiyas(B, "D2", "RES"), s: D2}}
    gecerli = not eksik and all(all(b.get("temiz_karar_ayni", {"x": True}).values()) and b.get("ilk_devre_ayni", True) and b.get("kayit_ayni", True) and b.get("teshisle_ayni", True) and b.get("yeniden_kurma", {"kabul": True})["kabul"] for b in B.values())
    o["gecerli"], o["eksik"] = gecerli, eksik
    if not gecerli or None in (T, D1, D2):
        return {**o, "hukum": "GECERSIZ", "neden": "Eksik aşama veya tutmayan bütünlük denetimi var."}
    zarar = ["%s: %s" % (z, KAPI_ADI[k]) for z, x in (("tarama", T), ("doğrulama 1", D1), ("doğrulama 2", D2)) for k in ZARAR if not x["kapi"][k]]
    cikar = {str(t): kiyas(B, "D1", s, [g for g in AGLAR if not g.startswith("%d_" % t)]) for t in TOHUMLAR} if len(TOHUMLAR) > 1 else {}
    o["koken_cikarma"] = {t: {"gecti": x["gecti"], "O2_fark": x["O2_fark"], "unutma": x["unutma"], "unutma_fark": x["unutma_fark"]} for t, x in cikar.items()}
    yon = {"D1'de her köken O2'de HEPSI'nin üstünde": all(x["O2_fark"] > 0 for x in D1["koken"].values()), "D1'de her kökende kayıp daha az": all(x["unutma_fark"] > 0 for x in D1["koken"].values()), "D2'de (rastgele geçiş) O2 farkı ve kayıp aynı yönde": D2["O2_fark"] > 0 and D2["unutma_fark"] > 0}
    o["yon"], o["zarar"] = yon, zarar
    if zarar:
        h = "DURDUR"
    elif not T["gecti"]:
        h = "OLUMSUZ"
    elif not D1["gecti"]:
        h = "ADAY"
    else:
        h = "DESTEKLENDI" if all(yon.values()) else "BELIRSIZ"
    return {**o, "hukum": h}


def toparlanma(B, g, kume, k):
    """N2'de N1 düzeyinin 3 puan altına dönmek için yaşanan tur (0: güncellemesiz). İkinci değer: HEPSI'nin N1 düzeyi hedef alınınca."""
    b = next((B[a] for a in ("%s_%s_%s" % (g, kume, s) for s in ("tarama", "dogrulama", "ayir")) if a in B and k in B[a]["kol"]), None)
    if b is None:
        return None
    e = b["kol"][k]["egri"]
    son = lambda c: yuzde([x for x in c if x["bolum"] == "N1"][-1]["N6"])
    h = next(B[a] for a in ("%s_%s_%s" % (g, kume, s) for s in ("tarama", "dogrulama")) if a in B)["kol"]["HEPSI"]["egri"]
    return [next((x["tur"] for x in e if x["bolum"] == "N2" and yuzde(x["N6"]) >= y - 3), None) for y in (son(e), son(h))]


# ───────────────────────── 6. SALT OKUNUR KAYNAKLAR ─────────────────────────
def kaynak_yolu8(kok, ad):
    return Path(kok) / ad / "gercek" / KAYNAKLAR[ad][0] / KAYNAKLAR[ad][1]


GOMULU = ("QHM_TEST007_CPU.py", "QHM_TEST006_CPU.py", "QHM_TEST005_CPU.py", "qhm_ortak.py")


def yeniden_hesap(J):
    """TEST007 bulguları ham sayılardan, öğrenci bazında. Raporlardaki ortalamalar kopyalanmaz."""
    sat, o = [], {}
    for kume in q7.KUME7:
        for g in AGLAR:
            L = {**J["%s_%s_kalici" % (g, kume)]["olc"], **J.get("%s_%s_pay" % (g, kume), {}).get("olc", {})}
            for k in ("HEPSI", "PAY", "SONUC", "KAPALI"):
                if k + "@N1" in L:
                    sat.append([g.split("_")[0], g.split("_")[1], kume, k] + [round(f(L[k + "@" + e]), 4) for f in (n6, o6, yN, yO) for e in ("N1", "O2", "N2")] + [round(o6(L["D0"]), 4), round(yuzde(L[k + "@O2"]["yasam_N"]["dusuk_stokta"]), 4), round(yuzde(L[k + "@N2"]["aliskanlik"]["dogru_kalan"]), 4), round(yuzde(L[k + "@N2"]["aliskanlik"]["yanlis_kalan"]), 4)])
    m = lambda kume, k, f: float(np.mean([f(x) for x in sat if x[2] == kume and x[3] == k]))
    o = {kume: {"N6_unutma": m(kume, "HEPSI", lambda x: x[5] - x[4]), "O6_D0_N1": m(kume, "HEPSI", lambda x: x[7] - x[16]), "PAY_N1_bedeli": m(kume, "PAY", lambda x: x[4]) - m(kume, "HEPSI", lambda x: x[4])} for kume in q7.KUME7}
    o["A"].update(SONUC_O6_N2=m("A", "HEPSI", lambda x: x[9]) - m("A", "SONUC", lambda x: x[9]), KAPALI_O6_N2=m("A", "HEPSI", lambda x: x[9]) - m("A", "KAPALI", lambda x: x[9]), dogru_kalan=m("A", "HEPSI", lambda x: x[18]), yanlis_kalan=m("A", "HEPSI", lambda x: x[19]))
    n2 = {}
    for g in AGLAR:                                          # eski üçlü: aynı 256 turda, aynı eğri panelinde
        q = J["%s_A_kalici" % g]["kol"]
        for k in ("HEPSI", "HEPSI_bos", "HEPSI_temiz"):
            n2.setdefault(k, []).append(yuzde(next(z for z in reversed(q[k]["egri"]) if z["bolum"] == (3 if k == "HEPSI" else 0) and z["tur"] <= 256)["N6"]))
    o["N2_256"] = {k: float(np.mean(v)) for k, v in n2.items()}
    return o, csv_bayt(["koken", "dunya", "kume", "kol"] + ["%s_%s" % (a, e) for a in ("N6", "O6", "yasam_N", "yasam_O") for e in ("N1", "O2", "N2")] + ["O6_D0", "O2_dusuk_stok_yuzde", "dogru_kalan", "yanlis_kalan"], sat)


def baslangic_denetimi8(K):
    T7, burasi = K["TEST007"], Path(__file__).resolve().parent
    for a in GOMULU:
        if T7.oku("kod/" + a) != (burasi / a).read_bytes():
            raise Durdur("Gömülü %s, TEST007 REV2 arşivindeki kodla aynı değil." % a)
    if T7.ozet["TEST007.json"] != OZET["TEST007.json"]:
        raise Durdur("TEST007.json özeti beklenenden farklı.")
    birim = sorted(a[9:-5] for a in T7.ozet if a.startswith("birimler/"))
    if len(birim) != 11 * len(AGLAR) or set(birim) != set(q7.asama_adlari()):
        raise Durdur("TEST007 kaydında beklenen %d birim yok (%d bulundu)." % (11 * len(AGLAR), len(birim)))
    s = json.loads(T7.oku("TEST007.json"))
    akt = json.loads(T7.oku("rev2_aktarim.json"))["aktarilan"] if "rev2_aktarim.json" in T7.ozet else []
    zin = json.loads(T7.oku("kaynak_zinciri.json"))
    for a in ("TEST002", "TEST004", "TEST005"):              # önceki arşiv yolları TEST007'nin kendi zincirinden doğrulanır
        if (zin[a]["deney"], zin[a]["kosu"], zin[a]["tamam_sha256"]) != tuple(KAYNAKLAR[a]):
            raise Durdur("%s yolu TEST007 kaynak zinciriyle aynı değil." % a)
    o, c = yeniden_hesap(s["birimler"])
    return {"birim": len(birim), "rev1_den_aktarilan": akt, "yeniden_hesap": o, "celiski": gorunen_celiski(TOHUMLAR[0])}, c, s["birimler"]


def kimlikler8(olcek):
    b = Path(__file__).resolve().parent
    d = sha(guzel({"kod": {a: sha((b / a).read_bytes()) for a in (Path(__file__).name,) + GOMULU}, "plan": sha(PLAN_METNI.encode()), "kaynak": KAYNAKLAR, "tohumlar": list(TOHUMLAR), "kume": KUME8, "olcek": olcek, "ayar": AYAR8, "kol": KOL8, "kural": KURAL8, "sema": SEMA}))[:16]
    return d, "K0001-" + sha(guzel({"deney": d, **ortak.ortam_ozeti()}))[:8]


# ───────────────────────── 7. TABLOLAR, EĞRİLER, RAPOR ─────────────────────────
def tablolar8(s):
    y, B = (lambda p: round(yuzde(p), 4) if p and p[1] else ""), s["birimler"]
    a, e, c, b, es, dal = [], [], [], [], [], []
    for ad, r in B.items():
        u = ad.split("_")
        for k, x in r.get("olc", {}).items():
            z = u + (k.split("@") if "@" in k else [k, ""])
            a.append(z + [y(x["N"][l]["dogru"]) for l in "4678"] + [y(x["O"][l]) for l in "4678"] + [x["t4"]["eski"][0], y(x["t4"]["6"])] + [w for v in ("yasam_N", "yasam_O") for w in (x[v]["ortalama_tur"], x[v]["susuzluktan_olen"], x[v]["acliktan_olen"], y(x[v]["dusuk_stokta"]))])
        for k, x in r.get("kol", {}).items():
            e += [u + [k, z["bolum"], z["tur"], y(z["N6"]), y(z["O6"])] for z in x.get("egri", [])]
            c += [u + [k, z["bolum"], y(z["secim_dogru"]), y(z["ilk_48"]), y(z["ilk_192"]), y(z["dusuk_stok"]), z["taze_hata"], z["hiz_carpani"]] for z in x.get("canli", [])]
            if "butce" in x:
                w = x["butce"]
                b.append(u + [k] + [w.get(q, 0) for q in ("karar", "guncelleme", "yeni_sunum", "eski_sunum", "ileri_dizi", "olgun_ileri", "yazilan", "atlanan_adim", "birim_tur", "ogrenen_sayi", "eski_pay", "gecici_banka", "iyilestirici", "hizli_agirlik", "olgunluk_sayaclari", "temiz_dosya", "egitim_cpu_s")] + [r["tepe_bellek_mb"], x["olum"]])
        for k, x in r.get("esleme", {}).items():
            es.append(u + [k, y(x["once"]), y(x["sonra"]), y(x["dogru_yanlis"]), y(x["yanlis_dogru"]), x["guven_once"], x["guven_sonra"], x["kaybedilenin_guveni"], x["korunanin_guveni"]] + [y(q) for q in x["guven_diliminde_kayip"]])
        dal += [u + [k, y(x["N6"]), y(x["O6"])] for k, x in r.get("agirlik", {}).items()]
    g, kk = ["koken", "dunya", "kume", "asama"], []
    for z, H in ((z, s["hukum"].get(z, {})) for z in KUME8):
        for k, x in H.items():
            if x:
                kk += [[*o["ag"].split("_"), z, k] + [round(o[q], 4) for q in ("N1", "O2", "N2", "unutma", "h_N1", "h_O2", "h_N2", "h_unutma", "O6_D0_N1", "O6_D0_O2", "O6_H_N1", "O6_H_O2", "yN_N1", "yN_O2", "yO_N1", "yO_O2", "TEST001", "TEST004")] for o in x["ogrenci"]]
    return {"dogruluk_yasam.csv": csv_bayt(g + ["kol", "an"] + ["N%s" % l for l in "4678"] + ["O%s" % l for l in "4678"] + ["TEST001_64", "TEST004_6"] + ["%s_%s" % (v, w) for v in ("yasam_N", "yasam_O") for w in ("tur", "susuzluk", "aclik", "dusuk_stok_yuzde")], a),
            "ogrenme_unutma_egrisi.csv": csv_bayt(g + ["kol", "bolum", "tur", "N6", "O6"], e), "canli_kararlar.csv": csv_bayt(g + ["kol", "bolum", "secim_dogru", "ilk_48_karar", "ilk_192_karar", "dusuk_stok", "taze_hata", "hiz_carpani"], c),
            "butce.csv": csv_bayt(g + ["kol", "karar", "guncelleme", "yeni_sunum", "eski_sunum", "ileri_dizi", "olgunlasma_ileri_dizi", "yazilan_kayit", "atlanan_adim", "birim_x_tur", "ogrenen_sayi", "eski_pay_bayt", "gecici_banka_bayt", "iyilestirici_bayt", "hizli_agirlik_bayt", "olgunluk_sayac_bayt", "temiz_dosya_bayt", "egitim_cpu_s", "tepe_bellek_mb", "olum"], b),
            "karar_gecisleri.csv": csv_bayt(g + ["panel", "N1_dogru", "O2_dogru", "dogru_yanlis", "yanlis_dogru", "guven_N1", "guven_O2", "kaybedilenin_guveni", "korunanin_guveni", "kayip_dilim1", "kayip_dilim2", "kayip_dilim3", "kayip_dilim4"], es), "katman_okuma.csv": csv_bayt(g + ["ag", "N6", "O6"], dal),
            "eslestirilmis_kiyas.csv": csv_bayt(["koken", "dunya", "kume", "kol", "N1", "O2", "N2", "unutma", "HEPSI_N1", "HEPSI_O2", "HEPSI_N2", "HEPSI_unutma", "O6_D0_N1", "O6_D0_O2", "O6_HEPSI_N1", "O6_HEPSI_O2", "yasam_N_N1", "yasam_N_O2", "yasam_O_N1", "yasam_O_O2", "TEST001_en_dusuk", "TEST004_en_dusuk"], kk)}


def _egri8(s, kume, asama, k, olcu, bol=EVRE):
    o, bas = [], 0
    e = [s["birimler"]["%s_%s_%s" % (g, kume, asama)]["kol"][k]["egri"] for g in AGLAR]
    for b in bol:
        t = [x["tur"] for x in e[0] if x["bolum"] == b]
        o += [(bas + q, float(np.mean([yuzde(next(x for x in z if x["bolum"] == b and x["tur"] == q)[olcu]) for z in e]))) for q in t if q or b == bol[0]]
        bas += t[-1]
    return o


def _dik(s, kume, asama):
    e, o, bas = s["birimler"]["%s_%s_%s" % (AGLAR[0], kume, asama)]["kol"]["HEPSI"]["egri"], [], 0
    for b in EVRE:
        o.append((bas, b[0]))
        bas += max(x["tur"] for x in e if x["bolum"] == b)
    return o, bas


def egriler8(s):
    sec, ad = s["hukum"]["secilen"], {"HEPSI": "HEPSI", "RES": "rastgele örnekleme", "OLG": "aday 1", "OLGP": "aday 2"}
    ic = []
    for i, (kume, asama, bas, kk) in enumerate((("T", "tarama", "Tarama, N 6 ara %", TARAMA), ("D1", "dogrulama", "Doğrulama 1, N 6 ara %", ("HEPSI", "RES", sec)), ("D2", "dogrulama", "Doğrulama 2 (rastgele geçiş), N 6 ara %", ("HEPSI", "RES", sec)))):
        dik, son = _dik(s, kume, asama)
        for j, (o, b) in enumerate((("N6", bas), ("O6", bas.replace("N 6", "O 6")))):
            ic += q7._tur_kutu(50 + 430 * j, 60 + 270 * i, 380, 160, b, [(ad[k], _egri8(s, kume, asama, k, o)) for k in kk], son, dik)
    a = q6._svg(900, 880, "Öğrenme ve unutma: kapalı 6 ara paneli, yaşanan tura göre", ic, "Altı öğrencinin ortalaması, temiz ağırlık. Rastgele seçim %50. Kesik çizgiler çevre değişimidir; öğrenciye bildirilmez. Sayılar: tablolar/ogrenme_unutma_egrisi.csv")
    B, n = s["birimler"], [g + "_A_neden" for g in AGLAR]
    e = lambda k, o: [(x["tur"], float(np.mean([yuzde(B[u]["kol"][k]["egri"][i][o]) for u in n]))) for i, x in enumerate(B[n[0]]["kol"][k]["egri"])]
    son = e("HEPSI", "N6")[-1][0]
    ic = q7._tur_kutu(50, 60, 380, 170, "Aynı N1'den O2: N 6 ara %", [(b, e(k, "N6")) for k, b in (("HEPSI", "HEPSI"), ("ESKI", "yalnız eski"), ("TAZE", "yalnız taze"), ("SIFIR", "sıfır gradyan"))], son)
    ic += q7._tur_kutu(480, 60, 380, 170, "Aynı N1'den O2: N 6 ara %", [(b, e(k, "N6")) for k, b in (("HEPSI", "HEPSI"), ("MOMENT0", "moment sıfır"), ("BANKA0", "banka boş"), ("YARIM", "yarım hız"))], son)
    return a, q6._svg(900, 330, "Kaybın kaynağı: aynı tam durumdan ayrılan dallar", ic, "Altı öğrencinin ortalaması. Adım atılmayan kopya 0. turdaki düzeyde kalır. Sayılar: tablolar/ogrenme_unutma_egrisi.csv")


yz, pu = (lambda x: "%" + tr(x)), (lambda x: ("+" if x > 0 else "") + tr(x))
YENILIK8 = ("**Mevcut yöntemlerin uygulaması:** rastgele akış örneklemesi (reservoir), eski çıktıya bağlı tekrar (dark experience replay), hataya bağlı öğrenme hızı (Pearce-Hall türü).",
            "**Bu projedeki bileşim:** yalnız olumlu sonuç almış turların saklanması ve hedefin 512 tur boyunca öğrencinin güncel kararını izleyip sonra donması. Amaç, ham kararı erken dondurmamaktır.",
            "Yeni ağ kurulmadı; aynı GRU kaldı. Literatür taranmadı ve ilk olma iddiası yoktur.")
SINIR8 = ("Üç eğitim kökeni vardır. İki dünya, yeni akış ve farklı başlangıç kopyası yeni köken değildir. Aralıklar yalnız betimleyicidir.",
          "Olgunluk süresi (512 tur) ve hata sınırları (0,6-1,0) 24 tasarım ağında elle seçildi; ağın bulduğu kurallar değildir. 512 tur, N1 ve O2 bölümlerinin yarısı kadardır; çok daha uzun veya kısa dünyalarda işe yaradığı gösterilmedi.",
          "Hataya bağlı hız, ödül gürültüsü yüksek bir dünyada hatayı yanlışlıkla 'öğrenilecek şey var' diye okur. Bu durum burada sınanmadı.",
          "Bellek O ve N'yi yaşandıkları sıklıkla örnekler. Uzun süre görülmeyen beceri sonunda bellekten de düşer.",
          "O ve N üçüncü işarette gözlemden ayrılır. Aynı gözlemin iki karar istediği bir dünyada bu sonuç geçerli olmayabilir.",
          "Karma ağ okumaları (katman değiştirme) tek başına neden kanıtı değildir.")


def rapor8(s):
    li, H, B = lambda x: ["- " + z for z in x], s["hukum"], s["birimler"]
    T = lambda bas, k, r: ["**%s**" % bas, "", "| " + " | ".join(k) + " |", "|" + "---|" * len(k)] + ["| " + " | ".join(map(str, x)) + " |" for x in r] + [""]
    y = ["# QHM TEST008 raporu", "", "Deney `%s` · Koşu `%s` · Kaynak TEST007 `%s/%s`" % (s["deney_kimligi"], s["kosu_kimligi"], *KAYNAKLAR["TEST007"][:2]), "", "## Karar: %s" % HUKUM8[H["hukum"]], ""]
    if H["hukum"] == "GECERSIZ":
        return "\n".join(y + [H["neden"] + " Eksik: %s" % (", ".join(H["eksik"]) or "yok"), ""])
    k, S = H["secilen"], lambda z: H[z][H["secilen"]]
    y += li(["Seçilen: **%s**. Taramada geçen aday: %s." % (KOL_ADI8[k], ", ".join(KOL_ADI8[x] for x in H["secim"]["taramada_gecen"]) or "yok")]
            + ["%s: N 6 ara N1 %s, O2 %s, N2 %s; HEPSI'de %s, %s, %s. O2'deki kayıp %s puan (HEPSI %s); O2 farkı %s puan." % (b, *(yz(S(z)[x]) for x in ("N1", "O2", "N2", "h_N1", "h_O2", "h_N2")), pu(S(z)["unutma"]), pu(S(z)["h_unutma"]), pu(S(z)["O2_fark"])) for z, b in (("T", "Tarama"), ("D1", "Bağımsız doğrulama"), ("D2", "Rastgele geçiş zamanlı doğrulama"))]
            + ["Ölçümler O2 bitince, hiçbir yeniden eğitim yapılmadan, yalnız ağırlık dosyası gören yeni süreçte alındı. Banka, eski pay ve iyileştirici yoktu.", "Ağır zarar: %s." % ("; ".join(H["zarar"]) or "yok")]) + [""]
    y += T("Kilitli kapılar", ["Kapı", "Tarama", "Doğrulama 1", "Doğrulama 2"], [[KAPI_ADI[x]] + [("geçti" if S(z)["kapi"][x] else "**geçmedi**") + " (%s)" % (S(z)["TEST001"] if x == "TEST001" else pu(S(z)[{"N1_geri": "N1_fark"}.get(x, x)])) for z in ("T", "D1", "D2")] for x in KAPI_ADI])
    y += li(["%s: %s" % (a, "evet" if v else "**hayır**") for a, v in H["yon"].items()] + ["Bir köken çıkarılınca doğrulama 1: " + "; ".join("%s çıkınca %s (O2 farkı %s, kayıp %s)" % (t, "geçer" if x["gecti"] else "geçmez", pu(x["O2_fark"]), pu(x["unutma"])) for t, x in H["koken_cikarma"].items()) + "."]) + [""]
    y += T("Öğrenci çiftleri: O2 farkı ve kayıp (puan)", ["Öğrenci"] + [a for z in ("Tarama", "Doğ. 1", "Doğ. 2") for a in (z + " O2 farkı", z + " kayıp", z + " HEPSI kaybı")], [[g.replace("_", "-")] + [pu(v) for z in KUME8 for o in [next(o for o in S(z)["ogrenci"] if o["ag"] == g)] for v in (o["O2"] - o["h_O2"], o["unutma"], o["h_unutma"])] for g in AGLAR])
    y += T("Köken ortalamaları ve belirsizlik", ["Küme", "köken: O2 farkı / kayıp", "O2 farkı, %95 betimleyici aralık", "en kötü öğrenci kaybı"], [[b, "; ".join("%s: %s / %s" % (t, pu(v["O2_fark"]), pu(v["unutma"])) for t, v in S(z)["koken"].items()), "%s; %s" % tuple(tr(v) for v in S(z).get("O2_fark_aralik95", (0, 0))), pu(S(z)["en_kotu_kayip"])] for z, b in (("T", "Tarama"), ("D1", "Doğrulama 1"), ("D2", "Doğrulama 2"))])
    # neden
    ort = lambda a, f, kume="A", asama="neden": float(np.mean([f(B["%s_%s_%s" % (g, kume, asama)]) for g in AGLAR]))
    N = lambda kol, f=n6: ort(None, lambda b: f(b["olc"][kol + "@O2"]))
    n1 = ort(None, lambda b: n6(b["olc"]["N1"]))
    G = {x: ort(None, lambda b, x=x: b["gradyan"][x]) for x in B[AGLAR[0] + "_A_neden"]["gradyan"]}
    E = [B["%s_%s_teshis" % (g, z)] for z in "AB" for g in AGLAR]
    m = lambda f: float(np.mean([f(b) for b in E]))
    say = lambda p: 100 * p[0] / p[1]
    y += ["## Beceri neden kayboluyor?", ""] + li([
        "Gözlemde çelişki yok: O ve N üçüncü işarette ayrılıyor ve N'nin doğru kapısı gözlenen beş işaretten çıkarılabiliyor. Kayıp bilgi eksikliğinden değil, ağırlıkların değişmesinden.",
        "N 6 ara: adım atılmayan kopya %s, HEPSI %s. Geçişin kendisi, güncelleme olmadan, kayıp üretmedi." % (yz(n1), yz(N("HEPSI"))),
        "Yalnız eski tekrar %s; yalnız taze O öğrenmesi %s (O 6 ara %s). Baskın zarar taze O güncellemelerinden; eski tekrar bunu frenliyor ama N'yi temsil etmediği için durduramıyor." % (yz(N("ESKI")), yz(N("TAZE")), yz(N("TAZE", o6))) if N("TAZE") < N("ESKI") else "Yalnız eski tekrar %s, yalnız taze öğrenme %s: zarar eski tekrarın baskısından da geliyor." % (yz(N("ESKI")), yz(N("TAZE"))),
        "Aynı HEPSI kayıtlarıyla çevrimdışı: yalnız eski %s, yalnız taze %s. Canlı ve çevrimdışı sonuç arasındaki fark, öğrencinin kendi kararlarının değişmesinden gelir." % (yz(ort(None, lambda b: n6(b["olc"]["ESKI|kayit@O2"]))), yz(ort(None, lambda b: n6(b["olc"]["TAZE|kayit@O2"])))),
        "Sıfır gradyanla bile N 6 ara %s: momentler ağı oynatıyor ve temiz ağırlık (yavaş ortalama) daha oynak olan hızlı ağırlığa yaklaşıyor. Hızlı ağırlığın N1'deki başarısı %s, temiz ağırlığınki %s." % (yz(N("SIFIR")), yz(m(lambda b: say(b["agirlik"]["N1_hizli"]["N6"]))), yz(m(lambda b: say(b["agirlik"]["N1"]["N6"])))),
        "Moment sıfırlanınca %s, geçici banka boşaltılınca %s, hız yarıya inince %s." % (yz(N("MOMENT0")), yz(N("BANKA0")), yz(N("YARIM"))),
        "Gradyan boyu ortanca: taze %s, eski %s; aralarındaki açı kosinüsü %s. Kırpılan adım payı %s. N'yi koruyacak yönle kosinüs: taze %s, eski %s (dış tanı, öğrenciye verilmez)." % (tr(G["taze_boy"], 2), tr(G["eski_boy"], 2), tr(G["taze_eski_kosinus"], 2), yz(100 * G["kirpilan_pay"]), tr(G["taze_N_kosinus"], 2), tr(G["eski_N_kosinus"], 2)),
        "N1'de doğru olan N kararlarından O2 boyunca hiç bozulmayanlar %s; O2 sonunda yanlış olanlar %s. Kaybedilen kararların N1'deki güveni ortanca %s, korunanların %s." % (yz(m(lambda b: say(b["bozulma"]["hic_bozulmayan"]))), yz(m(lambda b: say(b["bozulma"]["o_anda_yanlis"][-1]))), tr(m(lambda b: b["esleme"]["N6"]["kaybedilenin_guveni"]), 2), tr(m(lambda b: b["esleme"]["N6"]["korunanin_guveni"]), 2))]) + [""]
    y += T("Dallar: O2 sonunda, aynı N1 tam durumundan (A kümesi, altı öğrenci)", ["Dal", "N 6 ara", "N1'e göre", "O 6 ara", "N yaşam", "O yaşam"], [[KOL_ADI8[a], tr(N(a)), pu(N(a) - n1), tr(N(a, o6)), tr(N(a, yN)), tr(N(a, yO))] for a in NEDEN])
    nk = E[0]["bozulma"]["nokta"]
    y += T("O2 boyunca N 6 ara % ve N1'de doğruyken o anda yanlış olan kararlar (12 kopya)", ["Tur"] + [str(x) for x in nk], [["N 6 ara"] + [tr(m(lambda b, i=i: say(b["bozulma"]["N6"][i]))) for i in range(len(nk))], ["o anda yanlış %"] + [tr(m(lambda b, i=i: say(b["bozulma"]["o_anda_yanlis"][i]))) for i in range(len(nk))]])
    y += T("Ağırlık okuma (12 kopya): katman değiştirme ve ara noktalar", ["Ağ", "N 6 ara", "O 6 ara"], [[a.replace("<-", "içine").replace("_hizli", ", hızlı ağırlık"), tr(m(lambda b, a=a: say(b["agirlik"][a]["N6"]))), tr(m(lambda b, a=a: say(b["agirlik"][a]["O6"])))] for a in E[0]["agirlik"]])
    ar = m(lambda b: say(b["agirlik"]["0.50 N1 + 0.50 O2"]["N6"]))
    y += li(["Katman okumasında en büyük etki: %s. O2 ağına N1'in bu katmanı takılınca N %s, N1 ağına O2'nin bu katmanı takılınca %s." % (max(KATMAN, key=lambda k: m(lambda b, k=k: say(b["agirlik"]["O2 <- N1 " + k]["N6"]))), yz(max(m(lambda b, k=k: say(b["agirlik"]["O2 <- N1 " + k]["N6"])) for k in KATMAN)), yz(m(lambda b: say(b["agirlik"]["N1 <- O2 " + max(KATMAN, key=lambda k: m(lambda c, k=k: say(c["agirlik"]["O2 <- N1 " + k]["N6"])))]["N6"]))))]) + li(["N1 ile O2'nin tam ortasındaki ağ N'de %s, O'da %s. İki beceri aynı ağırlıklarda birlikte durabiliyor; kayıp kapasite sınırından çok sürüklenmeye benziyor." % (yz(ar), yz(m(lambda b: say(b["agirlik"]["0.50 N1 + 0.50 O2"]["O6"])))) if ar - m(lambda b: say(b["agirlik"]["O2"]["N6"])) >= 2 else "N1 ile O2'nin ortasındaki ağ N'yi belirgin geri getirmedi (%s)." % yz(ar)]) + [""]
    # mekanizma
    tt = lambda z, x: H[z].get(x) or {}
    y += ["## Hangi parça işe yaradı?", ""] + T("Tarama akışı, bütün kollar (N 6 ara %, altı öğrenci)", ["Kol", "N1", "O2", "N2", "kayıp", "O2 farkı", "N1 farkı", "O'da en kötü fark (HEPSI'ye)", "TEST001"], [["HEPSI, TEST007 kuralı"] + [tr(S("T")["h_" + e]) for e in ("N1", "O2", "N2")] + [pu(S("T")["h_unutma"]), "", "", "", ""]] + [[KOL_ADI8[x]] + [tr(tt("T", x)[e]) for e in ("N1", "O2", "N2")] + [pu(tt("T", x)["unutma"]), pu(tt("T", x)["O2_fark"]), pu(tt("T", x)["N1_fark"]), pu(tt("T", x)["O6_HEPSI"]), tt("T", x)["TEST001"]] for x in ("RES",) + ADAY + AYIRMA if tt("T", x)])
    c = ["Rastgele örneklemeden aday 1'e geçince (olumlu sonuç + olgunlaşan hedef): N1 %s, O2 %s puan." % (pu(tt("T", "OLG")["N1"] - tt("T", "RES")["N1"]), pu(tt("T", "OLG")["O2"] - tt("T", "RES")["O2"])), "Aday 1'e hataya bağlı hız eklenince: N1 %s, O2 %s puan." % (pu(tt("T", "OLGP")["N1"] - tt("T", "OLG")["N1"]), pu(tt("T", "OLGP")["O2"] - tt("T", "OLG")["O2"]))]
    if tt("T", "SAB"):
        c += ["En güçlü karşı açıklama: yalnızca daha yavaş öğrenmek. Sabit yarım hızlı aday 1'e göre aday 2: N1 %s, O2 %s puan. Fark küçükse zamanlamanın ek yararı gösterilmiş sayılmaz." % (pu(tt("T", "OLGP")["N1"] - tt("T", "SAB")["N1"]), pu(tt("T", "OLGP")["O2"] - tt("T", "SAB")["O2"])),
              "Aynı kayıtlar yanlış hedeflerle eşlenince O2 %s puan, O 6 ara farkı %s puan değişti; yarar kaydın varlığından değil içeriğinden geliyorsa bu sayıların belirgin eksi olması beklenir." % (pu(tt("T", "TERS")["O2"] - tt("T", "OLGP")["O2"]), pu(tt("T", "TERS")["O6_HEPSI"] - tt("T", "OLGP")["O6_HEPSI"])), "Yalnız hataya bağlı hız: kayıp %s puan (HEPSI %s)." % (pu(tt("T", "P")["unutma"]), pu(tt("T", "P")["h_unutma"]))]
    else:
        c += ["Ayırma kolları süre sınırı nedeniyle ertelendi; en güçlü karşı açıklama (yalnız daha yavaş öğrenmek) bu koşuda sınanmadı."]
    y += li(c) + [""]
    # yeniden öğrenme
    tp = lambda z, x: "; ".join("-" if v is None else "/".join("-" if q is None else str(q) for q in v) for v in (toparlanma(B, g, z, x) for g in AGLAR))
    y += ["## İlk karar ve yeniden öğrenme (ayrı sonuçlar)", ""]
    ilk = lambda z, x, a: float(np.mean([yuzde(next(q for q in B["%s_%s_%s" % (g, z, "tarama" if z == "T" else "dogrulama")]["kol"][x]["canli"] if q["bolum"] == "N2")[a]) for g in AGLAR]))
    y += T("N'ye dönüş", ["Küme", "Kol", "yaşarken ilk 48 karar %", "ilk 192 karar %", "kendi N1 düzeyine / HEPSI'nin N1 düzeyine (3 puan altı) dönüş turu, öğrenciler"], [[z, KOL_ADI8[x], tr(ilk(z, x, "ilk_48")), tr(ilk(z, x, "ilk_192")), tp(z, x)] for z in KUME8 for x in ("HEPSI", k)])
    y += ["Yaşarken verilen kararlar hızlı ağırlıkla ve %10 keşifle verilir; panel sonuçları temiz ağırlıkladır. 0: güncellemesiz; -: ulaşılmadı.", ""]
    if AGLAR[0] + "_A_donus" in B:
        D = lambda x, i: float(np.mean([yuzde(B[g + "_A_donus"]["kol"][x]["egri"][i]["N6"]) for g in AGLAR]))
        q = B[AGLAR[0] + "_A_donus"]["kol"]
        nk = [z["tur"] for z in q["tam"]["egri"]]
        y += T("HEPSI ile N'ye dönüş, banka ve iyileştirici bağımsız (A kümesi, N 6 ara %)", ["Durum"] + ["%d. tur" % x for x in nk], [[x] + [tr(D(x, i)) for i in range(len(nk))] for x in q])
        R = s["baslangic"]["yeniden_hesap"]["N2_256"]
        y += li(["TEST007'nin 'banka boş' (%s) ve 'yalnız ağırlık' (%s) kolları 256. turda 'banka açık' (%s) ile kıyaslanmıştı. O iki kolda yalnız banka değişmiyordu: eski tekrar da kapatılmış, kapasite 64'ten 160'a, taze sunum 16'dan 24'e çıkmıştı. 'Yalnız ağırlık' kolunda ayrıca momentler, stok, sonuç ortalaması ve hızlı ağırlık sıfırlanmıştı. Yukarıdaki tablo tek değişkenlidir." % (yz(R["HEPSI_bos"]), yz(R["HEPSI_temiz"]), yz(R["HEPSI"]))]) + [""]
    y += ["## Yaşam ve düşük stok (doğruluktan ayrı)", ""]
    oy = lambda z, x, e, f: float(np.mean([f(olc8(B, g, z, "%s@%s" % (x, e))) for g in AGLAR]))
    y += T("O2 sonunda", ["Küme", "Kol", "N yaşam turu", "O yaşam turu", "N susuzluk / açlık ölümü (128 bölüm)", "N düşük stok %", "TEST004 6 ara %"], [[z, KOL_ADI8[x], tr(oy(z, x, "O2", yN)), tr(oy(z, x, "O2", yO)), "%s / %s" % (tr(oy(z, x, "O2", lambda e: e["yasam_N"]["susuzluktan_olen"])), tr(oy(z, x, "O2", lambda e: e["yasam_N"]["acliktan_olen"]))), tr(oy(z, x, "O2", lambda e: yuzde(e["yasam_N"]["dusuk_stokta"]))), tr(oy(z, x, "O2", e4))] for z in KUME8 for x in ("HEPSI", "RES", k)])
    w = lambda x, a: float(np.mean([B[g + "_T_tarama"]["kol"][x]["butce"].get(a, 0) for g in AGLAR]))
    y += ["## Maliyet", ""] + T("Tarama, öğrenci başına", ["Kol", "eski pay bayt", "geçici banka", "iyileştirici", "hızlı ağırlık", "ek sayaç", "temiz dosya", "öğrenen sayı", "sunum (taze / eski)", "olgunlaştırma dizisi", "etkin birim x tur", "işlemci sn"], [[KOL_ADI8[x]] + [tr(w(x, a), 0) for a in ("eski_pay", "gecici_banka", "iyilestirici", "hizli_agirlik", "olgunluk_sayaclari", "temiz_dosya", "ogrenen_sayi")] + ["%s / %s" % (tr(w(x, "yeni_sunum"), 0), tr(w(x, "eski_sunum"), 0)), tr(w(x, "olgun_ileri"), 0), tr(w(x, "birim_tur"), 0), tr(w(x, "egitim_cpu_s"))] for x in TARAMA])
    r7 = s["baslangic"]["yeniden_hesap"]
    y += ["## TEST007'nin yeniden hesabı", ""] + li(["N 6 ara kaybı N1'den O2'ye: %s ve %s puan. O 6 ara D0'dan N1'e: %s ve %s. PAY'ın ilk N öğrenimindeki bedeli: %s ve %s." % (*(pu(r7[z]["N6_unutma"]) for z in "AB"), *(pu(r7[z]["O6_D0_N1"]) for z in "AB"), *(pu(r7[z]["PAY_N1_bedeli"]) for z in "AB")),
        "Yazılı sonuca göre %s, tekrarsız kola göre %s puan (N2 sonunda O 6 ara). Süren kararlar: başta doğru olanlardan %s, yanlış olanlardan %s." % (pu(r7["A"]["SONUC_O6_N2"]), pu(r7["A"]["KAPALI_O6_N2"]), yz(r7["A"]["dogru_kalan"]), yz(r7["A"]["yanlis_kalan"])), "%d birim doğrulandı; %d aşama REV1'den aktarılmıştı. 12 HEPSI kopyası yeniden kuruldu: kararlar, N1 ağırlıkları ve O1, N1, O2 panelleri arşivle aynı. TEST007 O2 ağırlığını dosyaya yazmamıştı; 'son durum' dosyaları N2 sonudur." % (s["baslangic"]["birim"], len(s["baslangic"]["rev1_den_aktarilan"])), "Öğrenci satırları: `test007_yeniden_hesap.csv`."]) + [""]
    y += ["## Yenilik ve sınırlar", ""] + li(YENILIK8 + SINIR8) + [""]
    y += ["## Dibekgöz'e ne taşınabilir?", "", "Hiçbir şey doğrudan taşınmaz. Ayrı bir deneyle sınanabilecek iki fikir var: yeni becerinin de korunan bellekte yer alması ve hedefin erken dondurulmaması. Ders 4H'de benzer ödüle karşın yaşam belirgin düşmüştü; bu yüzden yaşam ve su içme davranışı ayrı kapı olmalıdır.", ""]
    y += ["Eğriler: `ogrenme_unutma.svg`, `kaybin_kaynagi.svg`. Süre %s sn (yalnız son oturum), aşama başına en yüksek bellek %s MB. Ertelenen dal: %s. Python %s, NumPy %s. Qwen çağrılmadı; hiçbir ağırlık ana öğrenciye aktarılmadı." % (tr(s["sure_s"], 0), tr(max(b["tepe_bellek_mb"] or 0 for b in B.values()), 0), ", ".join(s["pilot"]["ertelenen"]) or "yok", s["ortam"].get("python", "-"), s["ortam"].get("numpy", "-")), ""]
    return "\n".join(y)


def ozet_goster8(s, yer, dizin, hazir):
    H = s["hukum"]
    print("\n" + ("Bu koşu daha önce tamamlanmış; yalnız özeti gösteriliyor." if hazir else "TEST008 tamamlandı."))
    print("Karar   : %s" % HUKUM8[H["hukum"]])
    if H["hukum"] != "GECERSIZ":
        for z, b in (("T", "Tarama      "), ("D1", "Doğrulama 1 "), ("D2", "Doğrulama 2 ")):
            x = H[z][H["secilen"]]
            print("%s: N, O2 sonunda %s (HEPSI %s); kayıp %s puan (HEPSI %s)" % (b, yz(x["O2"]), yz(x["h_O2"]), pu(x["unutma"]), pu(x["h_unutma"])))
        print("Seçilen : %s" % KOL_ADI8[H["secilen"]])
    print("Kayıt (%s): %s" % (yer, dizin))
    print("Rapor   : rapor.md")


PILOT_YUK = {"cekirdek": 3380, "ayir": 635, "donus": 185}      # aşamaların işlemci yükü, 128 turluk pilot cinsinden (tasarım ağlarındaki tam ölçekli provadan)


# ───────────────────────── 9. AKIŞ ─────────────────────────
def birimleri_calistir8(adlar, is_dizini, bitti, isci):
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


ZIP_ADI = {**q7.ZIP_ADI, "TEST007": "QHM_TEST007_sonuc_%s.zip"}


def yerel_kaynak8(ad, gecici, icerik=Path("/content")):
    """H yolu: /content altındaki klasör veya kayıt ZIP'i, sonra zaten bağlı Drive. Yoksa None."""
    if (kaynak_yolu8(icerik / KOK_ADI, ad) / "TAMAM.json").is_file():
        return kaynak_yolu8(icerik / KOK_ADI, ad)
    z = icerik / (ZIP_ADI[ad] % KAYNAKLAR[ad][1])
    if z.is_file():
        h = Path(gecici) / ("kaynak_" + ad)
        with zipfile.ZipFile(z) as a:
            if any(n.startswith("/") or "\\" in n or ".." in n.split("/") for n in a.namelist()):
                raise Durdur("Kaynak ZIP güvenli değil.")
            a.extractall(h)
        return h
    if (kaynak_yolu8(icerik / "drive/MyDrive" / KOK_ADI, ad) / "TAMAM.json").is_file():
        return kaynak_yolu8(icerik / "drive/MyDrive" / KOK_ADI, ad)
    return None


def deneyi_yap8(kosu, K, deney, olcek, gecici, isci):
    burasi, t0 = Path(__file__).resolve().parent, time.time()
    if not kosu.parca_saglam("baslangic"):                   # plan ve sözleşme her ölçümden önce mühürlenir
        d = {"karar_sozlesmesi.md": PLAN_METNI.encode(), "ortam.json": guzel(ortak.ortam_ozeti()), "yapilandirma.json": guzel({
            "surum": SURUM, "sema": SEMA, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik, "plan_sha256": sha(PLAN_METNI.encode()), "ayar": AYAR8, "test006_ayar": q6.AYAR, "kol": KOL8, "kol_adi": KOL_ADI8, "kume": KUME8, "kural": KURAL8, "olcek": olcek, "tohumlar": list(TOHUMLAR)})}
        d.update({"kod/" + ad: (burasi / ad).read_bytes() for ad in DOSYALAR if (burasi / ad).exists()})
        kosu.parca_yaz("baslangic", d)
    b, csv7, J = baslangic_denetimi8(K)                      # devamda da kaynak yeniden doğrulanır
    if not kosu.parca_saglam("kaynak"):
        kosu.parca_yaz("kaynak", {"baslangic_denetimi.json": guzel(b), "test007_yeniden_hesap.csv": csv7, "akis_denetimi.json": guzel(akis_denetimi8(olcek))})
        print("Kaynak doğrulandı: TEST007 REV2, %d birim." % b["birim"], flush=True)
    is_ = Path(gecici) / "is"
    is_.mkdir()
    yaz = lambda a, c: ortak.guvenli_yaz(is_ / a, c)
    yaz("ayar.json", guzel(olcek))
    for u in AGLAR:
        yaz("t1_%s.npz" % u, K["TEST002"].oku("ozel/eski_yasam_%s.npz" % u))
        yaz("t2_%s.npz" % u, K["TEST002"].oku("ozel/yasam_%s.npz" % u))
        for z, (S, Y, _) in q7.KUME7.items():
            yaz("t4_%s_%s.npz" % (u, S), K["TEST004"].oku("ozel/yasam_kaydi_%s_%s.npz" % (u, S)))
            yaz("t5_%s_%s_%s.npz" % (u, S, Y), K["TEST005"].oku("ozel/yasam_kaydi_%s_%s_%s.npz" % (u, S, Y)))
            yaz("ag_%s_%s_%s.npz" % (u, S, Y), K["TEST005"].oku("temiz_ag/%s_%s_%s_C.npz" % (u, S, Y)))
            yaz("yasam007_%s_%s.npz" % (u, z), K["TEST007"].oku("ozel/yasam_%s_%s_kalici.npz" % (u, z)))
            yaz("aday007_%s_%s.npz" % (u, z), K["TEST007"].oku("ozel/adaylar_%s_%s_kalici.npz" % (u, z)))
            yaz("olc007_%s_%s.json" % (u, z), guzel(J["%s_%s_kalici" % (u, z)]["olc"]))
    if not kosu.parca_saglam("pilot"):
        kosu.parca_yaz("pilot", {"pilot.json": guzel(pilot8(is_, olcek, isci))})
    pilot = json.loads(kosu.oku("pilot.json"))
    print("Tahmini süre %d dakika.%s" % (round(pilot["kestirim_dk"]), " Ertelenen ikincil dal: %s." % ", ".join(pilot["ertelenen"]) if pilot["ertelenen"] else ""), flush=True)
    dalgalar = asama_adlari8(pilot["ertelenen"])
    adlar = [a for z in dalgalar for a in z]
    say = [sum(kosu.parca_saglam("birim_" + a) for a in adlar)]
    isim = {"teshis": "teşhis", "neden": "kaybın kaynağı", "donus": "N'ye dönüş", "tarama": "tarama", "ayir": "ayırma kolları", "dogrulama": "bağımsız doğrulama"}

    def bitti(ad, dosyalar):
        kosu.parca_yaz("birim_" + ad, dosyalar)
        t, d, z, s = ad.split("_")
        say[0] += 1
        print("Aşama %d/%d kaydedildi: %s-%s %s, %s (%d sn)" % (say[0], len(adlar), t, d, z, isim[s], time.time() - t0), flush=True)
    for no, dalga in enumerate(dalgalar):
        if no == 1:                                          # neden ve dönüş dalları teşhisin tam durumlarından başlar
            for a in dalgalar[0]:
                if a.split("_")[2] == "A":
                    for e in ("N1", "O2"):
                        yaz("durum_%s_%s.npz" % (e, a), kosu.oku("ozel/durum_%s_%s.npz" % (e, a)))
        if no == 2:
            if not kosu.parca_saglam("secim"):
                kosu.parca_yaz("secim", {"secim.json": guzel(secim8({a: json.loads(kosu.oku("birimler/%s.json" % a)) for a in dalgalar[1]}))})
            yaz("secim.json", kosu.oku("secim.json"))
            print("Taramadan doğrulamaya geçen: %s." % KOL_ADI8[json.loads(kosu.oku("secim.json"))["secilen"]], flush=True)
        birimleri_calistir8([a for a in dalga if not kosu.parca_saglam("birim_" + a)], is_, bitti, isci)
    for k in K.values():
        k.yeniden_denetle()
    if not kosu.parca_saglam("zincir"):
        kosu.parca_yaz("zincir", {"kaynak_zinciri.json": guzel({**{a: {"deney": KAYNAKLAR[a][0], "kosu": KAYNAKLAR[a][1], "tamam_sha256": KAYNAKLAR[a][2], "okunan": k.okunan} for a, k in K.items()}, "once_sonra_ayni": True}), "sure.json": guzel({"sure_s": round(time.time() - t0, 1), "bitis": ortak.simdi()})})
    B = {a: json.loads(kosu.oku("birimler/%s.json" % a)) for a in adlar}
    s = json.loads(guzel({"surum": SURUM, "sema": SEMA, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik, "olcek": olcek, "ortam": json.loads(kosu.oku("ortam.json")), "baslangic": json.loads(kosu.oku("baslangic_denetimi.json")), "akis": json.loads(kosu.oku("akis_denetimi.json")), "pilot": pilot, "birimler": B,
                          "hukum": hukum8(B, adlar, json.loads(kosu.oku("secim.json"))), **json.loads(kosu.oku("sure.json"))}))
    g1, g2 = egriler8(s)
    kosu.parca_yaz("sonuc", {"TEST008.json": guzel(s), "rapor.md": rapor8(s).encode(), "ogrenme_unutma.svg": g1, "kaybin_kaynagi.svg": g2, **{"tablolar/" + k: v for k, v in tablolar8(s).items()}})
    kosu.tamamla({"surum": SURUM, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik})
    return s


def pilot8(is_, olcek, isci):
    """Bir öğrencinin 128 turu: bütün koşunun süresi buradan kestirilir. Aşarsa ikincil dallar sabit sırayla ertelenir; sonuçlara bakılmaz."""
    ad = AGLAR[0]
    t, d = ad.split("_")
    oku = lambda a: npz_oku((is_ / (a + ".npz")).read_bytes())
    g = {"ag_C": oku("ag_%s_S1_Y1" % ad), "t1": oku("t1_" + ad), "t2": oku("t2_" + ad), "t4": oku("t4_%s_S1" % ad), "t5": oku("t5_%s_S1_Y1" % ad)}
    a, b = ogrenci8(g, int(t), d, "T", "HEPSI"), bolum8(int(t), "T", 0)
    s = []
    for i in range(3):                                       # en hızlı 64 tur: açılış ve başka yük karışmasın
        t0 = time.time()
        a.yasa({k: v[4 * i:4 * i + 4] for k, v in b.items()})
        s.append(time.time() - t0)
    p = 2 * min(s)
    sure = lambda ert: p * sum(v for k, v in PILOT_YUK.items() if k not in ert) / isci / 60 / olcek["oran"]
    ert = []
    for x in ("ayir", "donus"):
        if sure(ert) <= KURAL8["sure_dk"]:
            break
        ert.append(x)
    return {"pilot_128_tur_s": round(p, 4), "isci": isci, "kestirim_dk": round(sure(ert), 2), "ertelemesiz_dk": round(sure([]), 2), "ertelenen": ert}


def ana(sor=input, kok=None, kaynak_kok=None, yerel=None, olcek=None, isci=None):
    """Tek kullanıcı sorusu burada sorulur. Öteki değişkenler yalnız sınamalarda verilir."""
    print("QHM TEST008 · sonradan öğrenilen beceri neden kayboluyor, nasıl kalıcı olur? · yalnız CPU")
    print("E: sonuç özel Drive'ınıza yazılır. H: Drive'a hiçbir şey yazılmaz, sonuç ZIP olarak iner; önceki özel kayıtlar /content altında yoksa yalnız okumak için Drive izni istenir.")
    try:
        c = str(sor(SORU)).strip().upper()
    except (EOFError, RuntimeError):
        c = ""
    if c not in ("E", "H"):
        print("Geçersiz yanıt. Hiçbir şey yazılmadı; hücreyi yeniden çalıştırıp E veya H yazın.")
        return None
    gecici = tempfile.mkdtemp(prefix="qhm8_")
    try:
        if c == "E":
            proje = Path(kok) if kok else q5.drive_bagla(False)
            yollar, hedef_kok, yer = {a: kaynak_yolu8(proje, a) for a in KAYNAKLAR}, proje / "TEST008" / "gercek", "özel Drive"
        else:
            yollar = {a: kaynak_yolu8(kaynak_kok, a) if kaynak_kok else yerel_kaynak8(a, gecici) for a in KAYNAKLAR}
            if None in yollar.values():
                proje = q5.drive_bagla(True)
                yollar = {a: y or kaynak_yolu8(proje, a) for a, y in yollar.items()}
            hedef_kok, yer = Path(yerel) if yerel else (Path("/content") if Path("/content").is_dir() else Path.cwd()) / "QHM_TEST008_yerel", "yerel"
        K = {a: Kaynak(a, y, KAYNAKLAR[a][2]) for a, y in yollar.items()}
        if c == "E":
            ortak.paylasim_denetle(hedef_kok)
        hedef_kok.mkdir(parents=True, exist_ok=True)
        if shutil.disk_usage(hedef_kok).free < KURAL8["alan_mb"] * 2 ** 20 or shutil.disk_usage(gecici).free < KURAL8["alan_mb"] * 2 ** 20:
            raise Durdur("Boş alan yetmiyor; en az %d MB gerekir." % KURAL8["alan_mb"])
        olcek = {**OLCEK8, **(olcek or {})}
        deney, kosu_id = kimlikler8(olcek)
        kilit = ortak.Kilit(hedef_kok.parent if c == "E" else hedef_kok).al()
        try:
            kosu = ortak.Kosu4(hedef_kok / deney / kosu_id, kilit)
            hazir = kosu.bitmis() is not None
            if hazir:
                s = json.loads(kosu.oku("TEST008.json"))
            else:
                if kosu.durum_oku():
                    print("Yarım koşu bulundu: sağlam aşamalar korunuyor, yalnız eksikler yapılacak.")
                s = deneyi_yap8(kosu, K, deney, olcek, gecici, isci or max(1, min(2, os.cpu_count() or 1)))
            ozet_goster8(s, yer, kosu.d, hazir)
            if c == "H":
                z = hedef_kok / ("QHM_TEST008_sonuc_%s.zip" % kosu.kimlik)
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
DOSYALAR = ("QHM_TEST008_CPU.py", "QHM_TEST007_CPU.py", "QHM_TEST006_CPU.py", "QHM_TEST005_CPU.py", "qhm_ortak.py", "test_qhm_008.py", "requirements.txt")


def defter_uret8(kaynaklar):
    """Tek hücre. Kaynaklar düz metin olarak gömülür ve özetleri denetlenir; ağırlık veya özel veri gömülmez."""
    U = "'" * 3
    k = ["#" + "@title QHM TEST008 | bu hücreyi çalıştırın", "_D = {}"]
    for ad in DOSYALAR:
        m = kaynaklar[ad]
        if U in m or not m.endswith("\n"):
            raise Durdur("Kaynak deftere gömülemedi: " + ad)
        k.append("_D[%r] = r%s" % (ad, U + m + U))
    k += ["_OZET = " + json.dumps({a: sha(kaynaklar[a].encode()) for a in DOSYALAR}), "import hashlib, importlib.util, pathlib, tempfile",
          "for _a, _m in _D.items():", "    assert hashlib.sha256(_m.encode()).hexdigest() == _OZET[_a], 'Gömülü kaynak değişmiş: ' + _a",
          "_y = pathlib.Path(tempfile.mkdtemp(prefix='qhm8_kod_'))", "for _a, _m in _D.items():", "    (_y / _a).write_bytes(_m.encode())",
          "_s = importlib.util.spec_from_file_location('qhm_test008', _y / 'QHM_TEST008_CPU.py')",
          "qhm8 = importlib.util.module_from_spec(_s); _s.loader.exec_module(qhm8)", "_r = qhm8.ana(input)"]
    c = lambda m: m.splitlines(True)
    return json.dumps({"cells": [
        {"cell_type": "markdown", "id": "aciklama", "metadata": {}, "source": c(
            "# QHM TEST008 · yeni beceri eski dünyaya dönünce neden kayboluyor?\n\nTEST005'te öğrenmiş ağların kopyaları iki dünya arasında gidip gelir; özgün ağlar değişmez. GPU, model indirme ve yayın yoktur. Hücreyi çalıştırın; tek soru gelir.\n\n"
            "**E**: sonuç özel Drive'ınıza yazılır. **H**: Drive'a yazılmaz, sonuç ZIP olarak iner.")},
        {"cell_type": "code", "execution_count": None, "id": "test008", "metadata": {"cellView": "form"}, "outputs": [], "source": c("\n".join(k))}],
        "metadata": {"colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
        "nbformat": 4, "nbformat_minor": 5}, ensure_ascii=False, indent=1) + "\n"


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--birim":
        birim_calis8(sys.argv[2], sys.argv[3])
    else:
        ana()

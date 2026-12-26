# -*- coding: utf-8 -*-
"""QHM TEST004 REV1 | Qwen-H3-Memory- | Proje sahibi: Mustafa Akbaş

Uzun gecikmede bozulan kararı ağ, yalnız kendi seçtiği eylemlerin sonucundan öğrenerek düzeltebiliyor mu?
Altı donuk YENI_AG ağının kopyalarında dört öğrenen kol ve bunların sonucu karıştırılmış eşleri çalışır. Yalnız CPU ve NumPy.
Eğitim, değerlendirme ve karar kuralları ayrı bölümlerdedir. Önceki testlerin gerekli parçaları qhm_ortak.py içindedir.
"""
import os
for _d in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_d, "1")
import ast, csv, hashlib, importlib.util, io, json, shutil, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
import numpy as np
_o = importlib.util.spec_from_file_location("qhm_ortak", Path(__file__).resolve().parent / "qhm_ortak.py")
ortak = importlib.util.module_from_spec(_o)
_o.loader.exec_module(ortak)
Durdur, sha, guzel, npz_bayt, npz_oku, ag_ozeti, ag_adim = (getattr(ortak, a) for a in ("Durdur", "sha", "guzel", "npz_bayt", "npz_oku", "ag_ozeti", "ag_adim"))
hedef, ara_rakamlari, olcumler, pay, yuzde, ridge, TEMIZ_ANAHTAR = (getattr(ortak, a) for a in ("hedef", "ara_rakamlari", "olcumler", "pay", "yuzde", "ridge", "TEMIZ_ANAHTAR"))

# ───────────────────────── 1. SABİTLER ─────────────────────────
SURUM, SEMA = "TEST004-REV1", 4
KOK_ADI = "Qwen-H3-Memory-"
T2_DENEY, T2_KOSU, T2_TAMAM = "58edbad9bb9584b1", "K0001-e50fe246", "34a31a9b5751f34e2647089fb34cde61ed67e61c2e548d5e8872ed1f81f6290b"
T3_DENEY, T3_KOSU, T3_TAMAM = "36641a1f7a216bb0", "K0001-3819d5dd", "b4e6a93475f3131081e402a612707cf1ec172236d90432478cfe29418b568931"
TOHUMLAR, DUNYALAR, SIRALAR, ODAK = (431, 719, 1013), ("A", "B"), (1, 2), "1013_B"
BEKLENEN = {"eski": 384, "uzun_ortak": {431: 491, 719: 481, 1013: 364}, "odak": {"4": 1910, "5": 4872, "6": 16428}}
OGREN = {"uzunluk": (4, 5, 6), "deneyim": 1536, "blok": 32, "guncelleme": 8, "yeni": 24, "eski": 8, "tampon": 256, "kesif": 0.1, "birim": 2,
         "hiz": {"B": 0.1, "C": 4e-3, "D": 2e-2, "Y": 5e-3}, "kirpma": 1.0}
NOKTA = (0, 32, 64, 128, 256, 512, 1536)                     # gelişim eğrisinin ölçüldüğü deneyim sayıları
KOLLAR = ("B", "C", "D", "Y")                                # gerçek sonuçla öğrenenler
KARISIK = {"FB": "B", "FC": "C", "F": "D", "FY": "Y"}        # aynı kol, blok içinde karıştırılmış sonuç
HEPSI = ("A",) + KOLLAR + tuple(KARISIK)
KOL_ADI = {"A": "A donmuş ebeveyn", "B": "B yalnız çıkış", "C": "C bütün ağ", "D": "D düzeltici geri besleme", "Y": "Y aynı yapı, yerel kural",
           "E": "E aynı yapı, öğrenme kapalı", "F": "F karıştırılmış D", "FB": "FB karıştırılmış B", "FC": "FC karıştırılmış C", "FY": "FY karıştırılmış Y"}
OLCEK = {"deneyim": 1536, "grup": "sinama", "uzak": 256, "ornekleme": 2000}
KURAL = {"temiz6": 80, "artis": 20, "ihtiyac_cift": 70, "karisik_fark": 10, "ek_puan": 5, "az_deneyim_orani": 0.5, "eski_en_az": 60, "kayip_en_cok": 3, "uzak_artis": 10}
PUAN_TOL = 1e-9
SORU = "Drive’a kaydedilsin mi? (E/H) "


def rng4(*k):
    return np.random.default_rng([2004] + [int(x) for x in k])


PLAN_METNI = r"""# QHM TEST004 deney planı (REV1)

Bu plan ve kod, gerçek altı ağda herhangi bir öğrenme sonucu görülmeden kilitlendi. Mimari ve öğrenme hızları ayrı tasarım kökenlerinde (11-83 ve 101-116) seçildi; ayrıntı MIMARI_KARARI.md içindedir.

## Soru

Ağ, TEST003'teki dış dönüşüm verilmeden, yalnız kendi seçtiği eylemlerin doğal sonucundan öğrenerek uzun gecikmedeki kararını düzeltebiliyor mu? Çözüm ayrılmış örneklerde, daha uzun gecikmelerde ve temiz açılışta sürüyor mu?

## Kaynak ve başlangıç

TEST002 `58edbad9bb9584b1/K0001-e50fe246` koşusunun altı YENI_AG ağı (431, 719, 1013; A ve B). Her iki TAMAM.json özeti, okunan her dosya ve ortak kod parçaları doğrulanır. Eski görev 384/384, uzun panel 491/481/364 ve altı ağın 2-6 ara sayıları TEST003 kaydıyla birebir tutmazsa koşu tanı kaydı bırakıp durur.

## Kollar

| Kol | Öğrenen bağlantı | Sayı |
|---|---|---|
| A | yok, donmuş ebeveyn | 0 |
| B | yalnız eylem çıkışı | 98 |
| C | mevcut ağın tamamı | 9586 |
| D | asıl aday: iki birimli düzeltici geri besleme yolu, eski ağırlıkların tamamı sabit | 194 |
| Y | D ile aynı yapı, zamanda geriye yayılım yerine yerel iz kuralı | 194 |
| E | D yapısı, öğrenme kapalı; aynı yaşam | 0 |
| F, FB, FC, FY | D, B, C, Y ile aynı bütçe; sonuç 32'lik blok içinde karıştırılır | aynı |
| R | TEST003 dış dönüşümü, yalnız referans | - |

D: her işaretten sonra `a = tanh(h K + c)`, `h ← h + a Y`. Y sıfırdan başlar; ilk kararlar ebeveynle birebir aynıdır. Yol her adımda aynıdır; adım numarası, kalan süre veya işaret kimliği görmez.

Öğrenme: yapılan eylemin gerçekleşen sonucunu tahmin eden lojistik kayıp, Adam, kırpma 1. Hızlar B 0,1; C 0,004; D 0,02; Y 0,005. Özdenetimli sinyal ve öğretmen etiketi yoktur.

## Deneyim

- 1536 gerçek karar; 4, 5 ve 6 aradan 512'şer. İki bağımsız sıra. Köken, dünya ve kollar aynı dış sırayı ve aynı rastgele sayıları görür.
- 32'lik blok: gözle, karar ver (%10 rastgele keşif), sonucu yaşa. Tüketilen stok korunduysa +1, azaldıysa -1. Seçilmeyen kapının sonucu hesaplanmaz. Ölümde çevre sıfırlanır, ağırlıklar kalır.
- Blok başına 8 güncelleme; her biri kendi son 256 deneyiminden 24 ve bütün kollarda aynı 32 eski TEST001 kaydından 8 örnek kullanır. Toplam 384 güncelleme.
- İki kapılı kesin görevde eylem ile sonucun çarpımı doğru kapıyı verir. Bu yüzden gerçek sonuçlu kolların öğrenme sinyali aynıdır; deneyimden öğrenme iddiası bu sınırda tutulur.

## Veri bölmesi

İlk dört nötr işaretin 256 öneği sabit tohumla 128 eğitim, 32 geliştirme, 96 değerlendirme olarak ayrılır. Bir öneğin bütün devamları, işaret değişimleri ve A/B eşleri aynı bölmededir. 4-6 ara değerlendirmesi 768, 3072 ve 12288 örnektir; bunlar güncellemelere girmez ama TEST003 tarafından tanı için taranmıştı. 7 ve 8 ara: değerlendirme öneklerinden, TEST003 örnekleri dışlanarak 256'şar ara dizi x 8. 2-3 ara tam evrendir ve yalnız koruma için bildirilir. Kapalı TEST001 görevi 64 örnektir.

## Ölçüm

Ana ölçüm, yalnız ağırlık dosyası ve ham işaretlerle açılan ayrı Python sürecinden gelir. Ek olarak: ihtiyaç, ilk, son ve ihtiyaç+ilk çevirme çiftleri; 0, 32, 64, 128, 256, 512, 1536 deneyimde eğri; yolu kapatma, ilk haline döndürme, geri yükleme, yalnız son işarette açma ve kapatma; C için gövde/çıkış çaprazı; TEST003 sondaları; 32 bölüm x en çok 64 geçitlik donuk yaşam. Güven aralıkları önek gruplarını veya yaşam bölümlerini 2000 kez eşlenmiş örnekler. Eğri ve değerlendirme öğrenmeyi, durmayı veya seçimi etkilemez.

## Karar kuralları

B, C, D ve Y için ayrı ayrı; odak ağ 1013-B, iki sıranın ikisi de sağlamalı.

1. **Kazanım:** 6 arada temiz doğruluk en az %80, ebeveyne göre en az 20 puan artış, ihtiyaç çiftlerinde en az %70 birlikte doğru, bütün ağlarda temiz açılış kararları birebir aynı. Aynı değilse GEÇERSİZ.
2. **Sonuç katkısı:** kendi karıştırılmış eşinden 6 arada en az 10 puan fazla. Karıştırılmış eşin ebeveyne göre değişimi ayrıca yazılır.
3. **Ek değer (D ve Y):** B ve C'nin iyisinden en az 5 puan fazla; ya da başarıya (6 arada %80 ve ihtiyaç çiftinde %70, sonraki bütün noktalarda korunarak) B ve C'nin her birinin en çok yarısı kadar deneyimle ulaşma.
4. **Koruma:** her ağ ve sırada eski görev en az 60/64; bütün ağlarda 4 arada ve 1013-B dışındaki beş ağda 6 arada düşüş en çok 3 puan.
5. **Görülmeyen uzunluk:** 1013-B'de 7 ve 8 aranın her birinde ebeveyne göre en az 10 puan artış.

Yaşam farkları ayrı verilir. Eksik birim BELİRSİZ yazılır. Hükümler tek bir sonuç altında birleştirilmez ve sonuç görüldükten sonra değiştirilmez.

## Bütçe ve durma

12 birim (6 ağ x 2 sıra) sırayla tamamlanır; erken durma ve kontrol noktası seçimi yoktur. Kesilen koşu kaydedilmiş birimleri korur, yarım birimi aynı tohumlarla baştan yapar. GPU, Qwen ve dış servis kullanılmaz. Hiçbir ağ ana öğrenciye terfi ettirilmez.
"""


# ───────────────────────── 2. BÖLME VE PANELLER ─────────────────────────
# Ara işaretler köken bağımsız anlamsal indislerle (0-3) numaralanır. Bir dizinin ilk dört indisi onun öneğidir; bölme yalnız öneğe göre yapılır.
V8 = ortak.VARYANT                                           # ihtiyaç, ilk, son


def bolme():
    s = rng4(1).permutation(256)
    return {"egitim": np.sort(s[:128]), "gelisim": np.sort(s[128:160]), "sinama": np.sort(s[160:])}


def akis(sira, n):
    """Dış olay sırası: [ara_no, uzunluk, ihtiyaç, ilk, son]. Köken, dünya ve kol girmez; hepsi aynı sırayı görür."""
    e, o = bolme()["egitim"], []
    for L in OGREN["uzunluk"]:
        r = rng4(2, sira, L)
        onek = np.concatenate([r.permutation(128) for _ in range(4)])
        v = np.concatenate([r.permutation(8) for _ in range(64)])
        no = e[onek] * 4 ** (L - 4) + r.integers(0, 4 ** (L - 4), 512)
        o.append(np.c_[no, np.full(512, L), V8[v]])
    return np.concatenate(o)[rng4(3, sira).permutation(1536)][:n]


def uzak_ornek(L, grup, adet):
    """7-8 ara: yalnız değerlendirme öneklerinden; TEST003'ün üç kökende ölçtüğü ara diziler dışlanır."""
    g, d = bolme()[grup], 4 ** (L - 4)
    aday = (g[:, None] * d + np.arange(d)).ravel()
    eski = np.unique(np.concatenate([ortak.rng3(9, t, L).choice(4 ** L, 256, replace=False) for t in (431, 719, 1013)]))
    temiz = aday[~np.isin(aday, eski)]
    return np.sort(rng4(4, L).choice(temiz, adet, replace=False)), int(np.isin(aday, eski).sum())


def panel4(olcek):
    """Değerlendirme anahtarları: L -> ara_no. 2-3 ara tam evren (koruma), 4-6 ayrılmış önekler, 7-8 yeni örneklem."""
    g = bolme()[olcek["grup"]]
    o = {L: np.arange(4 ** L) for L in (2, 3)}
    o.update({L: (g[:, None] * 4 ** (L - 4) + np.arange(4 ** (L - 4))).ravel() for L in (4, 5, 6)})
    o.update({L: uzak_ornek(L, olcek["grup"], olcek["uzak"])[0] for L in (7, 8)})
    return o


def dizi_yap(tohum, no, L, v):
    """Anlamsal anahtardan o kökenin ham işaretleri."""
    X, Y, ara = ortak.isaretler(tohum)
    v = np.asarray(v)
    return np.c_[np.where(v[:, 0] == 0, *ortak.IHTIYAC_ISARETI), np.where(v[:, 1] == 0, X, Y), ara[ara_rakamlari(no, L)], np.where(v[:, 2] == 0, X, Y)]


EN_UZUN4 = 11


def doldur(d):
    return np.c_[d, np.full((len(d), EN_UZUN4 - d.shape[1]), -1, np.int64)]


def panel_dizileri(tohum, olcek):
    """Bütün değerlendirme dizileri tek tabloda: ham işaretler ayrı, puanlayıcı anahtarları ayrı."""
    D, U, T = [], [], {}
    for L, no in panel4(olcek).items():
        n, v = np.repeat(no, 8), np.tile(V8, (len(no), 1))
        T[L] = {"yer": slice(sum(map(len, D)), sum(map(len, D)) + len(n)), "ara": n, "n": v[:, 0], "i": v[:, 1], "s": v[:, 2]}
        D.append(doldur(dizi_yap(tohum, n, L, v)))
        U.append(np.full(len(n), L + 3))
    dz, fk, _ = ortak.panel(tohum)                           # TEST001 kapalı görevi
    T["eski"] = {"yer": slice(sum(map(len, D)), sum(map(len, D)) + 64), "farkli": fk["sinama"]}
    D.append(doldur(dz["sinama"]))
    U.append(np.full(64, 5))
    g, r = bolme()[olcek["grup"]], rng4(9)                   # yaşam: 32 bölüm x 64 geçit, 4 ve 6 ara, değerlendirme önekleri
    b = ortak.AYAR["yasam_bolum"] * ortak.AYAR["yasam_gecit"]
    uzun, onek, dev, v = r.integers(0, 2, b), g[r.integers(0, len(g), b)], r.integers(0, 16, b), V8[r.integers(0, 8, b)]
    d = np.where((uzun == 0)[:, None], doldur(dizi_yap(tohum, onek, 4, v)), doldur(dizi_yap(tohum, onek * 16 + dev, 6, v)))
    T["yasam"] = {"yer": slice(sum(map(len, D)), sum(map(len, D)) + b), "varyant": v}
    D.append(d)
    U.append(np.where(uzun == 0, 7, 9))
    return np.concatenate(D), np.concatenate(U), T


def kacak_denetimi(olcek):
    """Eğitim akışı ile değerlendirme arasında önek veya dizi ortaklığı olmamalı."""
    b, P, o = bolme(), panel4(olcek), {}
    o["gruplar_ayrik"] = len(np.unique(np.concatenate(list(b.values())))) == 256 == sum(map(len, b.values()))
    for s in SIRALAR:
        a = akis(s, OGREN["deneyim"])
        onek = a[:, 0] // 4 ** (a[:, 1] - 4)
        o["sira%d" % s] = bool(np.isin(onek, b["egitim"]).all() and not np.isin(onek, b["sinama"]).any() and not np.isin(onek, b["gelisim"]).any())
        o["sira%d_dengeli" % s] = bool(all((a[:, 1] == L).sum() == 512 for L in (4, 5, 6)) and all((np.bincount(a[a[:, 1] == L][:, 2:] @ [4, 2, 1], minlength=8) == 64).all() for L in (4, 5, 6)))
        o["sira%d_7_8_yok" % s] = bool(a[:, 1].max() <= 6)
    o["panel_onekleri"] = bool(all(np.isin(P[L] // 4 ** (L - 4), b[olcek["grup"]]).all() for L in (4, 5, 6, 7, 8)))
    ortus = {str(L): int(np.isin(P[L], np.concatenate([ortak.rng3(9, t, L).choice(4 ** L, 256, replace=False) for t in (431, 719, 1013)])).sum()) for L in (7, 8)}
    o["test003_ile_ortak_7_8"] = sum(ortus.values()) == 0
    if not all(o.values()):
        raise Durdur("Veri bölmesinde kaçak bulundu: %s" % [k for k, v in o.items() if not v])
    return {"denetim": o, "ortusme_7_8": ortus, "dislanan_7_8": {str(L): uzak_ornek(L, olcek["grup"], olcek["uzak"])[1] for L in (7, 8)},
            "ozet": {k: sha(v.astype("<i8").tobytes()) for k, v in b.items()} | {"akis_%d" % s: sha(akis(s, OGREN["deneyim"]).astype("<i8").tobytes()) for s in SIRALAR}
            | {"panel_%d" % L: sha(v.astype("<i8").tobytes()) for L, v in P.items()},
            "adet": {k: len(v) for k, v in b.items()} | {"panel_%d" % L: len(v) * 8 for L, v in P.items()},
            "not": "4-6 aralı değerlendirme dizileri TEST004 güncellemelerine girmez, ama TEST003 bunları tanı için taramıştı; kör yeni veri değildir. 7-8 aralı diziler daha önce hiç ölçülmedi."}


# ───────────────────────── 3. ÇEVRE: SIRAYLA GÖZLEM, TEK KARAR, DOĞAL SONUÇ ─────────────────────────
class Gecit:
    """Koşut geçitler. Önce işaretler tek tek görünür, sonra karar verilir, sonuç en son açılır. Doğru kapı yalnız burada yaşar."""

    def __init__(self, isaret, uzunluk, varyant, dunya):
        self._d, self._u, self._v, self._w, self.t, self.karar_verildi = isaret, uzunluk, varyant, dunya, 0, False

    def gozle(self):
        """Sıradaki işaret. Dizisi biten geçitte -1 döner; öğrenci orada karar bekler."""
        if self.karar_verildi:
            raise Durdur("Karardan sonra işaret gösterilmez.")
        if self.t >= int(self._u.max()):
            return None
        self.t += 1
        return np.where(self.t <= self._u, self._d[:, self.t - 1], -1)

    def karar(self, eylem, beden, olum):
        """Yapılan eylemin stok sonucu: tüketilen kaynak korunduysa +1, azaldıysa -1. Seçilmeyen kapı hesaplanmaz, bildirilmez."""
        if self.karar_verildi or self.t < int(self._u.max()):
            raise Durdur("Karar yalnız bütün işaretlerden sonra ve bir kez verilebilir.")
        self.karar_verildi = True
        ver, sonuc, stok = ortak.verilen_kaynak(self._v, eylem, self._w), np.zeros(len(eylem)), []
        for j, (n, g) in enumerate(zip(self._v[:, 0], ver)):
            dg = beden[0].gec(int(n), int(g))
            sonuc[j] = 1.0 if dg[int(n)] >= 0 else -1.0
            stok.append(list(beden[0].stok))
            if not beden[0].canli:                           # ölüm çevreyi sıfırlar, öğrenilmiş ağırlık kalır
                beden[0] = ortak.Beden()
                olum.append(j)
        return sonuc, stok


# ───────────────────────── 4. ÖĞRENCİ VE ÖĞRENME ─────────────────────────
# Taban: TEST002 GRU'su. D ve Y'de her adımdan sonra aynı düzeltici geri besleme uygulanır:
#     a_t = tanh(h'_t K + c),  h_t = h'_t + a_t Y      (iki birim, 194 sayı, Y sıfırdan başlar)
# Adım numarası, kalan süre, işaret kimliği veya hedef durum girmez. Y = 0 iken ağ ebeveynle birebir aynıdır.
YOL = ("K", "c", "Yd")
GOVDE = tuple(k for k in TEMIZ_ANAHTAR if k not in ("Va", "ba"))
OGRENEN = {"B": ("Va", "ba"), "C": TEMIZ_ANAHTAR, "D": YOL, "Y": YOL}


def yol_ekle(p):
    q, m, H = {k: v.copy() for k, v in p.items()}, OGREN["birim"], p["bz"].size
    q["K"], q["c"], q["Yd"] = rng4(5).normal(size=(H, m)) / np.sqrt(H), np.zeros(m), np.zeros((m, H))
    return q


def adim4(p, h, isaret):
    y, iz = ag_adim(p, h, isaret)
    if "Yd" not in p:
        return y, (iz, y, None)
    a = np.tanh(y @ p["K"] + p["c"])
    return y + a @ p["Yd"], (iz, y, a)


def ileri4(p, dizi, uzunluk, iz=None):
    h = np.zeros((len(dizi), p["bz"].size))
    for t in range(int(uzunluk.max())):
        m = t < uzunluk
        y, i = adim4(p, h, np.where(m, dizi[:, t], 0))
        h = np.where(m[:, None], y, h)
        if iz is not None:
            iz.append((m, i))
    return h


def turev4(p, dizi, uzunluk, eylem, sonuc, kol):
    """Kayıp: yapılan eylemin gerçekleşen sonucunu tahmin (lojistik). Kolun öğrenen ağırlıkları dışında türev dönmez.
    D: iki birimin gerçek zamanda geriye yayılımı. Y: her birim yalnız kendi izini ve sondaki karar hatasını kullanır;
    iz, GRU'nun kapı sönümüyle (1-z) azalır, ağın tekrarlı bağlantılarından geri hesap yapılmaz."""
    n, iz = len(dizi), []
    h = ileri4(p, dizi, uzunluk, iz)
    q = h @ p["Va"] + p["ba"]
    yon = np.where(eylem == 1, 1.0, -1.0) * sonuc
    m = (q[:, 1] - q[:, 0]) * yon
    d = -ortak._s(-m) * yon / n
    dq = np.stack([-d, d], 1)
    if kol == "B":
        return {"Va": h.T @ dq, "ba": dq.sum(0)}
    g = {k: np.zeros_like(p[k]) for k in OGRENEN[kol]}
    dh = dq @ p["Va"].T
    if kol == "Y":
        kalan = np.ones_like(h)
        for maske, ((x, hp, z, r, c), y, a) in reversed(iz):
            b = dh * kalan * maske[:, None]
            da = b @ p["Yd"].T * (1 - a * a)
            g["Yd"] += a.T @ b
            g["K"] += y.T @ da
            g["c"] += da.sum(0)
            kalan = kalan * np.where(maske[:, None], 1 - z, 1.0)
        return g
    if kol == "C":
        g["Va"], g["ba"] = h.T @ dq, dq.sum(0)
    for t in range(len(iz) - 1, -1, -1):
        maske, ((x, hp, z, r, c), y, a) = iz[t]
        b = dh * maske[:, None]
        if a is not None:
            da = b @ p["Yd"].T * (1 - a * a)
            if kol == "D":
                g["Yd"] += a.T @ b
                g["K"] += y.T @ da
                g["c"] += da.sum(0)
            b = b + da @ p["K"].T
        dz, dc = b * (c - hp) * z * (1 - z), b * z * (1 - c * c)
        dr = (dc @ p["Uh"].T) * hp * r * (1 - r)
        if kol == "C":
            for ad, dd, giren in (("z", dz, hp), ("r", dr, hp), ("h", dc, r * hp)):
                g["W" + ad] += x.T @ dd
                g["U" + ad] += giren.T @ dd
                g["b" + ad] += dd.sum(0)
            np.add.at(g["E"], np.where(maske, dizi[:, t], 0), dz @ p["Wz"].T + dr @ p["Wr"].T + dc @ p["Wh"].T)
        dh = dh * ~maske[:, None] + b * (1 - z) + dz @ p["Uz"].T + dr @ p["Ur"].T + (dc @ p["Uh"].T) * r
    return g


class Adam4:
    def __init__(self, hiz):
        self.hiz, self.t, self.m, self.v = hiz, 0, {}, {}

    def adim(self, p, g):
        self.t += 1
        c = min(1.0, OGREN["kirpma"] / (np.sqrt(sum(float((x * x).sum()) for x in g.values())) + 1e-9))
        for k, x in g.items():
            self.m[k] = .9 * self.m.get(k, 0.0) + .1 * x * c
            self.v[k] = .999 * self.v.get(k, 0.0) + .001 * (x * c) ** 2
            p[k] = p[k] - self.hiz * (self.m[k] / (1 - .9 ** self.t)) / (np.sqrt(self.v[k] / (1 - .999 ** self.t)) + 1e-8)


def yasa4(p0, eski, tohum, dunya, sira, kol, n, karisik=False, ogrenme=True, izle=None):
    """Tek çevrimiçi yaşam. 32'lik blok: gözle, karar ver, sonucu yaşa, sonra 8 küçük güncelleme.
    Güncelleme yalnız kendi son 256 deneyiminden 24 ve bütün kollarda aynı eski 32 kayıttan 8 örnek kullanır."""
    ak, r_kesif, r_tekrar, r_karis = akis(sira, n), rng4(6, sira), rng4(7, sira), rng4(8, sira)
    D = np.full((n, EN_UZUN4), -1, np.int64)
    for L in OGREN["uzunluk"]:
        j = ak[:, 1] == L
        D[j] = doldur(dizi_yap(tohum, ak[j, 0], L, ak[j, 2:]))
    p = yol_ekle(p0) if kol in ("D", "Y") else {k: v.copy() for k, v in p0.items()}
    opt, beden, W, B = Adam4(OGREN["hiz"].get(kol, 0.0)), [ortak.Beden()], OGREN["blok"], {"dizi": [], "uzunluk": [], "eylem": [], "sonuc": []}
    kayit = {"eylem": [], "kesif": [], "sonuc": [], "verilen_sonuc": [], "stok": [], "olum": []}
    Ed = doldur(eski["dizi"])
    for b in range(0, n, W):
        if izle:
            izle(b, p)
        g = Gecit(D[b:b + W], ak[b:b + W, 1] + 3, ak[b:b + W, 2:], dunya)
        h, gorulen = np.zeros((W, p["bz"].size)), []
        while (x := g.gozle()) is not None:                  # öğrenci yalnız o anki işareti ve kendi durumunu kullanır
            gorulen.append(x)
            h = np.where((x >= 0)[:, None], adim4(p, h, np.where(x >= 0, x, 0))[0], h)
        q = h @ p["Va"] + p["ba"]
        u = r_kesif.random((W, 2))                           # eşlenmiş rastgele sayılar: bütün kollarda aynı
        kesif = u[:, 0] < OGREN["kesif"]
        e = np.where(kesif, u[:, 1] < .5, q[:, 1] > q[:, 0]).astype(np.int64)
        olum = []
        s, stok = g.karar(e, beden, olum)
        verilen = s[r_karis.permutation(W)] if karisik else s
        for k, v in (("eylem", e), ("kesif", kesif), ("sonuc", s), ("verilen_sonuc", verilen), ("stok", stok), ("olum", np.array([b + j for j in olum], np.int64))):
            kayit[k].append(np.asarray(v))
        G = np.stack(gorulen, 1)                             # öğrencinin kendi gözlem kaydı
        for k, v in (("dizi", doldur(G)), ("uzunluk", (G >= 0).sum(1)), ("eylem", e), ("sonuc", verilen)):
            B[k] = (B[k] + [v])[-(OGREN["tampon"] // W):]
        if not ogrenme:
            continue
        T, m = {k: np.concatenate(v) for k, v in B.items()}, len(B["dizi"]) * W
        for _ in range(OGREN["guncelleme"]):
            i, j = r_tekrar.integers(0, m, OGREN["yeni"]), r_tekrar.integers(0, len(Ed), OGREN["eski"])
            opt.adim(p, turev4(p, np.r_[T["dizi"][i], Ed[j]], np.r_[T["uzunluk"][i], eski["uzunluk"][j]], np.r_[T["eylem"][i], eski["eylem"][j]],
                               np.r_[T["sonuc"][i], eski["getiri"][j]], kol))
    if izle:
        izle(n, p)
    return p, {k: np.concatenate(v) for k, v in kayit.items()}


# ───────────────────────── 5. DEĞERLENDİRME: GERİ BİLDİRİMSİZ ─────────────────────────
def tara(p, dizi, uzunluk, kip="acik"):
    """Karar farkı (kapı 1 - kapı 0). Ortak önekler bir kez hesaplanır; her dizi sıfır durumdan başlar.
    kip: acik | hep (her adımda geçmişi sil) | ilk (ihtiyaçtan sonra sil) | son_kapali | yalniz_son (düzeltici yolun son işaretteki etkisini ayırır)."""
    cikti = np.zeros(len(dizi))
    yolsuz = {k: v for k, v in p.items() if k not in YOL}
    for n in np.unique(uzunluk):
        i = np.where(uzunluk == n)[0]
        dugum, h = np.zeros(len(i), np.int64), np.zeros((1, p["bz"].size))
        for t in range(n):
            u, dugum = np.unique(dugum * 8 + dizi[i, t], return_inverse=True)
            if kip == "hep" or (kip == "ilk" and t == 1):
                h = np.zeros_like(h)
            son = t == n - 1
            q = yolsuz if (kip == "son_kapali" and son) or (kip == "yalniz_son" and not son) else p
            h = adim4(q, h[u // 8], u % 8)[0]
        f = h @ p["Va"] + p["ba"]
        cikti[i] = (f[:, 1] - f[:, 0])[dugum]
    return cikti


TEMIZ_KOD4 = r"""import sys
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
with np.load(sys.argv[2], allow_pickle=False) as z:
    D, U = z["isaret"].astype(np.int64), z["uzunluk"].astype(np.int64)
s = lambda x: 1.0 / (1.0 + np.exp(-x))
def adim(h, i):
    x = p["E"][i]
    z = s(x @ p["Wz"] + h @ p["Uz"] + p["bz"])
    r = s(x @ p["Wr"] + h @ p["Ur"] + p["br"])
    c = np.tanh(x @ p["Wh"] + (r * h) @ p["Uh"] + p["bh"])
    h = (1 - z) * h + z * c
    return h + np.tanh(h @ p["K"] + p["c"]) @ p["Yd"] if "Yd" in p else h
def kos(kip):
    cikti = np.zeros(len(D))
    for n in np.unique(U):
        i = np.where(U == n)[0]
        d, h = np.zeros(len(i), np.int64), np.zeros((1, p["bz"].size))
        for t in range(n):
            u, d = np.unique(d * 8 + D[i, t], return_inverse=True)
            if kip == "hep" or (kip == "ilk" and t == 1):
                h = np.zeros_like(h)
            h = adim(h[u // 8], u % 8)
        q = h @ p["Va"] + p["ba"]
        cikti[i] = (q[:, 1] - q[:, 0])[d]
    return cikti
sonuc = {k: kos(k) for k in ("acik", "hep", "ilk")}
yasak = sorted(m for m in ("torch", "transformers", "google", "qhm_ortak", "qhm_test004") if m in sys.modules)
sonuc["not"] = np.array("|".join(yasak) + "#" + "|".join(sorted(set(acilan))))
with open(sys.argv[3], "wb") as f:
    np.savez(f, **sonuc)
"""


def temiz_ag(p):
    return npz_bayt({k: p[k] for k in TEMIZ_ANAHTAR + (YOL if "Yd" in p else ())})


def temiz_ag_denetle(b):
    """Pakette yalnız öğrenilmiş parametreler: gömme, GRU, çıkış ve varsa düzeltici yol."""
    p, m = npz_oku(b), OGREN["birim"]
    bicim = {"E": (8, 16), "Va": (48, 2), "ba": (2,)}
    for k in "zrh":
        bicim.update({"W" + k: (16, 48), "U" + k: (48, 48), "b" + k: (48,)})
    if "Yd" in p:
        bicim.update({"K": (48, m), "c": (m,), "Yd": (m, 48)})
    if set(p) != set(bicim) or any(p[k].shape != s or p[k].dtype != np.float64 or not np.isfinite(p[k]).all() for k, s in bicim.items()):
        raise Durdur("Temiz ağ paketinde eksik, izinsiz veya geçersiz alan var.")
    return p


def temiz_kos4(b, D, U, karistir):
    """Yalıtılmış yeni Python süreci: yalnız ağırlık dosyası ve ham işaretler. Etiket, banka, eğitim kaydı yoktur."""
    temiz_ag_denetle(b)
    with tempfile.TemporaryDirectory(prefix="qhm4_temiz_") as d:
        y = [os.path.join(d, a) for a in ("oku.py", "ag.npz", "girdi.npz", "cikti.npz")]
        for yol, v in zip(y, (TEMIZ_KOD4.encode(), b, npz_bayt({"isaret": D[karistir].astype(np.int8), "uzunluk": U[karistir].astype(np.int8)}))):
            Path(yol).write_bytes(v)
        ortam = {k: v for k, v in os.environ.items() if k in ("PATH", "SYSTEMROOT", "LD_LIBRARY_PATH")}
        ortam.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
        s = subprocess.run([sys.executable, "-I", *y], cwd=d, env=ortam, capture_output=True, text=True)
        if s.returncode:
            raise Durdur("Temiz okuyucu açılamadı: " + s.stderr[-400:])
        with np.load(y[3], allow_pickle=False) as z:
            c = {k: z[k] for k in z.files}
        yasak, dosya = str(c.pop("not")).split("#")
        if yasak or set(dosya.split("|")) - set(y[1:]):
            raise Durdur("Temiz okuyucu izinsiz kaynağa dokundu.")
    ters = np.argsort(karistir)
    return {k: v[ters] for k, v in c.items()}


def panel_dogru(T, f, dunya):
    """Puanlayıcı: L -> doğru dizisi. Eski görev kendi kuralıyla."""
    o = {L: (f[T[L]["yer"]] > 0) == (hedef(T[L]["n"], T[L]["i"], T[L]["s"], dunya) == 1) for L in T if isinstance(L, int)}
    o["eski"] = (f[T["eski"]["yer"]] > 0) == (ortak.dogru_kapi(T["eski"]["farkli"], dunya) == 1)
    return o


def ornek_aralik(x, grup, ornekleme):
    """x: örnek başına değer (puan). Aynı önekin bütün devam ve varyantları birlikte yeniden örneklenir."""
    u, j = np.unique(grup, return_inverse=True)
    t, a = np.bincount(j, x), np.bincount(j)
    k = rng4(10, len(u)).integers(0, len(u), (ornekleme, len(u)))
    return [round(float(v), 3) for v in np.quantile(100 * t[k].sum(1) / a[k].sum(1), [.025, .975])]


def karsilastir(a, b, grup, ornekleme):
    """a kolu eksi b kolu; eşlenmiş."""
    return {"fark_puan": round(100 * float(a.mean() - b.mean()), 4), "aralik95": ornek_aralik(a.astype(float) - b, grup, ornekleme), "duzelen": pay(a[~b]), "bozulan": pay(~a[b])}


# ───────────────────────── 6. MÜDAHALE VE TANI (YALNIZ KOPYADA) ─────────────────────────
def durumlar(p, tohum, no, L):
    """Son işaretten hemen önceki durum; satır = ara_no, n, i."""
    v = np.tile(V8[::2], (len(no), 1))
    d = dizi_yap(tohum, np.repeat(no, 4), L, v)[:, :-1]
    return ileri4(p, d, np.full(len(d), L + 2)), v


def okuyucu(X, y):
    mu, sd = X.mean(0), X.std(0)
    f = lambda Z: np.c_[(Z - mu) / np.where(sd > 1e-12, sd, 1.0), np.ones(len(Z))]
    w = ridge(f(X), y, 1e-4)
    return lambda Z: f(Z) @ w


def tani(p, tohum, dunya, olcek):
    """TEST003 sondaları: eğitim öneklerinde öğrenilir, değerlendirme öneklerinde sınanır. Hiçbiri öğrenciye verilmez."""
    b, o, S = bolme(), {}, {}
    for L in (4, 6):
        for g in ("egitim", olcek["grup"]):
            S[L, g] = durumlar(p, tohum, (b[g][:, None] * 4 ** (L - 4) + np.arange(4 ** (L - 4))).ravel(), L)
    ist = lambda v: np.where(v[:, 0] ^ v[:, 1], 1.0, -1.0)
    ok = {L: okuyucu(S[L, "egitim"][0], ist(S[L, "egitim"][1])) for L in (4, 6)}
    dene = lambda k, L: pay((ok[k](S[L, olcek["grup"]][0]) > 0) == (ist(S[L, olcek["grup"]][1]) > 0))
    o["p_4"], o["p_6"], o["p_4ten_6ya"], o["p_6dan_4e"] = dene(4, 4), dene(6, 6), dene(4, 6), dene(6, 4)
    X, Y, _ = ortak.isaretler(tohum)

    def sonra(g):
        h, v = S[6, g]
        return np.concatenate([adim4(p, h, np.full(len(h), a))[0] for a in (X, Y)]), np.concatenate([hedef(v[:, 0], v[:, 1], s, dunya) for s in (0, 1)])
    (H, y), (H2, y2) = sonra("egitim"), sonra(olcek["grup"])
    o["eylem_6_dogrusal"], q = pay((okuyucu(H, y * 2.0 - 1)(H2) > 0) == (y2 == 1)), H2 @ p["Va"] + p["ba"]
    o["eylem_6_ag"] = pay((q[:, 1] > q[:, 0]) == (y2 == 1))
    a, c = S[4, olcek["grup"]][0], S[6, olcek["grup"]][0]
    o["durum_kaymasi"] = round(float(np.linalg.norm(c - np.repeat(a.reshape(-1, 4, a.shape[1]), 16, 0).reshape(c.shape), axis=1).mean() / np.linalg.norm(a - a.mean(0), axis=1).mean()), 6)
    return o


def dis_donusum(p, tohum, dunya, olcek):
    """R: TEST003'ün dış 6>4 dönüşümü, aynı bölmeyle yeniden. Eşlenmiş kısa durumları görür; yalnız referanstır, hiçbir kola veri geçmez."""
    b, k = bolme(), {}
    for g in ("egitim", olcek["grup"]):
        no = (b[g][:, None] * 16 + np.arange(16)).ravel()
        h6, v = durumlar(p, tohum, no, 6)
        h4 = durumlar(p, tohum, b[g], 4)[0].reshape(-1, 4, h6.shape[1])
        k[g] = (h6, np.repeat(h4, 16, 0).reshape(h6.shape), v)
    h = okuyucu(k["egitim"][0], k["egitim"][1])(k[olcek["grup"]][0])
    X, Y, _ = ortak.isaretler(tohum)
    v, d = k[olcek["grup"]][2], []
    for s, a in enumerate((X, Y)):
        q = adim4(p, h, np.full(len(h), a))[0] @ p["Va"] + p["ba"]
        d.append((q[:, 1] > q[:, 0]) == (hedef(v[:, 0], v[:, 1], s, dunya) == 1))
    return pay(np.concatenate(d))


def mudahaleler(P, D, U, T, dunya):
    """Kapatma, ilk haline döndürme, geri yükleme ve gövde/çıkış çaprazları."""
    say = lambda p, kip="acik": {str(L): pay(v) for L, v in panel_dogru(T, tara(p, D, U, kip), dunya).items() if L in (4, 6, 7, 8, "eski")}
    f = {k: tara(P[k], D, U) for k in ("A", "D", "Y")}
    A, o, n = P["A"], {}, {}
    yolsuz = lambda p: {k: v for k, v in p.items() if k not in YOL}
    ilk = yol_ekle(A)
    n["ogrenmesiz_yapi_ebeveynle_ayni"] = bool(np.array_equal(tara(ilk, D, U), f["A"]))
    for k in ("D", "Y"):
        n[k + "_yol_kapali_ebeveynle_ayni"] = bool(np.array_equal(tara(yolsuz(P[k]), D, U), f["A"]))
        n[k + "_yol_ilk_hali_ebeveynle_ayni"] = bool(np.array_equal(tara({**P[k], **{a: ilk[a] for a in YOL}}, D, U), f["A"]))
        n[k + "_geri_yukleme_ayni"] = bool(np.array_equal(tara({**yolsuz(P[k]), **{a: P[k][a] for a in YOL}}, D, U), f[k]))
        n[k + "_eski_agirliklar_degismedi"] = all(np.array_equal(P[k][a], A[a]) for a in TEMIZ_ANAHTAR)
        o[k + "_son_isarette_kapali"], o[k + "_yalniz_son_isarette_acik"] = say(P[k], "son_kapali"), say(P[k], "yalniz_son")
    n["B_govde_degismedi"] = all(np.array_equal(P["B"][a], A[a]) for a in GOVDE)
    o["C_govde_eski_cikis"] = say({**P["C"], "Va": A["Va"], "ba": A["ba"]})
    o["eski_govde_C_cikis"] = say({**A, "Va": P["C"]["Va"], "ba": P["C"]["ba"]})
    o["B_eski_cikis"] = say({**P["B"], "Va": A["Va"], "ba": A["ba"]})
    return {"denetim": n, "kosul": o}


# ───────────────────────── 7. BİR BİRİM: BİR AĞ, BİR DENEYİM SIRASI ─────────────────────────
def egri_olc(p, D, U, T, dunya):
    f, o = np.zeros(len(D)), {}
    i = np.concatenate([np.arange(T[a]["yer"].start, T[a]["yer"].stop) for a in (4, 6, "eski")])
    f[i] = tara(p, D[i], U[i])
    d = panel_dogru(T, f, dunya)
    v = d[6].reshape(-1, 8)
    return {"4": pay(d[4]), "6": pay(d[6]), "eski": pay(d["eski"]), "ihtiyac_cift6": pay(v[:, :4] & v[:, 4:])}


def cevrimici_ozet(k):
    n = len(k["sonuc"])
    return {"karar": n, "sonuc_arti": pay(k["sonuc"] > 0), "kesif": int(k["kesif"].sum()), "olum_ve_sifirlama": len(k["olum"]),
            "kapi1": pay(k["eylem"] == 1), "dilim128": [pay(k["sonuc"][i:i + 128] > 0) for i in range(0, n, 128)],
            "verilen_arti": pay(k["verilen_sonuc"] > 0), "bagi_bozulan": pay(k["verilen_sonuc"] != k["sonuc"])}


def birim_olc(p0, eski_yasam, tohum, dunya, sira, olcek):
    """Bütün kolları eğitir ve ölçer. Kontrol noktası veya mimari seçimi yapılmaz; ölçülen her zaman son ağdır."""
    once, n = ag_ozeti(p0), olcek["deneyim"]
    p0 = {k: p0[k] for k in TEMIZ_ANAHTAR}
    eski = ortak.eski_banka(eski_yasam, tohum)
    D, U, T = panel_dizileri(tohum, olcek)
    gizli = {tuple(x) for x in ortak.panel(tohum)[0]["sinama"].tolist()}
    if any(tuple(x[:5]) in gizli for x in eski["dizi"].tolist()):
        raise Durdur("Eski kayıt kapalı görev dizisi içeriyor.")
    P, yasam, egri, sure, ag_b = {"A": p0}, {}, {}, {}, {}
    for kol in KOLLAR + tuple(KARISIK):
        asil, e, t0 = KARISIK.get(kol, kol), [], time.process_time()
        olcum_s = [0.0]

        def izle(b, p):
            if b in NOKTA or b == n:
                z = time.process_time()
                e.append({"deneyim": b, **egri_olc(p, D, U, T, dunya)})
                olcum_s[0] += time.process_time() - z
        P[kol], yasam[kol] = yasa4(p0, eski, tohum, dunya, sira, asil, n, kol in KARISIK, True, izle if kol in KOLLAR + ("F",) else None)
        sure[kol], egri[kol] = round(time.process_time() - t0 - olcum_s[0], 3), e
    P["E"], yasam["E"] = yasa4(p0, eski, tohum, dunya, sira, "D", n, ogrenme=False)
    if ag_ozeti(p0) != once:
        raise Durdur("Eğitim ana ebeveyni değiştirdi.")
    kr = rng4(11, sira).permutation(len(D))
    f, dog, yas, o, bit, orn = {}, {}, {}, {"kol": {}}, {}, olcek["ornekleme"]
    ic = {}
    for kol in HEPSI:
        b = temiz_ag(P[kol])
        ag_b[kol] = b
        f[kol], ic[kol] = temiz_kos4(b, D, U, kr), tara(P[kol], D, U)
        dog[kol] = panel_dogru(T, f[kol]["acik"], dunya)     # ana ölçüm temiz süreçten gelir
        yas[kol] = ortak.yasamlar((f[kol]["acik"][T["yasam"]["yer"]] > 0).astype(int), T["yasam"]["varyant"], dunya)
        bit[kol] = np.packbits(np.concatenate([dog[kol][a] for a in (2, 3, 4, 5, 6, 7, 8, "eski")]))
    grup = {L: T[L]["ara"] // 4 ** max(L - 4, 0) for L in T if isinstance(L, int)}
    for kol in HEPSI:
        F = f[kol]
        k = {"olcum": {str(L): olcumler({**{a: T[L][a] for a in ("ara", "n", "i", "s")}, "marj": F["acik"][T[L]["yer"]]}, dunya) for L in grup}}
        k["eski"] = {"dogru": pay(dog[kol]["eski"]), "yanlis": [{"no": int(j), "isaretler": D[T["eski"]["yer"]][j, :5].tolist()} for j in np.where(~dog[kol]["eski"])[0]]}
        k["temiz"] = {"karar_ayni": bool(np.array_equal(F["acik"] > 0, ic[kol] > 0)), "en_buyuk_fark": float(np.abs(F["acik"] - ic[kol]).max()), "karar": len(D),
                      "gecmis_hep_silinince_6": pay(panel_dogru(T, F["hep"], dunya)[6]), "ihtiyac_silinince_6": pay(panel_dogru(T, F["ilk"], dunya)[6]), "ag_sha256": sha(ag_b[kol])}
        y = yas[kol]
        k["yasam"] = {**ortak.yasam_ozeti(y), "gecilen_bolum": y["gecilen"].tolist()}
        if kol != "A":
            x = y["gecilen"].astype(float) - yas["A"]["gecilen"]
            i = rng4(12).integers(0, len(x), (orn, len(x)))
            k["yasam"]["fark_A"] = {"gecilen": round(float(x.mean()), 4), "aralik95": [round(float(v), 3) for v in np.quantile(x[i].mean(1), [.025, .975])]}
            k["fark_A"] = {str(L): karsilastir(dog[kol][L], dog["A"][L], grup[L], orn) for L in grup}
            k["cevrimici"], k["egitim_cpu_s"], k["egri"] = cevrimici_ozet(yasam[kol]), sure[kol], egri[kol]
            k["ogrenen_sayi"] = int(sum(P[kol][a].size for a in OGRENEN[KARISIK.get(kol, kol)]))
        o["kol"][kol] = k
    o["E"] = {"cevrimici": cevrimici_ozet(yasam["E"]), "ebeveynle_ayni_karar": bool(np.array_equal(tara(P["E"], D, U), ic["A"]))}
    cift = [(a, b) for a in ("D", "Y") for b in ("B", "C")] + [("Y", "D"), ("C", "B")] + [(v, k) for k, v in KARISIK.items()]
    o["kiyas"] = {"%s-%s" % c: {str(L): karsilastir(dog[c[0]][L], dog[c[1]][L], grup[L], orn) for L in (4, 5, 6, 7, 8)} for c in cift}
    o["mudahale"] = mudahaleler(P, D, U, T, dunya)
    o["tani"] = {k: tani(P[k], tohum, dunya, olcek) for k in ("A", "C", "D", "Y")}
    o["R_dis_donusum_6"] = dis_donusum(p0, tohum, dunya, olcek)
    # iki kapıda eylem x sonuç çarpımı doğru kapıyı verir; bu yüzden gerçek sonuçlu kolların öğrenme sinyali aynıdır
    yon = {k: np.where(yasam[k]["eylem"] == 1, 1, -1) * yasam[k]["verilen_sonuc"] for k in yasam}
    o["sinyaller"] = {"ogretmen_etiketi": 0, "ozdenetim": 0, "gercek_sonuc": n, "gecmis_tekrari": n // OGREN["blok"] * OGREN["guncelleme"] * OGREN["yeni"],
                      "eski_gorev_tekrari": n // OGREN["blok"] * OGREN["guncelleme"] * OGREN["eski"], "eski_gorev_ayri_kayit": len(eski["eylem"]),
                      "guncelleme": n // OGREN["blok"] * OGREN["guncelleme"], "sinyal_kollarda_ayni": all(np.array_equal(yon[k], yon["C"]) for k in KOLLAR + ("E",)),
                      "yon_tutarliligi": {k: pay(yon[k] == yon["C"]) for k in KARISIK}}
    ad = "%s_%s_S%d" % (tohum, dunya, sira)
    d = {"birimler/%s.json" % ad: guzel(o), "ozel/dogru_bitleri_%s.npz" % ad: npz_bayt(bit),
         "ozel/yasam_kaydi_%s.npz" % ad: npz_bayt({"%s_%s" % (k, a): v.astype(np.int16) for k, z in yasam.items() for a, v in z.items()})}
    d.update({"temiz_ag/%s_%s.npz" % (ad, k): ag_b[k] for k in KOLLAR})
    return d


def birim_calis(is_dizini, ad):
    """Ayrı süreç: yalnız doğrulanmış girdi kopyasını okur, çıktıyı geçici klasöre yazar. Drive'ı görmez."""
    y = Path(is_dizini)
    ayar = json.loads((y / "ayar.json").read_text("utf-8"))
    t, d, s = ad.split("_")
    p, e = npz_oku((y / ("ag_%s_%s.npz" % (t, d))).read_bytes()), npz_oku((y / ("eski_%s_%s.npz" % (t, d))).read_bytes())
    b = io.BytesIO()
    np.savez(b, **{k: np.frombuffer(v, np.uint8) for k, v in birim_olc(p, e, int(t), d, int(s[1:]), ayar).items()})
    ortak.guvenli_yaz(y / (ad + ".cikti"), b.getvalue(), True)


# ───────────────────────── 8. ÖNCEDEN SABİT KARAR KURALLARI ─────────────────────────
def basari_deneyimi(egri):
    """6 arada en az %80 ve ihtiyaç çiftinde en az %70'e ilk kez ulaşılan ve sonraki bütün noktalarda korunan deneyim sayısı."""
    ok, son = [yuzde(e["6"]) >= KURAL["temiz6"] and yuzde(e["ihtiyac_cift6"]) >= KURAL["ihtiyac_cift"] for e in egri], None
    for e, v in list(zip(egri, ok))[::-1]:
        if not v:
            break
        son = e["deneyim"]
    return son


def hukumler4(B):
    """B: birim adı -> birim JSON. Her öğrenen kol için beş ayrı hüküm; sayılar DENEY_PLANI.md'deki eşiklerle karşılaştırılır."""
    odak, H = ["%s_S%d" % (ODAK, s) for s in SIRALAR], {}
    tam = all("%s_%s_S%d" % (t, d, s) in B for t in TOHUMLAR for d in DUNYALAR for s in SIRALAR)
    a6 = lambda k, u, L="6": yuzde(B[u]["kol"][k]["olcum"][L]["dogru"])
    for kol in KOLLAR:
        h = H[kol] = {}
        if not tam:
            h.update({x: {"hukum": "BELIRSIZ", "neden": "Eksik birim var."} for x in ("kazanim", "sonuc_katkisi", "ek_deger", "koruma", "uzunluk")})
            continue
        temiz = all(z["kol"][kol]["temiz"]["karar_ayni"] for z in B.values())
        q = [{"temiz6": a6(kol, u), "artis": a6(kol, u) - a6("A", u), "cift": yuzde(B[u]["kol"][kol]["olcum"]["6"]["cift_ihtiyac"]["ikisi_de_dogru"])} for u in odak]
        ok = all(x["temiz6"] >= KURAL["temiz6"] and x["artis"] >= KURAL["artis"] and x["cift"] >= KURAL["ihtiyac_cift"] for x in q)
        h["kazanim"] = {"hukum": "GECERSIZ" if not temiz else "GECTI" if ok else "GECMEDI", "siralar": q, "temiz_acilis_ayni": temiz}
        es = {v: k for k, v in KARISIK.items()}[kol]
        f = [a6(kol, u) - a6(es, u) for u in odak]
        h["sonuc_katkisi"] = {"hukum": "GECTI" if all(x >= KURAL["karisik_fark"] for x in f) else "GECMEDI", "fark": f, "karisik_eksi_A": [a6(es, u) - a6("A", u) for u in odak]}
        if kol in ("D", "Y"):
            e = [a6(kol, u) - max(a6("B", u), a6("C", u)) for u in odak]
            n = [{k: basari_deneyimi(B[u]["kol"][k]["egri"]) for k in ("B", "C", kol)} for u in odak]
            az = all(x[kol] is not None and all(x[k] is None or x[kol] <= KURAL["az_deneyim_orani"] * x[k] for k in "BC") for x in n)
            h["ek_deger"] = {"hukum": "GECTI" if all(x >= KURAL["ek_puan"] for x in e) else "AZ_DENEYIM" if az else "GECMEDI", "fark": e, "basari_deneyimi": n}
        else:
            h["ek_deger"] = {"hukum": "UYGULANMAZ", "neden": "B ve C karşılaştırma tabanıdır."}
        kotu = []
        for u, z in B.items():
            k = z["kol"][kol]
            if k["eski"]["dogru"][0] < KURAL["eski_en_az"]:
                kotu.append("%s eski görev %d/64" % (u, k["eski"]["dogru"][0]))
            for L in ("4", "6"):
                x = a6(kol, u, L) - a6("A", u, L)
                if x < -KURAL["kayip_en_cok"] and (L == "4" or not u.startswith(ODAK)):
                    kotu.append("%s %s ara %.1f puan" % (u, L, x))
        h["koruma"] = {"hukum": "GECMEDI" if kotu else "GECTI", "ihlaller": kotu, "eski_en_dusuk": min(z["kol"][kol]["eski"]["dogru"][0] for z in B.values()),
                       "en_buyuk_kayip": round(min(a6(kol, u, L) - a6("A", u, L) for u in B for L in ("4", "6")), 4),
                       "iki_uc_ara_en_buyuk_kayip": round(min(a6(kol, u, L) - a6("A", u, L) for u in B for L in ("2", "3")), 4)}
        g = {L: [a6(kol, u, L) - a6("A", u, L) for u in odak] for L in ("7", "8")}
        h["uzunluk"] = {"hukum": "GECTI" if all(x >= KURAL["uzak_artis"] for v in g.values() for x in v) else "GECMEDI", "artis": g}
        y = [B[u]["kol"][kol]["yasam"]["fark_A"] for u in B]
        h["yasam"] = {"odak": [B[u]["kol"][kol]["yasam"]["fark_A"] for u in odak], "kotulesen": [u for u, x in zip(B, y) if x["aralik95"][1] < 0], "iyilesen": [u for u, x in zip(B, y) if x["aralik95"][0] > 0]}
    return H


# ───────────────────────── 9. SALT OKUNUR KAYNAKLAR ─────────────────────────
class Kaynak:
    """Bitmiş bir gerçek koşu. Yalnız okur; her dosya TAMAM.json özetiyle doğrulanır."""

    def __init__(self, ad, klasor, tamam_sha):
        self.ad, self.d, self.tamam_sha = ad, Path(klasor), tamam_sha
        y = self.d / "TAMAM.json"
        if not y.is_file():
            raise Durdur("%s gerçek koşusu bulunamadı. Yerine başka koşu veya ağ konmadı." % ad)
        b = y.read_bytes()
        if sha(b) != tamam_sha:
            raise Durdur("%s TAMAM.json özeti beklenenden farklı; kaynak kullanılmadı." % ad)
        self.ozet, self.okunan = json.loads(b)["dosyalar"], {}

    def oku(self, ad):
        y = self.d / ad
        if ad not in self.ozet or not y.is_file():
            raise Durdur("%s kaynağında dosya eksik: %s" % (self.ad, ad))
        b = y.read_bytes()
        if sha(b) != self.ozet[ad]:
            raise Durdur("%s kaynak dosyasının özeti uyuşmuyor: %s" % (self.ad, ad))
        self.okunan[ad] = self.ozet[ad]
        return b

    def yeniden_denetle(self):
        if sha((self.d / "TAMAM.json").read_bytes()) != self.tamam_sha or any(sha((self.d / a).read_bytes()) != o for a, o in self.okunan.items()):
            raise Durdur("%s kaynağı koşu sırasında değişmiş; sonuç mühürlenmedi." % self.ad)


def kaynak_yolu(kok, no):
    return Path(kok).joinpath(*(("TEST002", "gercek", T2_DENEY, T2_KOSU) if no == 2 else ("TEST003", "gercek", T3_DENEY, T3_KOSU)))


def kod_parcalari(metin):
    """Üst düzey tanımlar: ad -> kaynak metni özeti. ortak_uret.py ile aynı kesim."""
    s, o = metin.splitlines(True), {}
    for d in ast.parse(metin).body:
        ad = [d.name] if isinstance(d, (ast.FunctionDef, ast.ClassDef)) else [x.id for h in d.targets for x in ast.walk(h) if isinstance(x, ast.Name)] if isinstance(d, ast.Assign) else []
        for a in ad:
            o[a] = sha(("".join(s[d.lineno - 1:d.end_lineno]).rstrip("\n") + "\n").encode())
    return o


def kod_denetle(k2, k3):
    """Paketteki ortak parçalar, arşivde mühürlü özgün kodla harfi harfine aynı mı? Arşivdeki kod çalıştırılmaz."""
    o, burada = {}, kod_parcalari(Path(ortak.__file__).read_text("utf-8"))
    for dosya, k in ortak.KAYNAK.items():
        b = (k3 if "TEST003" in dosya else k2).oku("kod/" + dosya)
        p = kod_parcalari(b.decode("utf-8"))
        fark = [a for a, h in k["parca"].items() if p.get(a) != h or burada.get(a) != h]
        if sha(b) != k["dosya"] or fark:
            raise Durdur("Ortak kod arşivdeki özgün kodla aynı değil: %s %s" % (dosya, fark))
        o[dosya] = {"sha256": sha(b), "alinan_parca": len(k["parca"])}
    return o


def baslangic_denetimi4(k2, t3):
    """Altı ağın başlangıç sayıları TEST002 raporu ve TEST003 sayısal kaydıyla birebir aynı olmalı."""
    n, o, eski = [], {"uzun_ortak": {}, "ag": {}}, 0
    for t in TOHUMLAR:
        P, k = ortak.paneller(t), {}
        for d in DUNYALAR:
            ad = "%s_%s" % (t, d)
            p = temiz_ag_denetle(k2.oku("temiz_ag/%s_YENI_AG.npz" % ad))
            dog = lambda a: (tara(p, P[a]["dizi"], P[a]["uzunluk"]) > 0) == ortak.dogru_vektor(P, a, d)
            k[d], e = dog("uzun"), int(dog("eski").sum())
            eski += e
            ag = ortak.Ag(ortak.t2, p, t)
            S, m = ag.agac(6), {}
            for L in (2, 3, 4, 5, 6):
                m[str(L)] = olcumler(ortak.tablo_kur(ag, S, L), d)["dogru"]
                if m[str(L)] != t3["aglar"][ad]["olcum"][str(L)]["dogru"]:
                    n.append("%s, %d ara: %s, TEST003 kaydı %s" % (ad, L, m[str(L)], t3["aglar"][ad]["olcum"][str(L)]["dogru"]))
            o["ag"][ad] = {"dogru": m, "eski": [e, 64]}
        o["uzun_ortak"][str(t)] = pay(k["A"] & k["B"])
        if o["uzun_ortak"][str(t)][0] != BEKLENEN["uzun_ortak"][t]:
            n.append("%s uzun panel ortak doğru %d, beklenen %d" % (t, o["uzun_ortak"][str(t)][0], BEKLENEN["uzun_ortak"][t]))
    o["eski"] = [eski, 128 * len(TOHUMLAR)]
    if eski != BEKLENEN["eski"]:
        n.append("eski görev %d, beklenen %d" % (eski, BEKLENEN["eski"]))
    for L, x in BEKLENEN["odak"].items():
        if o["ag"][ODAK]["dogru"][L][0] != x:
            n.append("%s %s ara: %d, beklenen %d" % (ODAK, L, o["ag"][ODAK]["dogru"][L][0], x))
    o["uyusmazlik"] = n
    return o


# ───────────────────────── 10. KAYIT ─────────────────────────
class Kosu4(ortak.Kosu):
    """TEST001'in doğrulayarak yazan kayıt sınıfı; bitiş denetimi TEST004 dosyalarına bakar."""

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


def kimlikler4(olcek):
    """Deney kimliği kod, plan ve kaynaklardan; koşu kimliği ayrıca ortamdan türer. Saat ve E/H girmez."""
    d = sha(guzel({"kod": sha(Path(__file__).read_bytes()), "ortak": sha(Path(ortak.__file__).read_bytes()), "plan": sha(PLAN_METNI.encode()), "kaynak": [T2_TAMAM, T3_TAMAM],
                   "tohumlar": list(TOHUMLAR), "siralar": list(SIRALAR), "olcek": olcek, "ogren": OGREN, "kural": KURAL, "sema": SEMA}))[:16]
    return d, "K0001-" + sha(guzel({"deney": d, **ortak.ortam_ozeti()}))[:8]


def birimleri_calistir(adlar, is_dizini, bitti, isci):
    """Birimler ayrı süreçlerde koşar; biten birim hemen kaydedilir. Kesilirse yalnız kaydedilmemiş birim baştan yapılır."""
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


# ───────────────────────── 11. TABLOLAR VE EĞRİ ─────────────────────────
def csv_bayt(baslik, satirlar):
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(baslik)
    w.writerows(satirlar)
    return ("\ufeff" + b.getvalue()).encode("utf-8")


def tablolar4(s):
    y = lambda p: round(yuzde(p), 4) if p[1] else ""
    d, c, f, e, ya, m, t, cv, h = [], [], [], [], [], [], [], [], []
    for u, z in s["birimler"].items():
        k0 = u.rsplit("_S", 1)
        for kol, k in z["kol"].items():
            a = [*k0, kol]
            for L, x in k["olcum"].items():
                fa = k.get("fark_A", {}).get(L)
                d.append(a + [L, *x["dogru"], y(x["dogru"]), x["dengeli_yuzde"], x["marj_dogru_yon"], x["log_kaybi"], y(x["son_kopyalama"])] +
                         ([fa["fark_puan"], *fa["aralik95"], *fa["duzelen"], *fa["bozulan"]] if fa else [""] * 7))
                for q in ("ihtiyac", "ilk", "son", "ihtiyac_ve_ilk"):
                    v = x["cift_" + q]
                    c.append(a + [L, q, *v["karar_degisen"], y(v["karar_degisen"]), *v["ikisi_de_dogru"], y(v["ikisi_de_dogru"]), v["marj_farki"]])
            v = k["yasam"]
            ya.append(a + [v["gecilen"], v["tamamlama"], v["dusuk_orani"], v["su_tukenen"], v["besin_tukenen"]] + ([v["fark_A"]["gecilen"], *v["fark_A"]["aralik95"]] if "fark_A" in v else [""] * 3))
            h += [a + [x["no"], " ".join(map(str, x["isaretler"]))] for x in k["eski"]["yanlis"]]
            for x in k.get("egri", []):
                e.append(a + [x["deneyim"], y(x["4"]), *x["6"], y(x["6"]), y(x["ihtiyac_cift6"]), x["eski"][0]])
            if "cevrimici" in k:
                v = k["cevrimici"]
                cv.append(a + [v["karar"], *v["sonuc_arti"], v["kesif"], v["olum_ve_sifirlama"], v["kapi1"][0], *v["verilen_arti"], v["bagi_bozulan"][0], k["egitim_cpu_s"], k["ogrenen_sayi"]] + [y(x) for x in v["dilim128"]])
        v = z["E"]["cevrimici"]
        cv.append([*k0, "E", v["karar"], *v["sonuc_arti"], v["kesif"], v["olum_ve_sifirlama"], v["kapi1"][0], *v["verilen_arti"], 0, 0, 0] + [y(x) for x in v["dilim128"]])
        f += [[*k0, q, L, x["fark_puan"], *x["aralik95"], *x["duzelen"], *x["bozulan"]] for q, r in z["kiyas"].items() for L, x in r.items()]
        m += [[*k0, q, L, *x, y(x)] for q, r in z["mudahale"]["kosul"].items() for L, x in r.items()]
        t += [[*k0, kol, q, *x, y(x)] if isinstance(x, list) else [*k0, kol, q, "", "", x] for kol, r in z["tani"].items() for q, x in r.items()]
    b = ["ag", "sira", "kol"]
    n = max([len(x) for x in cv] + [0]) - 14
    return {
        "dogruluk.csv": csv_bayt(b + ["ara", "dogru", "toplam", "yuzde", "dengeli_yuzde", "dogru_yonlu_marj", "log_kaybi", "son_isareti_kopyalama", "A_farki_puan", "alt95", "ust95", "duzelen", "A_yanlis", "bozulan", "A_dogru"], d),
        "ciftler.csv": csv_bayt(b + ["ara", "cevrilen", "karar_degisen", "cift", "yuzde", "ikisi_de_dogru", "cift2", "yuzde2", "marj_farki"], c),
        "kol_karsilastirma.csv": csv_bayt(["ag", "sira", "kiyas", "ara", "fark_puan", "alt95", "ust95", "duzelen", "taban_yanlis", "bozulan", "taban_dogru"], f),
        "gelisim_egrisi.csv": csv_bayt(b + ["deneyim", "ara4_yuzde", "ara6_dogru", "ara6_toplam", "ara6_yuzde", "ara6_ihtiyac_cifti_yuzde", "eski_dogru_64"], e),
        "yasam.csv": csv_bayt(b + ["gecilen", "tamamlama", "dusuk_stok_orani", "su_tukenen", "besin_tukenen", "A_farki", "alt95", "ust95"], ya),
        "mudahale.csv": csv_bayt(["ag", "sira", "kosul", "ara", "dogru", "toplam", "yuzde"], m),
        "tani.csv": csv_bayt(b + ["okunan", "dogru", "toplam", "deger"], t),
        "cevrimici.csv": csv_bayt(b + ["karar", "sonuc_arti", "toplam", "kesif", "olum_sifirlama", "kapi1", "verilen_arti", "toplam2", "bagi_bozulan", "egitim_cpu_s", "ogrenen_sayi"] + ["dilim%d" % (i + 1) for i in range(n)], cv),
        "eski_hatalar.csv": csv_bayt(b + ["ornek_no", "isaretler"], h)}


def egri_svg(s):
    """Odak ağda 6 aralı ayrılmış panel. Her kol ayrı çerçeve; iki çizgi iki deneyim sırası."""
    R, G, Y0, YU = ("#257de0", "%s"), 190, 74, 150
    renk = ("#257de0", "#f47230")
    z = {k: [s["birimler"]["%s_S%d" % (ODAK, a)]["kol"][k]["egri"] for a in SIRALAR] for k in KOLLAR}
    x = [e["deneyim"] for e in z["B"][0]]
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 290" font-family="system-ui,sans-serif" font-size="11" fill="#666666">', '<rect width="860" height="290" fill="#ffffff"/>',
         '<text x="40" y="24" font-size="15" font-weight="600" fill="#191919">1013-B, 6 ara işaret: deneyim arttıkça doğruluk (%)</text>']
    for a, c in enumerate(renk):
        o.append('<path d="M%d 44h18" stroke="%s" stroke-width="2"/><text x="%d" y="48">%d. deneyim sırası</text>' % (40 + 130 * a, c, 64 + 130 * a, a + 1))
    for j, k in enumerate(KOLLAR):
        x0 = 40 + j * 205
        px, py = lambda i: x0 + 8 + i * (G - 16) / max(len(x) - 1, 1), lambda v: Y0 + YU * (1 - v / 100) + 16
        o.append('<text x="%d" y="%d" font-size="12" font-weight="600" fill="#191919">%s</text>' % (x0, Y0, KOL_ADI[k]))
        for v in (0, 50, 100):
            o.append('<path d="M%d %.1fh%d" stroke="#e7e7e7"/>' % (x0, py(v), G))
            if j == 0:
                o.append('<text x="%d" y="%.1f" text-anchor="end">%d</text>' % (x0 - 6, py(v) + 4, v))
        o.append('<path d="M%d %.1fh%d" stroke="#666666" stroke-width="1.5" stroke-dasharray="6 4"/>' % (x0, py(KURAL["temiz6"]), G))
        if j == 0:
            o.append('<text x="%d" y="%.1f" text-anchor="end">%d</text>' % (x0 - 6, py(KURAL["temiz6"]) + 4, KURAL["temiz6"]))
        for i, v in enumerate(x):
            o.append('<text x="%.1f" y="%d" text-anchor="middle" font-size="10">%d</text>' % (px(i), Y0 + YU + 34, v))
        for a, c in enumerate(renk):
            n = [(px(i), py(yuzde(e["6"])), e) for i, e in enumerate(z[k][a])]
            o.append('<polyline fill="none" stroke="%s" stroke-width="2" stroke-linejoin="round" points="%s"/>' % (c, " ".join("%.1f,%.1f" % q[:2] for q in n)))
            o += ['<circle cx="%.1f" cy="%.1f" r="4" fill="%s" stroke="#ffffff" stroke-width="2"><title>%d. sıra, %d deneyim: %%%s</title></circle>' % (q[0], q[1], c, a + 1, q[2]["deneyim"], tr(yuzde(q[2]["6"]))) for q in n]
    o.append('<text x="40" y="280">Yatay eksen: gerçek deneyim sayısı (eşit aralıklı noktalar). Kesik çizgi: önceden konan %80 ölçütü. Çakışan çizgiler üst üste görünür. Sayılar: tablolar/gelisim_egrisi.csv</text></svg>')
    return ("\n".join(o) + "\n").encode("utf-8")


# ───────────────────────── 12. RAPOR ─────────────────────────
def tr(x, n=1):
    return ("%.*f" % (n, round(x, n) + 0.0)).replace(".", ",")


def pp(p, n=1):
    return "%%%s (%d/%d)" % (tr(yuzde(p), n), *p) if p[1] else "yok (0/0)"


HUKUM_ADI = {"GECTI": "ölçüt karşılandı", "GECMEDI": "ölçüt karşılanmadı", "AZ_DENEYIM": "daha az deneyimle aynı başarı", "UYGULANMAZ": "uygulanmaz (taban)", "BELIRSIZ": "BELİRSİZ", "GECERSIZ": "GEÇERSİZ"}


def bes_cevap(s):
    """İlk sayfanın beş yanıtı. Yalnız önceden sabit hükümlerden ve sayılardan üretilir."""
    B, H = s["birimler"], s["hukumler"]
    o = [B["%s_S%d" % (ODAK, a)] for a in SIRALAR]
    v = lambda k, L="6": " ve ".join("%" + tr(yuzde(z["kol"][k]["olcum"][L]["dogru"])) for z in o)
    g = lambda k, x: H[k][x]["hukum"] == "GECTI"
    gecen, kisa = [k for k in KOLLAR if g(k, "kazanim")], lambda L: ", ".join(KOL_ADI[k] for k in L) or "hiçbiri"
    c = {}
    nedensel = [k for k in gecen if g(k, "sonuc_katkisi")]
    c[1] = ["%s 1013-B'de, 6 arada, temiz açılışta: donuk ebeveyn %s; %s (iki deneyim sırası)." % (
        "Evet, bu görevin sınırları içinde." if nedensel else "Ölçütler bunu göstermedi." if not gecen else "Doğruluk arttı, ama kazanım gerçek sonuca bağlanamadı.", v("A"), "; ".join("%s %s" % (KOL_ADI[k][0], v(k)) for k in KOLLAR)),
        "Sonucu blok içinde karıştırılan eşler: " + "; ".join("%s %s" % (KOL_ADI[k].split()[0], v(k)) for k in KARISIK) + ". Ölçütü karşılayanlar: kazanım %s; sonuç geri bildirimi %s." % (kisa(gecen), kisa([k for k in KOLLAR if g(k, "sonuc_katkisi")])),
        "Sınır: iki kapı var ve sonuç kesin. Yapılan eylem ile sonucu birlikte doğru kapıyı ele verir; bu, etiketle öğrenmeye bilgi bakımından eşdeğerdir."]
    if not g("B", "kazanim"):
        b = "Yalnız çıkışı güncellemek (B) kazanım ölçütünü karşılamadı: %s." % v("B")
    else:
        fark = [yuzde(z["kol"]["C"]["olcum"]["6"]["dogru"]) - yuzde(z["kol"]["B"]["olcum"]["6"]["dogru"]) for z in o]
        b = "Yalnız çıkışı güncellemek (B) 6 arada ölçütü karşıladı (%s; C'den farkı %s puan). Koruma: %s, görülmeyen uzunluk: %s." % (
            v("B"), " ve ".join(tr(-x) for x in fark), HUKUM_ADI[H["B"]["koruma"]["hukum"]], HUKUM_ADI[H["B"]["uzunluk"]["hukum"]])
    m = [z["mudahale"]["kosul"] for z in o]
    q = lambda k: " ve ".join("%" + tr(yuzde(x[k]["6"])) for x in m)
    c[2] = [b, "D'de yalnız %d sayılık geri besleme yolu öğrenir; yol kapatılınca kararlar ebeveyninkiyle %s. Yol yalnız son işarette kapatılınca %s, yalnız son işarette açık bırakılınca %s." % (
        o[0]["kol"]["D"]["ogrenen_sayi"], "birebir aynı" if all(z["mudahale"]["denetim"]["D_yol_kapali_ebeveynle_ayni"] for z in B.values()) else "AYNI DEĞİL", q("D_son_isarette_kapali"), q("D_yalniz_son_isarette_acik")),
        "C'de öğrenen gövde eski çıkışla %s; eski gövde C'nin çıkışıyla %s." % (q("C_govde_eski_cikis"), q("eski_govde_C_cikis")),
        "Yeni yapının B ve C'ye göre ek değeri: D %s, Y %s. D ile C'nin başarı deneyimi: %s." % (HUKUM_ADI[H["D"]["ek_deger"]["hukum"]], HUKUM_ADI[H["Y"]["ek_deger"]["hukum"]],
            "; ".join("%d. sıra D %s, C %s" % (i + 1, x["D"] if x["D"] is not None else "yok", x["C"] if x["C"] is not None else "yok") for i, x in enumerate(H["D"]["ek_deger"]["basari_deneyimi"])))]
    c[3] = ["7 ara: ebeveyn %s; " % v("A", "7") + "; ".join("%s %s" % (k, v(k, "7")) for k in KOLLAR) + ".", "8 ara: ebeveyn %s; " % v("A", "8") + "; ".join("%s %s" % (k, v(k, "8")) for k in KOLLAR) + ".",
            "Görülmeyen uzunluk ölçütünü karşılayanlar: %s." % kisa([k for k in KOLLAR if g(k, "uzunluk")]),
            "Banka, eğitim kaydı ve iyileştirici olmadan açılan ayrı süreçte kararlar %s. Geçmiş her adımda silinince 1013-B, 6 ara: %s." % (
                "birebir aynı kaldı" if all(z["kol"][k]["temiz"]["karar_ayni"] for z in B.values() for k in HEPSI) else "AYNI KALMADI",
                "; ".join("%s %s" % (k, " ve ".join("%" + tr(yuzde(z["kol"][k]["temiz"]["gecmis_hep_silinince_6"])) for z in o)) for k in KOLLAR))]
    c[4] = []
    for k in KOLLAR:
        h = H[k]["koruma"]
        c[4].append("%s: %s. Eski görevde en düşük %d/64; 4 ve 6 arada en büyük kayıp %s puan; 2-3 arada en büyük kayıp %s puan (2-3 ara ölçüte girmez).%s" % (
            KOL_ADI[k], HUKUM_ADI[h["hukum"]], h["eski_en_dusuk"], tr(max(0.0, -h["en_buyuk_kayip"])), tr(max(0.0, -h["iki_uc_ara_en_buyuk_kayip"])), " İhlaller: " + "; ".join(h["ihlaller"][:6]) + "." if h["ihlaller"] else ""))
    aday = [k for k in ("Y", "D", "C", "B") if all(g(k, x) for x in ("kazanim", "sonuc_katkisi", "koruma"))]
    uzak = [k for k in aday if g(k, "uzunluk")]
    c[5] = ["Kazanım, sonuç katkısı ve koruma ölçütlerini birlikte karşılayanlar: %s; bunlardan görülmeyen uzunlukta da karşılayanlar: %s." % (kisa(aday), kisa(uzak))]
    if "C" in uzak:
        c[5].append("Önce en basiti sınanmalı: mevcut ağın, gerçek gecikme uzunluklarını içeren deneyimle öğrenmeye devam etmesi.")
    if "D" in uzak:
        c[5].append("Geri alınabilirlik önemliyse: eski ağırlıklara dokunmayan, kapatılınca eski ağı birebir veren küçük düzeltici yol.")
    if "Y" in aday:
        c[5].append("Zamanda geriye yayılım istenmiyorsa: aynı yolun yerel iz kuralı.")
    if not aday:
        c[5].append("Bu koşudan aktarılmaya değer bir öğrenme mekanizması çıkmadı.")
    c[5] += ["Ölçüm olarak: öğrenen yolu kapatıp geri açma, karıştırılmış sonuç kontrolü ve eğitimde görülmeyen gecikme sınaması.",
             "Bunlar yalnız kopya öğrenciyle denenecek önerilerdir. Dibekgöz'de işe yarayacakları gösterilmedi; hiçbir ağırlık aktarılmadı."]
    return c


SORULAR = ("Ağ yaşadığı sonuçlardan kendi kararını düzeltti mi?", "Düzeltme hangi öğrenen bağlantıya bağlı ve basit çıkış güncellemesi yeterli mi?", "Yeni uzunluklarda ve geçici kayıtlar silinince sürdü mü?",
           "Hangi eski beceriler zarar gördü?", "Dibekgöz'de yalnız kopya öğrenciyle sınamaya değer hangi mekanizma veya ölçüm ortaya çıktı?")
SINIRLAR = (
    "1013-B zayıflığı bilinerek seçildi. Üç köken üç ayrı eğitimdir; iki deneyim sırası yeni köken değildir, binlerce dizi bağımsız eğitim tekrarı değildir.",
    "4-6 aralı değerlendirme dizileri güncellemelere girmedi, ama TEST003 bunları tanı için taramıştı. 7-8 aralı diziler daha önce hiç ölçülmedi.",
    "Mimari, birim sayısı ve öğrenme hızları gerçek altı ağda değil, ayrı tasarım kökenlerinde seçildi.",
    "Kararlar 32'lik bloklarla verildi; blok içinde ağırlık değişmez. Bütün kollar aynı sayıda deneyim, güncelleme ve tekrar kullandı.",
    "Karıştırılmış sonuç yalnız yararsız değil, bozucudur; bu yüzden karıştırılmış eş ebeveynden kötü olabilir. Ebeveynle fark ayrıca verilir.",
    "Sondanın okuyabilmesi ağın o bilgiyi kullandığını kanıtlamaz. Öğrenen yolun TEST003 dönüşümünü yeniden keşfettiği varsayılmaz.",
    "Güven aralıkları önekleri veya yaşam bölümlerini yeniden örnekler; yeni köken belirsizliğini kapsamaz.",
    "Qwen yüklenmedi. Hiçbir ağ ana öğrenciye terfi ettirilmedi.")


def rapor_metni4(s):
    li, c = lambda x: ["- " + z for z in x], bes_cevap(s)
    B, H = s["birimler"], s["hukumler"]
    T = lambda bas, k, r: ["**%s**" % bas, "", "| " + " | ".join(k) + " |", "|" + "---|" * len(k)] + ["| " + " | ".join(map(str, x)) + " |" for x in r] + [""]
    ad = lambda u: u.replace("_S", " · ").replace("_", "-")
    y = ["# QHM TEST004 raporu", "", "Deney `%s` · Koşu `%s`" % (s["deney_kimligi"], s["kosu_kimligi"]), "",
         "Kaynaklar: TEST002 `%s/%s`, TEST003 `%s/%s`." % (T2_DENEY, T2_KOSU, T3_DENEY, T3_KOSU), ""]
    for i, q in enumerate(SORULAR, 1):
        y += ["## %d. %s" % (i, q), ""] + li(c[i]) + [""]
    y += ["## Hükümler", ""]
    y += T("Her öğrenen kol için ayrı ayrı (1013-B, iki sıra; koruma bütün ağlar)", ["Kol", "1 kazanım", "2 sonuç katkısı", "3 ek değer", "4 koruma", "5 görülmeyen uzunluk"],
           [[KOL_ADI[k]] + [HUKUM_ADI[H[k][x]["hukum"]] for x in ("kazanim", "sonuc_katkisi", "ek_deger", "koruma", "uzunluk")] for k in KOLLAR])
    y += ["## Bütün ağlar", ""]
    for L in ("4", "5", "6", "7", "8"):
        y += T("%s ara, temiz açılışta doğruluk %%" % L, ["Ağ · sıra"] + list(HEPSI), [[ad(u)] + [tr(yuzde(z["kol"][k]["olcum"][L]["dogru"])) for k in HEPSI] for u, z in B.items()])
    y += T("6 ara, ebeveynden fark (puan) ve %95 aralık; düzelen / bozulan", ["Ağ · sıra"] + list(KOLLAR), [[ad(u)] + ["%s [%s; %s] · %d / %d" % (tr(f["fark_puan"]), *(tr(q) for q in f["aralik95"]), f["duzelen"][0], f["bozulan"][0])
           for f in (z["kol"][k]["fark_A"]["6"] for k in KOLLAR)] for u, z in B.items()])
    y += T("6 ara, kol farkları (puan)", ["Ağ · sıra"] + list(next(iter(B.values()))["kiyas"]), [[ad(u)] + [tr(q["6"]["fark_puan"]) for q in z["kiyas"].values()] for u, z in B.items()])
    y += T("6 ara, ihtiyaç çevrilince iki karar da doğru %", ["Ağ · sıra", "A"] + list(KOLLAR), [[ad(u)] + [tr(yuzde(z["kol"][k]["olcum"]["6"]["cift_ihtiyac"]["ikisi_de_dogru"])) for k in ("A",) + KOLLAR] for u, z in B.items()])
    y += T("6 ara, ihtiyaç ve ilk işaret birlikte çevrilince kararın değişmesi % (0 beklenir)", ["Ağ · sıra", "A"] + list(KOLLAR), [[ad(u)] + [tr(yuzde(z["kol"][k]["olcum"]["6"]["cift_ihtiyac_ve_ilk"]["karar_degisen"])) for k in ("A",) + KOLLAR] for u, z in B.items()])
    y += T("İki dünyada birlikte doğru, 6 ara", ["Köken · sıra", "A"] + list(KOLLAR), [[u] + [pp(z[k]["6"]) for k in ("A",) + KOLLAR] for u, z in s["ortak"].items()])
    y += T("Eski görev /64", ["Ağ · sıra"] + list(HEPSI), [[ad(u)] + [z["kol"][k]["eski"]["dogru"][0] for k in HEPSI] for u, z in B.items()])
    y += T("Donuk yaşam: 64 geçitten geçilen (32 bölüm ortalaması)", ["Ağ · sıra"] + list(HEPSI), [[ad(u)] + [tr(z["kol"][k]["yasam"]["gecilen"]) for k in HEPSI] for u, z in B.items()])
    o = [("%d. sıra" % a, B["%s_S%d" % (ODAK, a)]) for a in SIRALAR]
    y += ["## 1013-B: gelişim ve iç gösterim", "", "Eğri: `gelisim_egrisi.svg`", ""]
    y += T("Gerçek deneyim sayısına göre 6 ara doğruluğu %", ["Kol"] + ["%s · %d" % (a, e["deneyim"]) for a, z in o for e in z["kol"]["B"]["egri"]],
           [[KOL_ADI[k]] + [tr(yuzde(e["6"])) for _, z in o for e in z["kol"][k]["egri"]] for k in KOLLAR + ("F",)])
    adlar = (("p_4", "p, 4 ara"), ("p_6", "p, 6 ara"), ("p_4ten_6ya", "4'te öğrenilen okuyucu 6'da"), ("eylem_6_dogrusal", "eylem, son durumdan"), ("eylem_6_ag", "ağın kararı"))
    y += T("Sondalar %", ["Sıra · kol"] + [x for _, x in adlar] + ["durum kayması"], [["%s · %s" % (a, k)] + [tr(yuzde(z["tani"][k][q])) for q, _ in adlar] + [tr(z["tani"][k]["durum_kaymasi"], 2)] for a, z in o for k in ("A", "C", "D", "Y")])
    y += ["p, ihtiyaç ile ilk işaretin birleşimidir. Okuyucular eğitim öneklerinde öğrenildi, ayrı öneklerde sınandı.", ""]
    y += T("Müdahaleler, 6 ara %", ["Koşul"] + [a for a, _ in o], [[k.replace("_", " ")] + [tr(yuzde(z["mudahale"]["kosul"][k]["6"])) for _, z in o] for k in o[0][1]["mudahale"]["kosul"]])
    y += T("Öğrenme sırasında yaşam", ["Sıra · kol", "olumlu sonuç", "ölüm ve sıfırlama", "öğrenmeye verilen olumlu", "bağı bozulan"],
           [["%s · %s" % (a, k), pp(v["sonuc_arti"]), v["olum_ve_sifirlama"], pp(v["verilen_arti"]), pp(v["bagi_bozulan"])] for a, z in o for k, v in [(k, z["kol"][k]["cevrimici"]) for k in KOLLAR + tuple(KARISIK)] + [("E", z["E"]["cevrimici"])]])
    g = o[0][1]["sinyaller"]
    y += ["## Bütçe ve sinyaller", ""] + li([
        "Her öğrenen kol: %d gerçek karar, %d güncelleme, %d kendi geçmişi tekrarı, %d eski görev tekrarı (%d ayrı eski kayıt). Kontroller aynı bütçeyi kullanır." % (g["gercek_sonuc"], g["guncelleme"], g["gecmis_tekrari"], g["eski_gorev_tekrari"], g["eski_gorev_ayri_kayit"]),
        "Öğretmen etiketi %d, özdenetimli sinyal %d. Gerçek sonuçlu kollarda eylem ve sonuçtan çıkan öğrenme yönü %s." % (g["ogretmen_etiketi"], g["ozdenetim"], "birebir aynıydı; farklar öğrenen bağlantıdan ve onun öğrenme hızından gelir" if all(z["sinyaller"]["sinyal_kollarda_ayni"] for z in B.values()) else "AYNI DEĞİLDİ"),
        "Öğrenen sayı: " + ", ".join("%s %d" % (k, o[0][1]["kol"][k]["ogrenen_sayi"]) for k in KOLLAR) + ". Eğitimin işlemci süresi (1. sıra, 1013-B): " + ", ".join("%s %s sn" % (k, tr(o[0][1]["kol"][k]["egitim_cpu_s"], 2)) for k in KOLLAR) + ".",
        "E kolu (aynı yapı, öğrenme kapalı) bütün ağlarda ebeveynle %s karar verdi; yeni yol eklenince ilk karar değişmez." % ("birebir aynı" if all(z["E"]["ebeveynle_ayni_karar"] for z in B.values()) else "AYNI OLMAYAN"),
        "R (yalnız referans): TEST003 dış dönüşümü kendi panelinde %%92,0 vermişti. Bu panelde eğitim ve sınama önekleri ayrılınca 1013-B: %s. Eşlenmiş kısa durumları görür; hiçbir kola veri geçmedi." % pp(o[0][1]["R_dis_donusum_6"]),
        "Müdahale denetimleri: %s." % ("hepsi beklendiği gibi" if all(all(z["mudahale"]["denetim"].values()) for z in B.values()) else "BEKLENMEYEN SONUÇ VAR, birimler/ kayıtlarına bakın")])
    y += ["", "## Sınırlar", ""] + li(SINIRLAR) + ["", "Süre: %s sn, yalnız CPU." % tr(s["sure_s"], 0)]
    return "\n".join(y) + "\n"


def ozet_goster4(s, yer, dizin, hazir):
    c, H, o = bes_cevap(s), s["hukumler"], [s["birimler"]["%s_S%d" % (ODAK, a)] for a in SIRALAR]
    print("\nDurum   : " + ("bitmiş koşu doğrulandı, yeniden çalıştırılmadı" if hazir else "tamamlandı ve doğrulandı"))
    print("Sonuç   : " + c[1][0])
    for k in KOLLAR:
        print("  %-30s kazanım: %s | koruma: %s | yeni uzunluk: %s" % (KOL_ADI[k], *(HUKUM_ADI[H[k][x]["hukum"]] for x in ("kazanim", "koruma", "uzunluk"))))
    print("Maliyet : %s sn CPU, GPU yok, Qwen yüklenmedi" % tr(s["sure_s"], 0))
    print("Kayıt   : %s · %s" % (yer, dizin))
    print("Ayrıntı : rapor.md, TEST004.json, gelisim_egrisi.svg, tablolar/")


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


def yerel_kaynak(no, gecici, icerik=Path("/content")):
    """H yolu: /content altındaki klasör veya kayıt ZIP'i, sonra zaten bağlı Drive. Yoksa None."""
    if (kaynak_yolu(icerik / KOK_ADI, no) / "TAMAM.json").is_file():
        return kaynak_yolu(icerik / KOK_ADI, no)
    z = icerik / ("QHM_TEST002_kayit_%s.zip" % T2_KOSU if no == 2 else "QHM_TEST003_sonuc_%s.zip" % T3_KOSU)
    if z.is_file():
        h = Path(gecici) / ("kaynak%d" % no)
        with zipfile.ZipFile(z) as a:
            if any(n.startswith("/") or "\\" in n or ".." in n.split("/") for n in a.namelist()):
                raise Durdur("Kaynak ZIP güvenli değil.")
            a.extractall(h)
        return h
    if (kaynak_yolu(icerik / "drive/MyDrive" / KOK_ADI, no) / "TAMAM.json").is_file():
        return kaynak_yolu(icerik / "drive/MyDrive" / KOK_ADI, no)
    return None


def deneyi_yap4(kosu, k2, k3, deney, olcek, gecici, isci):
    burasi, t0 = Path(__file__).resolve().parent, time.time()
    if not kosu.parca_saglam("baslangic"):                   # plan ve kurallar her ölçümden önce mühürlenir
        d = {"karar_belgesi.md": PLAN_METNI.encode(), "ortam.json": guzel(ortak.ortam_ozeti()), "yapilandirma.json": guzel({
            "surum": SURUM, "sema": SEMA, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik, "plan_sha256": sha(PLAN_METNI.encode()), "ogren": OGREN, "kural": KURAL, "olcek": olcek,
            "tohumlar": list(TOHUMLAR), "siralar": list(SIRALAR), "odak": ODAK, "kollar": KOL_ADI, "egri_noktalari": list(NOKTA), "rng": "default_rng([2004, ...])"})}
        for ad in ("QHM_TEST004_CPU.py", "qhm_ortak.py", "test_qhm_004.py", "requirements.txt"):
            if (burasi / ad).exists():
                d["kod/" + ad] = (burasi / ad).read_bytes()
        kosu.parca_yaz("baslangic", d)
    if not kosu.parca_saglam("kaynak"):
        t3 = json.loads(k3.oku("TEST003.json"))
        b = {"ortak_kod": kod_denetle(k2, k3), **baslangic_denetimi4(k2, t3)}
        if b["uyusmazlik"]:
            ortak.guvenli_yaz(kosu.d / "tani.json", guzel(b), True)
            raise Durdur("Başlangıç sayıları önceki testlerle uyuşmadı: %s. Öğrenme başlatılmadı; tani.json yazıldı." % "; ".join(b["uyusmazlik"][:4]))
        kosu.parca_yaz("kaynak", {"baslangic_denetimi.json": guzel(b), "veri_bolmesi.json": guzel(kacak_denetimi(olcek))})
        print("Kaynak doğrulandı: eski görev %d/%d, başlangıç sayıları TEST003 ile birebir." % tuple(b["eski"]))
    adlar = ["%s_%s_S%d" % (t, d, s) for t in TOHUMLAR for d in DUNYALAR for s in SIRALAR]
    eksik = [a for a in adlar if not kosu.parca_saglam("birim_" + a)]
    is_ = Path(gecici) / "is"
    is_.mkdir()
    ortak.guvenli_yaz(is_ / "ayar.json", guzel(olcek))
    for t in TOHUMLAR:                                       # devamda da bütün girdiler zincire girsin
        for d in DUNYALAR:
            ortak.guvenli_yaz(is_ / ("ag_%s_%s.npz" % (t, d)), k2.oku("temiz_ag/%s_%s_YENI_AG.npz" % (t, d)))
            ortak.guvenli_yaz(is_ / ("eski_%s_%s.npz" % (t, d)), k2.oku("ozel/eski_yasam_%s_%s.npz" % (t, d)))
    bitti_ = [len(adlar) - len(eksik)]

    def bitti(ad, dosyalar):
        kosu.parca_yaz("birim_" + ad, dosyalar)
        bitti_[0] += 1
        print("Birim %d/%d kaydedildi: %s, %s. deneyim sırası" % (bitti_[0], len(adlar), ad[:-3].replace("_", "-"), ad[-1]), flush=True)
    birimleri_calistir(eksik, is_, bitti, isci)
    k2.yeniden_denetle()
    k3.yeniden_denetle()
    if not kosu.parca_saglam("zincir"):
        kod_denetle(k2, k3)
        k3.oku("TEST003.json")
        kosu.parca_yaz("zincir", {"kaynak_zinciri.json": guzel({"test002": {"deney": T2_DENEY, "kosu": T2_KOSU, "tamam_sha256": T2_TAMAM, "okunan": k2.okunan},
                                  "test003": {"deney": T3_DENEY, "kosu": T3_KOSU, "tamam_sha256": T3_TAMAM, "okunan": k3.okunan}, "once_sonra_ayni": True}),
                                  "sure.json": guzel({"sure_s": round(time.time() - t0, 1), "bitis": ortak.simdi()})})
    B = {a: json.loads(kosu.oku("birimler/%s.json" % a)) for a in adlar}
    boy = {L: len(v) * 8 for L, v in panel4(olcek).items()}
    son = np.cumsum([boy[L] for L in (2, 3, 4, 5, 6, 7, 8)])
    ortak_ = {}
    for t in TOHUMLAR:
        for s in SIRALAR:
            z = {d: npz_oku(kosu.oku("ozel/dogru_bitleri_%s_%s_S%d.npz" % (t, d, s))) for d in DUNYALAR}
            q = {k: np.unpackbits(z["A"][k])[:son[-1]].astype(bool) & np.unpackbits(z["B"][k])[:son[-1]].astype(bool) for k in HEPSI}
            ortak_["%s · %d" % (t, s)] = {k: {str(L): pay(v[a:b]) for L, a, b in zip((2, 3, 4, 5, 6, 7, 8), [0, *son[:-1]], son)} for k, v in q.items()}
    s = {"surum": SURUM, "sema": SEMA, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik, "olcek": olcek, "baslangic": json.loads(kosu.oku("baslangic_denetimi.json")),
         "veri_bolmesi": json.loads(kosu.oku("veri_bolmesi.json")), "birimler": B, "ortak": ortak_, "hukumler": hukumler4(B), **json.loads(kosu.oku("sure.json"))}
    s = json.loads(guzel(s))
    kosu.parca_yaz("sonuc", {"TEST004.json": guzel(s), "rapor.md": rapor_metni4(s).encode(), "gelisim_egrisi.svg": egri_svg(s), **{"tablolar/" + k: v for k, v in tablolar4(s).items()}})
    kosu.tamamla({"surum": SURUM, "deney_kimligi": deney, "kosu_kimligi": kosu.kimlik})
    return s


def ana(sor=input, kok=None, kaynak_kok=None, yerel=None, olcek=None, isci=None):
    """Tek kullanıcı sorusu burada sorulur. Öteki değişkenler yalnız sınamalarda verilir."""
    print("QHM TEST004 · ağ kendi sonuçlarından uzun gecikmeyi öğrenebiliyor mu? · yalnız CPU")
    print("E: sonuç özel Drive'ınıza yazılır. H: Drive'a hiçbir şey yazılmaz, sonuç ZIP olarak iner; önceki özel ağlar /content altında yoksa yalnız okumak için Drive izni istenir.")
    try:
        c = str(sor(SORU)).strip().upper()
    except (EOFError, RuntimeError):
        c = ""
    if c not in ("E", "H"):
        print("Geçersiz yanıt. Hiçbir şey yazılmadı; hücreyi yeniden çalıştırıp E veya H yazın.")
        return None
    gecici = tempfile.mkdtemp(prefix="qhm4_")
    try:
        if c == "E":
            proje = Path(kok) if kok else drive_bagla(False)
            yollar, hedef_kok, yer = [kaynak_yolu(proje, n) for n in (2, 3)], proje / "TEST004" / "gercek", "özel Drive"
        else:
            yollar = [kaynak_yolu(kaynak_kok, n) if kaynak_kok else yerel_kaynak(n, gecici) for n in (2, 3)]
            if None in yollar:
                proje = drive_bagla(True)
                yollar = [y or kaynak_yolu(proje, n) for y, n in zip(yollar, (2, 3))]
            hedef_kok, yer = Path(yerel) if yerel else (Path("/content") if Path("/content").is_dir() else Path.cwd()) / "QHM_TEST004_yerel", "yerel"
        k2, k3 = Kaynak("TEST002", yollar[0], T2_TAMAM), Kaynak("TEST003", yollar[1], T3_TAMAM)
        if c == "E":
            ortak.paylasim_denetle(hedef_kok)
        olcek = {**OLCEK, **(olcek or {})}
        deney, kosu_id = kimlikler4(olcek)
        kilit = ortak.Kilit(hedef_kok.parent if c == "E" else hedef_kok).al()
        try:
            kosu = Kosu4(hedef_kok / deney / kosu_id, kilit)
            hazir = kosu.bitmis() is not None
            if hazir:
                s = json.loads(kosu.oku("TEST004.json"))
            else:
                if kosu.durum_oku():
                    print("Yarım koşu bulundu: sağlam birimler korunuyor, yalnız eksikler yapılacak.")
                s = deneyi_yap4(kosu, k2, k3, deney, olcek, gecici, isci or max(1, min(2, os.cpu_count() or 1)))
            ozet_goster4(s, yer, kosu.d, hazir)
            if c == "H":
                z = hedef_kok / ("QHM_TEST004_sonuc_%s.zip" % kosu.kimlik)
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
def defter_uret4(kaynaklar):
    """Tek hücre. Kaynak düz metin olarak gömülür ve özeti denetlenir; ağırlık veya özel veri gömülmez."""
    U = "'" * 3
    k = ["#" + "@title QHM TEST004 | bu hücreyi çalıştırın", "_D = {}"]
    for ad in ("QHM_TEST004_CPU.py", "qhm_ortak.py", "test_qhm_004.py", "requirements.txt"):
        if U in kaynaklar[ad] or not kaynaklar[ad].endswith("\n"):
            raise Durdur("Kaynak deftere gömülemedi: " + ad)
        k.append("_D[%r] = r%s" % (ad, U + kaynaklar[ad] + U))
    k += ["_OZET = " + json.dumps({a: sha(v.encode()) for a, v in kaynaklar.items()}), "import hashlib, importlib.util, pathlib, tempfile",
          "for _a, _m in _D.items():", "    assert hashlib.sha256(_m.encode()).hexdigest() == _OZET[_a], 'Gömülü kaynak değişmiş: ' + _a",
          "_y = pathlib.Path(tempfile.mkdtemp(prefix='qhm4_kod_'))", "for _a, _m in _D.items():", "    (_y / _a).write_bytes(_m.encode())",
          "_s = importlib.util.spec_from_file_location('qhm_test004', _y / 'QHM_TEST004_CPU.py')",
          "qhm4 = importlib.util.module_from_spec(_s); _s.loader.exec_module(qhm4)", "_r = qhm4.ana(input)"]
    c = lambda m: m.splitlines(True)
    return json.dumps({"cells": [
        {"cell_type": "markdown", "id": "aciklama", "metadata": {}, "source": c(
            "# QHM TEST004: ağ kendi sonuçlarından öğrenerek düzelebiliyor mu?\n\nTEST002'nin donuk ağlarının kopyaları öğrenir; özgün ağlar değişmez. GPU ve yayın yoktur. Hücreyi çalıştırın; tek soru gelir.\n\n"
            "**E**: sonuç özel Drive'ınıza yazılır. **H**: Drive'a yazılmaz, sonuç ZIP olarak iner.")},
        {"cell_type": "code", "execution_count": None, "id": "test004", "metadata": {"cellView": "form"}, "outputs": [], "source": c("\n".join(k))}],
        "metadata": {"colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
        "nbformat": 4, "nbformat_minor": 5}, ensure_ascii=False, indent=1) + "\n"


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--birim":
        birim_calis(sys.argv[2], sys.argv[3])
    else:
        ana()

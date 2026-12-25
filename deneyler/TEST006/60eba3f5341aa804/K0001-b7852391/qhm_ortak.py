# -*- coding: utf-8 -*-
"""QHM ortak parçalar. TEST001-TEST004 kaynaklarından harfi harfine alınmıştır; ortak_uret.py üretir.
Yayın, GitHub ve Qwen kodu alınmadı. KAYNAK tablosu koşuda arşivdeki özgün kodla karşılaştırılır.
"""
import ast, csv, datetime, hashlib, io, itertools, json, os, platform, secrets, socket, sys, time
from pathlib import Path
from types import SimpleNamespace
import numpy as np


# ═════ QHM_TEST001_T4.py · SHA-256 6b1edd2e6b8c2761d33afac978724a21809bcd5ff47a218aee6205283e6987c3 ═════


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
AG_ANAHTAR = ("E", "Wz", "Uz", "bz", "Wr", "Ur", "br", "Wh", "Uh", "bh", "Vs", "bs", "Va", "ba")
TEMIZ_ANAHTAR = tuple(k for k in AG_ANAHTAR if k not in ("Vs", "bs"))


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


def npz_bayt(d):
    import io
    b = io.BytesIO()
    np.savez(b, **{k: d[k] for k in sorted(d)})
    return b.getvalue()


def npz_oku(b):
    import io
    with np.load(io.BytesIO(b), allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def tam_banka(y):
    return {a: y[a].reshape(-1, *y[a].shape[2:]) for a in ("gozlem", "eylem", "getiri", "metin")}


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


def zip_bayt(d):
    import io, zipfile
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for k in sorted(d):
            i = zipfile.ZipInfo(k, (1980, 1, 1, 0, 0, 0))
            i.compress_type, i.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(i, d[k])
    return b.getvalue()


def paylasim_denetle(y):
    g = os.path.realpath(y)
    if ".shortcut-targets-by-id" in g or "Shareddrives" in g or ".Encrypted" in g:
        raise Durdur("Hedef klasör paylaşılan bir konuma gidiyor; yazma durduruldu.")


t1 = SimpleNamespace(rng=rng, panel=panel, dogru_kapi=dogru_kapi, tam_banka=tam_banka, ag_adim=ag_adim)   # TEST002 parçaları bu önekle çağırır

# ═════ QHM_TEST002_T4.py · SHA-256 a34bcbaed26771539b3dc64962d6a85b5e848f9a3d1b9a40d8bf64e7fceab409 ═════
DUNYALAR = ("A", "B")
AYAR = {
    "gomme": 16, "durum": 48, "blok": 8, "baslangic_stok": 4, "stok_sinir": 6,
    "cevrimici_parti": 8, "cevrimici_hiz": 5e-4, "yardimci_kayip": 0.05,
    "deneme_sayisi": 64, "deneme_olay": 10, "deneme_adim": 10, "deneme_hiz": 5e-3,
    "kapasite": 56, "eski_kapasite": 32, "kapi_sicaklik": 0.15,
    "pekistirme_adim": 300, "pekistirme_parti": 16, "eski_pay": 4, "pekistirme_hiz": 2e-3,
    "olcum_adim": [0, 25, 75, 150, 300], "yasam_bolum": 32, "yasam_gecit": 64, "dusuk_stok": 2,
    "donuk_ridge": 1e-2, "puan_toleransi": 1e-8, "yeniden_ornekleme": 4000,
}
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


def eski_banka(eski_yasam, tohum):
    """TEST001 eğitim yaşamından, sonuç vermiş sabit küçük alt küme. Sınama dizisi veya doğru kapı listesi kullanılmaz."""
    y = t1.tam_banka(eski_yasam)
    aday = np.where(y["getiri"] != 0)[0]
    i = np.sort(rng2(4, tohum).choice(aday, AYAR["eski_kapasite"], replace=False))
    d = np.full((len(i), EN_UZUN), -1, np.int64)
    d[:, :5] = y["gozlem"][i]
    return {"dizi": d, "uzunluk": np.full(len(i), 5, np.int64), "eylem": y["eylem"][i].astype(np.int64), "getiri": y["getiri"][i]}


def oran(x):
    return round(float(np.mean(x)), 6)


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

# ═════ QHM_TEST003_CPU.py · SHA-256 6c48874ede29805ee7ced4c70188212c15ae483e67b26a79f6da09ba751f0075 ═════


def rng3(*k):
    return np.random.default_rng([2003] + [int(x) for x in k])


def hedef(n, i, s, dunya):
    """Değerlendirici tanımı: doğru kapı. p = n^i son işaretten önce gereken en küçük bilgidir."""
    k = np.asarray(n) ^ np.asarray(i) ^ np.asarray(s)
    return k if dunya == "A" else 1 - k


def ara_rakamlari(no, L):
    no = np.asarray(no)
    return np.stack([(no // 4 ** (L - 1 - j)) % 4 for j in range(L)], -1)


def pay(v):
    v = np.asarray(v, bool)
    return [int(v.sum()), int(v.size)]


def yuzde(p):
    return 100.0 * p[0] / p[1] if p[1] else float("nan")


def ridge(F, y, lam):
    A = F.T @ F
    return np.linalg.solve(A + lam * len(F) * np.eye(len(A)), F.T @ y)


ortak = SimpleNamespace(**globals())   # TEST004 parçaları bu önekle çağırır

# ═════ QHM_TEST004_CPU.py · SHA-256 c3d48aa9162111c729a62f19fed5a861cd324dffa9c664aab43b68e47eb25931 ═════
OGREN = {"uzunluk": (4, 5, 6), "deneyim": 1536, "blok": 32, "guncelleme": 8, "yeni": 24, "eski": 8, "tampon": 256, "kesif": 0.1, "birim": 2,
         "hiz": {"B": 0.1, "C": 4e-3, "D": 2e-2, "Y": 5e-3}, "kirpma": 1.0}
OLCEK = {"deneyim": 1536, "grup": "sinama", "uzak": 256, "ornekleme": 2000}


def rng4(*k):
    return np.random.default_rng([2004] + [int(x) for x in k])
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
YOL = ("K", "c", "Yd")


def adim4(p, h, isaret):
    y, iz = ag_adim(p, h, isaret)
    if "Yd" not in p:
        return y, (iz, y, None)
    a = np.tanh(y @ p["K"] + p["c"])
    return y + a @ p["Yd"], (iz, y, a)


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


def okuyucu(X, y):
    mu, sd = X.mean(0), X.std(0)
    f = lambda Z: np.c_[(Z - mu) / np.where(sd > 1e-12, sd, 1.0), np.ones(len(Z))]
    w = ridge(f(X), y, 1e-4)
    return lambda Z: f(Z) @ w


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


def kod_parcalari(metin):
    """Üst düzey tanımlar: ad -> kaynak metni özeti. ortak_uret.py ile aynı kesim."""
    s, o = metin.splitlines(True), {}
    for d in ast.parse(metin).body:
        ad = [d.name] if isinstance(d, (ast.FunctionDef, ast.ClassDef)) else [x.id for h in d.targets for x in ast.walk(h) if isinstance(x, ast.Name)] if isinstance(d, ast.Assign) else []
        for a in ad:
            o[a] = sha(("".join(s[d.lineno - 1:d.end_lineno]).rstrip("\n") + "\n").encode())
    return o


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


def csv_bayt(baslik, satirlar):
    b = io.StringIO()
    w = csv.writer(b, lineterminator="\n")
    w.writerow(baslik)
    w.writerows(satirlar)
    return ("\ufeff" + b.getvalue()).encode("utf-8")


def tr(x, n=1):
    return ("%.*f" % (n, round(x, n) + 0.0)).replace(".", ",")


def pp(p, n=1):
    return "%%%s (%d/%d)" % (tr(yuzde(p), n), *p) if p[1] else "yok (0/0)"


KAYNAK = {
 "QHM_TEST001_T4.py": {
  "dosya": "6b1edd2e6b8c2761d33afac978724a21809bcd5ff47a218aee6205283e6987c3",
  "parca": {
   "Durdur": "76afc5a4eaddf9a3d6a091f905f28d7155f44569bc3e7e029fbb11fbed906a69",
   "sha": "59a2f91625c6da82f4ba92171b6fecc39d9e6eb8d894444d8e1003f3a0669524",
   "kanonik": "4abc3d430d5029673fc18447507c173e5cb5f5b1d9bd83dcde4376fde4dbd5b6",
   "guzel": "5caf396c70e0b85600e813208b09dd32c2305a78f2a422ca4f3641007f637ddb",
   "rng": "4ce01dd4c1097e08418c8ccf92d13f949385374eda2a6a8ee31447e4ec61ce08",
   "panel": "19d75cecb4cca141d91907a55bae4cbb182aa77552e1279608de96273344b11e",
   "dogru_kapi": "95474e4c0e6f23c3896a303e412c8091025578be0990e893d33e9452061727e7",
   "AG_ANAHTAR": "6191f8bb81d1b234716d7601f1c8886c22f2310c83a1b99ebd39a8eb239381b7",
   "TEMIZ_ANAHTAR": "0c9f5394694adb3c6ff2f3802770c0314c23f799fe3d3fb3906d5bda734ab7f1",
   "ag_ozeti": "b1908807f4c3e50d0bcc57f4a027a9bacadb9837a1bb5aebe55584f84c0c1db9",
   "_s": "191b2da0a43d9a2ccbe8b9d436432bdffd7d30b5aa2a35cf0f2a38852b7dd682",
   "ag_adim": "7ebcad6456cba52d56449a9c124c9d7fe2da8a81e3d28c46c8ea604d9a883580",
   "npz_bayt": "e82f45774c259a555aa72d9cae1822a7cf52c8b378810e2ff65a2af0fb63023e",
   "npz_oku": "2eaf8383c37e29081c64dda4b328588e04a757f882954211defeea9c52e62a92",
   "tam_banka": "10bb5dad150c91ebee129ee9dcf5257dcb6b8f680471c4925651ed5875d43fa3",
   "simdi": "1385735a9f7cffefbe828edba6ddfc3d8fecf99e6d854d82ff6cd17e60f2a4b5",
   "guvenli_yaz": "04b0994728e581c887c84e5f6f1964b68b2bcb572dec18bd843024e4a8dcbe87",
   "Kilit": "adb369715693b7b296445db12644e3da59475e0348aadc29f6ee7ca063b0c0b9",
   "ortam_ozeti": "5c177fff5fb9902ce857ca69cea34f4fc0cba29af28d11cda4a23eab1cfa30f7",
   "DEGISMEZ_DISI": "5a88f580acd271e634726690bd974dedf7f35f4f69dff1d7dec4392ac8d77139",
   "Kosu": "72671a7630b3bd71ce3cbe9a887f822040fc727df57712170c229cc97fb08b19",
   "zip_bayt": "5905665bb7eaeaadeb4982ad630b98c15d6fe177c1f90f12aeb429f56be65efe",
   "paylasim_denetle": "9ee5ba5a920c139088b4f107835efcf7da2e0ab1b9d93f8ed8921154089365aa"
  }
 },
 "QHM_TEST002_T4.py": {
  "dosya": "a34bcbaed26771539b3dc64962d6a85b5e848f9a3d1b9a40d8bf64e7fceab409",
  "parca": {
   "DUNYALAR": "21f001ca752f1734a9ba5ad1eb4685e492d8f8582db70228f7b3d1d27aea8c0a",
   "AYAR": "667649ceac0a1f5f30770f9284cf094f1c62250f1cd1a3e93b06ecc09474ca72",
   "SU": "24ea8fb86222fd91636f61c03b1c3922ed29497a4e0ecd7d0a11ddf06e01cd19",
   "IHTIYAC_ISARETI": "674bb80bcbe84928e3b805fc5623f39150785fe82835d7769aa5472fa305adad",
   "EN_UZUN": "43982f3e4745da0fbedafe591769224b64b1eebb38b30b96af2d555790c6061d",
   "VARYANT": "f3c50507e94c493a0d459e23dc53cad0d24d6bfc95fa2c3c98f236f65222da24",
   "rng2": "ae0fdda798c6afbf091305de09aecebe9759d9464cfe4b65556057c6b8ec7829",
   "isaretler": "38d2311948723cd20c371b8a334f0d857b4a3cbe36f703d2c9afb2c27355f6c9",
   "dogru_kapi2": "06ed2ba22add184b276d1f2d3d7cbb8cb4cc5660242cb6d361471c217c3e7298",
   "Beden": "db7250ce53bdb290bd020ef7149c3fcc9041eced57fa629e0815eaa42dd7d6d0",
   "verilen_kaynak": "c26caa176f95c242ab62d48e1bef7eed882adefca3f9d154d9b6c6f40ddc4b76",
   "eski_banka": "e8c9f7b628cf0dc0c7376d9f79a699b389a40bb99c73e8f9f5f2c53bec66d4d9",
   "oran": "7f2f810eee0a09d69d3a2717ccd059392a164cd12156b061147cca619a9fb3b4",
   "yasamlar": "a82726dd788c4298d1f40b3602a8ca965d1ef0b1a19f16c5b8f321acb1feee9a",
   "yasam_ozeti": "a682eb3d0458fea2997bf1f4bf61010a5e0018b079dc322f4200cd1fc16b5ea7"
  }
 },
 "QHM_TEST003_CPU.py": {
  "dosya": "6c48874ede29805ee7ced4c70188212c15ae483e67b26a79f6da09ba751f0075",
  "parca": {
   "rng3": "2e8e524dd3288a40ce4efa120aaa65d57b61817f87011355bb05788e5cc450e8",
   "hedef": "cfcc52b6522303d416273f70d3e9d7651f0442756e9a0710f72f182706325ffe",
   "ara_rakamlari": "f8d3feb4e94bbb47556c4e116d0267f28f94d21b7f939345efd261ec28cd5394",
   "pay": "7037ac25e0cc65e2de67f68ba756e260b43636f45e0ed3d699d102555fc91803",
   "yuzde": "eeac66cbf81b38ef3e7ccd4b2dad5784f0aa2e772d62b1fd88a98b25b04c5ed1",
   "ridge": "2779494b7605f04750e6512de27482f4708bbe2228673263c3d90937d3bb823f"
  }
 },
 "QHM_TEST004_CPU.py": {
  "dosya": "c3d48aa9162111c729a62f19fed5a861cd324dffa9c664aab43b68e47eb25931",
  "parca": {
   "OGREN": "d08a5b0b19f3d65b87c0fa6f8e7f03f0c4d17e0a7d187cfc8b42a0ce41379db5",
   "OLCEK": "05a2bf15a6b8adb0cc246d306825b1bf5762721982c9517d5008221c0b8a2ac5",
   "rng4": "523ee96da495f910f41f0455e5a6f0ff51f23a6bb107488d384a93b21be8b947",
   "V8": "f86ee9b70f202521db4f10dc9f2b93a650ef399f0c175f7ea24ac98107a46d6f",
   "bolme": "0b70178ca253be3f594c6d51a5d57b8ebd3dd3c8fc0c92bc37ae524d0757d3f0",
   "akis": "318138a14313f041b7c4d9dc7e4e1036e766a81e8f07afa43e95a2be97611018",
   "uzak_ornek": "047a5cff3b8611011078a36ee0efcf971ee1902d5e98825ee7a39da9451cdfa6",
   "panel4": "12235cc737a65087ad8e1c015498c8d7b7fda222d7e28477c7b02cc6f91ad32d",
   "dizi_yap": "a1a4d46806c6ab6601037ffedbc47f66a7c66a688f163406a99e1dec6b0a79c1",
   "EN_UZUN4": "3bf66eef732eac4a733f5bcb4bf3e659573f65cd6ce3b19385fa6bad70753802",
   "doldur": "f4caff7f24898ee4149e5a873bcfc561bc9520ecade0a6cd7deced4650ccf582",
   "panel_dizileri": "d1f151f35edb895e69f21ba132a9fda906f5c3b52588a39bccb060f26afe5aa4",
   "YOL": "8b8cfc4f87cc685f43dcb655b81205e28687650187632afe46c17eafbad4fe9f",
   "adim4": "a49ac7d514ae0da1b68149603cf71a63484e67a33999ab612c2f3fc2a5c5a885",
   "tara": "b7705be52bbd46df2e8b2c0392e3f9f7b494a5ca0f0ba9b56e7d4542259b1b42",
   "panel_dogru": "6273317b446bd2432e133ebd80da97286d9ccd129f352b5001fecfa8ed427a1c",
   "ornek_aralik": "acc77bb7a6e8e27b85e8422165f2903c0fa2ac02592ae22808d451311f13107d",
   "karsilastir": "d5e5b79354bc222b68d2ca35aedcf95931f8b1f9bb1e65fbfc3624a59b075d4c",
   "okuyucu": "4014fcdc02143a2adc56736b988bfc82e9c7056684b0afdbca05583df41b4e89",
   "Kaynak": "f4522ab6386d33327148a430f7c3c37c16422ef820940551a9f8434463d29704",
   "kod_parcalari": "2cd9ecb6e8308835139c1e5661ccedf540c175462b331b51117d5a7a57f0c96f",
   "Kosu4": "9b2f9b0196a4b5bbe30f41779538f72b08da1c73e746a48bd532ace65e0f962c",
   "csv_bayt": "414d922f0e84c019ec992ba5dfc3db7075f4c4ac417fa2aa36a05e0f607b9803",
   "tr": "7f0693b5de9a34a06f3b16451990257950cefb0eb2939df3c411c31d02533342",
   "pp": "ef5b490f3617ef89dd33d94f912a898cf9d0596382ce4c23b1b7497cbb318e36"
  }
 }
}

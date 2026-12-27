"""TEST013 CPU koşusu. Kullanıcı girdisi yalnız Colab defterinde alınır. Her aşama ayrı, özetli ve atomik kaydedilir; kopmada yalnız eksik veya bozuk aşama koşar."""
import sys
sys.dont_write_bytecode = True
import concurrent.futures as cf
import hashlib
import io
import json
import multiprocessing as mp
import os
import platform
import re
import secrets
import signal
import threading
import time
from pathlib import Path

# TEST012 ölçüleriyle eşleşen OpenBLAS çekirdeğini NumPy yüklenmeden seç.
os.environ["OPENBLAS_CORETYPE"] = "Haswell"
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
import deney

NABIZ = 15
KILIT_OMRU = 180
AGIRLIK = {"D0": .1, "R_": .8, "Y_": .8, "A_": 3., "B_": 7.2, "C_": 8., "K_": 5.9, "S_": 3.2, "O_": 1.8, "Z_": 10.}      # aşama başına göreli iş; yalnız kalan süre tahmini içindir


def dogrula(kosul, mesaj):
    if not kosul:
        raise RuntimeError(mesaj)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def kodla(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False, indent=1) + "\n").encode("utf-8")


def yaz(path, data):
    """Aynı dizinde önce geçici dosya, sonra atomik değiştirme ve geri okuma."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + "." + secrets.token_hex(8) + ".tmp")
    try:
        with tmp.open("xb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        dogrula(sha(tmp.read_bytes()) == sha(data), "Geçici dosya bozuldu.")
        os.replace(tmp, path)
        dogrula(sha(path.read_bytes()) == sha(data), "Kayıt doğrulanamadı " + path.name)
    finally:
        tmp.unlink(missing_ok=True)


def yol_kontrol(proje, cikti):
    dogrula(proje.is_dir(), "Qwen-H3-Memory- proje kökü bulunamadı.")
    p, c = proje.resolve(), cikti.resolve()
    for yol in (c, cikti.absolute()):
        dogrula(not set(yol.parts).intersection({"Shareddrives", ".shortcut-targets-by-id"}), "Paylaşımlı alan veya kısayol üzerinden kayıt yapılamaz.")
    dogrula(c != p and c not in p.parents, "Çıktı için ayrı bir deney dizini gerekir.")
    if p in c.parents:
        dogrula(c.relative_to(p).parts[:3] == ("TEST013", "gercek", "REV2"), "Proje içinde yalnız TEST013/gercek/REV2 altına yazılabilir.")
    dogrula(not any(x.is_symlink() for x in [cikti, cikti / "birimler", cikti / "ozel", cikti / "acik", cikti / "egriler", cikti / "kilit"]), "Çıktı dizini simgesel bağlantı içeriyor.")


class Oturum:
    """Tek yazıcı kilidi. Nabız 15 saniyede bir yenilenir; üç dakika yenilenmeyen kilit bırakılmış sayılır."""

    def __init__(self, cikti):
        self.path = cikti / "kilit"
        self.im = secrets.token_hex(16).encode()
        self.dur = threading.Event()
        self.ip = threading.Thread(target=self.izle, daemon=True)
        self.etkin, self.t0, self.ta, self.sorun = "kaynaklar doğrulanıyor", time.monotonic(), time.monotonic(), None
        self.bitti = self.toplam = 0
        self.is_kalan = self.is_bitti = self.simdiki = 0.
        self.kosan = {}

    def dosya_al(self):
        for _ in range(2):
            try:
                with self.path.open("xb") as f:
                    f.write(self.im)
            except FileExistsError:
                try:
                    if time.time() - self.path.stat().st_mtime < KILIT_OMRU:
                        raise RuntimeError("Başka bir TEST013 oturumu etkin. Bağlantı koptuysa son kayıttan üç dakika sonra yeniden deneyin.")
                    self.path.unlink()
                except FileNotFoundError:
                    pass
                continue
            self.kontrol()
            return
        raise RuntimeError("Kayıt kilidi alınamadı.")

    def basla(self):
        self.ip.start()

    def kontrol(self):
        dogrula(not self.sorun and self.path.read_bytes() == self.im, "Kayıt kilidi kaybedildi, yazma durduruldu.")

    def kalan(self):
        gecen = time.monotonic() - self.ta
        if self.is_bitti < 8 or gecen < 10:
            return "kalan süre ölçülüyor"
        s = max(0., self.is_kalan) * gecen / (self.is_bitti + self.simdiki / 2)
        return f"yaklaşık {int(s // 60)} dk {int(s % 60)} sn kaldı"

    def izle(self):
        while not self.dur.wait(NABIZ):
            try:
                self.kontrol()
                os.utime(self.path, None)
                simdi = time.monotonic()
                etkin = " + ".join(f"{a} ({int(simdi - t)} sn)" for a, t in list(self.kosan.items())) or self.etkin
                print(f"{self.bitti}/{self.toplam} tamam · etkin {etkin} · toplam {int(simdi - self.t0)} sn · {self.kalan()}", flush=True)
            except OSError as exc:
                self.sorun = exc
                return
            except RuntimeError:
                return

    def birak(self):
        self.dur.set()
        if self.ip.ident is not None:
            self.ip.join()
        try:
            if self.path.read_bytes() == self.im:
                self.path.unlink()
        except FileNotFoundError:
            pass


def kimlik(veri, isler):
    src = Path(__file__).resolve().parent
    ortak = src.parents[2] / "TEST010" / "REV1" / "src"
    kod = {p.name: sha(p.read_bytes()) for p in sorted(src.glob("*.py"))}
    if (src / "deney10.py").is_file():
        kod.update({"ortak/" + p.name: sha(p.read_bytes()) for p in sorted(ortak.glob("*.py"))})
    return {"surum": "TEST013 REV2", "openblas_coretype": os.environ["OPENBLAS_CORETYPE"], "python": platform.python_version(), "numpy": np.__version__, "makine": platform.machine(), "isler": list(isler),
            "kod": kod, "kaynaklar": {k: sha(v) for k, v in veri.items()}}


def yukle(dizin, ad, iz):
    try:
        kayit = json.loads((dizin / "birimler" / (ad + ".json")).read_bytes())
        dosya = (dizin / "ozel" / (ad + ".npz")).read_bytes()
        icerik = kayit["icerik"]
        if sha(kodla(icerik)) == kayit["sha256"] and icerik["deney"] == iz and icerik["ad"] == ad and icerik["ag"] == sha(dosya):
            return icerik
    except (FileNotFoundError, KeyError, TypeError, ValueError):
        pass
    return None


_VERI, _DUR = None, False


def durdur(*_):
    """İlk durdurma isteği işi keser. İstisna bir kütüphane geri çağrısında yutulsa bile bayrak kalır ve döngü onu görür; yinelenen istek temizliği bölmez."""
    global _DUR
    if not _DUR:
        _DUR = True
        raise KeyboardInterrupt


def dur_mu():
    if _DUR:
        raise KeyboardInterrupt


def _kur(veri):
    global _VERI
    _VERI = veri
    signal.signal(signal.SIGINT, signal.SIG_IGN)                        # durdurmayı ana süreç yönetir
    signal.signal(signal.SIGTERM, signal.SIG_DFL)
    ana = os.getppid()

    def bekci():                                                        # ana süreç ölürse işçi artık kalmaz
        while os.getppid() == ana:
            time.sleep(1)
        os._exit(1)
    threading.Thread(target=bekci, daemon=True).start()


def _hazir():
    return True


def _is(ad, onceki=None, veri=None):
    t = time.monotonic()
    olcum, ag = deney.kos(ad, _VERI if veri is None else veri, onceki)
    return olcum, ag, time.monotonic() - t


def calistir(proje, taban):
    yol_kontrol(proje, taban)
    isler = list(deney.JOBS)
    dogrula(isler and len(set(isler)) == len(isler) and all(re.fullmatch(r"[A-Za-z0-9_-]+", ad) for ad in isler), "Aşama adları geçersiz.")
    print("TEST013 · CPU · kaynaklar ve TEST012 kaydı doğrulanıyor (salt okunur).", flush=True)
    oku, t0 = threading.Event(), time.monotonic()

    def nabiz():
        while not oku.wait(NABIZ):
            print(f"kaynaklar okunuyor · {int(time.monotonic() - t0)} sn", flush=True)
    threading.Thread(target=nabiz, daemon=True).start()
    try:
        veri = deney.hazirla(proje)
    finally:
        oku.set()
    kim = kodla(kimlik(veri, isler))
    iz = sha(kim)
    # Kod, kaynak veya Python/NumPy sürümü değişirse kimlik değişir ve koşu kendiliğinden ayrı dizine gider.
    cikti = taban / f"py{platform.python_version()}_np{np.__version__}_{iz[:8]}"
    yol_kontrol(proje, cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    kilit, havuz, isciler = Oturum(cikti), None, []
    kilit.dosya_al()
    try:
        sabit = cikti / "kimlik.json"
        if sabit.exists():
            dogrula(sabit.read_bytes() == kim, "Bu dizindeki deney kimliği farklı. Eski kayıtla birleştirilmedi.")
        else:
            dogrula(not any((cikti / x).exists() for x in ["birimler", "ozel", "TAMAM.json", "TEST013.json", "rapor.md"]), "Mevcut klasörün deney kimliği eksik. Üzerine yazılmadı.")
            yaz(sabit, kim)
        for alt in ("birimler", "ozel"):
            (cikti / alt).mkdir(exist_ok=True)
        sonuc = {ad: yukle(cikti, ad, iz) for ad in isler}
        bekleyen = [ad for ad in isler if sonuc[ad] is None]
        bagli = getattr(deney, "BAGLI", {})
        n, agir = len(isler), lambda ad: AGIRLIK.get(ad[:2], 1.)
        kilit.toplam, kilit.bitti, kilit.is_kalan = n, n - len(bekleyen), sum(map(agir, bekleyen))
        # Süre ölçümü yalnız koşar; diğer aşamalar iki işlemci varsa iki işçiyle. İşçi dosya yazmaz, tek yazıcı ana süreçtir.
        yalniz = [ad for ad in bekleyen if ad.startswith("Z_")]
        kuyruk = [ad for ad in bekleyen if ad not in yalniz]
        isci = min(2, os.cpu_count() or 1, len(kuyruk))
        if isci > 1:
            havuz = cf.ProcessPoolExecutor(isci, mp_context=mp.get_context("fork"), initializer=_kur, initargs=(veri,))
            havuz.submit(_hazir).result()                               # süreçler nabız ipliğinden önce açılır
            isciler = [p.pid for p in havuz._processes.values()]
        kilit.basla()
        print(f"{n - len(bekleyen)}/{n} aşama sağlam · {len(bekleyen)} aşama koşacak · {max(isci, 1)} işçi.", flush=True)
        damga = cikti / "TAMAM.json"
        if bekleyen:
            damga.unlink(missing_ok=True)

        def kaydet(ad, olcum, ag, gecen):
            dogrula(isinstance(olcum, dict), "Aşama ölçümü geçersiz.")
            with np.load(io.BytesIO(ag), allow_pickle=False) as z:
                dogrula(z.files and all(not z[k].dtype.hasobject and (z[k].dtype.kind != "f" or np.isfinite(z[k]).all()) for k in z.files), "Ağ dosyası geçersiz.")
            icerik = {"deney": iz, "ad": ad, "ag": sha(ag), "olcum": olcum, "sure": round(gecen, 2)}
            kilit.kontrol()
            yaz(cikti / "ozel" / (ad + ".npz"), ag)
            kilit.kontrol()
            yaz(cikti / "birimler" / (ad + ".json"), kodla({"icerik": icerik, "sha256": sha(kodla(icerik))}))
            sonuc[ad] = yukle(cikti, ad, iz)
            dogrula(sonuc[ad] is not None, "Aşama doğrulanamadı " + ad)
            kilit.bitti += 1
            kilit.is_kalan -= agir(ad)
            kilit.is_bitti += agir(ad)

        def ozel(ad):
            """Doğrulanmış kayıt diskten okunur; bozulmuşsa kullanılmaz."""
            b = (cikti / "ozel" / (ad + ".npz")).read_bytes()
            dogrula(sonuc[ad] is not None and sha(b) == sonuc[ad]["ag"], "Önceki durum kaydı doğrulanamadı " + ad)
            return b

        def hazir(ad):
            return ad not in bagli or sonuc[bagli[ad]] is not None

        def girdi(ad):
            return ozel(bagli[ad]) if ad in bagli else None

        kilit.ta = time.monotonic()
        if havuz:
            etkin = {}
            while kuyruk or etkin:
                dur_mu()
                while len(etkin) < isci and any(map(hazir, kuyruk)):
                    ad = next(a for a in kuyruk if hazir(a))           # yaşayan öğrencinin sonraki parçası, önceki parça diske yazılıp doğrulanınca başlar
                    kuyruk.remove(ad)
                    etkin[havuz.submit(_is, ad, girdi(ad))] = ad
                    kilit.kosan[ad] = time.monotonic()
                kilit.simdiki = sum(agir(a) for a in etkin.values())
                for f in cf.wait(etkin, timeout=1, return_when=cf.FIRST_COMPLETED).done:
                    ad = etkin.pop(f)
                    r = f.result()
                    kilit.kosan.pop(ad)
                    kaydet(ad, *r)
                kilit.kontrol()
            havuz.shutdown()
            havuz = None
        for ad in kuyruk + yalniz:
            dur_mu()
            kilit.kontrol()
            kilit.simdiki = agir(ad)
            kilit.kosan[ad] = time.monotonic()
            r = _is(ad, girdi(ad), veri)
            kilit.kosan.pop(ad)
            kaydet(ad, *r)
        kilit.etkin = "rapor ve son kaynak denetimi"
        son = {k: sha(v) for k, v in deney.hazirla(proje).items()}
        dogrula(son == json.loads(kim)["kaynaklar"], "Koşu sırasında bir kaynak değişti. Sonuç geçersiz.")
        kilit.kontrol()
        olcumler = {a: s["olcum"] for a, s in sonuc.items()}
        denetim = deney.son_denetim(olcumler, ozel, veri)               # son durumlar geri okunup sınanmadan tamamlandı damgası basılmaz
        dosyalar = deney.rapor(olcumler, {a: s["sure"] for a, s in sonuc.items()}, True, denetim)
        for ad, b in dosyalar.items():
            if not (cikti / ad).exists() or (cikti / ad).read_bytes() != b:
                kilit.kontrol()
                damga.unlink(missing_ok=True)
                yaz(cikti / ad, b)
        tamam = kodla({"deney": iz, "asama": n, "kaynaklar_korundu": True, "ozetler": {k: sha(b) for k, b in dosyalar.items()},
                       "birimler": {a: sha((cikti / "birimler" / (a + ".json")).read_bytes()) for a in isler}, "ozel": {a: sonuc[a]["ag"] for a in isler}})
        if not damga.exists() or damga.read_bytes() != tamam:
            kilit.kontrol()
            yaz(damga, tamam)
        print(f"TEST013 tamamlandı · {n}/{n} · bu oturum {time.monotonic() - kilit.t0:.0f} sn · birikimli aşama hesabı {sum(s['sure'] for s in sonuc.values()):.0f} sn")
        print("SONUC", cikti, flush=True)
    finally:
        if havuz:                                                       # yarım iş: işçiler havuzun iç durumuna bakılmadan kapatılır
            for pid in isciler or [p.pid for p in mp.active_children()]:
                try:
                    os.kill(pid, signal.SIGKILL)
                    os.waitpid(pid, 0)
                except (ProcessLookupError, ChildProcessError):         # zaten bitmiş veya havuz ipliği toplamış
                    pass
        kilit.birak()


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, durdur)
    signal.signal(signal.SIGINT, durdur)
    try:
        if len(sys.argv) != 3:
            raise ValueError("Kullanım: python calistir.py PROJE_KÖKÜ ÇIKTI_KLASÖRÜ")
        calistir(Path(sys.argv[1]), Path(sys.argv[2]))
    except BaseException as exc:
        # Çıkış, kapanan havuzun ipliklerini beklemez; kayıtlar bu noktadan önce diske yazılıp doğrulanmıştır.
        dur = _DUR or isinstance(exc, KeyboardInterrupt)
        print("Durduruldu. Doğrulanmış aşamalar aynı dizinde korunuyor." if dur else f"TEST013 durdu ({type(exc).__name__}) · {exc}", flush=True)
        os._exit(130 if dur else 1)

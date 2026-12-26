"""TEST010 CPU koşusu. Kullanıcı girdisi yalnızca Colab defterinde alınır."""
import sys
sys.dont_write_bytecode = True
import hashlib
import io
import json
import os
import platform
import re
import secrets
import threading
import time
from pathlib import Path

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
import deney

NABIZ = 15
KILIT_OMRU = 180


def dogrula(kosul, mesaj):
    if not kosul:
        raise RuntimeError(mesaj)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def kodla(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False,
                       indent=1) + "\n").encode("utf-8")


def yaz(path, data):
    """Aynı dizinde önce geçici dosya, sonra atomik değiştirme ve geri okuma."""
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
        dogrula(not set(yol.parts).intersection({"Shareddrives", ".shortcut-targets-by-id"}),
                "Paylaşımlı alan veya kısayol üzerinden kayıt yapılamaz.")
    dogrula(c != p and c not in p.parents, "Çıktı için ayrı bir deney dizini gerekir.")
    if p in c.parents:
        parca = c.relative_to(p).parts
        dogrula(len(parca) >= 2 and parca[0] == "TEST010" and
                not parca[1].lower().startswith("teslim"),
                "Proje içinde yalnız TEST010 sonuç alt dizinine yazılabilir.")
    dogrula(not any(x.is_symlink() for x in
                    [cikti, cikti / "birimler", cikti / "ozel", cikti / "kilit"]),
            "Çıktı dizini simgesel bağlantı içeriyor.")


class Oturum:
    def __init__(self, cikti):
        self.path = cikti / "kilit"
        self.im = secrets.token_hex(16).encode()
        self.dur = threading.Event()
        self.ip = threading.Thread(target=self.izle, daemon=True)
        self.bilgi = "Kaynaklar doğrulanıyor"
        self.t0 = time.monotonic()
        self.sorun = None

    def al(self):
        for _ in range(2):
            try:
                with self.path.open("xb") as f:
                    f.write(self.im)
            except FileExistsError:
                try:
                    if time.time() - self.path.stat().st_mtime < KILIT_OMRU:
                        raise RuntimeError("Başka bir TEST010 oturumu etkin. Bağlantı koptuysa "
                                           "son kayıttan üç dakika sonra yeniden deneyin.")
                    self.path.unlink()
                except FileNotFoundError:
                    pass
                continue
            self.kontrol()
            self.ip.start()
            return
        raise RuntimeError("Kayıt kilidi alınamadı.")

    def kontrol(self):
        dogrula(not self.sorun and self.path.read_bytes() == self.im,
                "Kayıt kilidi kaybedildi, yazma durduruldu.")

    def izle(self):
        while not self.dur.wait(NABIZ):
            try:
                self.kontrol()
                os.utime(self.path, None)
                print(f"{self.bilgi} · {int(time.monotonic()-self.t0)} sn", flush=True)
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
    return {"python": platform.python_version(), "numpy": np.__version__,
            "makine": platform.machine(), "isler": list(isler),
            "kod": {p.name: sha(p.read_bytes()) for p in sorted(src.glob("*.py"))},
            "kaynaklar": {k: sha(v) for k, v in veri.items()}}


def yukle(dizin, ad, iz):
    try:
        kayit = json.loads((dizin / "birimler" / (ad + ".json")).read_bytes())
        dosya = (dizin / "ozel" / (ad + ".npz")).read_bytes()
        icerik = kayit["icerik"]
        if (sha(kodla(icerik)) == kayit["sha256"] and icerik["deney"] == iz and
                icerik["ad"] == ad and icerik["ag"] == sha(dosya)):
            return icerik["olcum"]
    except (FileNotFoundError, KeyError, TypeError, ValueError):
        pass
    return None


def calistir(proje, cikti):
    yol_kontrol(proje, cikti)
    isler = list(deney.JOBS)
    dogrula(isler and len(set(isler)) == len(isler) and
            all(re.fullmatch(r"[A-Za-z0-9_-]+", ad) for ad in isler),
            "Aşama adları geçersiz.")
    cikti.mkdir(parents=True, exist_ok=True)
    kilit = Oturum(cikti)
    kilit.al()
    try:
        print("TEST010 · CPU · Kaynaklar doğrulanıyor.", flush=True)
        veri = deney.hazirla(proje)
        kim = kodla(kimlik(veri, isler))
        iz = sha(kim)
        sabit = cikti / "kimlik.json"
        kilit.kontrol()
        if sabit.exists():
            dogrula(sabit.read_bytes() == kim, "Kaynak, kod veya Python/NumPy sürümü "
                    "değişmiş. Eski koşuyla birleştirilmedi. Ayrı bir çıktı dizini seçin.")
        else:
            dogrula(not any((cikti / x).exists() for x in
                            ["birimler", "ozel", "TAMAM.json", "TEST010.json", "rapor.md"]),
                    "Mevcut klasörün deney kimliği eksik. Üzerine yazılmadı.")
            yaz(sabit, kim)
        for alt in ("birimler", "ozel"):
            (cikti / alt).mkdir(exist_ok=True)
        sonuc = {ad: yukle(cikti, ad, iz) for ad in isler}
        bekleyen = [ad for ad in isler if sonuc[ad] is None]
        n = len(isler)
        print(f"{n-len(bekleyen)}/{n} doğrulandı · {len(bekleyen)} aşama kaldı.", flush=True)
        damga = cikti / "TAMAM.json"
        if bekleyen:
            damga.unlink(missing_ok=True)
        for i, ad in enumerate(bekleyen, n-len(bekleyen) + 1):
            kilit.kontrol()
            kilit.bilgi = f"{i}/{n} çalışıyor · {ad}"
            t = time.monotonic()
            olcum, ag = deney.kos(ad, veri)
            dogrula(isinstance(olcum, dict), "Aşama ölçümü geçersiz.")
            with np.load(io.BytesIO(ag), allow_pickle=False) as z:
                dogrula(z.files and all(not z[k].dtype.hasobject for k in z.files),
                        "Ağ dosyası geçersiz.")
            icerik = {"deney": iz, "ad": ad, "ag": sha(ag), "olcum": olcum}
            kayit = kodla({"icerik": icerik, "sha256": sha(kodla(icerik))})
            kilit.kontrol()
            yaz(cikti / "ozel" / (ad + ".npz"), ag)
            kilit.kontrol()
            yaz(cikti / "birimler" / (ad + ".json"), kayit)
            sonuc[ad] = yukle(cikti, ad, iz)
            dogrula(sonuc[ad] is not None, "Aşama doğrulanamadı " + ad)
            print(f"{i}/{n} kaydedildi · {ad} · {time.monotonic()-t:.1f} sn", flush=True)

        kilit.bilgi = "Rapor hazırlanıyor"
        kilit.kontrol()
        rapor, metin = deney.rapor(sonuc)
        dosyalar = {"TEST010.json": kodla(rapor), "rapor.md": metin.encode("utf-8")}
        for ad, b in dosyalar.items():
            if not (cikti / ad).exists() or (cikti / ad).read_bytes() != b:
                kilit.kontrol()
                damga.unlink(missing_ok=True)
                yaz(cikti / ad, b)
        tamam = kodla({"deney": iz, "asama": n,
                       "ozetler": {k: sha(b) for k, b in dosyalar.items()},
                       "birimler": {a: sha((cikti / "birimler" / (a + ".json")).read_bytes())
                                    for a in isler}})
        if not damga.exists() or damga.read_bytes() != tamam:
            kilit.kontrol()
            yaz(damga, tamam)
        print(f"TEST010 tamamlandı · {n}/{n} · {time.monotonic()-kilit.t0:.1f} sn")
        print("Rapor dosyaları rapor.md ve TEST010.json", flush=True)
    finally:
        kilit.birak()


if __name__ == "__main__":
    try:
        if len(sys.argv) != 3:
            raise ValueError("Kullanım: python calistir.py PROJE_KÖKÜ ÇIKTI_KLASÖRÜ")
        calistir(Path(sys.argv[1]), Path(sys.argv[2]))
    except KeyboardInterrupt:
        print("Durduruldu. Doğrulanmış aşamalar aynı dizinde korunuyor.", flush=True)
        sys.exit(130)
    except Exception as exc:
        print(f"TEST010 durdu ({type(exc).__name__}) · {exc}", flush=True)
        sys.exit(1)

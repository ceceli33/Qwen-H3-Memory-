"""QHM 120'yi yalnız açık sentetik kaynaklardan geri kur. Ağ bağlantısı kullanmaz."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

BURADA = Path(__file__).resolve().parent
DENEY = "QHM_120"
ZIP = DENEY + "_Deneyler.zip"
INDEKS = "bba4412ec34f1222f1c792fc8df58658544cea34ad111aa52f99576b27e5396e"
SAATLER = "0abcbb63f99e471789c34d4d363af6a2b11682b61680bfd62f3d361d9bac0f1a"
OZGUN_ZIP = "b2c28b00cf8729df7b81c153c3183b7a8f94cbbdceb7209c30379e2fcad33807"
SON = "45d883b13fb68d39cd8c88bcf6fa32adc030bf4babb4bd6d94ae5dbf5530687d"
RAPOR = "8e86548866a36fec66ee60a69b0478bca9bd1e9dc1c90a8a6caacb62f1be01a5"


def ozet(veri):
    return hashlib.sha256(veri).hexdigest()


def dogrula(kosul, ileti):
    if not kosul:
        raise ValueError(ileti)


def acik_kaynak():
    # Yalnız özgün listedeki dosyaları al. Klasördeki fazladan dosyaları çalıştırma.
    yol = BURADA / "kaynak"
    veri = (yol / "ACIK.sha256").read_bytes()
    dogrula(ozet(veri) == "385d12e1a7213c7ff9a1545b37e71195155be9bb26ddc29afbef12f91dab8778", "Açık dosya listesi değişmiş.")
    belge = (BURADA / "dosyalar.json").read_bytes()
    dogrula(ozet(belge) == SAATLER, "Dosya tarihleri eşleşmedi.")
    tarihler = json.loads(belge)
    saat = tarihler["metin"]
    dosyalar, bekle = {}, {}
    for satir in veri.decode().splitlines():
        deger, ad = satir.split("  ", 1)
        ham = (yol / ad).read_bytes()
        dogrula(ozet(ham) == deger, f"İçerik değişmiş veya eksik • {ad}")
        k = "README.md" if ad == "DENEY_NOTLARI.md" else ad
        dosyalar[k], bekle[k] = ham, deger
    dogrula(len(dosyalar) == 61, "Kaynak listesi eksik.")
    # 20 yerel kayıt için yalnız doğrulama değerlerini oturum günlüğünden oku.
    for s in json.loads(dosyalar["sonuclar/zincir.json"]):
        i = s["oturum"]
        ad = f"sonuclar/{i:02d}.q120"
        bekle[ad] = s["ag"]
        saat[ad] = tarihler["oturum_saatleri"][i-1]
    sira = sorted(bekle, key=lambda ad: Path(ad).parts)
    ozgun = "".join(bekle[k] + "  " + k + "\n" for k in sira).encode()
    dogrula(ozet(ozgun) == INDEKS, "Özgün arşiv listesi eşleşmedi.")
    bekle["SHA256SUMS"] = INDEKS
    dosyalar["SHA256SUMS"] = ozgun
    saat = {k:saat[k] for k in [*sira, "SHA256SUMS"]}
    dogrula(len(bekle) == 82 and bekle["sonuclar/20.q120"] == SON, "Kayıt listesi eksik.")
    for k in ("sonuclar/zincir.json", "denetim/TEKRAR.json"):
        gunluk = json.loads(dosyalar[k])
        dogrula(len(gunluk) == 20, k)
        for i, kayit in enumerate(gunluk, 1):
            kok = f"sonuclar/{i:02d}"
            dogrula(kayit["oturum"] == i and kayit["sha"] == bekle[kok+".json"]
                    and kayit["ag"] == bekle[kok+".q120"], kok)
    rapor = (BURADA / "QHM_120_Rapor.pdf").read_bytes()
    dogrula(ozet(rapor) == RAPOR, "PDF özeti uyuşmadı.")
    print("62 kaynak ve sonuç dosyası, iki deney zinciri ve rapor doğrulandı.", flush=True)
    return bekle, saat, dosyalar


def uret(kok, bekle, dosyalar):
    # Deneyin kendi işlevi her aşamada bir önceki kaydı yeniden açar.
    try:
        import numpy as np
    except ImportError as exc:
        raise ValueError("NumPy bulunamadı. Kurulum adımlarını izleyin.") from exc
    if np.__version__ != "2.3.5":
        print("Bu NumPy sürümü referanstan farklı. Birebir doğrulama yine zorunlu.")
    for ad, ham in dosyalar.items():
        dosya = kok / ad
        dosya.parent.mkdir(parents=True, exist_ok=True)
        dosya.write_bytes(ham)
    sys.path.insert(0, str(kok))
    import tur
    from ag import Ag
    z = kok / "sonuclar"
    x = tur.hazirla(tur.SEED)
    dogru, rapor = tur.karma(tur.SEED, x[-1])
    ag = Ag(*x[:5])
    for i in range(1, 21):
        kayit = json.loads((z / f"{i:02d}.json").read_bytes())["hat"]
        dogrula(ozet(ag.kaydet()) == kayit["bas"], f"{i}. oturumun başlangıcı eşleşmedi.")
        for satir in kayit["adim"]:
            t = ag.t
            sonuc = tur.adim(ag, *x[5:7], dogru[t], rapor[t])
            dogrula(sonuc == satir["sayim"] and satir["t"] == ag.t
                    and ozet(ag.kaydet()) == satir["sha"], f"{ag.t}. adım eşleşmedi.")
        ad = f"sonuclar/{i:02d}.q120"
        ham = ag.kaydet()
        dogrula(ozet(ham) == bekle[ad] == kayit["son"], ad)
        (kok / ad).write_bytes(ham)
        ag = Ag.ac((kok / ad).read_bytes())
        dogrula(ag.kaydet() == ham, ad)
        print(f"Oturum {i:02d}/20 • adım {ag.t}/240", flush=True)
    dogrula(ag.t == 240 and ag.m[:, 5:].sum() == 57, "Son ağ doğrulanamadı.")
    # Bir kopyanın yeni bildirim alabildiğini doğrula. Asıl 240. adım dosyasına dokunma.
    kopya = Ag.ac(ag.kaydet())
    kopya.adim(np.zeros((27, 4), dtype="i1"))
    dogrula(kopya.t == 241 and ag.t == 240, "Devam sınaması başarısız.")
    subprocess.run([sys.executable, "-B", "denetim/incele.py"], cwd=kok, check=True)


def paketle(kok, hedef, bekle, saat):
    with ZipFile(hedef, "x", compression=ZIP_DEFLATED, compresslevel=9) as z:
        for ad, zaman in saat.items():
            ham = (kok / ad).read_bytes()
            dogrula(ozet(ham) == bekle[ad], ad)
            bilgi = ZipInfo(DENEY + "/" + ad, (2026, 12, 29, *map(int, zaman.split(":"))))
            bilgi.create_system = 3
            bilgi.external_attr = 0o100644 << 16
            z.writestr(bilgi, ham, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(hedef) as z:
        dogrula(z.testzip() is None and len(z.namelist()) == 82, "ZIP bozuk.")
        for ad, deger in bekle.items():
            dogrula(ozet(z.read(DENEY + "/" + ad)) == deger, ad)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kontrol", action="store_true", help="NumPy kurmadan açık dosyaları denetle.")
    p.add_argument("--hedef", type=Path, default=BURADA / "kurtarilan", help="Yeni bir dizin seçin.")
    args = p.parse_args()
    bekle, saat, dosyalar = acik_kaynak()
    if args.kontrol:
        return
    hedef = args.hedef.absolute()
    if hedef.exists() or hedef.is_symlink():
        raise ValueError("Hedef zaten var. Mevcut dosyalar korunuyor. --hedef ile yeni bir ad verin.")
    if not __debug__:
        raise ValueError("Python -O kullanmayın.")
    sys.dont_write_bytecode = True
    for k in ("MKL_NUM_THREADS","BLIS_NUM_THREADS","OMP_NUM_THREADS","OPENBLAS_NUM_THREADS",
              "NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
        os.environ[k] = "1"
    hedef.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=hedef.parent, prefix=".qhm120-") as gecici:
        calisma = Path(gecici) / "teslim"
        kok = calisma / DENEY
        kok.mkdir(parents=True)
        uret(kok, bekle, dosyalar)
        paketle(kok, calisma / ZIP, bekle, saat)
        if hedef.exists() or hedef.is_symlink():
            raise ValueError("Hedef kullanımda.")
        calisma.rename(hedef)
    print("KURTARILDI • 82/82 dosya • 20/20 ağ kaydı • 240 adım • 57 ek bağlantı")
    print("Son ağ SHA-256", SON)
    print("Paket", hedef / ZIP)
    if ozet((hedef / ZIP).read_bytes()) == OZGUN_ZIP:
        print("ZIP de özgün arşivle bayt bayt aynı.")
    else:
        print("82 dosya aynı. ZIP kapsayıcısı farklı. Sıkıştırma sürümünü kontrol edin.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, AssertionError, subprocess.CalledProcessError, ImportError) as e:
        print("Kurtarma durdu.", e, file=sys.stderr)
        print("Eksiksiz bir kopya ve desteklenen ortam için README.md belgesine bakın.",file=sys.stderr)
        sys.exit(1)

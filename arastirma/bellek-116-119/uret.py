"""Üç dizinin yayıma alınmayan sentetik örneklerini ve katsayılarını yerelde üret.

Bölüm dizininde çalıştırın: python3 -B uret.py
Şablonlar deneylerin kendi kodundan gelir. Önceden var olan dosyalar değişmez.
"""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent
A = Path("QHM_117_Baglarca_3B")
B = Path("QHM_118")
C = Path("QHM_119")
OUT = Path("sonuclar")
EX = OUT / "ornek"
ENV = dict(os.environ, PYTHONHASHSEED="0", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1",
           OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
           NUMEXPR_NUM_THREADS="1", BLIS_NUM_THREADS="1")


def read(name):
    return json.loads((ROOT / name).read_bytes())


def expected():
    data = read(A / OUT / "03.json")["ornek"]
    refs = {A / EX / "ag.b3d": data["ag_sha"], A / EX / "olay.avb": data["dka_sha"]}
    for folder, step, names, params in [
        (B, 6, ("gece.b3d", "gunduz.b3d", "iz.npz", "olay.avb"), 2),
        (C, 2, ("ilk.b3d", "yerel.b3d", "hedef.npy", "kod.npy", "yon.npy", "olay.avb"), 5),
    ]:
        chain = read(folder / OUT / "zincir.json")
        for name in names:
            refs[folder / EX / name] = chain[step - 1]["ornek"][name]
        refs[folder / OUT / f"{params:02d}.json"] = chain[params - 1]["sha"]
        locked = read(folder / OUT / "kilit.json")["dosyalar"]
        for name in ("temel/ornek/ag.b3d", "temel/ornek/olay.avb"):
            refs[folder / name] = locked[name]
        if folder == C:
            for name in ("ornek118/gece.b3d", "ornek118/olay.avb", "ornek118/02.json"):
                refs[folder / name] = locked[name]
    return refs


def verify(path, digest):
    if not path.is_file() or sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"Özet uyuşmuyor. Dosya yazılmadı. {path.name}")


def run(folder, *args):
    return subprocess.check_output([sys.executable, "-B", *map(str, args)], cwd=folder, env=ENV)


def generate(tmp):
    # İlk iki kaynağı doğrudan kullan. 119, içe aktarımda 118'in katsayılarını okur.
    for folder in (A, B, C):
        (tmp / folder / OUT).mkdir(parents=True)
    print("117 3B • Örnek ağ ve bellek üretiliyor.", flush=True)
    run(ROOT / A, "deney.py", 3, tmp / A / OUT)
    print("118 • Katsayılar ve iki ağ üretiliyor.", flush=True)
    params = run(ROOT / B, "tur.py", 2, tmp / B / OUT)
    (tmp / B / OUT / "02.json").write_bytes(params)
    run(ROOT / B, "tur.py", 6, tmp / B / OUT)

    print("119 • Yerel düzeltme ve güven hesabı yineleniyor.", flush=True)
    for folder in (B, C):
        base = tmp / folder / "temel/ornek"
        base.mkdir(parents=True)
        for name in ("ag.b3d", "olay.avb"):
            (base / name).write_bytes((tmp / A / EX / name).read_bytes())
    old = tmp / C / "ornek118"
    old.mkdir()
    (old / "02.json").write_bytes(params)
    for name in ("olay.avb", "gece.b3d"):
        (old / name).write_bytes((tmp / B / EX / name).read_bytes())
    # Yalnızca kilitteki Python kaynaklarını geçici dizine kopyala.
    for path in (ROOT / C).rglob("*.py"):
        name = path.relative_to(ROOT / C)
        if name.as_posix() in read(C / OUT / "kilit.json")["dosyalar"]:
            dst = tmp / C / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(path.read_bytes())
    run(tmp / C, "tur.py", 2, tmp / C / OUT)
    (tmp / C / OUT / "05.json").write_bytes(run(tmp / C, "tur.py", 5, tmp / C / OUT))


def main():
    refs = expected()
    missing = []
    for name, digest in refs.items():
        p = ROOT / name
        if p.resolve() != p:
            raise SystemExit(f"Bağlantılı yola yazılamaz. {name}")
        if p.exists():
            verify(p, digest)
        else:
            missing.append(name)
    if missing:
        with TemporaryDirectory() as folder:
            tmp = Path(folder)
            generate(tmp)
            for name, digest in refs.items():
                verify(tmp / name, digest)
            for name in missing:
                p = ROOT / name
                p.parent.mkdir(parents=True, exist_ok=True)
                with p.open("xb") as f:
                    f.write((tmp / name).read_bytes())
    print(f"{len(refs)} özet eşleşti. {len(missing)} dosya oluşturuldu.", flush=True)
    for folder in (A, B, C):
        flags = ["--kontrol"] if folder == A else []
        print(folder, run(ROOT / folder, "yonet.py", *flags).decode().strip())


if __name__ == "__main__":
    main()

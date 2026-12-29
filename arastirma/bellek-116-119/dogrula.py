"""Açık dosyaları ve sayımları çevrimdışı denetle. Eğitim veya NumPy gerekmez."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from uret import ROOT, expected

if not __debug__:
    raise SystemExit("Denetimler açık olmalı. Python -O kullanmayın.")


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def read(file):
    return json.loads(file.read_bytes())


def check(folder, local):
    d = ROOT / folder
    manifest = {}
    for row in (d / "SHA256SUMS").read_text(encoding="utf8").splitlines():
        value, name = row.split("  ", 1)
        file = d / name
        assert file.resolve().is_relative_to(d) and not file.is_symlink()
        assert file not in manifest and digest(file) == value, name
        manifest[file] = value
    for file, value in local.items():
        if file.is_relative_to(d):
            assert file not in manifest
            if file.exists():
                assert digest(file) == value, file
            manifest[file] = value

    out = d / "sonuclar"
    legacy = (d / "KILIT.json").is_file()
    lock = d / "KILIT.json" if legacy else out / "kilit.json"
    sources = read(lock) if legacy else read(lock)["dosyalar"]
    for name, value in sources.items():
        assert manifest[d / name] == value, name

    chains = [out / ("ZINCIR.json" if legacy else "zincir.json"), d / "denetim/TEKRAR.json"]
    files = [out / f"{i:02d}.json" for i in range(1, 11)]
    for path in chains:
        log = read(path)
        assert len(log) == 10
        prev = digest(lock)
        for i, (row, file) in enumerate(zip(log, files), 1):
            assert row["sira" if legacy else "tur"] == i and row["onceki"] == prev, path
            assert row["sonuc" if legacy else "sha"] == manifest[file], file
            assert row["baslangic"] <= row["bitis"]
            if i > 1:
                assert log[i - 2]["bitis"] <= row["baslangic"]
            if legacy:
                payload = json.dumps(row, indent=1, ensure_ascii=False, sort_keys=True) + "\n"
                prev = sha256(payload.encode()).hexdigest()
            else:
                prev = manifest[file]
    n = sum(f.is_file() for f in files)
    print(f"{folder} • İki koşuda 10 tur eşleşti. {n} sonuç dosyası okundu, {10-n} yerel sonuç yalnız özetle denetlendi.")


def results(folder, *indices):
    for i in indices:
        row = read(ROOT / folder / "sonuclar" / f"{i:02d}.json")
        yield row.get("sonuc", row)


def scores():
    checks = [g[k]["karar"] for x in results("QHM_116", 6, 10)
              for g in x["gruplar"].values() for k in ("bagimsiz", "ortak")]
    assert len(checks) == 8 and all(c["koruma"] and not c["uygulama"] for c in checks)
    groups = next(results("QHM_117", 6))["gruplar"]
    assert sum(c["kollar"]["ag"]["yeni"] for g in groups.values() for c in g.values()) == 11456
    assert sum(g["ozet"]["kollar"]["birlesik"]["yeni"]
               for g in results("QHM_117_Baglarca_3B", 4, 5)) == 6467
    prev = Counter()
    for g in results("QHM_118", 7, 8):
        prev.update(g["toplam"]["karma"])
    assert (prev["gunduz"], prev["gece"], prev["eski_kayip"]) == (4044, 5107, 0)
    assert (prev["tek_yon_ek"], prev["ek"]) == (2574, 2067)
    stats = {}
    count = 0
    for g in results("QHM_119", 6, 7):
        count += g["ucuncu"]
        for name, row in g["toplam"].items():
            assert Counter(row) == sum((Counter(w["kollar"][name]) for w in g["dunyalar"]), Counter())
            stats.setdefault(name, Counter()).update(row)
    a = stats["yerel"]
    assert (stats["ilk"]["dogru"], stats["tam"]["dogru"], a["dogru"]) == (3209, 4077, 4080)
    assert (a["duzelen"], a["bozulan"], a["ac"], a["kapat"]) == (913, 42, 561, 503)
    assert (a["korunan_dogru"] + a["gec_dogru"], a["eski_kayip"] + a["gec_kayip"]) == (5398, 0)
    assert (stats["tarama"]["cozum"], a["cozum"], count) == (17280, 11024, 1364)
    print("Ana sayımlar doğrulandı. QHM 119 • 4.080 / 4.320 doğru, korunan 5.398 doğruda kayıp yok.")


if __name__ == "__main__":
    local = {ROOT / path: value for path, value in expected().items()}
    assert len(local) == 21
    for folder in ("QHM_116", "QHM_117", "QHM_117_Baglarca_3B", "QHM_118", "QHM_119"):
        check(folder, local)
    scores()

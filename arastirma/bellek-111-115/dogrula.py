"""QHM 111–115 arşivindeki beş bağımsız doğrulayıcıyı sırayla çalıştırır."""
from pathlib import Path
import json
import subprocess
import sys

if not __debug__:
    raise SystemExit("Denetim için Python optimizasyonunu kapatın.")

root = Path(__file__).resolve().parent
for test in range(111, 116):
    folder = root / f"QHM_{test}"
    print(f"QHM {test}", flush=True)
    subprocess.run([sys.executable, "-B", "dogrula.py"], cwd=folder, check=True)

doc = json.loads((root/"QHM_115/ana/SONUC.json").read_text(encoding="utf-8"))
for group, targets in zip("AB", ((7301, 6104, 7422), (7233, 6296, 7460))):
    groups = doc[group]["standart"]["groups"]
    arms = groups["hepsi"]["arms"]
    for method, target, passed in zip(("Q113","Q114","celiski"), targets,(5,1,4)):
        assert arms[method]["N"] == 7680
        assert arms[method]["full"] == target
        assert arms[method]["passed"] == passed
    assert not groups["kopya"]["arms"]["celiski"]["pass"]
assert not doc["decision"]["promote"]
print("5/5 arşiv denetimi ve son karşılaştırma doğrulandı. Yeni eğitim yapılmadı.")

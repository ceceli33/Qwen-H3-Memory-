"""Ortak, daha önce yayımlanmış TEST010 motorunu aynı depo içinden yükler."""
from pathlib import Path
import importlib.util
import sys

DIZIN = Path(__file__).resolve().parents[3] / "TEST010" / "REV1" / "src"
if not (DIZIN / "deney.py").is_file():
    raise ImportError("Birim testleri için depoyu TEST010/REV1 ile birlikte indirin.")
sys.path.insert(0, str(DIZIN))
try:
    spec = importlib.util.spec_from_file_location("_qhm_d10", DIZIN / "deney.py")
    motor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(motor)
finally:
    sys.path.remove(str(DIZIN))

ARMS, COPIES, ORIGINS = motor.ARMS, motor.COPIES, motor.ORIGINS
Gate, Net, q = motor.Gate, motor.Net, motor.q
hazirla, kos, network = motor.hazirla, motor.kos, motor.network
probes, score = motor.probes, motor.score

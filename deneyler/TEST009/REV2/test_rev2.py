from pathlib import Path
import json
import pytest
from dogrula import denetle

DIZIN = Path(__file__).resolve().parent


def test_acik_sayilar_ve_defter():
    sayilar = json.loads((DIZIN / "sonuc.json").read_text(encoding="utf-8"))
    defter = json.loads((DIZIN / "QHM_TEST009_REV2_CPU.ipynb").read_text(encoding="utf-8"))
    kod, = [c for c in defter["cells"] if c["cell_type"] == "code"]
    assert not kod["outputs"] and kod["execution_count"] is None
    ortam = {"__name__": "acik"}
    exec("".join(kod["source"]), ortam)
    assert ortam["veri"] == sayilar
    assert ortam["sonuc"] == denetle(sayilar) == {
        "D1": (6, ["unutma_fark"]), "D2": (5, ["N1_geri"])
    }


def test_eksik_veya_degisik_olcum():
    s = json.loads((DIZIN / "sonuc.json").read_text(encoding="utf-8"))
    s["D2"]["KAPI"]["esler"][0]["N1"] += 1
    with pytest.raises(ValueError, match="ortalama"):
        denetle(s)
    s["D2"]["KAPI"]["esler"].pop()
    with pytest.raises(ValueError, match="Altı"):
        denetle(s)

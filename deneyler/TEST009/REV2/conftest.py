"""REV1 defterinin üreteç sınaması için geçici ve çıktısız bir kopya kur."""
import pytest

@pytest.fixture(autouse=True)
def kaynak_defter(request, monkeypatch, tmp_path):
    if request.node.name != "test_defter_tek_hucre_kaynak_ozdesligi_ve_yasak_icerik":
        return
    m = request.module
    kaynak = {a: (m.BURASI / a).read_text(encoding="utf-8") for a in m.q.DOSYALAR}
    for a, s in kaynak.items():
        (tmp_path / a).write_text(s, encoding="utf-8")
    (tmp_path / "QHM_TEST009_CPU.ipynb").write_text(m.q.defter_uret9(kaynak), encoding="utf-8")
    monkeypatch.setattr(m, "BURASI", tmp_path)

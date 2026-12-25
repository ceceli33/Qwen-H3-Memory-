# TEST006 · TEST006-REV1

Yeni bağlantılar fayda sağladı. Öğrenilen kayıt seçici sabit kuralı geçemedi.

[Sonuç raporu](SONUC.md) · [Deney planı](DENEY_PLANI.md) · [Colab](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST006/60eba3f5341aa804/K0001-b7852391/QHM_TEST006_CPU.ipynb)

CPU kullanır. Özgün koşu önceki deneylerin doğrulanmış özel arşivlerini gerektirir. Birim testleri yapay girdilerle çalışır. Colab bağlantısı kaynak defterini açar.

Bu klasörde sınamaları çalıştırmak için

```bash
python -m pip install numpy pytest
python -m pytest -q test_qhm_006.py
```

Dosya denetimi için `sha256sum -c SHA256SUMS.txt` çalıştırın.

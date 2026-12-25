# TEST003 · TEST003-REV1

1013-B’nin doğruluğu beşinci nötr işarette %93,3’ten %59,5’e düştü.

[Sonuç raporu](SONUC.md) · [Deney planı](DENEY_PLANI.md) · [Colab](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST003/36641a1f7a216bb0/K0001-3819d5dd/QHM_TEST003_CPU.ipynb)

CPU kullanır. Özgün koşu önceki deneylerin doğrulanmış özel arşivlerini gerektirir. Birim testleri yapay girdilerle çalışır. Colab bağlantısı kaynak defterini açar.

Bu klasörde sınamaları çalıştırmak için

```bash
python -m pip install numpy pytest
python -m pytest -q test_qhm_003.py
```

Dosya denetimi için `sha256sum -c SHA256SUMS.txt` çalıştırın.

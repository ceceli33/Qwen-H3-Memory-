# TEST005 · TEST005-REV1

Üç karar sonrası tek sonuçla 194 parametreli D kolu %78,5, donmuş ağ %48,5 doğruluk sağladı.

[Sonuç raporu](SONUC.md) · [Deney planı](DENEY_PLANI.md) · [Colab](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST005/e9a9cfa45739e923/K0001-3293dc20/QHM_TEST005_CPU.ipynb)

CPU kullanır. Özgün koşu önceki deneylerin doğrulanmış özel arşivlerini gerektirir. Birim testleri yapay girdilerle çalışır. Colab bağlantısı kaynak defterini açar.

Bu klasörde sınamaları çalıştırmak için

```bash
python -m pip install numpy pytest
python -m pytest -q test_qhm_005.py
```

Dosya denetimi için `sha256sum -c SHA256SUMS.txt` çalıştırın.

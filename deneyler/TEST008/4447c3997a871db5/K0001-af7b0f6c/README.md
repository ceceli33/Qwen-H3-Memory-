# TEST008 REV1 · Yeni beceri neden kayboluyor?

[Resmî rapor](SONUC.md) · [Sayısal tablolar](sonuc.json) · [Deney planı](DENEY_PLANI.md) · [Karar ölçütleri](KARAR_SOZLESMESI.md) · [Tasarım gerekçeleri](MIMARI_GEREKCELER.md) · [Colab](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST008/4447c3997a871db5/K0001-af7b0f6c/QHM_TEST008_CPU.ipynb)

**Hüküm olumsuz.** 48 aşama tamamlandı. Olgunlaşan bellek her iki doğrulamada daha az unuttu. İlk öğrenme 2,6 ve 2,4 yüzde puan geride kaldı. Eski ortama dönüş sonunda yeni becerideki avantaj yalnız 0,3 ve 1,3 puandı. Üç bağımsız kökenle genelleme sınırlı.

12 kopyada önceki tekrarlayan çekirdeği geri takınca yeni beceri ortalama %70,2’den %78,7’ye çıktı. Bu müdahale kaybı araştırmak içindir. Öğrenciye eski ağırlıklar verilerek kazanılmış bir sonuç değildir.

## Çalıştırma

CPU ve NumPy yeterlidir. Qwen çağrılmaz. Özgün koşu TEST002, TEST004, TEST005 ve TEST007 REV2 arşivlerinin doğrulanmış özel kopyalarını gerektirir. Özel kayıtlar bu depoda bulunmaz. Yapay veriyle birim testleri için klasörde şu komutları çalıştırın.

```bash
python -m pip install -r requirements.txt
python -m pytest -q test_qhm_008.py
sha256sum -c SHA256SUMS.txt
```

sonuc.json rapordaki tabloların metin biçimindeki hücrelerini içerir. Tasarım denemelerinin rakamları resmî doğrulama sonuçlarından ayrıdır.

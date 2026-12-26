# TEST010 REV1 · Geçici iz ve bağlantı seçimi
[Colab sayı denetimi](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST010/REV1/QHM_TEST010_CPU.ipynb) · [Colab sonuç raporu](SONUC.md) · [Plan](DENEY_PLANI.md) · [Ölçümler](sonuc.json)

18 birim ve 11 kolda geçici iz, sürekli açık kola göre erken doğruluğu ilk öğrenmede 1,35 ve uyumda 2,02 yüzde puan artırdı. Dört mekanizma birlikte O2 sonunda 1,52 ve 2,02 puan geriledi. Seçici koruma karışık frenlerden daha iyi görünse de ilk öğrenme panelinde eski beceri sürekli açık kola göre 1,99 puan geriledi. Gürültüde de 12 bağlantı eklendi. İhtiyaca göre büyüme henüz gösterilemedi.

Üç kökenin ikişer dünyası aynı sırayla eşlenmiştir. Bu keşif çalışması ana öğrenciye aktarım yapmaz. Yerel prova ile gerçek Colab arasında tek bir IZ ölçümünde 0,033 puan fark çıktı. Burada Colab sayıları kullanıldı.

## Çalıştırma
Açık defter veya python dogrula.py anonim ölçümleri denetler. Python 3.13 ve NumPy 2.4.6 ile python -m unittest test_runner test_mekanizma komutu özel veri gerektirmez.

Özgün eğitimi çalıştırmak için doğrulanmış TEST005 proje kökü ile TEST009 arşivleri gerekir. Açık sürümde özel konumlar kaldırıldı. QHM_REV1 ve QHM_REV2 ortam değişkenlerini yerel TEST009 koşu klasörlerine, QHM_SHA256 değerini önceden doğrulanmış kaynaklar.json özetine ayarlayın. python src/calistir.py PROJE_KÖKÜ ÇIKTI_DİZİNİ komutunu kullanın. Kayıtları depo dışında tutun. Kaynak motorları TEST009 ile aynıdır.

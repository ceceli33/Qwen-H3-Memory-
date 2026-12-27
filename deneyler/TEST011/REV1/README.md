# TEST011 REV1 · Budama sırasında hangi bağlantılar korunmalı?

[Colab’da aç](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST011/REV1/QHM_TEST011_CPU.ipynb) · [Sonuçlar](SONUC.md) · [Deney planı](DENEY_PLANI.md) · [Mimari](MIMARI.md) · [Ölçümler](sonuc.json) · [Karar ölçütleri](SOZLESME.json)

75/75 aşama tamamlandı. Geri alınabilir budama etkin bağ × tur sayısını %25,16 düşürdü. İkinci ağın deneme maliyeti sayıldığında aynı gösterge, budamasız karşılaştırmanın %35,05 üstüne çıktı. Basit küçük ağırlık kuralı da budama hedefini karşıladı.

## Açık denetim

Colab’da tek kod hücresini CPU ile çalıştırın. Etkin bağları ve deneme için çalışan gölge ağın ek bedelini ayrı ayrı hesaplayın. Defter ölçümleri kendi içinde taşır. Ağ indirme, hesap anahtarı ve arşiv erişimi gerekmez.

Yerelde bu klasörü açın. `dogrula.py` Python standart kitaplığıyla toplu verileri denetler. Birim testleri için depoyu [ortak motorla](../../TEST010/REV1/src) birlikte indirin. Python 3.12 veya 3.13, NumPy 2 ve Linux kullanabilirsiniz.

```bash
python dogrula.py
python -m unittest discover -v
sha256sum -c SHA256SUMS.txt
```

Yayın denetiminde 42 test geçti. Testler mekanizmaları ve yürütücüyü sınar. Sonuç tablolarında üç bağımsız köken eşit ağırlık taşır. Gözlem, ağ parametreleri ve kişisel oturumlar açık veriye dahil edilmez.

## Arşivli çalışmanın kapsamı

Yayımlanan sürümde deneylerin öğrenme ve karar işlevleri korunur. Önceki arşivlerin konumu ve beklenen özetler çalıştıranın yerel ayarlarından alınır. Özgün eğitim için deney sahiplerinin daha önce doğruladığı yerel kayıtlar gerekir. Açık defter ve testler bu kayıtlara erişmez.

[TEST010 motoru](../../TEST010/REV1/README.md) için gereken üç ortam ayarına ek olarak `QHM_ARSIV` değişkeni depo dışındaki yerel bir JSON dosyasına işaret eder. Her kayıt, mutlak yerel klasörü belirten `dizin` alanı ve aşağıdaki dosyalar için bağımsız olarak doğrulanmış SHA-256 değerleri içerir.

| Kayıt | Özet anahtarları |
|---|---|
| `TEST010` | `TAMAM.json`, `kimlik.json` |

TEST010 arşivindeki tamamlanma ve kimlik dosyalarının özetleri gerekir. Arşivli çalışmanın giriş noktası `python src/calistir.py PROJE_KÖKÜ ÇIKTI_DİZİNİ` komutudur. Girdileri, yerel yapılandırmayı ve yeni koşu çıktılarını deponun dışında tutun. Kaynak veya sayısal ortam değiştiğinde yeni bir koşu kimliği oluşur.

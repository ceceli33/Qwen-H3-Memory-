# TEST013 REV2 · Kalıcı kapı ve iki kuralın birlikte hatırlanması

[Colab’da aç](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST013/REV2/QHM_TEST013_CPU.ipynb) · [Sonuçlar](SONUC.md) · [Deney planı](DENEY_PLANI.md) · [Mimari](MIMARI.md) · [Ölçümler](sonuc.json) · [Karar ölçütleri](SOZLESME.json)

86/86 aşama tamamlandı. Nadir görev geri geldikten 16 tur sonra birleşik ağ, 12 eşleşmenin 11’inde yalın ağı geçti. Yeni kuralda doğruluk artarken önceki kuralda geriledi. Kalıcı kapının etkisini ayıran ek analiz, iki kural arasında kendiliğinden seçim sorusunu açık bırakıyor.

## Açık denetim

Colab’da tek kod hücresini CPU ile çalıştırın. Önce açık ölçümlerden yedi kararı denetleyin. Aynı hücre daha sonra 24 merkezli sentetik bir ağda kalıcı kapıyı açık ve nötr olarak karşılaştırır. Yeni örneğin sayıları resmî deneyin sonuçlarından ayrıdır. Defter ölçümleri kendi içinde taşır. Ağ indirme, hesap anahtarı ve arşiv erişimi gerekmez.

Yerelde bu klasörü açın. `dogrula.py` Python standart kitaplığıyla toplu verileri denetler. Birim testleri için depoyu [ortak motorla](../../TEST010/REV1/src) birlikte indirin. Python 3.12 veya 3.13, NumPy 2 ve Linux kullanabilirsiniz.

```bash
python dogrula.py
python -m unittest discover -v
sha256sum -c SHA256SUMS.txt
```

Yayın denetiminde 59 test geçti. Testler mekanizmaları ve yürütücüyü sınar. Sonuç tablolarında üç bağımsız köken eşit ağırlık taşır. Gözlem, ağ parametreleri ve kişisel oturumlar açık veriye dahil edilmez.

### Küçük bir ağda kapıyı sınayın

`python ornek_kapi.py` komutuyla 24 merkezli bir ağda önce 60 devre öğrenme, sonra 28 devre gözlem yapılır. Bir dalda kural beş devre sonra eski haline döner. Diğerinde 28 devre boyunca ters kalır. Her dalın aynı son ağını önce öğrenilmiş kalıcı kapıyla, sonra kapıyı nötrleyerek okuruz. Üç sentetik tohumun ortalaması gösterilir. Merkezler önceden verilir. Bu örnek, arşivdeki altı öğrencinin davranışını yeniden üretme veya gizli kuralı otomatik seçme sınaması değildir.

[Örnek kaynak kodu](ornek_kapi.py) · [Ağın uygulaması](src/ogrenci.py) · [Önceki bekleme hesabı](T12_DUZELTME.md)


## Arşivli çalışmanın kapsamı

Yayımlanan sürümde deneylerin öğrenme ve karar işlevleri korunur. Önceki arşivlerin konumu ve beklenen özetler çalıştıranın yerel ayarlarından alınır. Özgün eğitim için deney sahiplerinin daha önce doğruladığı yerel kayıtlar gerekir. Açık defter ve testler bu kayıtlara erişmez.

[TEST010 motoru](../../TEST010/REV1/README.md) için gereken üç ortam ayarına ek olarak `QHM_ARSIV` değişkeni depo dışındaki yerel bir JSON dosyasına işaret eder. Her kayıt, mutlak yerel klasörü belirten `dizin` alanı ve aşağıdaki dosyalar için bağımsız olarak doğrulanmış SHA-256 değerleri içerir.

| Kayıt | Özet anahtarları |
|---|---|
| `TEST010` | `TAMAM.json`, `kimlik.json` |
| `TEST011` | `TAMAM.json`, `kimlik.json`, `TEST011.json` |
| `TEST012` | `TAMAM.json`, `kimlik.json`, `TEST012.json`, `rapor.md` |
| `PAKET012` | `QHM_TEST012_REV1.zip` |

TEST010 ve TEST011’e ek olarak TEST012 arşivi ve çalışmış TEST012 kod paketi gerekir. Kod paketinin bütünlüğü ve eşleşen deney işlevleri ayrı ayrı denetlenir. Devam testinde ana süreç ve alt süreç, NumPy yüklenmeden aynı OpenBLAS çekirdeğini seçer. Arşivli çalışmanın giriş noktası `python src/calistir.py PROJE_KÖKÜ ÇIKTI_DİZİNİ` komutudur. Girdileri, yerel yapılandırmayı ve yeni koşu çıktılarını deponun dışında tutun. Kaynak veya sayısal ortam değiştiğinde yeni bir koşu kimliği oluşur.

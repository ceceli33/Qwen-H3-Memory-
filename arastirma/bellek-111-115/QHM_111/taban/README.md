# QHM 111 · Önceki iki düzeneği yeniden sınama

[QHM kaynak sürümü](https://github.com/ceceli33/Qwen-H3-Memory-/tree/d5aaed993df992c5a7b88c553cd80cda907e4e27/arastirma) · [Yerel ölçüm özeti](ozet.json) · [Tekrar betiği](tekrar.py)

Bu aşama eski hesaplama ve öğrenme yolunu doğrular. Yeni ağın başarısı bu sayımlardan çıkarılamaz. Ölçüm ortamı Linux, Python 3.12.16, NumPy 2.3.5 ve GCC 14.2.0. İşlemci süresi makineye ve yüke bağlıdır.

## Tekrar

Kaynak sürümünü ayrı bir yerel kopyada kullanın. Betik 14 açık kaynak ve referans dosyasını içerik özetlerinden doğrular. Yalnız güvenilir kaynak dizinleriyle çalıştırın. GCC, sha256sum ve Python gerekir. İkinci komut, eski AVUL 5A bağımlılıklarını ve yerelde üretilmiş T28, T32 ve T39 öğrenci durumlarını da kullanır. QHM 110 karşılaştırması iki işçiyle çalışır. Komutlar bu klasördendir.

```sh
python3 -B tekrar.py /path/to/QHM
python3 -B tekrar.py /path/to/QHM --avul /path/to/AVUL/deneyler/5A
```

Kullanılan eski programlar ayrı ayrı doğrudan çalıştırıldı. Betik aynı komutları geçici dizinle birleştirir ve standart çıktıya yalnız ölçüm özeti verir. Depo, öğrenci, olay satırları ve derlenmiş kod bu ekin içinde yoktur.

## QHM 100 · Uyuyan gruplar

Özgün C akış testi 256 grup, altı dünya ve üç değişim yoğunluğunda 1.664 kare boyunca tahminleri ve hücre durumlarını tam hesapla karşılaştırdı. Yedi zamanlama tekrarında tam, yoklamalı ve olaylı yollar için toplam 378 satırın süre dışındaki alanları açık referansla eşleşti. Akış yapısı 15.132 bayt tuttu. Bu sayıya programın tamamı ve deney düzeneği dahil değildir.

Her dünyada önce yedi sürenin ortancası, sonra tam hesap süresinin olaylı süreye oranı alındı. Altı dünyanın ortanca hız oranı %6,25 yenilenmede 1,591×, %25’te 1,255× ve %100’de 1,083× oldu. Olaylı yöntem tam yoğunlukta altı dünyanın dördünde daha hızlıydı. Önceki çalışmanın %100’de 0,92× bulması, sürenin donanım ve çalışma yüküne duyarlı olduğunu gösteriyor. Bu düzende girdiler ve geri bildirimler taranıyor. Serbest üç boyutlu bağlantı, gecikmiş ödül ve eksik sonuç sınanmadı.

## QHM 110 · Öğrenci ve yardımcı

Sekiz kökün önceki 24 yerel durumunun çalışma kopyaları kullanıldı. T40’ın eski satır dosyaları bu kopyalarda yoktu. Yardımcı kapalıyken sekiz kökte 16.384 kararın ilk beş alanı ve son durum, özgün T40 işlevinin yeniden yürütülmesiyle karşılaştırıldı. Su oranları ayrıca GitHub’daki 103 özetinden sınandı. Yeniden başlatma, görünmeyen seçeneğin sonucunu tersleme ve ayna denetimleri uygulandı.

A ve B aynı sekiz kökün farklı dünya akışlarıdır. Ana karşılaştırmada her kol kendi seçiminin sonucundan öğrenir. Oylamasız kol aynı yardımcıyı ve diğer sabit eşikleri korur. Puan değiştirme ve eylem değiştirme oranları ayrı değerlendirilir.

| Akış | T28 | T28 ve oy | T28 ve toplam | Oy ile puan değişimi |
|---|---:|---:|---:|---:|
| Karma A | %57,32 | %61,07 | %61,11 | %49,90 |
| Karma B | %58,48 | %62,18 | %62,15 | %51,86 |
| Yanlı gürültü A | %80,36 | %80,40 | %80,19 | %16,80 |
| Yanlı gürültü B | %80,22 | %80,19 | %80,22 | %14,65 |

İki küme, yedi görev, sekiz kök ve üç kolda toplam 491.520 karar işlendi. Süre dışındaki 336 kök satırıyla 14 toplu satır GitHub referansıyla eşleşti. Beş koşulun üçü geçti. Karma görev, eski görevleri koruma ve bütçe hedefleri karşılandı. Yanlı gürültüde %10 sessizlik sınırı aşıldı. Oylamanın ek katkısı gösterilemedi. Yardımcı 128 bayt tuttu. Karma görevde oylamalı kolun temel kola göre eşli ortanca süre oranı bu çalıştırmada 1,073× oldu. Yalnız karar ve öğrenme döngüsü zamanlandı.

QHM 110, 100’deki beş girişli nöronu kullandı. Uyuyan ağın tamamını öğrenciye yüklemedi. Bu sonuç 3B bağlantı lehine kanıt olarak kullanılamaz. İki düzenekte de önceki başlangıçlar kullanıldı ve deneyler bağımsız yeni örnek sayısını artırmadı.

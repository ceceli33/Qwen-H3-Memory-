# Uzak eş geri geldiğinde eski yol işe yarıyor mu?

**Ayrı CPU tanısı.** Bir öğrenici, tek tek düğüm kimliklerini bilmeden altı yerel çıkış tercihini hatırlıyor. 64 düğümde eski kaynak tekrar yararlı olduğunda o yola ara sıra dönmek, ilk doğru kullanıma kadar geçen süreyi ortalama 58,61 turdan 13,18 tura düşürdü. Üçüncü kaynak tamamen yeniyse eski yolu yoklamak bir miktar zarar verdi.

## Hangi bilgi kimde?

Her dünyada 16 veya 64 düğüm iki rastgele sıralanmış çift yönlü halka oluşturuyor. Her düğüm kendi dört çıkışını tanıyor. İki çıkış bazen aynı komşuya gidiyor. İstek 12 bitlik yol tarifindeki her iki bit için bir adım ilerliyor ve aynı kenarları tersine izleyerek dönüyor. Bir rota kendine dönebilir. Uzak kaynak, isteyenin kendisi ve doğrudan komşuları dışından seçiliyor. Altı adımda erişim garantisi yok. Dünya üreteci tüm ağı kuruyor. Kararı veren choose işlevine yalnız yerel durum, yöntem ve rastgele sayı geliyor. Dönen paketin gönderen kimliği, doğru adres, zaman, kaynak değişimi veya küresel dizin verilmiyor.

Her tur 32 dengeli ikili gerçek sonuç var. Yerel tahmin her bitte %75 olasılıkla doğru. Yararlı kaynağın paketi güçlü ortamda %93,75, zayıf ortamda %81,25 doğru. Öbür düğümler rastgele bitler döndürüyor. Öğrenici yerel doğruluğun beklenen değerini 32 bitte 24 doğru olarak hazır alıyor. Bu ön bilgi başka bir ortama doğrudan taşınamayabilir. Tüm yöntemler aynı dünyada aynı düğüme giderse aynı paketi alır. İki yol her tur karardan önce seçilir, uygulama izni de o sırada sabittir. Gerçek sonuç ancak tahmin kilitlendikten sonra puanlamaya girer.

## Yöntemler

- random her tur iki rastgele yol dener ve ilkini kullanır. Bu zayıf kontrol keşif sıklığını gösterir. Yerel tahmin de ayrıca kaydedilir.
- lock ilk kabul edilen yolu değiştirmez.
- replace mevcut yolu ve rastgele bir yolu yoklar. Yol puanı sıfırsa ikisi de rastgeledir ve son karar yerel kalır. Puan pozitifse ilk paketi uygular. Sonuç açıklandığında ilk yolun puanına doğru bit sayısı eksi 24 ekler, üst sınır 16. Puan sıfır veya altındaysa ikinci pakette 24’ten fazla doğru olması koşuluyla bu yolu ve 24 üstü doğru sayısını saklar. Aksi durumda puan sıfırlanır.
- cache aynı işlemi yapar. Bir yol 16 puana ulaştığında en son doğrulanan farklı yolu yedek tutar. Yedek varsa ikinci adayın yerine 1/8 olasılıkla bu yolu koyar. Eski yolu yeni veri üzerinde tekrar sınamadan onunla karar vermez. Olasılık ve puan eşikleri tasarım kararlarıdır.

Tüm kollar tam iki gidiş dönüş yapar. Altı gidiş, altı dönüş, toplam 24 kenar geçişi ve tur başına iki 32 bit yanıt. İki yol aynı olsa da bütçe değişmez. 256 turluk evre başına 6.144 geçiş. Alıcının ortak durum yapısı derlemede 8 bayt tuttu. Kolların tamamı bu yapıyı ayırıyor. Bu bütçe ağdaki komşu bilgilerini, paketleri, veri üretimini, taşıma başlıklarını veya geçici alanları kapsamıyor. Yerel tahmin hiç iletişim harcamadan çalışabilir. İşlemci veya enerji kazancı iddiası yok.

## Sonuçlar

81900101–81900228 ve 82900101–82900228 başlangıçlarında toplam 256 dünya, her birinde 256 turluk üç ardışık evre. Evre sınırında durum sıfırlanmaz. stable sabit A, return güçlü A→B→A, weak zayıf A→B→A, novel güçlü A→B→C, fast her tur yeniden çekilen kaynak, noise tamamen ilişkisiz paketler. A, B ve C farklı düğümlerdir. Ağ yerleşimi ve kuralar koşullar arasında ortaktır. Koşullar bağımsız örnek sayılmadı.

| A→B→A, son evre | Uygulanan doğru kaynak / tüm turlar | Doğruluk | İlk doğru kullanıma kadar tur | Hiç kullanamayan dünya |
|---|---:|---:|---:|---:|
| 16 düğüm, replace | %95,93 | %92,74 | 10,43 | 0 |
| 16 düğüm, cache | %97,66 | %93,06 | 6,00 | 0 |
| 64 düğüm, replace | %77,11 | %89,23 | 58,61 | 12 |
| 64 düğüm, cache | %94,85 | %92,57 | 13,18 | 2 |

64 düğümde A’dan B’ye ilk geçişte iki güncellenen yöntem de %89,23 doğruluk verdi. İlk kabul ettiği eşe kilitlenen lock o evrede %50,12’de kaldı, yerel doğruluk %75,03’tü. A geri geldiğinde lock %89,67’ye ulaştı. Yalnız son evreye bakmak aradaki kaybı gizler.

| Son evrede cache eksi replace doğruluğu, yüzde puan | 16 düğüm | 64 düğüm |
|---|---:|---:|
| Eski güçlü kaynak geri geldi | +0,324 | +3,334 |
| Eski zayıf kaynak geri geldi | +0,154 | +1,284 |
| Yeni kaynak geldi | −0,048 | −0,199 |

64 düğümde güçlü dönüş farkı iki kümede +3,078 ve +3,590 puan çıktı. 256 eşleştirilmiş dünya için yaklaşık %95 aralık +2,764 ile +3,905 puan. İlk 32 turda fark +7,890 puan. Yeni kaynaktaki farkın aralığı −0,349 ile −0,050 puan. Bunlar dünya başına farkın ortalaması ±1,96 örnek standart hatasıyla hesaplandı. Çoklu karşılaştırma düzeltmesi yok. Keşif amaçlı sonuçlar.

Her tur değişen kaynakta cache son evrede 16 düğümde yerelin 3,31 puan, 64 düğümde 0,91 puan altında kaldı. Gürültüde iki boyutta da yaklaşık 0,05 puan kayıp var. 64 düğümlü güçlü dönüşte cache ilk evrenin sonunda ortalama 58,25, son evrenin sonunda 63,27 farklı uçla zaten karşılaşmıştı. Merkezi tarama yapılmıyor ama zamanla neredeyse tüm düğümlere ulaşmanın maliyeti ödeniyor. Uç sayısına alıcının kendine dönen yolları da dahil. Aynı anda tek alıcı var. Yollar fiziksel olarak sabit, kanal tıkanması ve gecikme yok. Birden fazla eşzamanlı öğrenici ve değişen topoloji ayrıca sınanmalı.

## Tekrarlama

```sh
gcc -std=c11 -O3 -Wall -Wextra -Werror route90.c -o route90
./route90 > route.csv
```

Başlık dışında 36.864 satır beklenir. Yerel O3 ve tanımsız davranış denetimli O2 sonuçları birebir eşleşti. phase 0–2 evreyi, first_hit ilk yolun kaynağa ulaşma sayısını, used_hit ulaşıp uygulanma sayısını, used toplam uygulanma sayısını verir. İlk üç sayım için yukarıdaki payda 256 turdur. base_correct ve correct için payda 8.192 bit. early32_net ve tail64_net ilk 32 ve son 64 turdaki net doğru bit kazancıdır. lag_capped ilk doğru kullanımı sıfırdan sayar ve hiç kullanılmadıysa 256 verir. cumulative_distinct gözlemcinin iki paketin uçlarından saydığı birikimli sayıdır, öğreniciye iletilmez.

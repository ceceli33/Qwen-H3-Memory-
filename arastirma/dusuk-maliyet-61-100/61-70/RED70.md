# Kırmızı takım · Yerel hata aynı, dış yardımın değeri farklı

**Bağımsız tanı.** Eşin adresi biliniyor. Deney tek uzak eşten ne zaman yardım isteneceğini ve cevabına ne zaman güvenileceğini sınar. Adres keşfi veya çoklu ağ başarısı ölçmez.

## Hata tek başına yeterli mi?

Her ikiz dünyada yerel tahminlerin ve sonradan görülen sonuçların dizisi birebir aynı. Birinde uzak eş yararlı, diğerinde bağımsız gürültü. Yalnızca yerel hata dizisini ve aynı kurayı kullanan bir yardım politikası ilk anda aynı kararı alır. Her adımdan sonra gördüğü yerel hata da aynı kalır. Dolayısıyla bütün yardım çağrıları eşleşir. İki ikizde farklı sıklıkla yardım çağırmak için başka bir gözleme ihtiyaç vardır.

İki işaretli görevde uzak kaynağın bugünkü sinyali, bir sonraki sonucun %85 olasılıkla doğru habercisidir. Rastgele eş bağımsız ve dengeli işaret üretir. Yerel tahmin her iki dünyada da %65 doğrulukla üretilir. Öğrenci bir sonraki sonucu görmeden yardım kararı alır. Yalnız çağrı yaptıysa eşin tahminini alır. Ardından nihai tahmin kilitlenir ve sonuç açıklanır. Denetçi ikizleri önceden üretir. Çağrılmayan eşin tahmini öğrenme hesabına girmez.

Seçilen tahmin gerçek sonucu değiştirmez. Böylece cevabı uygulamadan da bir sonraki gözlemle karşılaştırmak mümkün. Eylemin çevreyi değiştirdiği bir görevde aynı değerlendirme doğrudan kullanılamaz.

## Yöntemler

- never her zaman yerel tahmini, always her zaman eş tahminini seçer.
- error son sekiz yerel tahminde en az üç hata varsa eşe başvurur ve yanıtını uygular. İlk sekiz öncesindeki boş kayıtlar doğru sayılır.
- probe her sekiz adımda bir istek gönderir ve yanıtı uygular.
- paired sekiz adımda bir yoklama yapar. Ayrıca önceki fayda puanı en az 8 ise her adımda arar. Her gelen yanıtı uygular.
- shadow aynı çağrıları yapar. Puan 8'in altında iken gelen yanıtı yalnızca sonradan sınamak için tutar ve yerel tahmini uygular. Bu ek kol ilk beş kol görüldükten sonra aynı başlangıçlarda sınandı.

Her iki öğrenen kolda puan sıfırdan başlar. Yalnızca çağrılan eşin sonucu öğrenilince, eş doğru ve yerel yanlışsa bir eklenir. Tersi durumda bir çıkarılır. Diğer durumlarda puan değişmez. Puan 0–14 aralığında tutulur. İşlem anındaki çağrının faydası ancak sonraki kararlara etki eder. Cevabı uygulamak ve bilgi toplamak böylece ayrı sınanır.

## Sonuçlar

71560101–71560612 arası 512 başlangıç. Her biri 2.048 adımlık üç evre, toplam 6.144 tahmin. Tohumlar bütün koşullarda ortaktır. Ayrı doğrulama kümesi yoktur. Karşılaştırma çağrı başına 0,08 doğru tahmin eşdeğeri maliyet varsayar. Net kazanç, ham doğruluk eksi yerel doğruluk eksi 0,08 × çağrı yüzdesidir. Bu katsayı enerji veya süre ölçümü değildir.

| Son evre | Yararlı eş çağrı % | Gürültü çağrı % | Yararlı net puan | Gürültü net puan |
|---|---:|---:|---:|---:|
| never | 0 | 0 | 0 | 0 |
| always | 100 | 100 | +11,94 | −23,05 |
| error | 57,03 | 57,03 | +6,81 | −13,08 |
| probe | 12,50 | 12,50 | +1,52 | −2,88 |
| paired | 99,56 | 12,58 | +11,88 | −2,89 |
| shadow | 99,56 | 12,58 | +11,87 | −1,02 |

Yerel hata politikası ikizler boyunca 3.145.728 adımda tek bir çağrı farkı üretmedi. Son evrede shadow çağrıları adımların %86,98'inde ayrıştı. Sadece gürültülü bir dünyada hiç yardım almamak daha iyi. Beklenmedik faydayı sonradan keşfedebilmek için yapılan yoklamaların kalıcı bir maliyeti var. Yararlı eş sürekli kullanılacaksa, bu deneyde beklenen ham doğruluk artışı 20 puan olduğundan 0,20'yi aşan birim bedel avantajı ortadan kaldırır. Öğrencinin fayda puanı bu bedeli ayrıca öğrenmiyor.

İlk evreden sonra **on** dünyasında gürültü kalıcı olarak yararlı eşe dönüşüyor. shadow yeni evrenin ilk 256 adımında %28,17, son 256 adımında %99,57 istek yaptı. **off** dünyasında ters değişimde sırasıyla %27,20 ve %12,63. Eş değiştiğinde puan sıfırlanmıyor ve öğrenciye değişim anı bildirilmiyor.

## Yeniden çalıştırma

```sh
gcc -std=c11 -Wall -Wextra -Werror -O3 red70.c -o red70
./red70 > red70.csv
```

Çıktı başlık ve 72 veri satırıdır. phase 0, 1 ve 2 sıralı evrelerdir. rescue_pct ve harm_pct, tüm adımlarda yerel yanlışı düzelten ve yerel doğruyu bozan karar yüzdeleridir. twin_diff_pct yalnızca noise satırlarında yararlı ikizle çağrı ayrışmasıdır, diğer satırlarda −1. state_bytes ortak öğrenci yapısı boyutudur. Denetçi, derleyici ve geçici değişkenler dahil değildir. GCC ile optimizasyonlu ve tanımsız davranış denetimli yerel derlemelerin çıktıları birebir eşleşti.

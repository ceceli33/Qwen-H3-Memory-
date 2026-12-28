# Sekiz kanaldan hangisi yardım istemeli?

**Bağımsız tanı.** Bir kanalın çok hata yapması ile dış yardımın orada yararlı olması ayrı özellikler. Sekiz yerel tahmin kanalından her turda yalnız biri yardım isteyebilir. Öğrenciye ihtiyaç etiketi verilmiyor. Bir kanalın yerel hataları zaman içinde birbirine bağlıysa bu kanala yardım etmenin yararlı olabileceğini varsaydık. Bu bağıntıyı tasarımcı seçti. Test, doğru ipucunu kendiliğinden icat etmeyi veya uzak yardımcı bulmayı göstermiyor.

## Bilgi ve zaman sırası

Her tur başında bütün yöntemler geçmiş hatalardan aynı anda birer istek seçiyor. Sonra denetçi o turun gizli yararlı kanalını ve sekiz yerel tahminin hata bitlerini üretiyor. 1 hata, 0 başarı. Yardım yalnız yararlı kanala istenmişse o tahminin yerini %10 hata olasılıklı hazır yardımcı alıyor. Diğer kanallarda yanıt yerel kararı değiştirmiyor. Eylem sonrasında sekiz kanalın **yardımdan önceki** yerel tahminlerinin doğruluğu gözleniyor. Bu tam yerel geri bildirim, az bilgiyle çalışan gerçek bir ağda sağlanmayabilir. Yardımcının kazancı, kimliği ve sonraki hata bitleri seçiciye verilmiyor. Henüz hata bilgisi yoksa kurayla başlanıyor.

Dört kural aynı geçmişe bakıyor. `random` tek bir kurayı kullanıyor. `size` son en fazla 64 gözlemde hata sayısı en yüksek kanalı istiyor. `last` yalnız son hata bitini kullanıyor. `depend` her kanal için kayan pencerede ardışık hata bağımlılığını hesaplıyor. Eşit puanda ortak kuradan başlayıp kanallar döngüsel sırada ele alınıyor.

Pencerede m ardışık çift, önceki anda A hata, sonraki anda B hata ve iki anda da hata görülen C çift olsun. En büyük m × C − A × B puanı seçiliyor. Bu, ortak örneklem sayısı ile ölçeklenmiş kovaryanstır. Bir kanaldaki yüksek ama birbirinden bağımsız hata oranının etkisini azaltır. 8 geçmiş sözcüğü ve doluluk sayacı bu derlemede 72 bayt tuttu. Ortak durum maliyeti en ucuz kontrolün asgari bellek ihtiyacı sayılmamalı.

## Dünyalar ve sonuçlar

İki küme 61701701 ve 62701701 başlangıçlarından itibaren 256’şar ayrı tohum içeriyor. Her dünya 1.024 adım. 128 adımlık sekiz dönem var. Normal kanallar %40 bağımsız hata, sabit yanıltıcı kanal %50 bağımsız hata üretiyor. Yardım gereken kanal %70 olasılıkla son hata bitini tekrar ediyor. Kalan durumda %40 hata kurası çekiyor. Böylece başlangıçta aynı %40 hata oranına sahip bir kanalın hata miktarı yerine ardışık yapısı ipucu oluyor. Kaymada yeni kanal önceki hedef veya yanıltıcı kanal olamaz. `weak` tekrar olasılığını %25’e indiriyor.

| Gizli hedef | Rastgele | Hata sayısı | Son hata | Bağımlılık | Bağımlılık ilk 32 | Bağımlılık son 64 |
|---|---:|---:|---:|---:|---:|---:|
| stable · sabit | %12,53 | %21,36 | %12,03 | %97,24 | %93,35 | %98,61 |
| shift · 128 adımda değişim | %12,51 | %18,73 | %12,19 | %75,31 | %16,45 | %98,67 |
| weak · zayıf ipuçlu değişim | %12,51 | %9,09 | %12,17 | %51,26 | %16,35 | %68,98 |
| blind · ipucusuz sabit | %12,53 | %12,08 | %12,46 | %12,90 | %12,92 | %12,90 |
| fresh · ipucusuz yeni | %12,45 | %12,55 | %12,45 | %12,55 | %12,53 | %12,53 |
| twin · iki benzer iz | %12,54 | %24,94 | %12,48 | %49,22 | %47,87 | %49,82 |

Yüzdeler doğru kanala giden istek oranlarıdır. Erken ve geç ölçümler ilk dönem dahil her dönemde hesaplanır. İpucusuz iki kontrolde sekiz kanalın tümü %40 bağımsız hata veriyor. Sabit bir ipucusuz hedef sürekli aynı kanalda, yeni hedef her adımda bağımsız seçiliyor. Her ikisinde de yalnız geçmiş hata izinden beklenen isabet %12,5. İlk pilotta yanıltıcı kanal kör koşullarda da %50 hata ürettiği için bu koşulları eşitledik. Buradaki sayılar geliştirme tanısıdır, bağımsız ön kayıt yok.

İkiz deneyinde iki farklı kanal aynı türde fakat ayrı bağımlı hata dizileri üretir. Gizli kura hangisinin yararlı olduğunu belirler. Diğer altı kanal bağımsızdır. Yardımın sonuçlarıyla güncellenmeyen bir seçici için iki adayın hangisinin doğru olduğunu ayırt etmenin beklenen üst sınırı %50’dir. Yardım sonrası geri bildirim öğrenmeye açılırsa bu sınır değişebilir.

**Pratik yorum.** Değişen hedefte iyi dönem sonu ortalaması, ilk kararların zayıflığını gizliyor. Bir sonraki araştırmada yardımın gerçekten yerel kararı ne kadar düzelttiğini geri bildirim olarak kullanan bir kontrol gerekebilir. Yerel hata tekrarlarından yalnızca kendi tahminini düzelten ve hiç yardım istemeyen bir model burada sınanmadı.

## Tekrar

```sh
gcc -std=c11 -O3 -Wall -Wextra -Werror need70.c -o need70
./need70 > need.csv
```

CSV’de iki küme × 256 başlangıç × 6 ortam × 4 yöntem olmak üzere 12.288 satır var. Başlık ayrıca yazılır. `hits` için payda `requests`, `early_hits` için 256, `late_hits` için 512. `designated_decoy_requests` üreticide ikinci adresin talep sayısı. Kör deneylerde bu adres olağan kanal, ikizlerde yardımcı da olabilir. `gains` yerel hatayı düzelten yardımları, `losses` doğru yanıtı bozanları sayar. 100 × (gains − losses) / requests, bütün kanalların değil tek istek başına net kazanım puanıdır. Kaymada `depend` için 23,03 puan, sekiz kanalın tümüne bölünce yaklaşık 2,88 puan. Başlangıçlar eşleştiği için belirsizlik hesabında tek tek adımları bağımsız saymayın. GCC -O2 tanımsız davranış denetimi ve -O3 çıktıları birebir eşleşti.

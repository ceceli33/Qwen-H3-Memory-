# Kırmızı takım · İki grubun aynı hatayı birbirine onaylatması

Bu bağımsız tanıda iki alıcı eşzamanlı olarak hangi yanıtı isteyeceğini ve kullanacağını öğreniyor. Gönderim biçimleri sabit. İki yanıt biçimi içinden seçim yapabilmek ana ağın karşılıklı gönderim öğrenmesini kanıtlamaz.

## Sınama

80530101–80530612 arasında 512 başlangıç, her birinde 2.048 adımlık üç evre. Aynı başlangıçta yöntemler ve ortamlar ortak kuraları kullanıyor. İki alıcı için aynı gerçek sonuç geçerli. Alıcılar bağımsız örnek sayılmamalı. Her adımda iki ortak bağlamdan biri eşit olasılıkla geliyor. Her grubun kendi yerel tahmini, yanıtlar üretilmeden önce kilitleniyor.

Her grup yardım istemeyebilir, kendi gönderdiği işareti geri alabilir veya karşı grubun yerel tahminini isteyebilir. Yansıtma kanalı, eşin istekteki işareti aynen döndürdüğü kasıtlı tuzaktır. İki istek kararlaştırılmadan hiçbir yanıt işlenmiyor. İki nihai tahmin de kilitlenince konuşmadan etkilenmeyen gerçek sonuç açıklanıyor. Bu sayede yerel hata ve nihai hata aynı sonuçta karşılaştırılabiliyor. Eğer eylem çevrenin sonraki sonucunu değiştirirse bu doğrudan kıyas yanıltıcı olabilir.

| Ortam | Yerel tahminler |
|---|---|
| copy | Tek %65 doğru işaretin iki kopyası. İki grup birlikte yanılıyor. |
| equal | Her iki grup %65 doğru. Hatalar gerçek sonuç verildiğinde bağımsız. |
| one | A %60, B %90 doğru. B'den A'ya bilgi yararlı. |
| dual | Bağlam 0'da A %60 ve B %90, bağlam 1'de tersi. |
| change | dual ile başlar, orta evrede copy, son evrede yeniden dual. |
| flat | İki tahmin de bağımsız, %50 doğru. |

## Üç güven kuralı

local daima kendi tahminini kullanır. raw her seferinde karşı tarafın yerel tahminini uygular. Üç öğrenen kolda, her bağlamın her sekiz gelişinin ilk ikisinde sırasıyla yansıtma ve karşı tarafın yerel işaretleri yoklanır. Yoklamada karar yerel kalır. Yine de çağrı bedeli ödenir. Kalan altı gelişte en az 16 gözlemli ve ortalama puanı pozitif en iyi kanal kullanılır. Eşitlikte ilk kanal seçilir. Hiçbiri yeterli bulunmazsa yardım istenmez. 96 gözleme ulaşan kanalın sayacı ve toplamı yarıya indirilir. Puan yalnız istenmiş kanala yazılır.

- **agree** gelen yanıtı kendi yerel tahminiyle eşleşiyorsa +1, aksi halde −1 puanlar.
- **label** gelen yanıtı gerçek sonuçla eşleşiyorsa +1, aksi halde −1 puanlar.
- **gain** yerel yanlışı düzelten yanıta +7, yerel doğruyu bozana −9, diğer iki duruma −1 verir. Bu, yanıt doğruluğundan yerel doğruluğu ve 1/8 çağrı bedelini düşüp sekizle çarpmaktır.

Ortak başarıyı yalnızca sonucun doğruluğuyla puanlamak, yerelde zaten bulunan doğru bilginin tekrarına yüksek puan verebilir. gain için kopya her seferinde −1 alır. Karşı grubun iyileştirmesi kişinin yerel kararına göre ölçülür.

## Bulgular

Son evrede copy ortamında gruplar %100 aynı kararı verdi ve yalnızca %65,01 doğru çıktı. agree ve label tüm adımlarda çağrı yaptı, yaklaşık %75'inde yanıtı uyguladı. Tüm adımların %26,26'sında uygulanan yanıt yanlıştı. Hiçbir yanıt yerel bir hatayı düzeltmedi. gain yanıtı hiç uygulamadı. Yoklama nedeniyle çağrılar yaklaşık %25 düzeyinde kaldı. Yerel karara göre net kayıp yine 3,13 puandı. Eşit güçte bağımsız tahminler sunan equal ortamında A'nın güven oranı gain ile %0,21'e indi.

| Son evre | A doğruluk % | B doğruluk % | A net kazanç | B net kazanç |
|---|---:|---:|---:|---:|
| one, local | 59,99 | 90,04 | 0 | 0 |
| one, raw | 90,04 | 59,99 | +17,55 | −42,55 |
| one, gain | 82,51 | 90,04 | +10,03 | −3,13 |
| dual, local | 75,02 | 75,02 | 0 | 0 |
| dual, agree | 75,02 | 75,02 | −12,50 | −12,50 |
| dual, label | 86,28 | 86,26 | −1,25 | −1,26 |
| dual, gain | 86,26 | 86,24 | +3,43 | +3,42 |

change orta evresinde gain, A'da ilk 256 adımın %19,58'inde gelen yanıta güvendi. Son 256 adımda oran sıfırdı. Uzmanlık geri döndüğünde A, ilk 256 adımda yalnız %0,39 oranında yanıt uyguladı ve son 256 adımda %37,45'e çıktı. Eski güveni bırakma ile yeniden edinme arasında ölçülebilir bir gecikme var.

Net kazanç, nihai doğruluk yüzdesinden yerel doğruluk yüzdesi ve çağrı yüzdesinin sekizde biri düşülerek hesaplanır. Bir çağrının varsayımsal bedeli 0,125 doğru tahmin eşdeğeridir. İşlemci zamanı veya fiziksel enerji ölçülmedi. Bu seçim, sık yoklamaya doğrudan maliyet yükler. Bu sonuçlar keşif amaçlıdır.

## Tekrar

```sh
gcc -std=c11 -O3 -Wall -Wextra -Werror red80.c -o red80
./red80 > red80.csv
```

180 veri satırı ve başlık üretilir. phase 0, 1, 2 evre sırasını verir. reflected_pct ve peer_pct yanıt türüne göre çağrılar, trust_pct yoklama dışında yanıtı uygulama sıklığı, wrong_trust_pct yanlış yanıtı uygulama sıklığıdır. Payda tüm evre adımlarıdır. rescue_pct ve harm_pct yerel yanlışı düzelten ve yerel doğruyu bozan kararları gösterir. consensus_pct iki nihai kararın aynı olma yüzdesidir. early_trust_pct ve late_trust_pct ilk ve son 256 adımı kullanır. state_bytes alıcı başına kullanılan öğrenme kayıtlarının boyutudur. Yerel optimizasyonlu ve tanımsız davranış denetimli derlemelerde çıktılar birebir eşleşti.

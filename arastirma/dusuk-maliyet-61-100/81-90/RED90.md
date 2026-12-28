# Kırmızı takım · Hatanın kaynağı hangi uçta?

**Yerel başarı düşüşü tek başına hangi ucun yeniden öğrenmesi gerektiğini söylemiyor.** İki uçtan birinin değiştirilmesi yeterliyken 64 tur boyunca yalnız eski yolu gözleyen seçim %50, dört yolu sınayan seçim %95,92 doğru ucu seçti. Fakat aynı yoklama saf gürültüde %61,43 gereksiz değişim üretti. Bunlar ayrı bir ikili kanal deneyinin sonuçlarıdır.

## Neden bazı ayrımlar yapılamaz?

Alıcının mevcut veya alternatif isteği ile göndericinin mevcut veya alternatif yanıt kuralı var. İki tarafta da hazır bir yedek olduğu varsayılıyor. Tek denemede bir yol kullanılıyor. **0** eski yol, **R** yalnız alıcı, **S** yalnız gönderici, **RS** iki uç birlikte değişiyor. Değiştirme, o yolun sonraki 128 tur için seçilmesi demek. Burada sinir gruplarının eğitilme süresi veya bir yedeğin nasıl üretileceği sınanmıyor.

Her tur ortam dengeli bir gizli hedef biti ve bir gürültü kurası üretiyor. Seçilen yolun verdiği bit, aşağıdaki olasılıkla hedefe eşit. Seçici yalnız o yolu kullanıyor. Önce yanıt geliyor, sonra gerçek hedef açıklanıyor. Seçici hedefi, başarı olasılığını, ortam adını veya öteki yolların sonuçlarını seçim öncesinde bilmiyor.

| Ortam | 0 | R | S | RS |
|---|---:|---:|---:|---:|
| fixed | %85 | %50 | %50 | %50 |
| recv | %50 | %85 | %50 | %50 |
| send | %50 | %50 | %85 | %50 |
| both | %50 | %50 | %50 | %85 |
| faint | %56 | %50 | %50 | %50 |
| faintR | %50 | %56 | %50 | %50 |
| faintS | %50 | %50 | %56 | %50 |
| noise | %50 | %50 | %50 | %50 |
| twinR ve twinS | %50 | %85 | %85 | %50 |

recv ve send aynı kuraları paylaşır. Yol 0 üzerinde her turda alınan bit ve gerçek sonuç ikisinde de özdeş. İki dünya eşit olasılıklıysa yalnız bu kaydı gören bir seçici R ile S arasında en çok %50 doğru atıf yapabilir. Sonsuza kadar yerel kayıt tutmak bu sınırı kaldırmaz. Bir taraftan ek işaret alınması veya bir müdahale yapılması gerekir.

twinR ve twinS daha sert bir sınama. Varsayılan köken etiketleri farklı, dört yolun yanıt modeli tamamen aynı. Her iki uçtan birini değiştirmek onarabiliyor. Bu nedenle herhangi bir uyarlanan yoklama dizisinin de kaydı ikisinde özdeş olabilir. 64 turda probe iki dünyada da 2.048 başlangıcın 2.034’ünde (%99,32) yararlı bir değişim yaptı. Geri kalanlarında eski yolu seçti veya ikisini birden değiştirdi. Gerçek kökeni ikiye ayırmak için hâlâ bilgi yok. Bu kasıtlı eşdeğerlik bir tanımlanabilirlik sınaması. Gerçek bir ağda aynı tür arızaların hangi sıklıkla görüldüğünü ölçmez.

## Adil kaynak karşılaştırması

90.131.001–90.133.048 arasında 2.048 başlangıç. Her birinde tanı için 16, 64, 256 veya 1.024 tur, ardından sabit seçimin ölçüldüğü 128 yeni tur var. Her turda tek iletim ve tek geri bildirim var. Her dört turda yoklama sırası ortak bir kurayla karıştırılıyor. Bütçeler aynı uzun dizinin başlangıçlarını ve aynı ayrı ölçüm bölümünü kullanır. Ortamlar, yöntemler ve bütçeler aynı başlangıçta eşlidir.

- **hold** eski yolda kalır.
- **guess** tanıda eski yolun en az yarısı doğruysa R, aksi durumda S seçer. Tek tarafı seçmeye zorlanan pasif örnektir. Herhangi bir pasif yöntemin çiftteki sınırı aynıdır.
- **single** yalnız R ve S seçeneklerini eşit süre sınar, daha başarılı olanı seçer. Bir değişiklik zorunludur.
- **probe** dört yolu eşit sayıda dener. 128 turdaki beklenen ek doğru sayısından kalıcı değiştirilen uç başına dört doğru eşdeğeri düşer. En büyük pozitif değeri seçer, yoksa 0. Eşitlikte tek uç önde, iki tek uç arasındaki öncelik başlangıca göre dönüşümlüdür.
- **swap** probe ile birebir aynı yoklamaları yapar ama R ve S sonuçlarını yanlış uca kaydeder. Kredi ataması kontrolüdür.
- **cautious** probe ile aynı kayıtları kullanır. Yol başına n deneme varsa masraftan sonraki beklenen doğru oranı farkının √(4,10/n) değerini de aşmasını gerektirir. Bu elle seçilmiş tutucu karşılaştırma bağımsız, sabit başarı olasılıklı kurgu içindir. Ana ağın öğrendiği eşik değildir.

Sabit dört doğru bedeli fiziksel enerji veya işlemci süresi değildir. Uçları yoklama anında geçici olarak kullanmak da bedelsiz sayılmamalı. 64 turluk aktif kollar 64 geçici uç kullanımı yapıyor, pasif kollar sıfır. Toplam sonuçta keşif sırasındaki yanlış tahminler hesaba katılıyor. Geçici bir yedek çalıştırmanın donanım bedeli ayrıca düşülmedi. Bu deneyde alıcı ve gönderici arasında tanı yapılmasına ne zaman karar verileceği dışarıdan belirlenmiş.

## Sonuçlar

64 tur bütçesinde güçlü ve zayıf tek uç isabetleri ilgili alıcı ve gönderici dünyalarının eşit ağırlıklı ortalaması. Gürültü sütunu en az bir uç değiştirilen başlangıç oranı. Son sütun güçlü tek uçta tanı ve ölçüm birlikte, eski yolu korumaya göre bedel düşülmüş yüzde puan farkı.

| Kol | Güçlü tek uç | Zayıf tek uç | İkisi gerekli | Gürültüde değişim | Toplam fark |
|---|---:|---:|---:|---:|---:|
| hold | %0 | %0 | %0 | %0 | 0 |
| guess | %50 | %50 | %0 | %100 | +9,60 |
| single | %99,93 | %68,34 | %0 | %100 | +27,13 |
| probe | %95,92 | %37,67 | %92,29 | %61,43 | +23,34 |
| cautious | %10,79 | %0,29 | %5,03 | %0,24 | +5,26 |
| swap | %1,25 | %18,63 | %92,29 | %61,43 | +1,19 |

Probe için 64 turda yalnız ölçüm bölümünün net farkı recv ortamında +30,69 puan (yaklaşık %95 aralığı +30,35 ile +31,02), send ortamında +30,50 puan (+30,15 ile +30,85). Sabit sağlam ilişkide aynı yoklama tanı dönemiyle birlikte −9,09 puan kaybettirdi. 256 tura uzatmak güçlü tek uç isabetini %100’e çıkardı ama sabit ilişkide toplam kayıp −17,49 puana yükseldi. Bu bütçede cautious güçlü tek uçta %77,44 isabet ve gürültüde %0,10 gereksiz değişim üretti. Zayıf tek uçta isabeti %0,54’te kaldı.

**Mühendislik önerisi.** Önce yerel bozulmanın kalıcı olabileceğine dair kanıt ara. Kısa, geri alınabilir denemelerde yalnız bir ucu sırayla değiştir ve eski yolu kontrol olarak sakla. İkisi de belirsizse tekrarlı ölçüm veya iki uç birlikte denemesi için bütçe ayır. Kayıtlarda işe yarayan müdahaleyi ve doğrulanabilen arıza kaynağını ayrı sakla. Bu sıralı öneri bu sabit bütçeli deneyde doğrudan sınanmadı.

## Yeniden üretim

```sh
gcc -std=c11 -O3 -Wall -Wextra -Werror red90.c -o red90
./red90 > red90.csv
```

Başlık ve 240 satır. GCC O3 ve tanımsız davranış denetimli O2 çalıştırmaları birebir eşleşti. Kod karar öncesi ikizlerin bit eşliğini, pasif atıf eşliğini ve tamamen eşdeğer ikizlerde tüm seçimlerin aynı kaldığını denetler.

hold_n, R_n, S_n, RS_n son seçim sayılarıdır. best_net_route_pct gerçek başarı olasılığı ve değişim bedeli üzerinden en iyi yola ulaşma oranıdır. probe_acc_pct tanı doğruluğu, test_acc_pct sonraki 128 turun ham doğruluğudur. probed_sides geçici uç kullanımı, changed_sides son durumda değişen ortalama uç sayısı. net_test_over_hold_pp yalnız ölçümde eski yola göre puan farkı, low95 ve high95 aynı başlangıçtaki farkların ortalaması çevresindeki yaklaşık ±1,96 standart hata sınırlarıdır. Çoklu karşılaştırma düzeltmesi yoktur. total_over_hold_pp tanı ve ölçüm birlikte eski yola göre puan farkıdır. İki net ölçüde de son değişiklik bedeli bir kez düşülür. state_B ortak sayaç yapısının boyutudur. Bu derlemede 32 bayt. Yedek kurallar, ortam ve sürücü bu boyuta dahil değildir.

# Kırmızı takım • Seçilen sonuçlardan bağ kurma

## Önceden belirlenen stresler

Bu mini sınama 11–20 hattından ayrı bir denetimdir. Hazır bir doğru yanıt veya evre etiketi kullanılmaz. Öğrenci sadece iki seçeneği, ortak kurayı, ayrılmış keşif adımlarını ve yaptığı seçimin sonucunu görür. İki bağımsız 96 köklük küme kullanılır. Her yaşamda 1.024 adımın tam 102'si keşfe ayrılır. Aynı kökün dünya seçenekleri ve sonuç kuraları kollar arasında ortaktır. İki kolda seçilen girdiler farklılaşabilir.

1. **Dolu hücrelerde bile çakışma.** Üçüncü işaret iki işaretin çarpımına eşitse, çifte ait dört birleşimin tamamını görmek bu iki açıklamayı ayırmaz. Tekli ve çift hedeflerin özdeş gözlem bantları üretmesi sınanır. Dış puanlayıcı, görünmeyen birleşimler dahil 16 girdi üzerinde ayırt ediciliği ölçer.
2. **Nadir ayırıcı örnek.** Yukarıdaki eşitliği yalnız nadir seçeneklerde boz. Rastgele ve yönlendirilmiş keşif aynı bütçeyle ayrışan seçenekleri ne kadar örnekliyor? Sahte bir kuralın bir ara seçilmesi ile en sonunda kullanılması ayrı sayılmalı.
3. **Sonuç yanlılığı.** Ödül herhangi bir özellikten bağımsız olarak tek yönde yoğunlaşırken, bir çift de çoğunlukla aynı işareti taşıyabilir. Tekli ve çift adayları birbiriyle yarıştırmak, tüm adaylar gereksizken birini kazanan ilan edebilir. Sonuçların yönünü tek başına bilen bir rakibi onaya ekle. Bu korumanın güçlü fakat yanlı gerçek çift ve dengeli çiftteki bedelini ölç.
4. **Davranış ve bilgi sınırı.** Seçilmeyen sonuçların işaretini ters çevir, seçenekleri kurayla birlikte aynala, 32'lik blok ortasında kopyadan sürdür. Eksik sinyal olan dünyada her iki olası kuralın ayırt edilemediğini özel eş testle denetle.

Kümeler 430019 ve 830047 tohumlarından başlar. Dört işaretten oluşan altı olası çiftin her biri eşit sayıda odak olur. Hedef yönü dengelidir. Sinyalin doğru sonucu verme olasılığı %72. Özgün model sabit kalır. Denetim amaçlı yeni kolda yalnız bir sabit yön rakibinin etkisi incelenir.

## Sonuçlar

**En güçlü karşı örnek.** İki seçeneğin her birinde belirli bir çiftin çarpımı 7/8 olasılıkla artı. Bu çiftin hangi iki işaretten oluştuğu kökten köke değişiyor. Ödül seçeneklerin içeriğinden bağımsız, her kökte olasılığı ya %72 ya da %28. Altı çiftin her biri her iki yönde de eşit sayıda deneniyor. Bu dünyada girdi bilgisi ödüle katkı yapamaz. Buna rağmen yönlendirilmiş keşif, her iki kümede de 96 kökün 96'sında sahte bir bağı onayladı.

Nedeni merkezlenmemiş oy. Girdi ve sonuç bağımsız olsa bile ortalama çarpım, ortalamaların çarpımıdır. Bu örnekte rastgele sunulan bir seçenekte büyüklük 0,75 × 0,44 = 0,33 olur. Öğrencinin seçimleri bu değeri ayrıca etkileyebilir. Salt %50 gürültü kontrolü bu sorunu gizler.

**Düzeltme.** Seçilmiş sonuçların işaret toplamını 16 bitlik bir sayaçta tut. Her tamamlanan blokta, zaten elde bulunan sonuç kelimesindeki birlerin sayısının iki katından 32 çıkararak güncelle. En yüksek adayın mutlak oy sayısı, sonuç toplamının mutlak değerinden en az 16 yüksek değilse onayı geri çek. Böylece girişlerden bağımsız her zaman artı veya hep eksi tahmin eden basit bir açıklama yarışa giriyor. Eski 112 ve 16 eşikleri aynen korundu. Çekirdek değişmedi. Denetçi bu ek karşılaştırmayı kendi kopyasında yapıyor.

| Son adımda onaylanan bağ | Rastgele | Yönlendirilmiş | Yönlendirilmiş ve sabit rakip |
|---|---:|---:|---:|
| Sabit sonuç yanlılığı, hatalı | 96 / 96 | 96 / 96 | 0 / 0 |
| Aynı yanlı çift bu kez gerçek, doğru | 96 / 96 | 96 / 96 | 95 / 96 |
| Dengeli gerçek çift, doğru | 96 / 96 | 96 / 96 | 96 / 96 |
| Dengeli %50 gürültü, hatalı | 1 / 0 | 1 / 1 | 1 / 1 |
| Çifte denk üçüncü işaret, herhangi bir onay | 0 / 0 | 0 / 0 | 0 / 0 |
| Üçüncü işaretten nadiren ayrışan çift, doğru | 86 / 87 | 90 / 89 | 90 / 89 |
| Çiftten nadiren ayrışan üçüncü işaret, doğru | 88 / 87 | 92 / 89 | 92 / 89 |

Her hücre ilk ve ikinci küme için ayrı sayıdır. Her kümede payda 96. Sabit sonuç yanlılığında korumalı kol ara adımlarda da hiç yanlış onay vermedi. Yönlendirilmiş kolda temel gövde 44 bayt, korumalı kolda 48 bayt. Farka iki baytlık sayaç ile hizalama dahildir. Gerçek yanlı çiftte seçilmiş ödül %53,98 → %53,91 ve %54,08 → %54,02 oldu. Sabit rakibin ek işlemi her 32 adımda bir bit sayımı, bir toplama ve varsa bir onay karşılaştırmasıdır. Onayın değişmesi sonraki keşifleri de etkiler. Bu mini sınama hız veya güç tasarrufu sonucu vermiyor.

### Yanlış bağlantı kurmamak ile tüm koşullarda bilmek ayrıdır

İki işaretin çarpımını bir üçüncü işarete bire bir eşitledik. Çiftin hedef olduğu ve üçüncü işaretin hedef olduğu dünyalar eğitimde tamamen özdeş seçenekler ve sonuçlar sundu. Her iki kümede tüm yöntemler tam çekimser kaldı. Seçim sırasında iki açıklamanın ortak görüşü kullanılabildi. Eğitimde erişilebilir sekiz girdide son doğru yön %100, çarpımla üçüncü işaretin ayrıştığı diğer sekiz girdide eşitliğe yarım puan verilince %50, birlikte %75. Bu düzende yeni örnekler aynı eşitliği koruyorsa ek keşif de sorunu çözmez.

Tek bir seçeneğin iki açıklamayı ayırma ihtimali 1/32 yapıldığında gerçek çift görevinde toplam 9.792 keşif seçiminin ilk kümede 316'sı yerine 472'si, ikincide 306'sı yerine 425'i ayırıcı oldu. Ek onay koruması bunu değiştirmedi. Ayırıcı girdilerde son puan %94,79 → %96,88 ve %95,31 → %96,35'e çıktı. Yönlendirilmiş keşif bu senaryoda yararlıydı. Bu dünyanın iki güçlü adayının üç farklı girişe dayanması ve 1/32 ayrışma sıklığı, ana hattın 1/64 sınamasından farklıdır.

### Sınırlar ve tekrar

- Sabit rakip, bağlantı onayı üzerindeki bir korumadır. İki değişken açıklama aynı tahmini yapıyorsa geçici karar yine kullanılabilir. Yanlış onayın sıfırlanması geçici etkiyi sıfırlamaz.
- Kök başına gerçek ödül olasılığı sabitken hangi seçenek seçilirse seçilsin beklenen ödül aynıdır. Bu durumda sınıflandırma ve bağlantı onayı, toplam ödülden daha duyarlı ölçülerdir.
- Ayrı denetim sürücüsünde her küme ve koşulun ilk 12 kökü, üç kolda toplam 589.824 adım. Seçilmeyen sonucu ters çevirme, seçenek ve kurayı aynalama, kısmi bloklardan bellek içinde devam ile öğrenilen durumlar eşleşti. Her blok sonunda bağımsız skaler oy toplamları da aynıydı. Eşdeğer iki gizli hedefin aynı girdi ve sonucu ürettiği 192 kökün tamamında sınandı.
- Bu çalışmanın bağımsızlığı, ana koşu dışındaki tohumlar, üretici ve denetim yöntemleri içindir. Her kolun kullandığı öğrenci aynı `active.h` kaynağıdır. Sonuçlar önceden tanımlanmış ana kararları değiştirmez.
- Tekrar için `gcc -std=c11 -O3 -Wall -Wextra -Werror red20.c -o /tmp/red20 && /tmp/red20`. CSV başlığını 48 veri satırı izler. Eksi bir ilgili ölçümün o koşulda hesaplanmadığını belirtir. `-O2 -fsanitize=undefined -fno-sanitize-recover=all` ile yapılan tekrar ilk CSV ile bire bir eşleşti.

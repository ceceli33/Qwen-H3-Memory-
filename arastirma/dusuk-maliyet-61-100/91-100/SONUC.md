# QHM 100 · Hesap yapmadan bekleyebilen birleşik ağ

28 Aralık 2026 · 91–100 araştırma hattı · 48 ana dünya ve 6 yeni akış dünyası · 16, 64 ve 256 grup · C11 CPU

**Birleşik prototip çalıştı.** Aynı kararları ve aynı öğrenme durumunu koruyarak gereksiz nöron hesaplarını ve yol sorgularını atlayabildik. 256 grupta her tur girişlerin ortalama %6,25’i yenilenirken grup-turların %83,57’sinde ilgili grup hesap, öğrenme, yanıt veya aracılık yapmadı. Algılayıcı değişimini bulma, başlangıç öğrenmesi ve bütün çıkışları her tur okuma dahil ek sınamada sürekli hesaplamaya göre ortanca hızlanma ilk koşuda 1,30 kat, defterin yerel tekrarında 1,44 kat oldu. Tam yoğunlukta üstünlük tersine döndü.

Bu sonuç, küçük ve denetlenebilir bir ikili tahmin görevinde işlemci süresi kazanımıdır. Elektrik tüketimi, fiziksel devre uykusu, gerçek dil modeli veya T40 üzerindeki etki ölçülmedi.

## 1 · Ne kurduk?

Her sinir grubu kendi girişlerini başka gruplara sunuyor ve iki adım uzaktaki dört adaydan yararlı olanını buluyor. O kaynağın beş girdisini düz veya ters kullanmayı yerel sonuçlardan öğreniyor. Beş girişin en az üçü olumluysa çıkış 1. Her çağrıda 16 örneği bit işlemleriyle paralel değerlendiriyor.

- Kaynak değiştiğinde yalnız o kaynağa bağlı gruplara haber gidiyor. Hesaplanmış çıkış değişene kadar saklanıyor.
- Bir çıkış veya gerçek sonuç değiştiğinde grup başarısını denetliyor. Eski bir bağlantı bugünkü veriyi doğru açıklıyorsa geri çağırıyor. Aksi halde önce seçili kaynakta yeni ağırlıkları deniyor, gerekirse başka yola geçiyor.
- Grup bir etkin bağlantı ve iki eski beceri saklıyor. Yeni kuralı kalıcılaştırmadan önce farklı bir hedef paketinde yeniden deniyor. Gelecekteki sonuç, ilk kararın puanını değiştiremiyor.
- 90. oturumdaki fikirleri bu görev için yeniden kurduk. O deneydeki 64/33 alarmı yerine burada bir paketin 16 bitinden en az üçünde hata aranıyor. Hedef veri dışarıdan sağlanıyor. Tüm mimarinin ve uyanma eşiğinin ağ tarafından icat edildiği söylenemez.

Ağırlıklar ve yol seçimi öğreniliyor. Düğüm sayısı, iki adımlık dört yol, saklama kapasitesi ve işlem ailesi tasarım kararlarıdır. Bu birleştirme önceki 90 oturumdaki bütün programları aynen çalıştırmıyor.

## 2 · Gerçekten ne kadar iş atlandı?

Ana ortam A → B → C → A → B → C. Her evrede ağın dörtte birinin yararlı yolu ve ağırlıkları değişiyor. Kalan gruplar ilk beceriyi sürdürüyor. İlk öğrenme ve ilk A evresi sonrası iki ana küme birleştirildi. Her grubun her turda verdiği karar hesaba katıldı.

| Grup | Hiçbir ağ işi olmayan grup-tur | Tahmin hesabının çalıştığı oran | Değişen gruplarda doğruluk | Yalnız taze girişlerde |
|---:|---:|---:|---:|---:|
| 16 | %83,59 | %6,33 | %98,09 | %98,12 |
| 64 | %83,66 | %6,33 | %98,12 | %98,06 |
| 256 | %83,57 | %6,34 | %98,11 | %98,10 |

256 grupta tam hesap 15.728.640 tahmin çağrısı yaptı. Olaylı çekirdekte bu sayı 997.660’a indi. Buna ek olarak iki sürüm de 67.330 aday ve eski beceri yoklaması yaptı. Tahmin çağrısı %93,66 azalırken toplam CPU süresi aynı oranda düşmedi. Olayları tespit etmenin, sıraya koymanın ve sonuçları okumanın maliyeti var. Burada iletişim yerel bellekteki mantıksal bağlantıdır.

Bağımsız eşlik sınamasında 3.354.624 grup ve tur konumunda altı yürütmenin sonuçları tam hesapla karşılaştırıldı. Her konumda 16 bit çıktı var. Öğrenilen durum ve ters bağlantı kayıtları da her tur aynıydı. Tamamen durgun girişte olay çekirdeği ek tahmin, aday yoklaması veya geri bildirim çağrısı yapmadı. Önceki durum bayt düzeyinde korundu.

## 3 · İşlemci süresi

**Uygulamaya en yakın sınama** sonradan eklenen veri akışı arayüzü oldu. Altı yeni dünyada 256 grupta her tur tüm sonuçları okuduk. Açılış, 128 turluk ilk öğrenme, 1.536 tur çalışma, değişimi kendi bulma ve sonuç tamponlama süreye dahil. Bir dünya içinde yedi tekrarın ortancası, sonra altı dünyanın hız oranlarının ortancası alındı. İkinci koşu aynı başlangıçların tekrarıdır.

| Giriş yenilenme olasılığı | İlk koşu | Yerel defter tekrarı | İlk koşuda daha hızlı dünya |
|---|---:|---:|---:|
| %6,25 | 1,30× | 1,44× | 6/6 |
| %25 | 1,13× | 1,12× | 6/6 |
| %100 | 0,92× | 0,91× | 1/6 |

Oran tam hesap süresinin olaylı süreye bölümüdür. 1’in altı olaylı sürümün yavaşladığını gösterir. Seyrek girişte ucuz yoklama yöntemine karşı hız oranları 1,20 ve 1,28. Bu testlerde dış simülatörün girdi ve doğru sonuç üretimi süre dışında. Tam yoğunlukta toplu hesaba geçmek daha uygun görünüyor. En iyi geçiş eşiği henüz bilinmiyor.

Ana çekirdek zamanlamasında her tur tüm sonuçları dışarı taşımadık. İki ayrı kümenin ilk dünyasında dokuz zamanlamanın ortancası kullanıldı. 256 grup, değişen kurallar ve %6,25 yenilenme koşulunda ilk doğrudan çalıştırmanın oranları aşağıda.

| Karşılaştırma | Küme 1 | Küme 2 |
|---|---:|---:|
| Hazır giriş olayları, iki tarafta aynı sonuç bildirimleri | 2,77× | 2,84× |
| Tam giriş ve hedef değişimi taranırken tam hesaba karşı | 1,89× | 1,78× |
| Aynı tarama maliyetiyle alıcı başına yoklamaya karşı | 1,35× | 1,28× |

95. oturumun ayrı sabit toplama katmanında 256 grup, %1 değişimde tespit dahil 4,59 kat, %50 değişimde 0,43 kat ölçüldü. Bu değerler birleşik ağın hızına eklenmez. Saat hızı ve işlemci yükü sonuçları değiştirir. Tek bir hız katsayısını tüm kullanım alanlarına taşımıyoruz.

## 4 · Eski becerileri gerçekten hatırladı mı?

Geri dönen üç becerinin her birinde değişen grupların ilk 64 turunu ölçtük. 256 gruptaki A–B–C döngüsünde sonuçlar şöyleydi.

| Saklama | Dönüşlerin ilk 64 turu | Dönüşlerin tamamı |
|---|---:|---:|
| Yedeksiz, yeniden öğrenme | %82,84 | %95,54 |
| Bir yedek | %82,84 | %95,54 |
| İki yedek ve etkin beceri | %99,21 | %99,80 |

Yedeksiz sürüme göre ilk 64 turdaki kazanç iki ayrı kümede +16,56 ve +16,19 yüzde puan. Dünya bazlı yaklaşık %95 aralıklar +16,08 ile +17,03 ve +15,81 ile +16,57 puan. Toplam 9.216 geri yükleme kaydedildi. A–B–C–D–A–B düzeninde iki yedek de yetmedi. Son üç evrede iki yedek ve yedeksiz sürüm yaklaşık %95,60 doğruluk verdi. Bu düzenin kapasitesi üç beceri.

94. oturumun bağımsız tanısında, doğrulama için kullanılan alanı boşken de değerlendiren farklı bir mekanizma, dört becerinin tümünü 227/256 dünyada ilk 128 tur içinde geri getirdi. Beşinci beceri araya girdiğinde ilk üçü birden geri getirebildiği dünya sayısı 16/256’ya düştü. Bu ayrı mekanizma birleşik çekirdeğe eklenmedi.

## 5 · Teşhis, yanıltma ve uyumanın bedeli

- Yalnız ağırlıkların değiştiği ortamda 15.360 değişim fırsatında ilk kurulum 15.357 kez tam doğru yolu ve ağırlıkları buldu. Önce aynı uçta çözüm aramak yoklama oranını grup-tur başına %0,427’den %0,343’e indirdi. Ölçülebilir doğruluk artışı çıkmadı. Deney, bilinen dört aday ve beş ikili ağırlıkla sınırlı. Fiziksel arıza nedenini kanıtlamıyor.
- Bir turluk tam terslemede yeni kuralı hemen kabul etmek 15.008 yanlış kurulum üretti. İkinci kanıtı bekleyen sürümde sayı sıfırdı. Gerçek ve kalıcı yol değişiminde beklemek bedel getirdi. Etkilenen grupların doğruluğu hemen kabulde %99,34, doğrulamalı sürümde %98,11 oldu.
- Girdiler 64 tur donukken yararlı ilişki sessizce değişirse sonuç bildirimi açıkken doğruluk %93,17, bu bildirim kapatıldığında %81,09 oldu. Çıkış kendi başına değişirse iki kol da sonucu görebilir. Hiçbir yerel belirti yoksa grubun uyanması garanti edilemiyor.
- Kırmızı takımda sabit sekiz tur aralıklı denetimin arasına denk getirilen 8.192 kısa fırsatın tamamı kaçtı. Aynı temel bütçeyi rastgele zamanlara dağıtmak 4.039 döneme ulaştı, ancak 7.739 düzeltme fırsatının yalnız 325’ini kullanabildi. Bilgiye ulaşma ile yararlı düzeltme farklı ölçülerdir.

## 6 · Hangi parçayı kullanmalı?

Önerim, seyrek girişlerde iki yedekli olay çekirdeğini ve yoğun girişte tam hesabı başlangıç adayı olarak tutmak. Örnek C arayüzü extra/stream100.h içinde, çalışan örnek extra/stream.c içinde. Derlemede öğrenici durumu 32 bayt/grup, 256 düğüm kapasiteli kuyruklu ağ 10.508 bayt, bağlantı ve önceki veri tamponlarıyla akış yapısı 15.132 bayt tuttu. Bunlar birbirini içeren yapılardır, toplanmaz. Deney süreci, simülatör, kod ve geçici bellek bu sayılara dahil değildir.

Her boy ve ana kümede 13 ölçütün 11’i karşılandı. Dördüncü beceride eski yedeklerin ek kazancı ve aynı uç onarımının doğruluk artışı gösterilemedi. İlk iki koşu arasında zaman dışı kayıtlar doğrulandı. Ölçütler ve istatistik ayrıntıları PLAN100.md, doğrudan tekrar ve veri sözlüğü README.md içinde. Defter yerel CPU’da H seçeneğiyle çalıştırıldı. Google Colab hizmetinde ve GPU üzerinde çalıştırılmadı.

### Araştırma kararı

Deney küçük bir ikili ağda gerçek işlem atlama ile öğrenme ve geri dönüşün birlikte yürütülebildiğini gösteriyor. Temsil edilebilir ve temiz bir sentetik hedef kullandık. Aynı kazanımı T40’ta veya doğal veride beklemek için henüz yeterli kanıt yok. Sonraki en ayırt edici sınama, gerçek sonuçları geciktirip seyrekleştirmek, yoğunluğu ölçerek yürütmeyi değiştirmek ve dördüncü beceriyi aynı bellek bütçesinde tutmak olacaktır.

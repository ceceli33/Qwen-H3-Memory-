# QHM 114 · Tek eylem sonucundan öğrenen dört sinir devresi

**İlk sınamada dört devre iki grupta da daha çok doğru eylem seçti.** A grubunda sabit adres isabeti düştü. B grubunda değişim sırasındaki isabet düştü. Bu nedenle [ön plandaki](PLAN.md) genel isabet koşulu geçti. Eski bilgiyi koruma ile değişimi birlikte izleme koşulu geçmedi. Başka ağırlık başlangıçlarıyla yapılan [ek sınama](ek/README.md) ayrı değerlendirildi.

Bu bağımsız CPU deneyi QHM 113’ün yapay görevini korur. Öğrenilen ağırlıklar yeni örneklerle sıfırdan üretildi. Geçici bellek ve gecikmiş sonucun etkisini hesaplayabilmek için her dünyanın içindeki olay sırası korundu. Karşılaştırma yeni koşuda aynı sırayı gören yöntemler arasındadır.

## Görev ve denetimler

Her ortamda 12 adres ve 96 tur var. Altı adres sabit kalır. Diğer altısında adres başına 29–38. turlarda işaret değişir, 69–78. turlarda eski haline döner. Her tur ziyaret sırası karıştırılır. İlk 16 tur uyuma ayrılır. Önceki işaret +1 olarak kodlanır. Öğrenci değişim takvimini, ortam adını veya doğru adres listesini görmez.

Dört kaynağın rolleri A’da 24, B’de 11 turda bir döner. Kaynak isabet olasılıkları 0,97, 0,85, 0,66, son rolde A’da 0,38 ve B’de 0,22’dir. İlk roldeki kaynak, dönem ilerledikçe giderek daha çok hata yapar. Altı ortam şunlardır.

| Ortam | Uygulama |
|---|---|
| independent | Ayrı kaynak oyları |
| two_copies | İkinci kaynak birinciyi kopyalar |
| burst | Üç kaynak 18–29, 45–60 ve 81–89. turlarda gerçeğin tersini verir |
| rare | İkinci kaynak birinciyi kopyalar. Sonuç görülme olasılığı A’da %6, B’de %3,5 |
| shared_clean | Dört kaynak alternatif bir değişim düzenini aynı şekilde izler. Ödül işareti bağımsızdır |
| shared_misleading | Dört kaynak ve ödül işareti aynı alternatif değişim düzenini izler |

Alternatif düzende değişen adresler yeniden seçilir. Diğer ortamlarda ödülün işareti A’da %94, B’de %81 gerçek işaretle uyumludur. Seyrek ortam dışında sonuç görülme olasılığı %25’tir. İki eylemden biri seçildikten üç olay sonra, sonuç geldiyse eylem ile ödülün çarpımı tek öğrenme işaretini verir. Ödül, seçilen eylem ile deneycinin ürettiği deneme işaretinin çarpımı olduğundan bütün yöntemler aynı gözlenebilir bilgiye erişir. Son üç olay için zamanında sonuç gelmez. Öğrenci bilgi alacağı zamanı seçemez.

## Ortak girdiler ve ağırlık bütçesi

Her kaynak için oy, geçmişte görülmüş sonuçlarla hızlı ve yavaş uyum, diğer kaynaklarla ortak hata, o andaki oydaşma ve ilgili adresteki oy geçmişi vardır. Adresin hızlı ve yavaş sonuç ortalamaları, son görülen işareti ve üzerinden geçen süre eklenir. Bu 28 özelliğin hesaplanışını ve geçmiş ortalamalarının katsayılarını deneyci belirler.

- Tek gövde 28 → 8 → 1 ile 241 katsayı kullanır.
- Önceki ortak çift devre her kaynağa aynı 6 → 6 → 1 ağını uygular. 36 → 5 → 1 ağı, 28 ortak girdiyi dört yerel çıktı ve oylarla çarpımlarıyla birlikte okur. Toplam 240 katsayı vardır. İki ağ tek eylem kaybıyla birlikte öğrenir.
- Dört devrede ortak 28 girdiden türetilen sinyaller ve geçmiş sonuçlardan adres başına bir ek bellek değeri var. 240 katsayı sınırına uyuldu. Ek bellek, hesap süresi ve türevleri saklama maliyeti bu sayıya dahil değildir.

| Devre | Boyut | Katsayı | İşlev |
|---|---|---:|---|
| Önem | 6 → 4 → 1 | 33 | Her kaynakta ortak ağ çalışır. Dört çıktı softmax ile kaynaklara pay dağıtır |
| Doğruluk | 31 → 4 → 1 | 133 | Ortak girdileri, ağırlıklı işareti, toplam güveni ve adres belleğini kullanarak eylem işareti üretir |
| Güven | 6 → 5 → 1 | 41 | Her kaynak için kanıt ağırlığını 0 ile 1 arasında belirler |
| Plastisite | 6 → 4 → 1 | 33 | Dört adres özelliğinden, ortalama oydan ve büyüklüğünden yazma hızını üretir |

Her kaynak oyu önem payı ve güven ağırlığıyla çarpılır. Bu çarpımların toplamı yönlü işarettir. Oyu dışarıda bırakan ağırlıkların toplamı güven girdisidir. Önem ve güven ayrı ayrı doğru kaynak etiketiyle eğitilmez. Güven çıktısının olasılık olarak kalibre edildiği varsayılmamalıdır.

**Plastisitenin etkisi.** Karar anında seçilen hız a, görünür sonuç y gelirse ilgili adresin izini M ← M + a(y − M) ile günceller. Hızın aynı olaya ait tahmini geriye dönük değiştirmesi engellenir. Aynı adresteki sonraki eylemin kaybı bu yazımın etkisini öğrenmeye taşır. Hız ağırlıkları için iz E ← (1 − a)E + (y − M)∇a ile birikir. Sağ taraftaki M önceki değerdir. Zaman içinde ağırlıklar değiştiğinden bu çevrimiçi bir türev yaklaşımıdır. Her eylemde tahmin ve o tahminin türevi sonuç gelmeden kaydedilir.

## Eğitim ve denetim

Her geçişte 72.430 sonuç, geliştirmede 23.887 sonuç görüldü. Kayıp iki sınıflı çapraz entropidir. Eğitimde 64’lü gruplar, hareketli momentlerle ölçeklenen 0,003 adım ve her geçişin sonundaki eksik gruba güncelleme uygulandı. Üç yöntemde de geliştirmedeki görünür sonuç isabeti üçüncü geçişi seçti. Her test ortamı bu ağırlıkların kopyasından başlar. Sonuç geldikçe 0,012 adımlı stokastik gradyanla güncellenir.

240 katsayının her biri için beş önceki yazım sonrası sabit parametrelerle merkezi fark kontrolü yapıldı. Analitik türevle en büyük mutlak fark 1,28 × 10⁻¹¹’in altında kaldı. Bu kontrol hareketli ağırlıklarla çevrimiçi yaklaşımın hatasını ölçmez. Altı ayrı akışta gizli değerlendirme işaretleri ters çevrilince tüm kararlar aynı kaldı. Bir sonuç ters çevrilince iletilmesinden önceki eylemlerin değişmediği doğrulandı.

| Ağırlığı değişen akış / 384 | Önem | Doğruluk | Güven | Plastisite |
|---|---:|---:|---:|---:|
| A | 256 | 384 | 384 | 384 |
| B | 256 | 384 | 384 | 384 |

Dört kaynak tamamen aynı girdiye sahipse önem paylarını yeniden dağıtmanın toplam işarete etkisi yoktur. İki tam kopya ortamındaki 128 akışta önem ağırlıkları değişmedi. Plastisite ağırlıkları A’da 91.734, B’de 89.794 sonuç adımında değişti. Yazma hızının ortalaması A’da 0,587, B’de 0,563 oldu. Her güncelleme yarar sağlamak zorunda değildir.

## İlk sınamanın sayımları

| Her grupta 368.640 karar | A doğru | A isabet | B doğru | B isabet |
|---|---:|---:|---:|---:|
| Tek gövde | 333.928 | %90,584 | 311.797 | %84,580 |
| Ortak çift | 336.994 | %91,415 | 316.875 | %85,958 |
| Dört devre | 337.690 | %91,604 | 317.731 | %86,190 |
| Dört devre, sabit ağırlıklar | 337.637 | %91,590 | 317.656 | %86,170 |

Ortak çifte göre A’da 696, B’de 856 daha fazla doğru. Fark A’da +0,189 yüzde puan (%95 aralık +0,124 ile +0,255), B’de +0,232 (+0,115 ile +0,355). Tek gövdeye göre sırasıyla +1,021 ve +1,610 puan. Her grupta 64 başlangıç, her birinin altı ortamı bir arada tutularak 10.000 kez yerine koyarak örneklendi.

| Dört devre eksi ortak çift | A | B |
|---|---:|---:|
| Sabit adres doğruları | −427 / 184.320 | +421 / 184.320 |
| Ters kural sırasında doğrular | +724 / 91.947 | −357 / 92.220 |
| Değişimi ve dönüşü birlikte izleyen adres | −7 / 2.304 | +8 / 2.304 |
| En az dört ardışık yanlış ziyaret görülen sabit adres | +11 / 2.304 | +21 / 2.304 |

Sabit isabet A’da −0,232, B’de +0,228 puan. İki yönü birlikte izleme farkının aralığı iki grupta da sıfırı kapsıyor. Bir adresin önce ters kuralın son turunda, sonra deneyin son turunda doğru yanıtlanması gerekiyor. Bu ölçüler eylem davranışına aittir. Kalıcı bellek dosyasına zarar verildiğini kanıtlamaz.

Seyrek geri bildirimde dört devre A’da +0,719, B’de +1,401 puan kazandı. Üç kaynağın birlikte geçici yanıldığı ortamda −0,282 ve −0,610 puan geriledi. Ödül de ortak kopyadan türediğinde dört devre A’da 15.447/15.447, B’de 15.156/15.156 olumlu sonuç aldı. Gerçek eylem başarısı yalnızca %74,47 ve %75,37 oldu. Eksik bağımsız kanıt sorunu sürdü.

## Devre katkıları ve yorum sınırı

Ağırlıkları sabitleme kolunda aynı eğitim durumu ve dinamik bellek kullanıldı. Öğrenmeyi açık tutmak A’da 53, B’de 75 ek doğru getirdi. Bu farkların ek denetim aralıkları sıfırı kapsadı. Ağırlıkların güncellenmesiyle doğruluğun anlamlı ölçüde artması farklı iddialardır.

Diğer denetimler aynı güncel ağırlıklar altında yalnızca okumayı değiştirir. Eşit önem payı kullanmak A’da 10.887, B’de 15.597 daha az doğru verdi. Bütün güven değerlerini 0,5 yapmak A’da 5.011, B’de 5.191 daha az doğru verdi. Ek belleği sıfır okuyunca A’da 2.322, B’de 2.515 doğru kaybedildi.

Her adrese aynı sonuçları 0,5 sabit hızla yazan ikinci bir iz tutmak A’da 336 daha az, B’de 26 daha fazla doğru verdi. Öğrenilmiş hızın katkısı A’da +0,091 puan (+0,059 ile +0,123), B’de −0,007 (−0,073 ile +0,060). Bu kollar bağımsız yeniden eğitim değildir. Farklar, bütün devrelerin ayrı ayrı her koşulda gerekli olduğunu kanıtlamaz.

## Tekrar

Linux, GNU C++ 14.2.0 ve Python 3. Kaynak ve [toplu sayımlar](ozet.json) dışında dosya gerekmiyor. Bu dizinde çalıştırın.

```sh
g++ -std=c++17 -O3 -Wall -Wextra -pedantic devre.cpp -o deney
./deney > tekrar.json
python3 -B -c 'import json; assert json.load(open("tekrar.json")) == json.load(open("ozet.json"))'
```

İlk ve ikinci derleme özgün sayımları ve karşılaştırma aralıklarını aynı verdi. İkinci derlemeye iki ek karşılaştırma aralığı ve tam kopyadaki güncelleme denetimi eklendi. Özet dosyasında paired_points üçlüleri farkı, alt ve üst sınırı yüzde puanla verir. İlk ağırlık tohumu 7100’dür. Derleyici ve sayısal kitaplık değişirse kayan nokta hesabı değişebilir.

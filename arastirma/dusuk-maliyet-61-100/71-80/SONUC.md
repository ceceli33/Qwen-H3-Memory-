# QHM 71–80 · Bir grup yardıma ihtiyacı olduğunu nasıl anlar?

28 Aralık 2026 · 10 aşama ve ek sıkıştırma deneyi · C11 CPU · 256 başlangıç, 7 ortam, 19 yöntem, 68.096 yön kaydı

**İki grup birbirine faydalı olacak davranışı birlikte öğrendi.** Bunlardan biri ne soracağını, diğeri hangi bilgiyi göndereceğini kendi sonuçlarından çıkardı. Aynı turda roller iki yönde de çalıştı. Güçlü ve sabit ilişkide iki grup da 256 başlangıcın 256’sında kendi başına yaptığından daha iyi tahmin verdi. Her grubun başarısını kendi dört çıkışının toplamında ölçtük.

**Sınır** — Bu bulgu birbiriyle doğrudan haberleşen iki küçük, tablo tabanlı öğreniciye ait. 61–70’teki 16 gruplu halka burada yok. İhtiyaç etiketi, doğru adres ve gecikme çifti öğretilmedi. Ancak yerel hatanın hesabı, sekiz bitlik geçmiş, denenebilir işlem ailesi ve neyin başarı olduğu tarafımızdan tanımlandı. Ağın sıfırdan kendi amacını oluşturduğu, yeni bir sinir mimarisinin keşfedildiği veya büyük ağın darboğazının çözüldüğü söylenemez.

## 1 · Ağ neyi keşfetti?

Bir grup dört konuda tahmin yapıyor ama her tur karşı gruba yalnız bir konu sorabiliyor. Her konuda tek başına dörtte bir sıklıkla hata yapıyor. Hata saymak, yardımın hangi konuda işe yarayacağını göstermiyor. Geçmişteki iki belirli hatanın aynı ya da farklı oluşu, karşı gruptan gelecek bilginin yararlı olacağı anları haber veriyor. Bu iki konumu ve ilişkinin yönünü her başlangıçta gizlice değiştiriyoruz.

Grup önce kendi yerel tahminini tutuyor. Sonuç açıklandıktan sonra gelen yanıtın o tahmini düzeltip düzeltmeyeceğini ölçüyor. Hangi iki geçmiş olayın yardımın değerini öngördüğünü buluyor. Diğer grup aynı geri bildirimden hangi algılayıcısına güvenmesi gerektiğini öğreniyor. Her iki yanıt belirlenene kadar biri diğerinin yanıtını göremiyor.

| Güçlü, sabit ilişki | Sonuç |
|---|---:|
| Doğru iki geçmiş konumu kullandığı turlar | %97,32 |
| Gerçekten yardım edilebilir konuya yönelen sorular | %87,67 |
| Rastgele soruda aynı isabet | %49,56 |
| Göndericinin doğru algılayıcıyı seçmesi | %95,30 |
| İki seçimin birlikte doğru olması | %83,54 |
| En az bir konuda yardımın mümkün olduğu turlar | %91,19 |

**%97,32 yalnız adres eşleşmesi.** Genel doğruluk aşağıdaki dört çıkış üzerinden hesaplandı. İhtiyaç geçmişten tahmin edilemeyecek şekilde yazı turayla belirlendiğinde soru isabeti %50,03’e indi. O koşulda bile yararlı algılayıcı öğrenilebildi. Bu yüzden tek başına doğruluk artışını ihtiyaç keşfi saymadık.

## 2 · İki taraf da öğrenmeli mi?

| Yöntem | Doğruluk | Yerele fark, puan |
|---|---:|---:|
| Kendi tahmini | %75,01 | 0 |
| Rastgele konuşma | %72,95 | −2,06 |
| Yalnız soran rol öğreniyor | %72,96 | −2,05 |
| Yalnız gönderen rol öğreniyor | %75,72 | +0,72 |
| Yalnız A grubu iki rolü öğreniyor | %74,36 | −0,65 |
| Yalnız B grubu iki rolü öğreniyor | %74,32 | −0,68 |
| Karşılıklı, sabit ilk iki gecikme | %76,49 | +1,48 |
| Karşılıklı, en fazla tek gecikme | %77,21 | +2,21 |
| Karşılıklı, gecikmeler öğreniliyor | %79,08 | +4,07 |
| Aynı öğrenme, yanıtı reddedebiliyor | %79,43 | +4,43 |
| Son 16 yararlı olacağı düşünülen etkili öneriyi de denetliyor | %79,43 | +4,43 |
| Gerektiğinde hiç sormuyor | %78,35 | +3,35 |

İki rol beraber öğrenirken A ortalama +4,04 ve B +4,10 puan kazandı. İki kümede ortak etkinin yaklaşık %95 aralıkları +3,99 ile +4,14 ve +4,01 ile +4,15 puan. Yalnız göndereni eğitmeye karşı ek kazanç +3,35 ve +3,36 puan. İlk kümede görülen etki ikinci kümede tekrarlandı. Seçici kabul, iki küme toplamında 157.043 yanlışı düzeltti ve 17.747 doğruyu bozdu. Her seferinde sordu. Sormaktan da vazgeçebilen yöntemde çağrılar %24,07 azaldı, kural değişince yerelin 0,57 puan altına düştü.

Aynı 4.096 eğitim turunda iki rolü beraber eğitip dondurmak %79,49, önce göndericiyi sonra soranı eğitip dondurmak %78,83 verdi. İki kümede fark +0,68 ve +0,65 puan. Birlikte eğitimde her rol daha fazla güncelleme fırsatı buldu. Eşit süreli bu karşılaştırma, güncelleme sayısının etkisini ayırmıyor. Birbirinden bağımsız eğitilmiş herhangi iki ağın birleştirilmesi hakkında genel hüküm vermez.

## 3 · Eski bilginin zararını ne durdurdu?

Aşağıdaki sayılar kendi tahminine göre yüzde puan farkıdır. Korumalı alıcı, olumlu beklentili son 16 etkili önerinin yarısından azı yarar sağladıysa önerileri uygulamayı askıya alıyor. Gerçek sonuç geldiği için uygulamadığı öneriyi de değerlendirebiliyor.

| Koşul | Her yanıtı uygula | Yarar bekliyorsan uygula | Son 16 ile de denetle |
|---|---:|---:|---:|
| Sabit ilişki | +4,071 | +4,428 | +4,427 |
| İki adres ve algılayıcılar değişti | −0,108 | +0,614 | +1,061 |
| Zayıf ilişki | +0,641 | +1,418 | +1,358 |
| Üç gecikmeli ilişki | +2,286 | +2,385 | +2,336 |
| İhtiyaç gözlenemiyor | +0,954 | +0,927 | +0,756 |
| Başından beri gürültü | −3,130 | −0,002 | −0,002 |
| Önceki yardım tamamen bitti | −3,134 | −0,621 | −0,106 |

Kural değişince korumalı sürüm ilk 256 turda −0,60 puan, son 256 turda +3,22 puan verdi. Eski fayda tamamen bitince ilk 256 turdaki kayıp −0,60 puandı. Son 256 turda −0,001 puana indi. Tüm dönemde kaybı 0,10 puandan küçük tutma hedefi iki kümede de kaçtı. Üç gecikmeli koşulda kısmî tahmin yapılabildi. İki gecikmeli temsil üçlü kuralı tam kuramıyor.

Kırmızı takımın ayrı deneyinde aynı yanlışı kopyalayan gruplar %100 uzlaşırken doğruluk %65,01 oldu. Bağlama göre sırayla üstün olan iki grubun son evresinde uzlaşmayı ödüllendirmek yaklaşık %75 doğrulukta kaldı. Yerel kararın gerçekten düzelmesini ödüllendirmek yaklaşık %86,25 verdi. Ayrıntılar RED80.md içinde.

## 4 · Bellek süresi ve bağlantı yapısı

**Bellek süresi.** Ana sabit ortamda uyarlanan yöntem zamanın %98,32’sinde 1.024 örneklik pencereyi seçti. Sabit 1.024 ile fark yaklaşık +0,01 puan ve iki kümede de aralık sıfırı kapsıyor. Kural değiştiğinde kısa pencere %59,53 paya çıktı. Ayrı karma hız deneyinde uyarlanan seçim %59,58, en iyi sabit olan 64 örnek %59,30 verdi. Fark +0,278 puan, yaklaşık aralık +0,244 ile +0,311. Bağımsız uygulama durumları 144 ve 12 bayt. Sabit ortamda uzun pencere varken ek hesap için güçlü gerekçe yok.

**Dal kurma ve sökme.** Ayrı yapı deneyinde ikinci güçlü ilişkiyi öğrenen dal 236/256, rastgele aday 143/256, tek sabit adres 13/256 dünyada doğru çifti ve yönü buldu. Gereksizleşen 236 dalın tümü kaldırıldı. Zayıf ilişkide yalnız 65/256 doğru. Aynı seçimi yapan, adresleri değiştirilebilen tek sabit yuva 7.864.320 adımda dinamik bellek ayıran sürümle aynı tahminleri verdi. İlk tercihim adresi değişen tek yuva. Fiziksel büyümenin ek yararını burada göremedik.

## 5 · Düşük maliyetli kullanım için ek deney

Ana koşuda grup başına 1.208 baytlık ortak yapı ayrıldı. Doğrudan çalıştırmada korumalı yöntem iki grup için tur başına yaklaşık 177–180 ns, yalnız gönderimi öğrenen sürüm 41–44 ns kullandı. Üç pencere seçeneği de hesaplanıyor. Daha az işlemci süresi hedefi karşılanmadı.

Ölçümden önce öğrenmeyi dondurup seçilen tabloyu, gönderim puanlarını ve dört kısa geçmişi sakladık. **27 baytlık sürüm, 5.505.024 yön kararında dondurulmuş 1.208 baytlık sürümle aynı soruyu, algılayıcıyı, biti ve kabul kararını üretti.** Grup başına kalıcı durum %97,76 küçüldü. Bu sayı eğitim belleğini veya toplam RAM’i kapsamıyor. Sıkıştırma tek başına bu CPU’da hız kazandırmadı.

Üç bayt daha ekleyerek yakın başarıyı izledik. İki gruptan biri son 16 etkili olumlu beklentide 8’den az yarar gördüğünde iki grup da öğrenmeye yeniden başladı. Her grupta dört yerel iz kaldı, eğitilebilir tablolar sıfırlandı. Uyanma sonrası 1.208 bayt ek alan koşunun sonuna kadar tutuldu.

| Ortam | 27 bayt sabit | 30 bayt korumalı | Gerektiğinde yeniden öğren | Uyanan dünya | Ortalama bayt/grup |
|---|---:|---:|---:|---:|---:|
| Sabit | +4,48 | +4,48 | +4,48 | 5/256 | 49,4 |
| Kural ve kaynak değişti | −2,72 | −0,21 | +2,64 | 256/256 | 1.188,7 |
| Zayıf ama geçerli | +1,41 | +1,36 | +0,54 | 230/256 | 838,1 |
| Tam gürültü | −0,004 | −0,0002 | −0,0002 | 1/256 | 34,4 |
| Yardım ortadan kalktı | −2,77 | −0,21 | −0,12 | 256/256 | 1.188,8 |

Uyanmalı sürüm değişimde korumalı sabit sürüme +2,85 puan kattı. Yaklaşık aralık +2,78 ile +2,93. Zayıf ilişkide −0,82 puan kaybettirdi. Ortalama bayt yalnız ölçüm evresindeki etkin durum hesabıdır. Eğitim, çalışma alanı ve bellek ayırıcısı dahil değildir. Bu ek deney ana sonuçlar görüldükten sonra aynı dünyalarda tasarlandı. Yeni başlangıçlarda bağımsız doğrulama gerekiyor.

## Karar ve devam yönü

İki rolün birlikte öğrenmesini, kabul kararının sorudan ayrılmasını ve adresi değişen tek yuvayı koruyalım. Sabit ortamda 27 baytlık kural işe yarıyor. **En önemli açık sorun, zayıflayan ama hâlâ işe yarayan bağlantıyı, gerçekten yenilenmesi gereken bağlantıdan ayırmak.** Bir sonraki bağımsız deneyde eski kuralı saklayarak küçük bir alternatif denemek, iki tarafı birden sıfırlamadan yalnız bozulan rolü uyandırmak, işe yaramazsa geri dönmek ve bunu 16 gruplu halka üzerinde eşit bütçeyle doğrulamak öncelikli.

Her iki kümede aynı 11 ölçütten 8’i karşılandı. Üç açık hedef uzun sabit pencereyi aşmak, kaybolan yardımda 0,10 puan sınırını tutturmak ve işlemci süresini düşürmek. Ölçüt sayısı genel bir başarı oranı değildir. Doğrudan ve defter üzerinden yerel çalıştırmalarda sayısal deney çıktıları eşleşti. Süreler değişiyor. GPU, özel ağırlık veya gerçek kullanıcı verisi kullanılmadı.

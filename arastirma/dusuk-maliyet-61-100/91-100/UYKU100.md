# Bir grup değişiklik yokken gerçekten hesap yapmadan kalabilir mi?

**Bağımsız CPU tanısı.** Girdileri sabit kalan grupların tamsayı toplamlarını koruduk. Yalnız değişen algılayıcıların etkisini ilgili toplamlara ekledik. Her adımda bütün grupların değerleri baştan hesaplanan sürümle aynı çıktı. Bu sınama sabit bir katmanın işlem süresini ölçüyor. Öğrenme, iletişim, zamanla sönüm ve enerji tüketimi bu ölçüme dahil değil.

## Düzen

16, 64 ve 256 grupta her grubun dört farklı algılayıcısı, her algılayıcının dört farklı alıcısı var. İki rastgele permütasyon üstünde 0, 1, 3 ve 7 kaydırmaları kullanılıyor. Her boy için tek sabit bağlantı düzeni ve akış tohumu var. Sensör sayısı grup sayısına eşit. Her deneyde toplam 262.144 grup-tur bulunuyor. Üç boyutta sırasıyla 16.384, 4.096 ve 1.024 tur var.

Bütün algılayıcılar sıfırdan başlıyor. Her tur istenen yüzdeye göre bağımsız değişim kuraları çekiliyor. Değişen algılayıcı önceki değer hariç 0–127 arası bir tamsayı alıyor. Fark −127 ile +127 arasında. Her ağırlık −8 ile +8 arasında sıfır dışı bir tamsayı. Bir grubun değeri dört girdide ağırlık × (girdi − 64) toplamı. Sabit terim başlangıçta sıfır girdinin sonucunu verir. Bir algılayıcının yeni değeri geldiğinde dört alıcısına ağırlık × değişim eklemek yeterli. Bir turda birden fazla algılayıcı değişirse aynı alıcı birkaç kez güncellenebilir. Ara değerler int sınırında kalır.

| Kol | Ölçülen iş |
|---|---|
| dense | Her tur tüm grupları dört girdiden tekrar hesaplar. |
| ready | Önceden hazırlanmış değişiklik listesini okur, dört alıcıyı günceller. Liste üretim gideri hariç. |
| detect | Tam girişin şimdiki ve önceki satırını karşılaştırır, yerel listeyi oluşturur, sonra listedeki tüm olayları uygular. |
| fused | İki satırı karşılaştırırken her değişimi bekletmeden dört alıcıya uygular. Listeye gerek duymaz. |

İki tam maliyetli artımlı kol bütün algılayıcıların girişini kontrol eder. Yalnızca alıcı hesabı uyur. Girdi taramasını da atlayan ready, kaynağın yerleşik olarak olay sunduğu varsayımını sınar. Yeni verinin elde edilmesi ve iletilmesi hiçbir yöntemde zamanlanmaz. Önceki ham giriş satırı erişilebilir kabul edilmiştir. Çevrim içi bir uygulamada bu satır için grup sayısı kadar bayt gerekir. Olay başına bir kaynak baytı ve bir işaretli fark baytı var. Listeyi ayırmak için en fazla grup sayısının iki katı bayt, toplamlar için bu derlemede grup başına dört bayt yeterli. Ortak sürücü kullanılmayan yönlerdeki bağlantıları ve akışın tamamını da taşır.

## Zamanlama ve sonuç

İlk kontrol geçişinde her turda tüm grup toplamları dense ile tek tek eşleştirilir. Her artımlı yöntem için 3 × 13 × 262.144 = 10.223.616 değer karşılaştırması yapıldı. Sonra bir ısınma ve sırayı değiştirerek dokuz zamanlama yapılır. clock() ile tek işlemde tüketilen CPU süresi ölçülür. Başlangıç toplamlarının kurulması, her tur önceden seçilmiş bir grup değerinin okunup eşiklenmesi ve imza hesabı dahil. Ortam üretimi, tam eşlik denetimi ve CSV yazımı süre dışında. Tüm grupların her tur başka katmana gönderilmesi burada ölçülmemiş ek iş yaratabilir.

Aşağıdaki örnekler GCC 14.2 ile aynı makinede yapılan dört yerel çalıştırmada hücre başına 36 zamanlamanın ortancasıdır. Paketle yeniden üretilecek dokuzlu ölçümler farklı olabilir. Birim grup-tur başına nanosaniye, hız oranı dense süresinin fused süresine bölümüdür.

| Grup | Değişim | dense | ready | detect | fused | Hız oranı |
|---|---:|---:|---:|---:|---:|---:|
| 16 | %1 | 1,923 | 0,214 | 0,767 | 0,654 | 2,94× |
| 64 | %1 | 1,863 | 0,078 | 0,723 | 0,467 | 3,99× |
| 256 | %1 | 1,837 | 0,031 | 0,652 | 0,408 | 4,50× |
| 16 | %50 | 1,926 | 1,757 | 5,636 | 4,642 | 0,42× |
| 64 | %50 | 1,995 | 1,240 | 5,327 | 4,410 | 0,45× |
| 256 | %50 | 1,913 | 1,057 | 4,932 | 4,488 | 0,43× |

İlk hız kaybını çevreleyen ölçüm noktaları aşağıdadır. Bunlar aynı işlemcide dahi değişebilen yaklaşık aralıklardır. Çok kısa ölçümlerde saat çözünürlüğü önemli. Özellikle %0 için hazır olay kolunun mutlak süresi çok kısa. İşlem maliyeti değişim oranıyla doğrusal artmıyor. %100 değişimi işlemek bazı koşullarda %50’den daha hızlı.

| Grup | Algılama ve liste, detect | Anında güncelleme, fused | Hazır olay, ready |
|---|---:|---:|---:|
| 16 | %8–12 | %12–16 | %50–75 |
| 64 | %12–16 | %16–20 | %75–100 |
| 256 | %16–20 | %16–20 | Bu dört koşunun ortak ortancasında geçiş görülmedi. %100'de fark yaklaşık %3. |

**Uygulama kararı.** Değişim az olduğunda giriş farkını anında dağıtmak iyi bir aday. Yoğun akışta baştan hesaplamak daha ucuz olabilir. Sabit bir geçiş eşiğini başka işlemcilere taşımadan önce olayların gerçekten nasıl üretildiği ve ne kadar sık beklendiği ölçülmeli. Değişen ağırlıklar, geçen zamana bağlı durum veya art arda bağlı katmanlar ek uyandırma nedenleridir. Bu deney onlara çözüm göstermez.

## Tekrar

```sh
gcc -O3 -std=c11 -Wall -Wextra -Werror sleep100.c -o sleep100
./sleep100 > sleep.csv
```

Başlık dışında 1.404 satır. n grup sayısı, rate hedef değişim yüzdesi, rep tekrar numarası, arm yöntem, frames tur sayısı, sensors toplam algılayıcı-tur, events gerçekten değişenlerin sayısı, updates ağırlıkla çarpıp toplama sayısı, signature ortak örneklenmiş karar izi. Yalnız 10. sütun ns_per_group zaman ölçümüdür. 1–9. sütunlar dört O3 çalıştırması ve tanımsız davranış denetimli O2 derlemesinde eşleşti. Tam eşlik denetimini korumak için NDEBUG tanımlamayın.

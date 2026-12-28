# Yakın geçmiş mi, uzun geçmiş mi?

Bu bağımsız sentetik CPU tanısında bir düğüm, 64, 256 veya 1.024 seçilmiş sonucun hangisini kullanacağını sıradaki örnekte yaptığı tahmin hatasıyla öğreniyor. Bellek uzunluğu seçimi ile belleğe ayrılan alan ayrı şeyler. Düğüm kısa pencereyi kullandığı anda bile uzun geçmişi saklamayı sürdürüyor. Deney eş bulmayı, çoklu bağı veya fiziksel ağ maliyetini ölçmüyor.

## Nasıl seçiyor?

İki seçenek x = −1 ve +1. Öğrenci yalnız seçtiği eylemin y = ±1 sonucunu alıyor. Sonuç geldikten sonra z = x × y işaretini saklıyor. Çevrede iki seçeneğin kazanma olasılıkları birbirini 1'e tamamlar. Bu simetri sayesinde z’nin dağılımı hangi eylemin seçildiğine bağlı kalmıyor. Öğrenci seçilmeyen sonucu görmüyor, fakat bu düzen bilgi toplama sorununu kolaylaştırıyor.

1. Her pencere için önceki z’lerin aritmetik ortalamasını 1.024 ile çarp. Bölmeyi sıfıra doğru yuvarla. Dolu olmayan pencere, yalnız mevcut gözlemleri kullanır. Başlangıçta bütün tahminler sıfır.
2. 64 için avantaj puanı sıfır. Diğer iki puan da sıfırdan başlar. Önceki sonuçlara göre en yüksek puanlı pencereyi seç. Eşitlikte uzunu tercih et. Tahminin işareti eylemi belirler, sıfırda kura çekilir.
3. Seçilen sonuç geldikten sonra her pencerenin tahmin hatasını e = (1.024 × z − tahmin)² olarak hesapla. Hem 256 hem 1.024 için avantajı A ← A − sıfıra yuvarla(A/256) + e₆₄ − eₚ ile güncelle. Yeni tahminin kendi sonucuyla puanlanmasını önlemek için pencere toplamlarını en son değiştir.

Her yöntemin eylemine ait ayrı y örneklenir. Ortak kura dizileri, aynı dünyadaki eşit eylemlere aynı sonucu verir. Sabit kollar tek pencereyle karar verir. Karıştırılmış denetim kolu aynı üç toplamı, iki avantajı, tercih sırasını ve kurayı hesaplar. Son seçimde kazanan pencere indeksini rastgele 0, 1 veya 2 döndürür. Böylece aynı durum ve hesap düzeni korunurken doğru pencereyi seçme bilgisi koparılır. Makine kodunun çevrim süresinin eşit olduğu varsayılmıyor.

## Dünyalar

78100101 ile başlayan 256 ardışık başlangıç, her birinde 1.024 ısınma seçimi ve ardından puanlanan 8.192 seçim. İlk yön rastgele. Yön, değişim anı ve olasılıklar karar mekanizmasına girmez.

| Koşul | Doğru ve ters yönde kazanma | Değişim |
|---|---|---|
| weak | %54 ve %46 | Yön sabit |
| medium | %60 ve %40 | 640–1.024 adımda bir tersine dönüş |
| fast | %75 ve %25 | 128–256 adımda bir tersine dönüş |
| mixed | weak ve fast | 2.048 adımlık bölümlerde sırayla zayıf ve hızlı koşul. Her bölüm sınırında yön değişiyor |
| noise | %50 ve %50 | Gizli tercih yok |

## Ödül ve bellek

| Koşul | Sabit 64 | Sabit 256 | Sabit 1.024 | Karıştırma | Öğrenilen |
|---|---:|---:|---:|---:|---:|
| Zayıf | %51,94 | %53,22 | %53,94 | %53,05 | %53,57 |
| Orta | %58,27 | %56,95 | %47,70 | %54,30 | %58,03 |
| Hızlı | %66,55 | %42,95 | %48,40 | %52,63 | %66,55 |
| Karma | %59,30 | %48,60 | %50,69 | %52,83 | %59,58 |
| Gürültü | %50,03 | %50,05 | %50,04 | %50,03 | %50,06 |
| Bağımsız durum büyüklüğü | 12 B | 36 B | 132 B | 144 B | 144 B |

Öğrenilen seçim zayıf sabitte %82,60 uzun, hızlı değişimde %100 kısa pencereyi kullandı. Zayıf sabitte en iyi sabit yöntemin 0,371 puan, orta koşulda 0,247 puan gerisinde kaldı. Karma akışta en iyi sabite göre fark +0,278 puan. Eşleştirilmiş yaklaşık %95 aralık +0,244 ile +0,311. Aynı akışta karıştırılmış kontrole fark +6,752 puan. Gürültüde karıştırmaya fark +0,024 puan, aralık −0,032 ile +0,081. Gürültüde uzun pencerenin %82,91 seçilmesi, pencere tercihinin tek başına gerçek bir kural sinyali olmadığını gösteriyor.

Uyarlanan kolda tek bir 128 baytlık bit dizisi üç pencereye de hizmet ediyor. Üç toplam 6 bayt, konum ve örnek sayısını birlikte tutan sayaç 2 bayt, iki avantaj 8 bayt. Ölçülen yapı 144 bayt. Sabitlerin her biri için ayrı dizi, tek toplam ve sayaç içeren yapı boyutları tabloda. Karşılaştırma sürücüsü tüm kolları 144 baytlık durumla çalıştırır. Geçici değişkenler, denetim kayıtları ve ortam bu boyutlara dahil değil. 16 bitlik sayaç bu deneyin süresi için yeterli. 65.535 adımı aşan akışlar için sayaç genişletilmeli veya doluluk ve konum ayrılmalı.

## Tekrarlama

```sh
gcc -std=c11 -O3 -Wall -Wextra -Werror window80.c -o window80
./window80 > window.csv
```

Başlık ve 25 veri satırı üretilir. İlk başlangıçta her ortamda öğrenilen kolun toplamları her güncellemede baştan sayılarak denetlenir. GCC ile O3 ve tanımsız davranış denetimli O2 çıktıları birebir eşleşti. Bu bağımsız tanıda eşikler için ikinci bir doğrulama kümesi ayrılmadı.

CSV'deki win_pct gerçekleşen ödül yüzdesi. correct_direction_pct doğru gizli yönü seçme yüzdesi, gürültüde −1. brier seçilen ödülün olasılık tahminine ait ortalama karesel hata. share sütunları pencere kullanım yüzdeleri. learn_minus_win_pp, öğrenilen kol ile satırdaki kolun ödül farkı. lo95 ve hi95, 256 başlangıçta aynı dünyadaki farkların ortalaması çevresinde örnek standart hatasının ±1,96 katıyla hesaplanır. Çoklu karşılaştırma düzeltmesi yok.

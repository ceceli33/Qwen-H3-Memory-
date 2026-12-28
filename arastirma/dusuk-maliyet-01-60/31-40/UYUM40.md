# Güven eşiğini ve unutma hızını birlikte seçme

**Bağımsız küçük CPU sınaması, 28 Aralık 2026.** 21–30 hattında LEARN güven puanını öğreniyor, eşiği ve unutma oranını tasarımcı belirliyordu. Burada iki ayarı da seçilmiş ödüllerle değiştiren ayrı bir ikili yön öğrencisi sınanıyor. Öğrenci yalnız önceden tanımlı iki iz ve iki eşik arasında seçim yapabilir. Eski yol arşivini, CLOCK düzeltmesini veya çoklu bağı içermez. Qwen, T40 ve gerçek dil verisi kullanılmadı.

## Öğrencinin bilgisi

İki eylem x = −1 ve x = +1. Öğrenci güveniyorsa tahmin ettiği yönü, güvenmiyorsa eşit olasılıklı kurayı kullanır. Sadece yaptığı eylem x ve seçilmiş sonuç y = ±1 ile güncellenir. Seçilmeyen ödül hesaplanmaz. Yön, dünya türü, değişim noktaları ve kalan süre çekirdeğe girmez.

Her sekiz adımda z = 8 × toplam(xy) hesaplanır. Bu, son sekizli ortalamasının 64 katıdır. Tüm değişkenler sıfırdan başlar. Bir sonraki karar öncesinde üç işlem yapılır.

1. **Unutma hızını seç.** Bir önceki blok sonundaki uzun L ve kısa K tahminlerini yeni z ile sına. A puanını sıfıra doğru ayrı ayrı yuvarlayarak A/2 + ((z−L)² − (z−K)²)/16 yap. Pozitif fark kısa izi destekler. Ardından uzun izi (7L+z)/8, kısayı (K+z)/2 olarak en yakın tam sayıya yuvarla. Tam yarımda sıfırdan uzağa git. A > 32 ise kısa, aksi halde uzun izi kullan. Her iki iz de canlı kalır.
2. **Eşiği seç.** Yeni sonuçlar gelmeden önce seçili olan izi P diye adlandıralım. 5 ≤ |P| < 18 ise iki eşik ayrı karar üretir. Bu durumda kazanç G = işaret(P) × z/8 − 1 olur. Diğer durumlarda G = 0. Güven farkı B, sıfıra doğru yuvarlanan 7B/8 ile G toplamıdır. B > 1 ise eşik 5, aksi halde 18 olur. Kapı kapalıyken de seçilen sonuç x ile çarpılarak gözlem elde edilir. Kısa ve uzun izin ortak bir B puanı kullanması bir tasarım tercihidir.
3. **Yeni kararı hazırla.** Güncel izin mutlak değeri seçilen eşiği karşılıyorsa sonraki blokta yönünü kullan. Karşılamıyorsa kuraya dön. Hiçbir tahmin kendi oluşturulduğu blokla değerlendirilmez.

G formülündeki bir puanın gerekçesi bu dünyanın simetrisidir. Etkin yönün beklenen ödülünün adil kuraya göre farkı, işaret(P) × E[xy]/2 olur. Sekiz adım için işaret(P) × toplam(xy) değerinden 1 çıkarmak, kararlı seçim başına 1/16 ödül maliyetine denk gelir. Bu ilişki genel bir ortamda, özellikle eylemden bağımsız ödül yanlılığında garanti edilmez. Burada seçilen eylem gözlenebilir kanıt miktarını değiştirmez. Bu, kısmi geri bildirimdeki zor keşif problemini kolaylaştırır.

## Deney ve karşılaştırmalar

Her kümede 192 kök, kök başına dört dünya ve her dünyada 4.096 karar vardır. Sabit güçlü dünyada doğru eylem %76, yanlış eylem %24 ödül alır. Zayıf sabitte bu oranlar %60 ve %40. Ani değişimde güçlü yön 96–224 adım arayla tersine döner. Saf gürültüde iki eylem de %50 ödül alır. İlk yön rastgeledir. Eylem başına ödül kuraları ve eşitlik kurası aynı kökün bütün kollarında ortaktır. Her kol kendi ödül dizisiyle ilerler. İşaret ve değişim takvimi ayrı bir sayı akışından üretilir.

| CSV kolu | Yeni kanıtın ağırlığı | Eşik |
|---|---|---|
| fixed | 1/8 | 18 |
| speed | öğrenilir | 18 |
| level | 1/8 | öğrenilir |
| both | öğrenilir | öğrenilir |
| fast_high | 1/2 | 18 |
| slow_low | 1/8 | 5 |
| fast_low | 1/2 | 5 |
| middle | 1/4 | 12 |

İlk dört kol iki ayarın katkısını ayrı ölçer. Son dört kol, zayıf sabit karşılaştırma seçimiyle oluşabilecek yanıltıcı üstünlüğü denetler. Sabit dünyalarda hep düşük eşik, ani değişimde hep kısa iz kazanabilir. Her koşula göre sonradan ayrı yöntem seçmek öğrencinin sahip olmadığı bilgiyi kullanır.

## Dondurma ve değerlendirme

21301–21492 geliştirme köklerinde A ve B için sırasıyla şu sınır çiftleri karşılaştırıldı.

```text
(0,0), (16,3), (32,4), (48,6), (64,8), (96,9),
(16,0), (16,1), (16,2), (24,0), (24,2), (24,3), (32,0), (32,1), (32,2)
```

Gürültüde daha az açılma ile net ödül arasında denge için (32,1) seçildi. Aşağıdaki ölçütler pilottan sonra, onay için seçildi. Geliştirme sonuçları onay örneği sayılmaz. Her onay kümesinde sekiz koşul ayrı ayrı sınanır.

- İlk dört koşulda dört dünya türüne eşit ağırlık veren ortalama `net` kullanılır. `both` ayrı ayrı `fixed`, `speed`, `level` ve ek dört sabitin en yüksek ortalamasını geçmeli.
- `noise` dünyasında `both` için ortalama `open` en fazla %15 olmalı.
- `stable` dünyasında `both` ham ödülü `fixed` değerinden en çok 0,5 yüzde puanı düşük olabilir.
- `switch` dünyasında ham ödül `fixed` değerinden en az 5 puan yüksek olmalı.
- `weak` dünyasında ham ödül `fixed` değerinden en az 2 puan yüksek olmalı.

Bunlar ortalama düzeyinde kabul ölçütleri. Belirsizlik için her kökte aynı dünya ve kolların farklarını alıp dört dünya üzerinden ortala. 192 kökün fark ortalaması ve örnek standart sapmasının √192'ye bölünmesiyle elde edilen standart hata kullanılabilir. Dört sabitin en iyisini sonradan seçmek belirsizliği etkiler. Yakın farkları genel üstünlük kanıtı sayma. Ödül maliyeti tercihine duyarlılık için ham ödül farkını ve açılma farkını ayrıca raporla.

## Çalıştırma ve CSV

```sh
gcc -O3 -std=c11 -Wall -Wextra -Werror adapt.c -o adapt
./adapt 15311001 > adapt1.csv
./adapt 16311001 > adapt2.csv
```

Küme başına 6.144 satır ve başlık üretilir. `reward` yüzde ödül, `open` kararlı yön kullanılan adımların yüzdesi, `net = reward − open/16`. Bu maliyet varsayımsaldır. Elektrik tüketimi veya süreden türetilmedi. `wrong` yanlış yöne güvenilen adımların toplam adımlara oranıdır. Gürültüde tanımsız olduğundan −1 yazılır. `first32` yalnız yön değişimlerinden sonraki ilk 32 adımların kök içindeki birleşik ödül yüzdesidir. Son pencere kısalabilir. Payda `early_n`, diğer dünyalarda `first32` değeri −1 olur. `fast_rate` ve `low_rate` sırasıyla kısa izin ve düşük eşiğin seçildiği adımların yüzdesidir.

`bytes` kullanılan ayrı durum nesnelerinin sizeof toplamıdır. Bu derlemede temel gövde 4, hız seçicisi 4, eşik seçicisi 1 bayt. Birleşik 9 bayt, tek bir yapıda paketlendiğinde hizalamayla değişebilir. Toplam RAM, yığın, program, çevre ve değerlendirme sayaçları hariçtir. Çekirdek başlıksız C11, ölçüm programı standart sistem başlıklarını kullanır.

`ns_per_step` her kol için 16 karma dünyada bir ısınma ve 11 dönüşümlü turdan alınan işlemci süresi ortancasıdır. Her tur sekiz geçiş yapar. Eylem seçimi, seçilmiş ödülün eşik karşılaştırması, güncelleme ve sağlama hesabı dahildir. Dünya üretimi ve davranış sayaçları hariçtir. Aynı süre o kolun tüm satırlarında tekrarlanır. Bunlar bağımsız zaman ölçümleri değildir. İlk kökün her dünyasında zamanlama ve ayrıntılı ölçüm yollarının karar ve ödül sağlama değerleri karşılaştırılır. Uyuşmazlık halinde program 3 koduyla çıkar.

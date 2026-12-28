# Üç seçimden tek sonuç • CPU planı

Geliştirme tohumları 3101–3196. Kör başlangıç ve dünya sayısını yürütücü ayrı belirler. Önce geliştirmede taşma, sızıntı ve maliyet denetlenir. Kör akıştan sonra aday değiştirilmez.

- Öğrenciye rastgele yeniden adlandırılmış 32 duyusal adres, kendi uygulanan eylemleri ve üç eylem için tek çoğunluk sonucu verilir. Hazır adreslerin maliyeti dışarıdadır. Kodlayıcı öğrenmeyi ve yeni adreslere genellemeyi sınamıyoruz.
- 16 turluk devrede tüm seçimler önce yapılır. %10 bağımsız keşif, keşifte eş olasılıklı iki yön kullanılır. İlk 16 devre beceriyi edinmek içindir. 26–35 devre sonra geçiş yaşanır. Tekil isabetin teslim olasılığı 0,80 iken geçişten 8 devre önce 0,60 olur. Yanlış seçimde teslim olasılığı tamamlayıcıdır. Her kolda aynı tohum ve dış kura kullanılır.
- N sabit, T tüm yanıtların tersi, J14 dengeli 14 yanıt değişimi, ZERO teslimler tamamen rastgele, BRIEF üç devre tersleme ardından N. İlk 320 turun sonunda bir kopya 0,80 güvenilirlikte N'ye döner. Diğeri kendi sınama koşulunda 1.536 tur daha yaşar. İki kopya birbirini etkilemez. Öğrenciye geçiş veya dönüş anı verilmez.
- COUNTER sürekli öğrenen adres başına doygun işaret sayacı. PLAIN ve LOCAL aynı koruma ve seçim sistemini kullanır. LOCAL her seçime pay verirken yanındaki iki seçimin beklenen katkısını çıkarır. PLAIN bu düzeltmeyi çıkarır. Basit kolun alarm ve ayrı kalıcı yuvası yoktur, bu alanlar −1 olarak yazılır.
- Birincil hedef, J14'te 320. tur canlı doğruluğu ve uzatmada geçici izi kaldırılmış kayıt doğruluğunu iki rakibe göre artırmak. T, N ve eski N'ye dönüşte 64 ve 192 tur kaybı ayrıca raporlanır. N, ZERO ve BRIEF'te ayrı yola yazım sakıncalı kabul edilir. 96 dünyada her birinde en çok %5 istenir. Bir yolun yazılmış olması yeni becerinin edinildiği anlamına gelmez. Tüm dünyalar üzerinden puan hesaplanır.
- Temiz doğruluk, bütün adresler üzerinden 32'de doğru sayısıdır. Canlı durum, saklanmış yol ve eski yol ayrı okunur. Süre, yalnız öğrenci kararları ve güncellemeleri için işlemci saatiyle ölçülür. Süre karşılaştırmaları eşlenik dünyalarda toplanır. Bellek ölçüsü yapı gövdesidir. Ortak devre girişi, ortak eylem/sonuç kaydı, değerlendirme kopyaları ve yığın maliyeti ayrıca belirtilir.
- TEST016 ile aynı akış ailesinden küçük bir deneydir. Adres eşlemesi, üretici, başlangıç ve öğrenme kuralı farklıdır. Eski yüzdelerle doğrudan üstünlük sonucu verilmez.

## Uygulama ve okuma

```sh
cc -std=c99 -O3 -Wall -Wextra -Werror -pedantic tri.c -o tri
./tri 3101 96 > development.csv
```

Çekirdekte hiçbir başlık, kayan nokta, dosya işlemi veya dinamik bellek yoktur. Sınayıcı yalnız giriş/çıkış ve işlemci saati için C çalışma ortamına başvurur. 8 bit bayt, 32 bit unsigned int ve 64 bit unsigned long long hedeflenmiştir. Gözlem üretimi için SplitMix64 algoritmasının tamsayı karıştırmasını kullanır. Öğrenci kodu bu üreteci görmez. Her devrede üç ayrı permütasyondan 16'şar adres çekilir. Her seçimin tekil başarı kurası değerlendirme tarafında kalır.

Öğrenci için ilk 16 devrenin yerleşik kurala ait olduğu önceden varsayılır. LOCAL ve PLAIN, ilk 16 devre sonunda adreslerin işaretlerini 32 bite sıkıştırır. Yeni gözlemlerde eski açıklamanın kaybı veya tersinin üstünlüğü büyüyünce geçici yola geçer. Adayın sabit kopyası, henüz öğrenilmemiş 8–16 devre üzerinde hem eski yolu hem yönsüz tahmini geçerse bir kez saklanır. Ölçüt olarak y·r·z − (r·z)²/2 biçiminde yaklaşık puan kullanılır. Burada y çoğunluk sonucu, z aynı olay için tahminlerle yapılan üç eylemin işaret çarpımları toplamıdır. Katsayılar eski ve ters yol için 1/10, geri dönüş için 1/4, yeni yol için 1/20'dir. Bunlar kalibre edilmiş olasılıklar değildir. Yalnız ilk kabul edilmiş aday tutulur ve sonradan değişmez.

- Her satır bir dünya, kol ve akıştır. `change_block` geçişten önceki devre adedidir. `pre_alarm` geçiş öncesi açılışı ve `hit` sonraki 320 turda yeni açılışı gösterir. `delay` kaçırma durumunda da 320'dir. Kaçırmayı ayırmak için hit alanını kullanın.
- `before32`, `live320_32`, `cold320_32`, `return64_32`, `return192_32`, `live1856_32`, `cold1856_32` ve `old32` bütün 32 adres içindeki doğru sayılarıdır. `loss64_32` değişim öncesi sayı eksi 64 turluk dönüş sayısıdır. Yüzde puan için 100/32 ile çarpın. `old32` uzun akışın sonunda eski yolun doğrudan N okumasıdır. COUNTER'da ayrıca eski yol yoktur. `reward_sum` ilk 320 turun ±1 ödül toplamıdır.
- `write320` ve `write1856` o ana kadar herhangi bir ek kalıcı kabul olup olmadığını gösterir. Geçiş öncesi hata da bu sayıya girer. `cold` son kaydı varsa onu, aksi halde eski yolu doğrudan okur. COUNTER'ın tek sayacı her iki okumada aynıdır. Otomatik geri çağırma `return` sütunlarında ayrıca değerlendirilir.
- `state_bytes` kalıcı öğrenci nesnesinin boyutudur. COUNTER 32 bayt, diğerleri 76 bayttır. Ortak devre arabirimi 112 bayt, yalnız ileri öğrenmeden önce saklanması gereken adres ve eylem kısmı 96 bayttır. İki koldaki yerel hesapta üçer tam sayılık iki geçici dizi kullanılır. Toplam yığın derleyici ve platforma bağlıdır. GCC ile `-O3 -ffreestanding -fno-builtin -fstack-usage` kullanıldığında learn için 56, tri_update için 96 bayt raporlandı. Bu değerler dosya boyutu, toplam RAM veya kalıcı durumla aynı değildir. `cpu_us` başlangıç ve iki devam dahil tek işlemci zamanı toplamıdır. Ölçüm çağrılarının etkisi küçük sürelerde önemlidir. Bu ölçüden enerji sonucu çıkarılmaz.

## Geliştirme kaydı

3101–3196 tohumlarında ek bir varyant denendi. Hızlı iz doygunluk sınırının 12'den 7 ölçek birimine indirilmesi ve sonraki kabulün ilk kaydın üzerine yazılması birlikte J14'te uzun kayıt doğruluğunu %75,46'dan %71,45'e düşürdü. Bu iki değişiklik aynı anda sınandığından ayrı ayrı nedensel etkileri bilinmiyor. İlk tasarım korundu. Bu geliştirme sonuçları kör ölçümlere eklenmez.

Kontrol derlemesinde adres ve tanımsız davranış denetimleri kullanıldı. Bu ortamda süreç izleme nedeniyle sızıntı taraması kullanılamadı. Öğrenci dinamik bellek ayırmıyor. Zaman sütunu hariç geliştirme sonuçları karşılaştırıldı.

# QHM 112 · Uzak bağlantıyı bulma, değiştirme ve geri çağırma

Bu CPU alt deneyi QHM 111'in uyku fikrini ayrı bir yapay görevde sınar. İlk deneydeki sabit iki uzak kaynak burada deneyimle değiştirilebilen iki bağlantıya dönüştürüldü. Görev ve bilgi miktarı değiştiği için QHM 111 puanlarıyla doğrudan kıyas yapılamaz.

## Düzen

24 başlangıç, 64 grup, beş dönem ve dönem başına 320 kare var. Her satırda 2.457.600 karar alınır. Her grubun altı sabit komşusu, iki kalıcı uzak bağlantı yuvası ve geçici tek aday işaretçisi bulunur. Dış kaynakların aynı karede 4 veya 64 tanesi değişir. Her kaynağın beş adet üç bitlik girdisi vardır. Üç eşik nöronunun çoğunluk kararları sekiz sınıftan birini üretir.

Deneyci her grup için A, B ve C kaynaklarını, üç topolojide de altı komşunun dışında kalanlardan seçer. Sabit görev hep A’yı kullanır. Değişen görevde sıra A → B → A → C → A’dır. Ağ bir kaynaktan sınıfı tahmin eder. Tüm kararlar sabitlendikten sonra yalnızca doğru sınıfı görür. Kaynak adresini, değişim anını ve diğer grupların doğruluğunu öğrenme sırasında almaz. İlk dönemden sonra öğrenmeyi kapatan kolda kapanma zamanı deneyci tarafından belirlenir.

- Başlangıçta yakın bir kaynak etkin. Değişmiş bir tahmin ve sonuç çiftinde uyumsuzluk güveni iki azaltır, uyum bir artırır. Güven 0 ile 4 arasında tutulur. Tekrarlanan aynı çift güveni değiştirmez.
- Güven sıfırsa önce yedek adres denenir. Sonra sabit bir karma sırayla diğer olası uzak adresler aranır. Her karede en çok bir ek kaynağın verisi okunur. Sıradaki adresi bulmak için uygunluk denetimleri ayrıca sayılır. Arama sırası deneyci tarafından belirlenmiştir.
- Adayın ilk uyuşması ve onu izleyen iki sınıf değişikliğinde uyuşması gerekir. Aynı sınıfın tekrarına ek puan verilmez. Bir uyuşmazlık adayı düşürür. Etkin adres toparlanırsa arama iptal edilebilir. Doğrulanan adresin bağlantısı kurulur ve öncekisi yedeğe geçer. Üçüncü bir uzak adres gerektiğinde eski yedek çıkar. Bu kurallar önceden tanımlı. Bağlantı seçimi çevrimiçi değişir. Eşikler ve arama sırası öğrenilmez.
- Ters liste değişen kaynakların alıcılarını uyandırır. Önceki karede aday sınayan grup yeniden çalışır. Yeni sonuçlar kararlar kilitlendikten sonra uyuyan grubun güvenini güncelleyebilir. Kareye ait kuyruklar yinelenen bildirimleri tekilleştirir.

## Kontroller

Küp 4 × 4 × 4 çevrimli, düzlem 8 × 8 çevrimli üçgen örgüdür. Karışık ağda küpün çift yönlü bağlantı uçları değiştirilirken derece korunur. Aynı başlangıçta kaynaklar ve giriş akışları aynıdır. Gizli hedefler üçünde de uzaktır. Böylece yakın komşulukta kolayca bulunacak bir cevabın bir yerleşimi kayırması önlenir. Düzen kendiliğinden bir yerleşim üstünlüğü beklemeyi de güçleştirir.

Her koşuda bir gölge ağın fiziksel numaraları, kaynakları ve ilişkileri birlikte permüte edilir. Arama sırasını korumak için kaynakların özgün kimlikleri de taşınır. Karar, aktif yol, yedek, aday ve güven her karede eşlenir. Bu test arama sırasını değiştirmenin etkisini ölçmez.

## Sonuçlar

Sabit kaynak A ile sınıf doğruluğu küpte iki öğrenilen yuvayla seyrekte %93,93, yoğunda %98,00 oldu. Son karenin ardından her iki akışta 1.536 grubun tümünde kaynak doğru bağlandı. İki rastgele sabit adayda sınıf doğruluğu %15,21 ve %15,28 oldu.

| A → B → A → C → A | 4/64 değişim | 64/64 değişim |
|---|---:|---:|
| Küp, iki öğrenilen yuva | %76,096 | %93,250 |
| Küp, iki sabit uzak adres | %15,234 | %15,339 |
| Küp, tek öğrenilen yuva | %69,788 | %90,006 |
| Küp, ilk A’dan sonra donmuş | %58,872 | %63,000 |
| Küp, beş teyit | %66,257 | %92,750 |
| Düzlem, iki öğrenilen yuva | %76,040 | %93,242 |
| Karışık, iki öğrenilen yuva | %76,086 | %93,231 |

**Yorum.** Her grupta bir tahmin ve en fazla bir ek okuma yapılır. Sabit iki adresin hedef havuzunu kapsama olasılığı düşüktür. Bu kıyas aramaya izin vermenin katkısını gösterir. Arama yönteminin üstünlüğü veya üç boyutlu yerleşimin özel yararı gösterilmedi. Üç topolojide sınıf isabetlerinin aralığı seyrek akışta 0,056, yoğun akışta 0,019 yüzde puan. Sınıf rastlantıyla da tutabilir. Küpte iki öğrenilen yuvada, tahmin anında doğru kaynak kullanım oranları %72,68 ve %92,29 oldu.

**İlk anıya dönüş.** İki A dönüşünün ilk 64 karesinde iki yuva ile sınıf isabeti %38,91 ve %91,86, tek yuva ile %17,56 ve %50,85 oldu. Dondurulmuş kol A’ya dönünce yüksek isabet elde etti ancak B ve C dönemlerinin sonunda hiç doğru hedef bağlayamadı. Her dönem sonu adres sayımları [ölçüm dosyasında](ozet.json) yer alıyor.

**Bağlantı değişimi.** Ana küp koşulunda seyrekte 4.607 yeni kurulum, 3.070 geri çağırma ve 1.535 yedek çıkarma gerçekleşti. Yoğunda bunlar sırasıyla 4.939, 2.946 ve 1.867 oldu. Yoğun akışta 7.885 değişimin 205’inde yanlış adrese bağlanıldı. Seyrekte 7.677 değişimde yanlış adres kurulmadı ancak ilk 320 karenin sonuna kadar her grup doğruyu bulamadı.

**Ek denetim.** İlk koşudan sonra aynı akışlarda üç uyuşma yerine beş uyuşma istendi. Arka arkaya aynı sınıf yeni teyit sayılmadı. Yoğun akışta 7.683 değişimin yalnızca üçü yanlıştı. Seyrekte karar doğruluğu %76,10’dan %66,26’ya indi. Koşullar seçime kullanıldığı için bu ek kol bağımsız bir son sınama sayılamaz. Bu görevde sonuçlar temizdir. Bağımlı kopyalar, yanlış ödüller ve gecikme sınanmadı.

## Eşlik ve gerçek maliyet

20 satırda tam ve olaylı sürümlerin 49.152.000 tahmini ile 768.000 kare sonu durumu eşleşti. Yeniden etiketlenen ağla 49.152.000 karar kontrol edildi. RAM’de 480 kez durum geri yüklendi. Harici veri akışı bu sırada korunur. Geri yükleme sonrası kararlar kesintisiz tam hesapla karşılaştırılır.

| Küp ve iki öğrenilen yuva, değişen kaynak | Tam CPU | Uyku CPU | Süre oranı | Beş çiftin aralığı |
|---|---:|---:|---:|---:|
| 4/64 | 43,516 ms | 24,301 ms | 1,79 | 1,31–2,10 |
| 64/64 | 35,437 ms | 34,740 ms | 1,02 | 0,75–1,31 |

Seyrekte ilk tahminler 2.457.600’den 686.397’ye indi. İki kolda da 566.792 ek sorgu yapıldı. Toplam kaynak okumaları %58,56 azaldı. Yalnız sonuç değişimi 10.449 kez uyanmayı başlattı. Yoğunda ilk tahmin başına tasarruf yok. Zamanlar beş dönüşümlü tek iş parçacığı koşusunun ortancasıdır. Başlatma, girdi taraması, ters liste, kuyruk, tahmin, sonuç karşılaştırma, aday denemesi ve geri bildirim hesaplandı. Veri üretimi, karşılaştırmalı denetimler, RAM denemesi ve dosya çıktısı dışarıda kaldı.

Bu derlemede ağ durumu 1.744 bayt, bunun 512 baytı ters liste. Sabit grafik 512 bayt, tek kuyruk 16 bayttır. Sayaçlar 96 bayt, dışarıdan verilen bir kare 384 bayt. Bunlar nesne boyutlarıdır. Önceden hazırlanan akışların, programın ve işletim sisteminin belleği dahil değildir.

## Tekrar

Linux, GNU C++ 14.2.0. Bu klasörde çalıştırın. Ek dosya, özel ağırlık veya ağ erişimi gerekmez.

```sh
g++ -std=c++17 -O3 -Wall -Wextra -pedantic bag.cpp -o dene
./dene > tekrar.json
```

Özetin her satırındaki dönem sayımları 24 × 64 × 320 kararı, ilk ve son 64 kare sayımları 24 × 64 × 64 kararı kapsar. Dönem sonu doğru kaynak sayısı 24 × 64 üzerindendir. Süreler yüke göre değişir. Farklı C++ standart kitaplıkları karıştırma sırasını değiştirebilir.

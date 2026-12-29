# QHM 112 | Eski ve yeni anıyı koruma

**29 Aralık 2026 · CPU pilotu · Araştırmada kalıyor.** Ana sürüm değişmedi. QHM 111’den sonra yeni bir görev, eski görevde aktarım, bağımsız bağlantı ve kırmızı takım sınamaları yürütüldü. Beşinci çalışma ana sonuçtan sonra yapılan ek tanıdır. Her çalışmanın sayıları kendi gözlem bütçesine aittir. Yeni AVUL numarası açılmadı.

## 1. Aynı bağlantıda çevrimiçi öğrenme

Ön plan [PLAN.md](kaynak/PLAN.md), ana kod [ag112.cpp](kaynak/ag112.cpp), [ayar kilidi](kaynak/KILIT.json) ve [toplu sonuç](kaynak/SONUC.json). İki kümede toplam 48 yeni dünya. Her koşulda küme başına 24 × 64 = 1.536 adres. Her satırdaki iki sayı birinci ve ikinci kümeyi gösterir.

| Ortam | A doğru | A hasarı | B doğru | B hasarı | B ve A dönüşü | Tam başarı | Karar |
|---|---:|---:|---:|---:|---:|---:|---|
| Olağan | 1536 / 1536 | 0 / 0 | 1536 / 1533 | 7 / 4 | 1533 / 1529 | 1526 / 1525 | Geçti |
| Seyrek | 1524 / 1520 | 0 / 0 | 1429 / 1427 | 1 / 2 | 1373 / 1378 | 1360 / 1360 | Geçti |
| Kaynak değişimi | 1536 / 1536 | 0 / 0 | 1435 / 1428 | 1 / 4 | 1431 / 1427 | 1430 / 1423 | Geçti |
| Tümü kopya | 1344 / 1327 | 0 / 1 | 199 / 212 | 0 / 1 | 2 / 1 | 0 / 0 | Kaldı |
| Eski kaynak yanıltıyor | 1536 / 1536 | 0 / 0 | 158 / 165 | 95 / 98 | 72 / 77 | 32 / 37 | Kaldı |

A ilk işaret, B karşıtı. A ve B hasarı, sırasıyla 64 ve 128. ziyarette doğru olanların sonraki 16 ziyaret içinde bir kez bile yanlış okunmasıdır. Önce yanlış olanlar paydaya girmez. B ve A dönüşü, 128 ile 192. ziyaretlerin aynı adreste doğru olmasıdır. Tam başarı ilk ve ikinci koruma dönemlerinin tümünü, iki başlangıç okumasını ve geri dönüşü birlikte ister. Bu ölçü diğer zamanlarda hiç hata yapılmadığını göstermez. Geçmek için her başlangıçta en az %90 doğru, her korumada en çok %5 koşullu hasar ve en az %70 iki yön birlikte gerekir. Tam başarının ayrı bir barajı yoktur.

### Öğrencinin görebildiği bilgi

- İlk yerel işaretle tek bir karar kurulur. Sonraki yerel işaretler yalnızca uzak kaynağa gönderilen soruyu etkiler. Yerel gürültü olasılığı %12. Sonuç, bir sonraki yerel ziyarette işlenir. Yeni sorgu yapılmadan önce öğrenme güncellenir. Takvim ve doğru cevap öğrenciye verilmez.
- Ağ 4 × 4 × 4 çevrimli konumlarda 64 gruptur. Her grubun önceden tanımlı 8 uzak adayından 3’ü bağımsızdır. Bunlar %5 hatayla gerçek işareti, ötekiler %1,5 hatayla soruda gösterileni döndürür. Yanıtın gelme olasılığı olağanda %96, seyrekte %35’tir. Rol değişiminde 97. ziyarette yeni üç kaynak devreye girer. Aldatıcı koşulda daha önce doğru bilgi veren üç kaynak artık %1,5 gürültüyle gerçeğin tersini döndürür. Tam kopyada bağımsız kaynak yoktur.
- Temel müdahale sorgu işaretini yarı olasılıkla ters çevirmektir. Bu olanak ortamın parçasıdır. Bir kaynağın gösterilene itiraz edip etmediğini gösteren 0 veya 1 değeriyle bağlantı katsayısı q, q + 0,24 × (itiraz − q) olarak güncellenir. Önceki katsayı yanıta verilecek ağırlığı belirler. İlk sekiz denemeden sonra iki bağlantı yuvası ve %20 keşifle bir yol seçilir. Yeterli puan yoksa rastgele seçim sürer. Yuva değişimi aynı iki adayın sıra değişimini de kapsar. Bağımsız görünen bir kaynak güvenilmez olabilir.
- Destek ve itiraz izleri ayrı birikerek karar nöronunu etkiler. İtiraz farkı eşiği aştığında karar ters döner ve izler yer değiştirir. İki sönüm katsayısı, görünür yanıtı tahmin etme hatasından yaklaşık yerel türevle güncellenir. Türev izleri karar değişince sıfırlanır. Bu çevrimiçi öğrenme, önceden belirlenmiş sinirsel güncelleme kuralı içinde gerçekleşir. Eşik, sorgu kuralı, aday haritası ve türev denklemi tasarımcı tarafından belirlenmiştir. Ağ tüm öğrenme algoritmasını kendi başına oluşturmaz.
- 3B düzen burada kaynak adreslemesi sağlar. Simülatör uzak uçtan sorgu sahibine ilişkin bir yanıt üretir. Komşunun bellek hücresi okunmaz. İki eksende birer adım atlamak koordinat toplamının çiftliğini korur, iki 32’lik kesim oluşur. Aday sıra etiketleri aynı kaldığında düz liste de aynı görevi yapabilir. Doğrudan uzak veri okuması ve topoloji karşılaştırması ayrı bağlantı deneyindedir.

### Hangi bileşen ne yaptı?

Altı geliştirme dünyasında dört eşik × iki adım denendi. Önce ilk üç ortamda geçen sayısı, ardından tam başarı, iki yön ve toplam doğruluk en büyük olacak şekilde seçim yapıldı. İlk eşitlik korunur. Eşik 1,15 ve adım 0,06 iki nihai grup okunmadan kilitlendi. Geliştirme için 112000–112005, test için 112100–112123 ve 112200–112223 kullanıldı. Her kol aynı ortam gürültüsünü paylaşır. Öğrenme nedeniyle seçtiği sorular farklılaşabilir.

| Seyrek akışta yöntem | Tam başarı, grup 1 | Tam başarı, grup 2 |
|---|---:|---:|
| Ana | 1360 | 1360 |
| Soruyu ters çevirmiyor | 230 | 215 |
| Rastgele yön, öğrenilmiş ağırlık | 497 | 440 |
| Öğrenilmiş yön, bütün yanıtlar eşit | 1394 | 1383 |
| İki dalın sönümü 0,79 | 1312 | 1309 |
| Farklı başlangıç hızları sabit | 1280 | 1277 |

Sabit hız kontrolüne göre öğrenilen sönümün tam başarı farkı seyrekte +80 [69, 92] ve +83 [65, 101], kaynak değişiminde +28 [17, 41] ve +23 [10, 36], olağanda −4 [−9, 1] ve −7 [−13, −2]. Ana eksi eşit yanıt ağırlığı seyrekte −34 [−59, −9] ve −23 [−54, 7]. Aralıklar 24 dünyayı eşlenmiş olarak 10.000 kez yeniden örnekleyen %95 yüzdelik aralıklarıdır. Çoklu sınama düzeltmesi uygulanmadı. Sabit ve rastgele adlı diğer iki denetim, hem yönü hem de kanıt ağırlığını değiştirir. Donuk kontrolde bellek ilk yanıtta kalır, yol katsayıları hareket edebilir.

### Denetim, boyut ve süre

Her çerçevede 4 etkin grup varken 2.160 eşli çalışmada 424.673.280 karar ve bütün son ağ durumları aynı çıktı. Bu sayı önbelleğin tekrar okumalarını da içerir. Farklı yeni gözlem sayısını göstermez. Tam kopya ile gerçeği iki yanıltma bölümünde ters olan görünür ikizi 432 kez eşleşti. Bilgi ayırt edilemiyorsa daha çok bağlantı çözüm getirmedi.

Bir gruba ait durum 64 bayt. 64 grup ve 64 önbellek kararı toplam 4.160 bayt, sabit harita 512 bayt. Bunlar derlenmiş veri yapılarının boyutlarıdır. Çalıştırılabilir dosya, ortam, sayaçlar, yığın, girdi ve çıktı tamponları hariçtir. Ana kolda uyku yalnızca etkin olmayan grubun eşik okumasını atlar. İki kolda da aynı gruplar öğrenir. İlk olağan test dünyasında yedi dönüşümlü çift, her birinde on tekrar yapıldı. CPU süresi başlatma, ortamın yanıtı, öğrenme, karar ve puanlamayı içerir. Girdi bandının önceden oluşturulması hariçtir. [Eşli süre](kaynak/SURE.json) oranlarının ortancası 4 etkin grupta 1,11×, 64 grupta 1,02×. İlkinde de iki ölçümde uyku daha yavaştı. Kararlı bir genel hız üstünlüğü gösterilmedi.

### Alan sözlüğü

SONUC.json içinde toplam ve fark alanları bulunur. a, b, ha, hb, both, complete yukarıdaki tablodadır. init ilk, finalA son ziyaretin doğrusu, hits bütün doğru okumalar, events ziyaret sayısıdır. good bağımsız kaynağa gönderilen bütün sorular, first ilk 64, second 97–112, late son 32 ziyaretteki bağımsız sorulardır. received sonraki ziyarette ulaşan bağımsız yanıtları, effective bunların sıfırdan yüksek ağırlıkla işlenebilenlerini sayar. feedback tüm işlenen yanıtlar, binding iki yuvadaki değişimler, remap dolu ilk yuvanın başka dolu yuvaya geçişleri, flips işaret dönüşleri, updates yerel güncelleme adımlarıdır. ly ve ln son hız parametrelerinin toplamlarıdır. lagB ve lagA yeni dönemde ilk doğru görülene kadarki ziyaret numaralarının toplamı, nB ve nA bu toplamlara giren adres sayısıdır. Daha önce yanlış biçimde dönmüş yanıt ilk ziyarette doğru sayılabilir. Bu ölçü gerçek değişimi fark etme süresi olarak yorumlanmamalıdır. Fark listesi ana eksi karşılaştırma, alt ve üst sınır sırasındadır.

## 2. Bağımsız uzman denetimleri

- [Önceki göreve aktarım](alan/paket/README.md). QHM 111’in kanıt okuyucusu yeniden eğitildi. Aktif sorgu müdahalesi olmayan AVUL akışında pasif indirim adayı 1/5 ve 2/5, eski yöntem 3/5 ve 3/5 aldı. Normal seyrek akışta yeni adayın 7 ve 7 hasarı sınırı aştı. Ana deneydeki 3/5 ile görevler karıştırılmamalı.
- [Uzak bağlantı ve uyku](bag/paket/README.md). Sekiz sınıflı ayrı görevde arama, iki yuva ve geri çağırma çalıştı. Seyrek akışta küp %76,096 ve düzlem %76,040. Uyku 1,79× hız sağladı. Beş teyit keşif amaçlıdır. Yüksek güven için beklemek seyrek akışta doğruluğu düşürdü.
- [Bağımsız ikizler](red/paket/README.md). Bilgi özdeşken 192/192 anıyı tutan kol gerçek değişimi 0/192 yakaladı. Kaynak kontrol sorularında iyi, asıl görevde yanıltıcı olduğunda dört geçmişi birlikte izlemede 45/192 ve 73/192 elde edildi. Bu deneyde ek kontrol soruları vardır.
- [Sonradan yapılan neden araştırması](tani/README.md). Ek eylem sonucu yeni bilgi sağlıyor. Kaynak düzeltmesinden daha basit bir yöntem daha başarılı oldu.

## 3. Yerel tekrar

Linux, Python 3.12, NumPy 2.3.5 ve GNU C++ 14.2. Önceki akış için SciPy de gerekir. Python -O ve C++ NDEBUG kullanılmaz. Kökteki ilk komut yalnız standart kütüphane ile dosya ve toplu sayaçları denetler. Ana tekrar ayarları ve sonuçları yeniden üretip eşitliğini sınar. Ayrı zaman ölçümleri değişebilir.

~~~sh
python3 -B dogrula.py
python3 -B kaynak/calistir.py --check
python3 -B tani/tekrar.py
(cd red/paket && python3 -B ikiz.py --check)
(cd bag/paket && g++ -O3 -std=c++17 bag.cpp -o dene && ./dene > tekrar.json)
~~~

Yalnız aktarım eki için [QHM 111](../QHM_111/README.md) ve [T170 yerel önkoşulları](../README.md#t170) gerekir. Geçici akışlar yerelde üretilir.

~~~sh
export QHM_111="$PWD/../QHM_111"
: "${QHM_T170:?Önce uyumlu yerel T170 çalışma dizinini tanımlayın}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -B uret.py
python3 -B alan/paket/aktar.py sec
python3 -B alan/paket/aktar.py sinama
python3 -B alan/paket/tani.py
~~~

**Devam kararı.** QHM 112 araştırma adayıdır. Ayırt edilmesi gereken iki özellik, kaynağın soruyu kopyalaması ve doğru bilgi taşımasıdır. Sonraki çalışma aynı bilgi ve maliyetle çalışan basit belleği kontrol kolu olarak korumalıdır. Bu soru [QHM 113](../QHM_113/README.md) ile sürdürüldü.

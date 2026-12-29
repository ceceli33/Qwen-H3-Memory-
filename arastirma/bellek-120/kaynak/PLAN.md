# QHM 120 • Bir ağda beş işlev

29 Aralık 2026 · CPU · 20 ardışık süreç · Ön kararlar

Tek bir 27 bölgeli ağın 135 önceden öğretilmiş doğru işareti korunurken 108 değişken ipucunu sürekli güncellemesi sınanıyor. Girdiler Bağlarca DKA1 v2 ile kodlanan 24 görsel ve 32 ses özniteliği, 28 bayt. Aynı girdi ipuçları tekrar sorulur. Etiket değişebilir. Gerçek algı veya yeni nesneye genelleme testi yapılmaz. 119'un mimarisi ve duyusal üreticisi korunur. Öğrenme durumu bu deneye ait yeni tohumdan başlatılır. 119'un sonuç dosyası devralınmaz.

## Ana omurga

120240 tohumunda 20 kez 12 adım. Her oturum, önceki adımın ağırlıklarını, etkin bağları, kanıtı, yarar puanını, süre ve pekiştirme kayıtlarını dosyadan açar. Girdi kodları ve koruma özeti aynıdır. Ağ 240 adım boyunca sıfırlanmaz. Karşılaştırmalar bu dosyaya yazmaz. Ortam ilk 48 adımda değişir. İkinci 48 adımda seçilmiş dört bölgeye 24 adım bildirim gelmez. Üçüncü 48 adımda aynı yanıltıcı bildirim altı kez gelir. Dördüncü 48 adım hızlı değişimdir. Son 48 adımda ilk dört bölgeye 4–43 dahil 40 adım bildirim yoktur. İkinci, üçüncü ve son blokta temel doğru işaretler sabittir. Dış değerlendirici her adımda bildirimi vermeden önce 108 kararın isabetini sayar. Aynı adımın güncellemesinden sonra korunan 135 cevabı ve anlık değişimleri denetler.

## Oturumlar

Her oturum ayrıca aşağıdaki eşli kontrolü çalıştırır. Tohum dizileri ayrı tutulur. İlk geliştirme kontrolleri ve destek ajanlarının pilotları ana karara katılmaz.

| Oturum | Denetim |
|---|---|
| 01–04 | DKA1 biçimi, başlangıçta doğru yanıt, kayıt hasarı, donuk ve son rapor karşılaştırmaları |
| 05–08 | Tam tarama eşliği, aynı işaretin tekrarı, yanıltıcı rapor, sessizlik |
| 09–10 | Ana sınama A ve B, her biri 16 dünya ve 48 adım. İlk tohumlar 121000 ve 122000 |
| 11–14 | Temiz sabit, kopya baskısı, dört bölge sessizliği, hızlı değişim. Aynı 12 dünya, 123000–123011 |
| 15 | Tüm bölgelere 8, 24, 40 adım bildirim kesilmesi, 8 dünya, 124000–124007 |
| 16 | Uzun tekrar, 4 yeni dünya × 960 adım, değişen ilişkiler, 125000–125003 |
| 17–18 | Tek iş parçacıklı CPU, ana ve seyrek akış, iki yeni dünya, 126000 ve 126001. Süreler sayısal eşlikten ayrı saklanır |
| 19 | Sadece Bağlarca kodlarından yeniden tahmin, ek arıza ve yeniden başlatma |
| 20 | Her adımın kesintisiz çalışmayla eşliği, iki grubun ayrı kararları ve sınırlar |

## Karar kuralı

1. Teknik birleşim için ana 240 adım kesintisiz kopyayla her adımda aynı durumu üretmeli. Yarar güncellemesi, açma, kapama, kullanım yokluğunda sönme, uyku döneminde pekişme ve hesap atlama aynı akışta gözlenmeli. Korunan işaretlerde hiçbir kayıp kabul edilmez. 28 bayt içerik aynılığı, bildirimden önce tahmin, bozulan kayıtların reddi denetlenir.
2. İşlevsel kabul için iki ana grupta da tam modelin adım öncesi isabeti en az %85 olmalı. Son raporu anında uygulayan ve donuk ağlara göre farkın %95 alt sınırı pozitif olmalı. Doygun oya göre farkın alt sınırı −1 yüzde puanın üzerinde olmalı. Eski cevap kaybı sıfır olmalı. Her adımda tam taramayla öğrenme durumu eşleşmeli ve daha az aday çözülmeli. Kısa bölgesel sessizlikten ilk dönüşte pekiştirmesizden iyi olup olmadığı ayrıca gösterilir. Hız ve enerji farklı iddialar. Elektrik ölçülmez.
3. Fazladan yarar için her iki grupta yalın doygun oyu isabette pozitif alt sınırla geçme aranır. Ayrıca öğrenilmiş yararın seçimden kaldırılması, sönmeyi kapatma, kapamayı engelleme, geceyi iptal etme, aynı işlemi her adımda yapma karşılaştırılır. Her bir katkının ayrıca kanıtlandığı varsayılmaz. Güven aralıkları 5.000 eşli dünya örneklemesinden elde edilen yüzdelik aralıklardır. Bunlar keşif amaçlıdır, çoklu sınama düzeltmesi yoktur. Aynı dünya içindeki adımlar bağımsız deney sayılmaz.
4. Uykunun tanımı her dört adımda bir mevcut puandan yararlı bağı daha uzun süre tutma kararıdır. Yeni bir gözlem ya da ikinci oy verilmez. Etkiyi bağ ömrü, ilk dönüşte isabet ve aynı kanıtla anında pekiştirme üzerinden ölç. Denetleyici kurallar tasarlanmıştır. Ağ yalnız ağırlıklarını, ek bağlantılarını ve deneyime dayalı kanıt/yarar durumunu günceller.
5. Çalıştırma hatası olursa sonuç düşürülmez. Hata düzeltilerek baştan tekrar gerekir. Olumsuz bilimsel karar bir sonraki oturumu durdurmaz. Birden fazla mekanizma aynı başarıyı verirse en yalın kontrol de raporlanır.

Ek yalın kontrol, aynı başlangıç tahmininden sonra her adres için yalnız [−3,3] arası oy ve son işaret tutar. Sıfırda son işareti taşır. Hazır adres eşlemesi ve başlangıç verilidir. Algısal yönlendirme ve eski anıları bu kontrol tek başına sağlamaz. Uygulama içinde basit kol aynı oyu ağ üzerinde çözer. Tam kolda 8 adım süreyle ayrım yaratmayan bağları çıkarmak tercih edilir. Puan en az 2 ise her dört adımda bir 32 adımlık ömre geçebilir. Kayıtlı işaretin yönü tersine dönerse puan ve pekiştirme sıfırlanır. Tüm bölgeye rapor gelmediğinde süresi dolmamış güçlü komşuları silmeyi yasaklayan kural, 120019 geliştirme pilotunda görülen erken kayıp nedeniyle ana koşudan önce eklendi.

# QHM 118 • Bağlarca ile büyüme ve geri çekme
29 Aralık 2026 · CPU · Sınama planı

Bu çalışma 117'nin iki kolunu ayırır. Dört bitlik 24 görüntü ve 32 ses değeri ortak temsildir. 28 bayt yalnız içeriktir. Çalışma sırasında daha hassas matrisler ve ek kayıtlar kullanılır. Duyusal kol ve ana birleşim 117'nin sentetik görüntü ve ses üreticisini kullanır. Yardımcı deneyler DKA1 biçimindeki sentetik vektörleri kullanabilir. Bunlar tek bir beynin parçaları gibi toplanmaz.

1. 117 örneğini yeniden aç. 126 yanıt, veri biçimi ve başlangıç ağı kontrolü.
2. Testten ayrı dünyalarda duyusal sınırı, yardımcı büyüme kararını ve 27 bölgeli ağın seçicisini eğit. Katsayıları sakla ve dondur.
3. Katı, göreli ve sınırlı göreli eşleşmeyi 16 dünyada karşılaştır. Eski, son, bellekten düşen ve benzer ayrı olayları say.
4. 64–96 birimlik bağımsız kontrol. Karar verici ile basit kuralı iki bağımsız grupta sınayıp gereksiz büyümeyi say.
5. Gecikmeli yazım, kanıt tekrarları ve aynı kanıtı hemen kullanan kontrol. Hatalı ve doğru kesinleştirmeleri ayır.
6. Birleşik 27 bölgeli ağda durgun, temiz ve hatalı başlayıp tümüyle düzeltilen yük. Gündüz denemesi ve gece yeniden değerlendirmesi. Bir örneği kaydet.
7. A grubunda 20 yeni dünyada gürültülü ilk rapor ve iki ek gözlem.
8. B grubunda 20 ayrı dünyada aynı koşullar. 20 + 20 dünya eşli sonuçlar.
9. Ek kanıtları kopyalarla değiştir. Sonradan gerçek gözlem gelince daha önce kalıcılaştırılmış bağlantıların geri çekilmesini sına. Tümüyle sahte ihtiyaç koşulunu ayrıca ölç.
10. Yeni süreçte kaydedilmiş ağı ve DKA1 belleğini aç. Duyusal tamamlama ve karar doğruluğunu ayrı ölç. Sonuçları ve zinciri denetle.

## Öncelikler

- Duyusal kolda hafif sapmada (σ=0,03) iki yönde de katı eşleşmeden fazla doğru beklenir. Dışarıda/benzer olaylara verilen yanlışlar artarsa bu katı güvenlik koşulu geçmez. Sıfır yanlış gözlenmesi genel garanti sağlamaz.
- Ana ağda durgunken fazladan kalıcı bağ ve başlangıçtaki doğru cevap kaybı sıfır olmalı. Temiz yeni kayıtlarda hedef en az %95. Testte doğru etiketlere karar verici erişemez. Önceden doğru yanıtların korunmasında matematiksel kısıt vardır.
- A ve B'de gece sonu doğruluğu ilk denemeden yüksek mi? Eşli dünya farkı için 5.000 örneklemeli %95 aralığın iki grupta da alt sınırı sıfırdan büyük olmalı. Uyku adı, gecikmeli yeniden değerlendirme aşamasını anlatır. Aynı veriyle uyanık kontrol olmadan uykuya özgü bir etki ileri sürülmez.
- Öğrenilmiş seçicinin aynı adaylar ve kanıtlarla çalışan basit kurala üstünlüğü ancak her iki grupta doğruluk farkı aralığı pozitif ve kalıcı ek bağlantı sayısı daha fazla değilse kabul edilir. Başarısız sonuçlar saklanır. Basitlik lehine eşitliği üstünlük olarak saymayız.
- Geri çekme sayısı tek başına başarı değildir. Yanlış ve doğru cevap değişimlerini, geçici ve kalıcı bağlantıları, geri alınan yanlış ve yararlı bağlantı örneklerini ayrı say. Gerçekten ihtiyaç yokken yanlış uyarıyla açılan bağlantıların, sonradan gelen kanıtla ne kadarının kaldığını ölç.
- Dünya birimiyle eşli karşılaştırma yapılır. Çoklu sınama düzeltmesi yoktur. Keşif deneyidir. Tüm sonuçlar sentetik, öğrenim sonrası aynı ipuçlarında işaret belleğidir. Genelleme, insan uykusu veya genel zekâ testi değildir.

Önceki turdan bağımsız teknik hata zinciri durdurur. Bir bilimsel hedefin kaçırılması zinciri durdurmaz. İlk tam koşudan sonra yeni klasörde tam tekrar ve kayıt karşılaştırması yapılır.

## Kanıt ve karar sınırları

İlk rapor hata oranı %25, olağan iki yeni gözlemde ayrı ayrı %10. Yanıltıcı deneyin geç aşamasında iki kusursuz gözlem (üst sınır) ile iki ayrı %10 hatalı gözlemi ayır. Sadece aynı raporun kopyasını tanık sayma ve bilmeden sayma kolları vardır. Sonradan ortaya çıkan düzeltme önceki denemenin ilk raporuna iki yeni gözlemin eklenmesiyle değerlendirilir. İlk ağırlıklar ve tam deney izleriyle yeniden çözüm bir geri çekme yoludur. Diğer yolda mevcut ağırlıklara dokunmadan bağlantılar tek tek kapatılır. Bu ikinci yol eski örneklerin girişlerini ister.

Adaylar başlangıç, ilk beş bağlantıyla yeniden yazım ve dört ek adayın 15 boş olmayan altkümesidir. 117'den gelen korumalı sayısal çözümle her bölge için 16 ayrı aday çözülür. Beklenen doğru artışından ek bağlantı başına 0,06 düşülür. Bu maliyet ve en fazla dört ek bağlantı tasarım kararıdır. Gözlenen kanıt türüne göre dört katsayı, 16 eğitim dünyasında gelecekteki bağımsız geri bildirimle öğrenilir. Eşitlikte önceki maskeye yakın olan seçilir. Basit kontrol tüm katsayıları 1 alır. 64–96 kolunda ayrı 73 katsayılı seçici bulunur.

Kilitli tohum blokları · Eğitim 118801–118804, 218000–218383 ve 418100–418115. Sınamalar 518300–315, 318000–063 ve 318100–163, 518500 alt dizileri, 518600–611, 518700–719, 518800–819 ve 518900–911. Örnek 518600, gece aşamasında kusursuz ek kanıt verilen düzeltme koludur.

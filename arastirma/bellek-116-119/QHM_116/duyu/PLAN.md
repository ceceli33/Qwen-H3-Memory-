# QHM 116 · Duyudan ortak sinir ağına

4. oturumda 116450–479 eğitim, 116480–489 geliştirme ve 116490–509 pilot var. 8. oturumda aynı eğitim ve geliştirme birebir yinelenir. Yalnız 116510–569 kör sınama için kullanılır. Pilot ve kör dünyalarda aynı ayarlar korunur.

## Önceden belirlenen yöntem

- Dünyada 16 eski ve 16 yeni olay var. Her ikili eylem işareti yönünden karşıttır. Görüntüde sol ve sağ, seste alçak ve yüksek frekans gücü işarete gürültülü ipuçları verir. Her duyu tek başına yanıltıcı olabilir.
- Özgün Bağlarca `extract` ve `RelativeRing` sentetik 320 × 400 RGB8 ve 8.000 örneklik PCM16 sesini DKA1 v2 dosyasına yazar. Dosya baştan açılır. Ağın tek girdisi satırdan çözülen 24 görsel ve 32 işitsel nicelenmiş özelliktir. Saat, adres, koşul, tohum, doğru yanıt ve doluluk ağa verilmez.
- 56 → 16 tanh → 1 ortak ağ ilk 30 dünyadaki eylem ve sonuçtan eğitilir. Her sınama dünyası bu ağı ayrı kopyalar. İlk 16 olayın dördünde ortam ters sonuç verir. Sonraki turda yeni 16 olay ve eski 16 olayın yeniden denemesi tek geçerli gözlem grubu olur. Ağ doğru işareti görmez. İkili görevde seçilen eylem ile görünür sonuç çarpımı bir işaret verir, güvenilir sonuçta bu işaret hedefe eşittir. Son değerlendirme temiz imzaları yeniden sorgular. Bu, eşleşen imzaları yeniden tanıma görevidir.
- Mevcut kayıtlar 32 toplu gradyan adımıyla öğrenilir. Ek olarak hâlâ bellekte olan önceki gözlemlerle birlikte öğrenme denenir. Eski gözleme 0,25 veya 0,75 ağırlık verilir. Geliştirme grubunda temiz eski ve yeni doğrular toplamı en büyük ayar seçilir, eşitlikte küçük değer seçilir. Yalnız güncel gözlemle aynı adım sayısı ve en yakın iz karşılaştırmaları korunur. En yakın izde eşitlikte güncel kayıt önce gelir.
- 4. ve 8. oturumlarda temiz, yalnız yanlış ses ve yalnız yanlış görüntü karşılaştırılır. Yanlış ipucunda 32 kaydın yarısında bir duyunun kaynağı zıt işaretli eşle değiştirilir. 8. oturumda iki duyu da aynı yanlış eşten gelir. Ayrı eksik duyu kolunda aynı 16 olayın ses bayrağı kapatılır. Dört bit tam sıfır taşımadığından bu alan okurken bayrakla sıfırlanır. Ayrıca anlık kayma ve gürültü ile tam 126, 127 ve 142 yazım sınanır. İlave yazımlar 16 eski ve 32 güncel olay arasına eğitimden etiket taşımayan dolgu olarak girer. Dolgu öğrenme için kullanılmaz. 127 yazımda bir, 142 yazımda 16 eski iz düşer.
- Ana ölçüler yeni doğrular, başlangıçta doğru olup bozulan eski tahminler ve ilk yanlışlardan düzeltilenlerdir. Başlangıçta yanlış geri bildirim alan kayıtlarla doğru alanlar ayrıca sayılır. Eşik, sınama sonuçlarına göre değiştirilmez. Ağın her kabulde düzelme sağlaması beklenmez. Sağlam ve zaten bozuk kayıtlara maliyet ayrı değerlendirilir.

## Kapsam

Bu, bilinen olayların imzalarından öğrenme deneyidir. Sıfırdan keşif, açık uçlu tanıma ve fiziksel cihaz doğrulaması ölçülmez. Yalnız açık sentetik girdiler üretilir. Tüm geçici anılar işlem sonunda silinir. Python 3, NumPy ve aynı dizindeki özgün `bellek.py` yeterlidir. Depo `ceceli33/Ba-larca`, commit `8a01d3631db1eb71b6342ba522337463574c8ac9`, kaynak `kayitlar/0001-0100/BAG-0001/bellek.py`, lisans `LICENSE.md`. Her ikisi QHM 115 kopyasından aynen alındı.

Bir ağın 929 adet float32 katsayısı 3.716 bayttır. DKA1 dosyasına ek olarak her fiziksel yuva için bir işaretli baytlık sonuç dosyası yazılıp okunur. Toplam 4.096 + 126 + 3.716 = 7.938 bayt. Bu hesap kodu, Python belleğini, eğitim geçicilerini ve değerlendirme için ayrılan imzaları dışarıda tutar. 127 ve 142 yazımda son 126 satır kalır.

`python3 -B q116/duyu/deney.py 4` ve `python3 -B q116/duyu/deney.py 8` komutları çalışma kökünden ayrı çalışır. Çıktıda `ortak` önceki gözlemi de kullanan ağ, `guncel` yalnız son gözlemlerden öğrenen ağ, `yakin` en yakın imzayı okuyan kontroldür. Yeni bilgi ve sağlam kayıt ölçümleri adresteki kararın doğruluğunu sayar.

## Resmî koşudan önce bağımsız denetimin getirdiği iki kontrol

İlk dört yanlış geri bildirim, daha sonra karıştırılacak duyulardan bağımsız olarak dünyanın 16 eski örneğinden rastgele seçilir. Böylece ilk tahliye her seferinde yanlış gözlemden başlamaz. Denk kontrolü, eski geçmişin getirdiği ek satır sayısı ve ağırlığı kadar bu turdaki aynı adreslerin güncel gözlemlerini tekrar işler. Aynı gradyan adımı ile aynı sayıda örneği işlemek ayrı ayrı denetlenir. Pilot ve saklı sınama aynı son yöntemle başlar.

# QHM 114 • Ana deneyin yöntemi ve dosyaları

[Ön plan](PLAN.md) · [Ayar ve denetimler](KILIT.json) · [Sonuçlar](SONUC.json)

## Dört devre arasındaki bilgi akışı

QHM 112’nin sekiz aday arasından bir uzak yanıt seçen okuması O ve QHM 113’ün eylem izi S değişmeden kullanıldı. Yalnızca önceki deneme sonuçlarını alan S, 0,55 sönümü ve 1,15 karar eşiğiyle çalışır. S ilk yerel işaretle başlar. O ve S, dört küçük ağın girdilerini hazırlayan eski sistemin parçalarıdır. Yeni boyut hesabı yalnızca dört devreyi kapsar. Girişleri üreten çekirdeği, geçici izleri veya çalışma belleğini kapsamaz.

Her devre sekiz girdi, altı tanh birimi ve tek çıkışla 61 öğrenen katsayı kullanır. Katsayılar devreler arasında paylaşılmaz. Toplam 244 katsayı 32 bit olarak saklanırsa 976 bayt, deneydeki 64 bit duyarlılıkla 1.952 bayt yer tutar. Parametre sayısından işlem hızı veya çalıştırma belleği sonucu çıkarılamaz.

Ortak yedi özellik O’nun S ile uyumu, algının S ile uyumu, O’nun destek farkı, uzak kaynak puanı, S’nin kendi işareti yönündeki iz büyüklüğü, son görülen sonuç işaretinin S ile uyumu ve O’nun daha önce ulaşan sonuçlarla grup düzeyinde uyumudur. Son özellik, yalnız geçmiş çerçevelerden 0,22 adımlı bir ortalamadır. Aynı anda çalışan adresler birbirinin o çerçevede henüz görülmeyen sonucunu alamaz.

1. **Önem.** Sekizinci girdi o adresin görünen hata maliyetidir. Yüksek maliyet 4, olağan maliyet 1. Bu atama rastgele, hedefin işaretinden bağımsız ve dünya boyunca sabittir. Çıkışlar yalnız o anda çalışan adresler arasında üstel normalleştirilir. Payların toplamı etkin adres sayısıdır. Bu, gerçek yazım miktarının sabit olduğu anlamına gelmez.
2. **Doğruluk.** Sekizinci girdi daha önce yerel bir sonuç alınıp alınmadığıdır. Çıkış tanh ile −1 ile +1 arasına çevrilip S yönüne göre işaretlenir. Bu öneriyi d ile gösteriyoruz. Gerçeği bildiği varsayılmaz.
3. **Güven.** Sekizinci girdi henüz güncellenmemiş iz h ile S’nin çarpımıdır. Sigmoid çıktısı c, anlık okumada d’ye verilen paydır. Eylem, h + c × (d − h) ifadesinin işaretinden çıkar. c bir seçim ağırlığıdır. Kaynağın doğru olma olasılığı olarak kalibre edilmedi.
4. **Plastisite.** Aynı sekizinci özelliği ayrı katsayılarla işler. Sigmoid çıkışı p ve önem payı i ile etkin yazma katsayısı r = 1 − exp(−i × p) olur. Sonraki iz h + r × (d − h) biçiminde güncellenir. Güvenin bu yazıma doğrudan katkısı yoktur.

Anlık okuma ile yazılan iz ayrı raporlandı. İz sıfırdan başlar ve bir sonraki ziyarete taşınır. Deney boyunca gerçek bir bellek değişkenidir. Yeni dünyada sıfırlanır. Bir oturumlar arası bellek testi yapılmadı.

## Ortak öğrenme

Her eylem ±1. Ulaşan sonuç, seçilen işaretin başarısını %10 hatayla bildirir. Eylem ile yanıt çarpılınca gürültülü gözlem y elde edilir. Seçim gelecekteki dünyayı değiştirmediği ve iki cevap bulunduğu için, karşıt eylem seçilse de aynı y elde edileceğini üreticide sınadık. Bu sayede tüm kollar gerçekten aynı bilgilendirici olayları görebilir. Ödül işaretini tersine çevirdiğimiz ve yerel işareti kopyalattığımız stres koşullarında da aynı özellik korunur. Dış eylem çevreyi değiştirseydi bu eşdeğerlik genellenemezdi.

Çapraz entropi kaybı yalnızca sonradan görülen sonuçlar üzerinden hesaplanır. Karar büyüklüğü L = 3 × (h + c × (d − h)). Bir örnekteki kayıp maliyet × log(1 + exp(−y × L)). Görülmeyen bir sonuç sıfır katkı yapar. Görünür maliyetlerin toplamına bölünür. Maliyeti yalnız önem devresi doğrudan görür. Diğer devreler belleğin geçmişi ve ortak amaç üzerinden maliyetten dolaylı etkilenir.

Kararlar verildikten sonra önceki olaylara ait sonuçlar açılır. Eğitim sırasında 12 ziyaretlik blok üzerinden zaman içinde geriye yayılım kullanılır. Önem ve plastisite ancak sonraki okumaları etkilemeleriyle kredi alabilir. Blok sınırında bellek değeri taşınır, türevinin daha eski bloğa akışı kesilir. Dolayısıyla son adımın yazımı o blok içinde doğrudan öğrenme sinyali alamaz. İlk eğitimde 24 dünya × beş ortam, 12 dünya-ortam dizisi içeren gruplarda 0,009 adımlı Adam güncellemesi. Geliştirmede sekiz ayrı dünya. Aynı eğitimde 1, 2, 4 geçişten sonra görünür kayıp sırasıyla 0,42462, 0,41164 ve 0,39249 oldu. Dördüncü geçiş seçildi. Testte her dünya ve ortam kendi kopyasında 0,065 adımıyla 12 ziyaret başına güncellenir. Eğitim ve değerlendirme başlangıçları ayrıdır. Tek ana eğitim ilklememiz var. Ek mimari sınaması farklı başlatmaların etkisini ayrı bir modelde ölçer.

## Kontroller

- 244 türev merkezî farkla, bir eğitim dünyasındaki tek 12 ziyaretlik blokta sınandı. En büyük mutlak fark 4,88 × 10⁻¹¹’in altında. Bu kontrol güncellemenin matematiğine ilişkindir. Fayda, her devreyi sırayla etkisizleştirerek ayrıca sınanır.
- Önceki iki grubun 240 toplu sayımı özgün kodla eşleşti. İlk test denemesinde geleceği ters çevirme kontrolüne yanlışlıkla baştan itibaren cevapsız akış iletildi. Denetim sonuç yazılmadan durdu. Yalnız kopya ikizi cevapsız bırakıldı, öteki dört ortamda 96. olaydan itibaren geri bildirim terslendi. Kullanılmayan rastgele ödül türü üreticiden çıkarıldı. [İlk kilit](ILK_KILIT.json) ile son kilidin bütün ayarları, eğitim sayımları ve öğrenci kodu birebir karşılaştırıldı.
- Her grup için iki dünya ve beş ortamda puanlayıcı alanları tersleme ilk karardan son ağırlıklara kadar sonuçları değiştirmemeli. Kopyada aynı gözlemlere sahip karşıt ikizlerde kararlar, izler ve son ağırlıklar eşleşmeli. Diğer dört ortamda ters geri bildirim ulaşmadan önceki ilk 96 kararda hiçbir fark olmamalı.
- İlk anlık okumanın maliyeti zıt değere getirilip diğer girdiler ve bellek korunursa doğruluk, güven ve plastisite aynı kalır. Uzun akışta donmuş ağırlıklarla maliyetler değiştirildiğinde belleğin neden olduğu dolaylı farklar ayrıca kaydedilir. Maliyetin kendisi etikete ek bilgi sağlamaz.
- Tam başarı farklarındaki %95 aralıklar dünya düzeyinde 10.000 eşli yeniden örneklemedir. Aynı dünyadaki 64 adres bağımsız sayılmaz. Çok sayıda ikincil kıyas için düzeltme yapılmadı.

## Okuma anahtarı

SONUC.json içinde grup → koşul → ortam düzeni kullanılır. A ve B gruplarında 24’er dünya bulunur. Her ortamda 1.536 adres, 294.912 ziyaret. Her yöntem aynı dış gözlemleri alır. Kaydırılmış koşulda adres başına 0–63 boş çerçeve başa eklenir ve yalnız gerçek yerel ziyaretler sayılır.

- **arms** içinde joint ana eylem, trace her yazımdan sonraki iç iz, O uzak okuyucu, S basit eylem belleği, Q113 eski seçici. fallback yalnız o adreste daha önce hiç sonuç görülmediyse O’ya döner. Elle yazılmış kuraldır. frozen son eğitim ağırlıklarıyla sabit kalır, bellek hareket eder. uniform önemi eşitler, directS öneri yerine S’yi koyar, halfC güveni ve halfP plastisiteyi 0,5’e sabitler. Diğer devrelerin güncellemesi sürer. Alternatifleri sıfırdan yeniden eğitmedik.
- **a ve b** 64 ve 128. ziyaret doğru sayıları. ha ve hb bir sonraki 16 yerel ziyarette ilk doğru kümeden bir kez bile yanlış okunanlar. both, 128 ve 192. ziyarette aynı adreste ortak doğru. full her iki başlangıcı, iki koruma döneminin tümünü ve son dönüşü birlikte doğru izleyen adres. end 192. ziyarette doğru, hits bütün doğru ziyaretler. costly ve cheap yüksek ve olağan maliyetli doğru ziyaretlerdir.
- **delta** ana eylem eksi ilgili yöntemin farkı ve %95 alt, üst sınırlardır. **details** içindeki high ve low sırasıyla ortalama önem, güven, plastisite ve etkin yazma katsayısı değerleridir. mean_l2 ve moved sırasıyla önem, doğruluk, güven ve plastisite ağırlıklarındaki ortalama uzaklığı ve 10⁻¹⁰ üzerinde değişen dünya sayılarını verir. flip_cost_abs, yalnız donmuş ağda maliyetler baştan ters çevrildiğinde önem, öneri, güven, plastisite ve etkin yazımın ortalama mutlak farkını verir.

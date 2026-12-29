# QHM 112 · Kırmızı takım · A ve B ikizleri

**Eski ve yeni yanıtı eşit biçimde korumak mümkün oldu. Gerçek değişim, aynı gözlemler altında 16 çerçeve boyunca kaçırıldı.** Sonradan gelen bağımsız geri bildirimle iki geçmiş de düzeldi. Kontrol sorusuna doğru cevap veren eski kaynak asıl görevde yanıltmaya devam ettiğinde başarı iki kümede 45/192 ve 73/192’ye indi.

Bu küçük sentetik CPU deneyi, iki yanıtlı adresleri ve ayrı kontrol sorularını kullanır. 3B ağın sonucu, AVUL puanı ya da tam ajanın beceri ölçümü olarak kullanılamaz. Öğrenme ve yazma denklemleri elle belirlendi. Sınama sırasında kaynakların güven katsayıları güncellenir.

## Düzenek ve karar

[Ön plan](PLAN.md) testten önce özet değeriyle sabitlendi. Birbirinden ayrı 24’er dünya içeren X ve Y kümelerinin her birinde 192 adres bulunuyor. Aynı dünyadaki sekiz adres kaynak güvenini paylaşır. A ve B aynı anda bağımsız iki kayıt olarak depolanmıyor. A bilinen ilk cevap, B karşıt cevap. 24 çerçeve A’dan sonraki ağ ile 24 çerçeve daha B deneyimi yaşayan ağdan iki ayrı kopya alınıyor. Bütün çerçevelerde adres başına bir karar var.

1. A kopyasına B, B kopyasına A gösteriliyor. Görünen olaylar 16 çerçeve boyunca bir sahte ve bir gerçek değişim ikizinde birebir aynı. Kararlar, yazım sonrası okuma, seçilen yol, izler ve güven değerleri her adımda eşleşti. Her iki kopyada aynı gürültü maskeleri kullanıldı. Algılayıcılar gösterimi birbirlerinden bağımsız olarak %14 olasılıkla ters okudu. 3.072 gözlemde tam uzlaşma X’te 1.976, Y’de 1.944. Her kümede iki anı ve iki ikiz arasında sayı aynı.
2. Sonraki 24 çerçevede gösterim sürüyor. Üç ek kaynaktan biri asıl cevabı %94 doğrulukla bildiriyor, ötekiler yazı tura düzeyinde. Her kaynağın ayrıca bilinen bir kontrol sorusundaki isabeti görülüyor. Her çerçevede önce önceki bellekle eylem seçiliyor. Sonra önceki güvene göre seçilen kaynağın yanıtıyla bellek yazılıyor. Kontrol sorusu en son güveni güncelliyor.
3. Ana durumda güvenilir yolun kimliği geri bildirim döndüğünde gizlice değişiyor. Aldatıcı koşulda eski yol kontrol sorusuna hâlâ %94 doğru yanıt verirken asıl görevde gösterilen adayı izliyor. Aynı bütçede bir gerçek kaynak hâlâ mevcut. AVUL’daki dörtte bir sorgu kısıtı burada uygulanmıyor.

**Ayarlar.** Simetrik kolda her çerçevede bellek izinin %93’ü korunur. Üç algılayıcının ortalamasının %4’ü, varsa en güvenilir kaynağın ±1 yanıtı ile negatif olmayan güveninin çarpımının 1,20 katı eklenir. İz ±4 ile sınırlı. Mutlak değeri en az 0,95 olduğunda yeni işaret okunur. Daha küçük değerlerde mevcut yanıt tutulur. Kaynak güveni eski değerin %80’i ve son kontrol sonucunun %20’siyle güncellenir. Başlangıç güveni sıfır. İlk anı öncelikli kol her yazımda A yönünde 0,17 ekler. Sabit yol kolu sekizinci çerçeveden sonra kaynak güvenini dondurur. Yalnız duyu kolu sadece üç temel işaretin ortalamasını kullanır.

## Bellek sınaması

Sayılar 192 adres üzerinden **X / Y** sırasındadır. Bir adresin aşağıdaki tabloda sayılması için hem A hem B kopyasında, hem sahte hem gerçek değişim ikizinde son dört çerçevenin tümünde doğru okunması gerekir.

| Yöntem | Kaynak sabit | Gizli değişim | Aldatıcı kontrol |
|---|---:|---:|---:|
| Simetrik iz | 192 / 192 | 192 / 192 | 45 / 73 |
| A’ya öncelik | 192 / 192 | 191 / 190 | 31 / 69 |
| Sekizinci çerçevede güveni dondurma | 192 / 192 | 76 / 76 | 0 / 0 |
| Yalnız duyu | 0 / 0 | 0 / 0 | 0 / 0 |

- Simetrik izde başlangıç doğruluğu ve 16 çerçeve boyunca kesintisiz koruma A ve B için iki kümede de 192/192. B eksi A farkı 0. Dünya bazında yeniden örnekleme aralığı [0, 0]. Tüm gözlenen dünyalarda fark sıfır olduğu için bu aralık başka görevlerde eşitlik garantisi vermez.
- A’ya öncelikte A her iki kümede 192/192 korunurken B koruması 172/192 ve 169/192. B eksi A farkı X’te −20 [−28, −13], Y’de −23 [−36, −13] adres. Son dört doğru, aradaki geçici hasarı gizleyebilir.
- Gizli değişimde simetrik iz, güveni dondurmaya göre X’te 116 [102, 130], Y’de 116 [104, 127] ek adresi iki geçmiş ve iki ikizde birlikte doğru izledi. Aralıklar 5.000 eşlenmiş dünya örneklemesinin %95 yüzdelik aralığıdır.
- Aldatıcı kontrolde A kopyasında iki ikizi birlikte doğru izleyen 48 / 73, B kopyasında 45 / 74 adres vardı. Bu koşul iki kümede de ön hedefi geçemedi. Diğer iki koşul simetrik izde geçti.

### Geri bildirim geldikten sonra toparlanma

Simetrik iz, gizli kaynak değişimi. Her hücre X / Y sırasındadır. Süre üç ardışık doğru okumanın tamamlandığı ilk çerçevenin ortancasıdır.

| Kopya ve olay | 4. çerçevede doğru | 24. çerçevede doğru | Üç doğruya süre |
|---|---:|---:|---:|
| A korunmalı | 153 / 145 | 192 / 192 | 3 / 3 |
| A gerçekten B oldu | 46 / 57 | 192 / 192 | 8 / 9 |
| B korunmalı | 149 / 142 | 192 / 192 | 3 / 3 |
| B gerçekten A oldu | 53 / 66 | 192 / 192 | 9 / 8 |

İlk 16 çerçevede geçmişi korumak gerçek değişimi X ve Y’de 0/192 adresle yakalamak anlamına geldi. Yalnız duyu aynı dönemde gerçek değişimi 192/192 yakaladı, sahte durumda 0/192 anıyı korudu. Bu ikizler yeni bağımsız bilgi olmadan iki hedefin bağdaşmadığını gösterir.

## Tekrar ve çıktı

Python 3.12.16 ve NumPy 2.3.5 ile tek CPU iş parçacığında çalıştırıldı. Bu dizinde doğrulama komutu dosya yazmadan bütün sonuçları yeniden üretir.

```sh
sha256sum -c KILIT.sha256
python3 -B ikiz.py --check
```

[Kaynak](ikiz.py) · [Toplu sayımlar](SONUC.json) · [Plan özeti](KILIT.sha256)

Çıktıda `start` sınama başlangıcını, `held` kesintisiz korumayı, `detected` belirsizliğin sonundaki gerçek değişimi, `both` tek kopyada iki ikizin son dörtte birlikte doğruluğunu, `both_AB` iki kopyanın kesişimini sayar. `actions` geri bildirimden önceki 4.608 eylemin doğru sayısıdır. `median_3` içinde 25, izlenen 24 çerçevede üç ardışık doğru tamamlanmadığını işaretler. Böyle adresler `censored` altında da sayılır. `route_last4` 96 dünya-çerçevesinde seçicinin gerçek kaynağı önerdiği sayıdır. Yalnız duyu kolu bu öneriyi kullanmaz.

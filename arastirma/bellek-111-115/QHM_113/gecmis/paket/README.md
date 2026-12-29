# QHM 113 · Bir eylemin sonucu hangi dünyada olduğumuzu söylüyor mu?

**Tam kopyada hayır.** AVUL T170’in on sınıflı görevinde doğrulayıcılar ilk işareti kopyaladığında, gerçeği ters iki dünya aynı gözlemleri üretiyor. Soru değiştirerek bu iki dünyayı ayırmak mümkün olmadı. Yeni bilgi veren bir ölçüm eklendiğinde ayırım büyük ölçüde geri geldi. Geçmişte yalanlama öğrenen küçük ağ, sahte doğrulayıcıyı güvenilir biçimde tanımadı.

Bu çalışma QHM 113 ana deneyinden ayrı bir CPU sınamasıdır. QHM 111’den ikiz denetimi ve varış zamanına göre kanıt kullanımı, QHM 112’den aynı dünya içinde bir yolun geçmiş itirazlarını izleme fikri alınmıştır. Özgün AVUL modeli yalnızca asıl tam kopya denetiminde bellek karşılaştırması olarak kullanıldı. Diğer kollar dondurulmuş duyu ve soru akışı üzerinde yeni bir bellek okuyucusunu sınar. Soru siyaseti değişmediği için ölçülen etkiler yeni eylemlerin dünyayı değiştirmesinden kaynaklanmaz.

[Plan](PLAN.md) · [Seçim kaydı](KILIT.json) · [Ölçüm tabloları](SONUC.json) · [Üretici](kaynak.py) · [Öğrenme ve karşılaştırma](deney.py)

## Pasif sınır

A ve B’nin her birinde 24 başlangıç ve her başlangıcın karşıt ikizi var. Her dünyada 10 adres, adres başına 64 ziyaret ve her ziyarette sekiz olası sorudan bir seçim var. Gerçek etiketler 33–48. turlarda çiftin her adresinde farklı. Beş duyunun girdileri, her sekiz sorunun tüm birincil işaretleri, üç ek yolun bilgisi ve özgün seçicinin gözlem geçmişi iki tarafta aynı. Her iki taraf aynı tahmini yapınca bir adreste en fazla biri doğru olabilir. Dolayısıyla 48. tur doğruluğu en çok 240/480. O turda değişen adres doğruysa ikizindeki sabit adres yanlış olduğundan, iki yönlü doğru sayısı en az bir kez hasar gören sabit adres sayısını aşamaz.

| Seçilen sorunun bilgisi | A | B |
|---|---:|---:|
| Farklı sınıf hedefi olan iki taraflı olay | 3.840 | 3.840 |
| Bu sırada doğru eylemi iki tarafta farklı olan soru | 3.824 | 3.833 |
| Bu sorularda birincil işareti gelen | 3.590 | 3.617 |
| İki tarafı ayıran birincil veya kopya sonucu | 0 | 0 |
| T170’in 48. tur doğru sayısı | 240/480 | 240/480 |
| T170 hasar / çift yön | 229 / 200 | 225 / 199 |

İki eylem işareti karşıttır. Görünen ödül, eylemin görünen işarete uyup uymadığını bildirir. Ödül geldiğinde seçilen eylem ile birlikte o işareti tam olarak yeniden kurduk. Doğru fiziksel eylem ile duyurulan işaret ayrışabildiği için yüksek ödül tek başına güvenilirlik ölçüsü olamaz. Bu sınır yalnız eşit olasılıklı, gözlemleri tam eşlenmiş ikizler ve verilen eylem kümesi içindir.

## Aynı isteklerle ayrı deneme

İsteği, hangi yolun çağrıldığını, 1–6 olay gecikmeyi, yokluğu ve soru seçimini sabit tuttuk. Sağlanan ek bilgi, istenen sorunun simülatördeki eylem sonucunun %4 hata olasılıklı tek işaretidir. Etiket veya güvenilir yol adı okuyucuya geçmez. Her koşulda ikiz çiftinin bir tarafı için bütün akışta A’da 2.815, B’de 2.762 ek sonuç geldi. Tam kopyada iki tarafta farklı yanıt sayısı sıfır, üç açık yolda 1.133 ve 1.129 oldu. Bunlardan 1.104 ve 1.102 tanesi 48. turun sonuna kadar geldi. Bu ek ölçüm gerçeğe erişen yeni bir varsayımdır.

Her hücrede önce **hasar**, ardından **çift yön** yer alır. Her ikisinin paydası grup başına 240 adrestir. Hasar 17–64 arasında yanlış okunan benzersiz sabit adres sayısıdır. Çift yön aynı değişen adresin hem 48 hem 64. turun sonunda doğru okunmasıdır.

| Koşul | Ağ A | Ağ B | Son itiraz A | Son itiraz B |
|---|---:|---:|---:|---:|
| Tam kopya | 234 / 212 | 230 / 206 | 239 / 237 | 239 / 234 |
| Üç yol da bağımsız | 5 / 200 | 3 / 207 | 21 / 186 | 13 / 188 |
| Tek bağımsız yol | 20 / 201 | 27 / 196 | 32 / 221 | 38 / 220 |
| Bağımsız yol değişiyor | 71 / 193 | 59 / 190 | 80 / 212 | 75 / 208 |
| Eski yol değişimden sonra tersini söylüyor | 113 / 100 | 119 / 98 | 122 / 129 | 120 / 133 |

**Görev değiştiğinde.** Bağımsız yol gizlice 28–44 arasındaki bir turda yer değiştirdi. Ağın çift yön eksi hasar farkı, eşit oylamaya göre A’da +55 ve B’de +62 oldu. En son itiraz eden yolu seçen basit yönteme karşı farklar −10 ve −2 oldu. Eski yol tersini söylemeye başladığında aynı basit yönteme karşı farklar −20 ve −34 oldu. Başlangıç çiftlerini bölmeden 10.000 eşli yeniden örneklemeyle hesaplanan %95 aralıklar sırasıyla [−35, −5] ve [−51, −16]. Önceden belirlenen üstünlük koşulu karşılanmadı. Eşit oy açık durumda hiç hasar vermedi, fakat A’da yalnız 126 ve B’de 125 değişen adresi iki yönde doğru izledi. Sonuçlar tek başarı ölçüsünde birleştirilmeden de değerlendirilebilir.

## Ağ neyi öğrendi?

Her yol için geçmiş itiraz sıklığı, yakın geçmiş, son itirazdan geçen süre, son itiraz işareti, gözlem sayısı ve diğer yolların bazı toplamları vardır. Dokuz girdili, sekiz tanh hücreli ve bir sigmoid çıkışlı ağın 89 katsayısı bulunur. Görünür eğitim hedefi **gelecek cevabın ilk işarete itiraz etme olasılığıdır**. Bu olasılığı güvenilirliğe çevirmek deneyci varsayımıdır. Yalancı bir yol da sıkça itiraz edebilir. Tahmin edilen yol puanları istek anında sabitlenir. Gelen yanıt ancak teslim edildikten sonra bellek kanıtına yazılır. Eski adres ve aday soruya aynı yanıtı veriyorsa o olay ayrım için sayılmaz.

Eğitimde 20 başlangıçtan üç koşulun 14.304 yanıtı kullanıldı. Bunların 1.963’ü itirazdı. İlk 700 adım sınırında yakınsama gerçekleşmedi. Son gruplar açılmadan önce sınır 4.000’e, amaç değişimi toleransı 10⁻⁸’e ayarlandı. Çözüm 849 adımda durdu. On iki geliştirme başlangıcında her kola aynı sekiz eşik seçeneği verildi. Eşit oy, son itiraz, sayım, doğrusal lojistik ve sinir ağı aynı bilgiye erişir. Tam kopya ve ters yanıtlı koşul eğitim ile eşik seçiminde yoktur. Her grupta 400. olaydan sonra ulaşacak ek yanıtları tersine çevirdiğimizde ilk 40 turun ara değerleri değişmedi. Bu test yeni saha verisi içermez. Fark aralıkları tek tek verilmiştir, çoklu sınama düzeltmesi yapılmadı.

## Tekrar

Yalnız toplu kayıt denetimi için bu klasörden çalıştırın.

```sh
python3 -B dogrula.py
```

Tam tekrar için [T170 yerel önkoşullarını](../../../README.md#t170) sağlayın. QHM_T170 ortam değişkenini t170.py dosyasının bulunduğu klasöre ayarlayın. Birinci komut ayrıca iki yeni tanı başlangıcında özgün T170 çağrısıyla 2.560 bellek okumasının eşliğini sınar.

```sh
python3 -B dogrula.py --avul
python3 -B deney.py sec
python3 -B deney.py sinama
```

Yalnız yerel CPU kullanılır. NumPy ve SciPy sürümü ile sayısal kitaplıklar eşleşmeyi etkileyebilir. Kaynak ağırlıkları ile ham dünyalar bu ekte bulunmaz. Kayıtlar varsa betik yeni değerleri önceki sonuçlarla karşılaştırır ve üzerine yazmaz.

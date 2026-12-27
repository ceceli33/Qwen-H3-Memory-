# TEST012 REV1 · Sonuçlar

**256 hücreli basit ağ, 384 hücreli ağın 0,50 puan gerisinde kaldı ve aynı akışta öğrenci CPU süresinin %56’sını kullandı.** Gürültüde güvene göre öğrenme ortalama beklemeyi kısalttı. Gürültü gerçek değişimden önce başladığında ise basit ödül kuralı hem daha hızlı hem daha duyarlıydı.

76 aşamanın tamamı bitti. Üç bağımsız kökenin her biri iki dünya ve üç zamanlamada sınandı. Bunlar aynı köken içinde eşli tekrarlardır. Sonuçlar sentetik görevdeki keşif ölçümleridir. Qwen çağrılmadı. Ana öğrenciye aktarım yapılmadı.

## Yeni bağlantı ve geçmiş deneyim

Eski ortama dönüldükten sonra yeni görev doğruluğunu ölçtük. Tabloda ilk öğrenme ve kural değişimi koşullarının eşit ağırlıklı ortalaması var.

| Yöntem | Doğruluk | Büyümesiz kola göre fark |
|---|---:|---:|
| Büyüme yok | %77,62 | — |
| Yeni hücre yok, aynı kayıtlarla yeniden kurma | %77,62 | 0,00 puan |
| Yeni hücreler geçmiş sonuçlarla eğitilmedi | %79,94 | +2,31 puan |
| Yeni hücreler geçmiş sonuçlarla eğitildi, 384 hücre | %83,04 | +5,41 puan |
| Aynı yöntem, 256 hücre | %82,54 | +4,92 puan |

Yeni hücrelerin geçmiş sonuçlardan da öğrenmesi **+3,10 puan** sağladı. Tekrarsız kol da geçmiş işaretlerden merkez seçebildi. Hücresiz yeniden kurma sayısal özdeşlik kontrolüdür.

Daha karmaşık kullanım koruması %80,53’e ulaştı. Yaklaşık eşit hücre × tur bütçeli hemen büyümeyi 0,57 puan geçti. Aynı anlarda eşit sayıda rastgele merkez seçen kolun 0,02 puan gerisinde kaldı. İki karşılaştırmada da +2 puan hedefini kaçırdı. 384 hücreli kola karşı CPU oranı 0,737 olsa da 2,51 puan kaybetti. İzin verilen kayıp 1 puandı.

## Budama ve nadir göreve dönüş

256 hücreden 32’ye inildiğinde, nadir görev geri geldikten 16 tur sonra kanıtla eleme %79,29, küçük katsayıları eleme %79,06, budamasız ağ %80,50 doğruluk verdi. Kanıtla elemenin eş kapasitedeki farkı **+0,23 puan** oldu. Üç kökendeki farklar +0,02, +0,13 ve +0,55 puandı. Hiçbiri +2 puana ulaşmadı.

Bakım süresi dahil CPU oranı budamasız kola göre kanıtla elemede 0,882, küçük katsayıları elemede 0,678 oldu. İlk yöntem 0,850 sınırını aştı. CPU oranları aynı akışta tekrarlanan üç ölçümün en küçük sürelerinden hesaplandı. Donanım ve yük değiştiğinde oran değişebilir.

## Gürültüde değişimi fark etme

| Gürültü başlangıcı | Güvenle yakalanan | Ödülle yakalanan | Güvenle bekleme | Ödülle bekleme |
|---|---:|---:|---:|---:|
| 96 tur önce | 16/18 | 18/18 | 159,11 | 130,67 |
| Aynı anda | 18/18 | 18/18 | 71,11 | 152,89 |
| 96 tur sonra | 18/18 | 18/18 | 64,89 | 153,78 |
| Üç koşul birlikte | 52/54 | 54/54 | 98,37 | 145,78 |

**Hesap düzeltmesi.** İlk raporda güven ile ödül arasındaki bekleme farkına temiz değişim dalı da girmişti. Dört dalın ortalaması −57,11 turdur. Yalnız 0,60/0,40 koşulundaki üç dalda düzeltilmiş fark **−47,41 tur**. Kaçan değişimler 320 tur sayıldı. Önceden belirlenen 32 tur kazanç hedefi düzeltmeden sonra da karşılandı. Ana karşılaştırmadaki sabit eşikli yönteme göre fark −93,63 turdu.

Gürültü önce başladığında güven kolu 18 akışın yedisinde değişim öncesi alarm verdi. Yalnız gürültü varken öğrenme kapısının açık kaldığı süre güvenle %7,07, ödülle %7,45 oldu. Gerçek değişim sonrasında son doğruluk güvenle %52,22, ödülle %54,39’du. Güven kolunda eski duruma geri alma, sabit kuralda +1,53 puan sağlarken değişen kuralda −2,52 puana mal oldu. Bekleme süresindeki kazanç, yeni kuralı doğru uygulama üstünlüğü göstermiyor.

## Uykuda seçici aktarım

Geçici bozulmadan ve uzun bir eski görev döneminden sonra geçici izler olmadan yeni görev ölçüldü.

| Aktarım yöntemi | Doğruluk |
|---|---:|
| Rastgele | %71,48 |
| Tekrarsız | %71,73 |
| Ödüle göre | %74,31 |
| Deneyimlerin tutarlılığına göre seçim | %74,54 |
| Ödüle göre, seçici yöntemle aynı sayıda yazım | %75,00 |

Seçici yöntemin rastgeleye göre +3,06 ve tekrarsıza göre +2,81 puanlık farkları hedefleri karşıladı. Basit ödül yaklaşımı da hedefleri karşıladı. Eş sayılı kontrol, seçici kolun yazım miktarını dışarıdan aldı. Seçici yöntemin ek karmaşıklığına karşılık güvenilir bir üstünlük görülemedi.

## Denetim kapsamı

[Deney planı](DENEY_PLANI.md) · [Köken özetleri](sonuc.json) · [Çevrimdışı denetim](dogrula.py)

Klasörde `python dogrula.py` komutu, yayımlanan sayılardan dört davranış ve iki işlem maliyeti hükmünü yeniden hesaplar. Bu işlem ağın eğitimini tekrarlamaz. TEST012’deki izsiz okuma, karar davranışını ölçer. Öğrenme durumunun eksiksiz geri yüklenmesi ayrı bir araştırma sorusudur.

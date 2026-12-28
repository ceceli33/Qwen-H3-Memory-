# Dördüncü beceri için nerede yer var?

**Bağımsız CPU tanısı.** Bir alıcı, denemek için ayırdığı son adresi boşken yedek bağlantı saklamakta da kullanabiliyor. A, B, C ve ardından D öğretildiğinde 256 dünyanın 242’sinde dört doğru bağlantının hepsi aynı anda bellekteydi. Sırayla geri geldiklerinde 227 dünyada her dördü de kendi dönüşünün ilk 128 turunda yedekten çağrıldı. Beşinci bağlantıyı da öğrendiği anda en az birini silmek zorunda. Bu görevde beceri iki yerel girişin yönlü ikili ilişkisidir. Sonuç büyük bir ağın aynı bellekle beş karmaşık beceriyi saklayabildiğini göstermez.

## Ne öğreniliyor?

12 bağımsız, dengeli giriş biti var. A, B, C, D ve E gizlice seçilmiş farklı giriş çiftleri. Sonuç, o an geçerli çiftin XOR işlemi veya tersiyle %82 olasılıkla uyuşuyor. Her çiftin yönü başlangıçta ayrı seçiliyor. Öğrenici yalnız girdiyi görüp bir tahmin yapar. Sonra gerçek sonuç açıklanır ve yerel kaydı güncellenir. Evre adı, zaman sınırı, değişim haberi, doğru adres ve yön öğrenciye verilmez. Başlangıçta tahmin ilk giriş bitidir.

91100101 ve 92100101 ile başlayan iki kümede 128’er dünya var. Yöntemler aynı dünya içinde aynı girdileri, sonuçları ve öneri kuralarını kullanır. Beş ortamın A, B ve C öğrenme bölümü ortaktır. Ortamları beş bağımsız tekrar olarak saymadık.

| Evre | Düzen |
|---|---|
| 0, 1, 2 | Sırasıyla A, B ve C. Her biri 3.072–3.327 tur. |
| 3, 4 | Aşağıda açıklanan ara deney. Her biri 1.536–1.791 tur. |
| 5, 6, 7 | Her biri bir kez olmak üzere A, B, C dönüşleri. İlk dönüş A veya B, kalan iki becerinin sırası rastgele. Her biri 768–1.023 tur. |
| 8 | D öğretildiyse D, diğer koşullarda evre 5’teki kural. 768–1.023 tur. Kısa D burada kalıcı öğretim sayılmaz. |

Ara deneyde **abc** C'yi sürdürür. **abcd** iki evrede de D öğretir. **abcde** önce D, sonra E öğretir. **noise** bağımsız ve dengeli yazı tura verir. **brief** son 96 tur dışında C'yi sürdürür ve bu 96 turda D'yi getirir. Süreler başlangıca göre değişir. Blok akışı ve öğrenme durumu evre sınırında sıfırlanmaz.

## Tek değişken adres alanı

Bir bağlantı kodu, 66 adres çiftinden biri ve yönü için tek bayt tutar. Dört adres alanı bulunur. İlk adres her zaman etkin tahmini yapar. Geri çağırmada seçilen yedek öne gelir, aradakiler bir sıra geri kayar. Yeni beceri kurulurken en eski yedek önce çıkar.

- **search** yalnız etkin bağlantıyı tutar. Boş kalan puanlamaları yeni adaylara ayırır.
- **two** en çok iki, **three** en çok üç doğrulanmış kod tutar. Son alan yalnız geçici denemelere ayrılmıştır.
- **flex** doğrulanmış üç bağlantı varken bekleyen yeni aday da doğrulanırsa, bu dördüncü alanı en eski doğrulanmış bağlantıya verir. Yeni bir deneme gerektiğinde o bağlantı kaybedilir. Yeni aday başarısız olsa bile yerinden edilen bağlantı kendiliğinden geri gelmez.
- **fake** flex ile aynı alanı ve seçim kurallarını kullanır. Yeni bir beceri kurulduğunda yerinden edilen etkin kodun yerine rastgele adres ve yön kaydeder. Yedekten etkinleştirmelerde normal sıra değiştirme sürer. Rastlantısal doğru kod mümkündür.

Her 32 turda etkin bağlantı ve varsa yedekler, deneme ve kalan bütçe kadar rastgele yeni aday puanlanır. Adaylar tekrarlanabilir. Her yöntemde tam sekiz blok puanı ve tur başına tek tahmin vardır. Örneğin flex dört bağlantı tutuyorsa dört yeni öneriye bakar. search bekleyen aday yokken yedi yeni öneriye bakar. Puan doğru sayısı eksi yanlış sayısıdır.

1. En iyi yedek puanı en az 16 ve etkin puandan en az 10 fazla ise o yedeğe dönülür.
2. Aksi halde önceki bloktan gelen deneme kendi yönüyle en az 12 puan alır ve etkin puanı en az 6 geçerse kurulur.
3. İkisi de olmadıysa yeni adaylara yön çevirebilme hakkı tanınır. En iyi aday en az 16 puan alır, etkin puanı en az 8 geçer ve zaten saklanmıyorsa gelecek blokta sınanır.

Eşikler tasarım kararıdır. Kalıcı durum tüm yöntemlerde ölçülen 60 bayt. 12 giriş ve bir sonuç için 32'şer bitlik kayıt 52 bayt, adresler 4 bayt, blok sayacı ve deneme işareti 2 bayt, bu derlemede hizalama 2 bayt. İki ortak adres tablosu toplam 134 bayttır. Ölçüm sayaçları, geçici yerel değişkenler ve dünya üreticisi bu hesaba dahil değildir. Boş alanlar kontrol kollarında da ayrılmıştır. Eşitlik sabit durum ve mantıksal puanlama sayısı içindir. Öncelik seçimi, sıra değiştirme ve yön çevirme işlemleri farklıdır. Fiziksel enerji veya işlemci zamanı eşitliği gösterilmedi.

## Geri çağırma ve doğruluk

Bir dönüşün başarılı sayılması için doğru kod o evrenin başlangıcında yedekte olmalı ve ilk 128 sonuç içinde yeniden kurulmadan oradan seçilmelidir. Kurulum turun sonunda etkili olur. Zaten etkin durumda doğru bir kod bu sıkı ölçüte katılmaz. Erken doğruluk, evre 5–7’deki ilk 128’er tahminden oluşan 384 kararın yüzdesidir.

| Ara koşul | flex, üçü de zamanında /256 | flex erken | three erken | two erken | search erken | fake erken |
|---|---:|---:|---:|---:|---:|---:|
| C sürüyor | 252 | %70,66 | %70,54 | %59,39 | %51,97 | %53,33 |
| D | 232 | %70,15 | %59,42 | %51,93 | %51,60 | %52,04 |
| D sonra E | 16 | %60,29 | %53,41 | %51,66 | %51,80 | %51,60 |
| Gürültü | 188 | %71,07 | %70,68 | %59,13 | %52,00 | %54,62 |
| Kısa D | 245 | %70,76 | %69,61 | %58,68 | %51,90 | %53,25 |

D sonrasında flex ile ilk 128 tur içinde A 237, B 253, C 250, son sınamadaki D 250 dünyada yedekten geri geldi. A, B ve C sınamalarında three koluna karşı ortalama +10,73 puan, iki kümede +10,64 ve +10,83 puan. Eşleştirilmiş yaklaşık %95 aralık +10,01 ile +11,45. D gelmediğinde three karşısında fark +0,12 puan ve aralık −0,03 ile +0,27. Ek alanın faydası esas olarak dördüncü bağlantı geldiğinde ortaya çıktı.

Gürültüde flex 159 yanlış geri çağırma yaptı. Bunlar dünya başına tek olayla sınırlı değildir. Gürültü sonunda 240 dünyada A/B/C hâlâ saklıydı. Zaten doğru etkin olan kodlar da kabul edilirse üç dönüşün tamamında ilk 128 turda doğru bağlantıyla en az bir tahmin yapılabilen dünya sayısı 239’dur. Bu daha kolay ölçüt, yedekten geri çağırma ile karıştırılmamalıdır.

## Sınır ve maliyet

D ve E öğrenildikten sonra 221 dünyada hem D hem E bellekteydi. Yalnız 19 dünyada A/B/C üçlüsü aynı anda kalmıştı. Bu iki küme kesişemez. Dördüncü adresin deneme nedeniyle boşaltılması bu iki ara evrede toplam 251 kez görüldü. E sonrası eski A'yı ilk 128 turda yedekten geri getirebilen dünya sayısı 36, B için 137, C için 170 oldu. En eski beceri en fazla baskıyı gördü.

Bütün akış için her dünyada dokuz evrenin doğru sayısı toplam tur sayısına bölündü, ardından dünya oranları ortalandı. D koşulunda flex %78,05, search %75,92 verdi. D ve E koşulunda ise flex %75,01, search %75,16 verdi. İkinci fark −0,15 puan, yaklaşık aralık −0,33 ile +0,03. D ve E öğrenme evrelerinin kendi içinde flex %70,98, search %74,24 verdi. Yeni ilişki arama hakkını yedeğe ayırmanın bir bedeli var. Bağımsız doğrulama için bir sonraki soru, son kullanılan sıranın yerine tekrar kullanım sıklığıyla seçilen bir yedeğin bu kaybı azaltıp azaltmayacağıdır.

Aralıklar 256 eşli dünya farkı ortalaması çevresinde ±1,96 örnek standart hatadır. Çoklu karşılaştırma düzeltmesi yok. Bulgular keşif amaçlıdır.

## Tekrar

```sh
gcc -O3 -std=c11 -Wall -Wextra -Werror skills100.c -o skills100
./skills100 > skills.csv
```

Başlığa ek olarak 57.600 veri satırı üretilir. GCC O3 ve tanımsız davranış denetimli O2 çıktıları aynıydı. Program her evrede blok konumunu ve sekiz puanlama hakkını denetler.

CSV'de key yalnız değerlendirme etiketidir. N gürültüyü gösterir. brief evre 4 için C yazılır, son 96 tur D'dir. n tur, wins, first128 ve tail256 doğru tahmin adetleri. new aday kurulumları, recalls yedekten dönüşler, bad o anda geçerli doğru kodu getirmeyen dönüşlerdir. first_exact doğru kodla ilk tahminin, from_bank evre başında yedekte bulunan doğru kodun ilk geri yüklenmesinin sıra numarasıdır. Yoksa 0. entry_mask ve end_mask başlangıç ve bitişte yer alan doğrulanmış kodları işaretler. A, B, C, D ve E sırasıyla 1, 2, 4, 8 ve 16'dır. forced_evict son yedek denemeye bırakıldığında artar. four_steps dört doğrulanmış kodla geçirilen tur, score_calls puanlama ve bytes kalıcı durum boyutudur.

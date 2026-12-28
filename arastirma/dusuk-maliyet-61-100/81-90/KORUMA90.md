# Tek yedek bağlantı eski bir beceriyi kurtarabilir mi?

Bağımsız CPU tanısı. Bu deney bir alıcının daha önce öğrendiği ikili ilişkiye yeniden ulaşmasını ölçer. Ağda eş bulma, iki tarafın iletişim maliyeti veya ana öğrenicinin kendi uyanma eşiğini bulması konusunda kanıt sağlamaz.

**Kısa sonuç.** A ve B sırayla geri geldiğinde, yerinden edilen son bağlantıyı saklamak bütün akışta aynı bütçeli aramaya 1,59 yüzde puan kattı. Üç ayrı becerinin gerektiği akışta ise 1,72 puan kaybettirdi. Yedek bağlantıyı sınamak, yeni aday aramaya ayrılabilecek bir hakkı tüketiyor.

## Düzen

81920101 ve 82920101 ile başlayan 128’er dünya. Aynı başlangıçta tüm yöntemler aynı girdileri, sonuçları ve öneri kuralarını görür. Beş ortam ilk iki evreyi aynen paylaşır. Bu yüzden 256 bağımsız başlangıç vardır. Her tur 12 dengeli yerel bit üretilir. Doğru yanıt iki gizli bitin XOR işlemi veya tersidir. A, B ve C farklı adres çiftleridir. Her birinin yönü dünya başında rastgele seçilir. Normal koşulda bu ilişki %82 olasılıkla sonuçla uyumludur. Her yöntem önce tahminini kilitler, sonra yalnız o turun gözlenen sonucunu alır.

İlk iki evre 3.072–3.327, son iki evre 1.024–1.279 turdur. Süreler her dünyada rastgele seçilir. Öğreniciye evre adı, zaman sınırı, değişim haberi, doğru çift ve güvenilirlik verilmez. Blok sayacı evre geçişinde sıfırlanmaz. Öğrenici gözlemeyi sürdürür. İlk iki evre A ve B'dir.

| Ortam | Üçüncü evre | Dördüncü evre |
|---|---|---|
| aba | A | B |
| noise | Bağımsız yazı tura | A |
| third | C | A |
| burst | İlk 64 tur A, sonra B | B |
| weak | A ile %62 uyum | A ile %82 uyum |

## Nasıl öğreniyor?

Başlangıçta tahmin ilk bittir. Her 32 sonucun ardından bir çiftin puanı doğru sayısı eksi yanlış sayısıdır. Etkin bağlantı, yedek, önceki bloktan gelen deneme ve üç yeni aday için altı puan hesaplanır. 66 adres çifti arasından tekrar mümkün olacak şekilde seçim yapılır. Yeni adayların yönü gözlenen uyuma göre çevrilebilir. En iyi aday en az 16 puan alır ve etkin bağlantıyı en az 8 puan geçerse sonraki blokta denenir. Bu yeni blokta en az 12 puana ulaşır ve etkin bağlantıyı en az 6 puan geçerse kurulur. Aynı adımda yedek geri dönebiliyorsa öncelik yedeğindir. Bir kurulum veya geri dönüşten sonra bekleyen deneme temizlenir. Eşikler tasarım kararıdır.

- **keep** yerinden edilen son öğrenilmiş bağlantıyı yedeğe koyar. Yedek yönünü değiştirmeden en az 16 puan alır ve etkin bağlantıyı en az 10 puan geçerse geri döner. Bu kez ayrılan bağlantı yedeğe geçer.
- **scramble** aynı işlemleri uygular. Yedeğe yazma anında eski bağlantının yerine bağımsız, rastgele yönlü bir bağlantı koyar. Doğru adresi şans eseri bulabilir.
- **search** yedek alanını dördüncü yeni aday için kullanır. Bu aday önceden çekilir, diğer üç aday ile aynı seçim ve doğrulama koşullarına tabidir.
- **blind** etkin bağlantının puanı sıfır veya altına inerse yedeğin yararlı olduğuna bakmadan geri döner.

Her yöntemde tur başına tek tahmin hakkı ve 32 tur başına altı mantıksal puanlama vardır. Boş alan ilk bit olarak puanlanır ve yedek veya deneme sayılmaz. Derleyici kullanılmayan hesapları atabilir. Aynı aday bütçesi aynı CPU süresi anlamına gelmez. Derlenen kalıcı durum dört yöntemde de 56 bayt. 12 giriş ve bir sonuç için 32'şer bitlik kayıt 52 bayt, sayaç ile üç bağlantı kodu 4 bayt. Yedek kodu bunların içinde 1 bayt tutar. Ortak iki adres tablosu toplam 134 bayt, her öğreniciye ayrı kopyalanmaz. Ortam, geçici değişkenler ve ölçüm kayıtları bu tutara dahil değildir.

## Sonuçlar

A'nın ilk dönüşünü içeren aba evre 2 için yüzdeler dünya başına doğrulukların basit ortalamasıdır. İlk tam eşleşme, doğru adreslerin ve doğru yönün ilk kez tahminde kullanıldığı turun sıra numarasıdır. Bulunamazsa o evrenin uzunluğuna 1 eklenir.

| Yöntem | İlk 128 tur | Tüm dönüş evresi | İlk tam eşleşme ortancası | A evre sonunda etkin |
|---|---:|---:|---:|---:|
| keep | %70,60 | %80,13 | 43 | 255/256 |
| scramble | %52,37 | %64,71 | 600,5 | 188/256 |
| search | %51,42 | %66,13 | 505,5 | 205/256 |
| blind | %66,12 | %79,55 | 56 | 255/256 |

B evresi sonunda keep için 240/256 dünyada A yedekteydi. A geri döndüğünde ilk 128 sonuç içinde 238 dünyada doğru geri yükleme gerçekleşti. İlk 128 turdaki doğruluk farkı search karşısında +19,18 puan, iki kümede ayrı ayrı +18,87 ve +19,48 puan. Dünya bazında eşleştirilmiş yaklaşık %95 aralık +18,19 ile +20,16 puan. Sahte yedeğe karşı fark +18,22 puan. B tekrar döndüğünde keep ilk 128 turda %70,25, search %57,10’a ulaştı.

### İlk öğrenmenin ve yeni beceri aramanın bedeli

Her dünyanın dört evresindeki doğru sayıları toplanıp aynı dünyanın toplam tur sayısına bölündü. Tabloda bu oranların 256 dünya ortalaması veriliyor. Son sütun keep eksi search farkının puan cinsinden yaklaşık %95 aralığıdır.

| Ortam | keep | search | Fark | Aralık |
|---|---:|---:|---:|---:|
| aba | %75,09 | %73,50 | +1,59 | +1,14 ile +2,04 |
| noise | %71,08 | %70,83 | +0,25 | −0,15 ile +0,64 |
| third | %71,28 | %73,00 | −1,72 | −2,12 ile −1,31 |
| burst | %75,19 | %76,92 | −1,73 | −2,10 ile −1,36 |
| weak | %72,20 | %70,94 | +1,26 | +0,85 ile +1,67 |

- İlk A öğrenmesinde keep %73,60, search %75,74. Daha önce görülmeyen C geldiğinde keep %63,34, search %65,98. C evresi sonunda A yalnız 63 dünyada yedekte kaldı. Tek yedek her eski beceriyi koruyamaz.
- Saf gürültü evresinde kanıta bakan geri yüklemede 21, kör geri yüklemede 4.940 hatalı değişim oldu. Bunlar dünya sayısı değil, toplam olay sayılarıdır. Doğruluklar sırasıyla %49,92 ve %49,81. Etkin bağlantının bozulması tek başına eski becerinin işe yarayacağını göstermiyor.
- A yalnız 64 turluğuna geri geldiğinde üçüncü evrenin ilk 128 turunda keep %61,92, search %65,65 verdi. Geçici bir değişimi gereğinden uzun izleyebiliyor. Zayıf A durumunda ise keep ilk 128 tur içinde yalnız 46 dünyada doğru geri yükleme yaptı.
- Aralıklar her başlangıçtaki eşleştirilmiş farkın ortalaması çevresinde ±1,96 örnek standart hata ile hesaplandı. Çoklu sınama düzeltmesi yok. Bulgular keşif amaçlı. Bir sonraki kontrol için birden çok yedek ayırmadan önce, beklenen yeniden kullanım düşükse yedek puanlamasını geçici olarak yeni aday aramasına yönlendirmek denenebilir.

## Tekrar ve kayıt

```sh
gcc -std=c11 -O3 -Wall -Wextra -Werror retain90.c -o retain90
./retain90 > retain.csv
```

Başlık dışında 20.480 satır üretilir. GCC O3 çıktısı, O2 ve tanımsız davranış denetimi açık derleme ile birebir eşleşti. Program blok konumlarını ve puanlama bütçelerinin eşliğini denetler.

Evreler 0–3. n tur sayısı. wins, first128 ve tail256 doğru tahmin adetleri. installs yeni aday kurulumu. recalls yedekten geri yükleme, wrong_recalls o andaki hedefe uymayan geri yükleme. Gürültüde geri yüklemelerin hepsi yanlış sayılır. first_exact ilk doğru bağlantıyla tahmin, first_correct_recall ilk doğru geri yükleme yapılan turun sırasıdır. Olay yoksa 0. Geri yükleme turun sonunda yapıldığı için en erken izleyen tahmini etkiler. exact_steps doğru kodla yapılan tahmin sayısı. end_A ve end_B evre sonundaki etkin kodu, stored_A A'nın yedekte olup olmadığını gösterir. search için stored_A daima 0. score_calls mantıksal puanlamalar, bytes öğrenici başına durum boyutu.

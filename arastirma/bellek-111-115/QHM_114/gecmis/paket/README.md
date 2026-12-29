# QHM 114 · Dört devre, tek gözlenebilir sonuç

**Bağımsız yollar açıkken bellek korundu. Güvenilir yol el değiştirdiğinde ağ gerçek değişimin çoğunu kaçırdı.** Bu, ana QHM 114 deneyinden ayrı bir aktarım sınamasıdır. AVUL T170’in on sınıflı benzetiminde eski soru ve duyu politikası sabit kaldı. Aynı istekler ve cevaplar üzerinde bellek okumasını karşılaştırdık. Kararların çevreyi değiştirip sonraki soruları etkilediği yeni bir ajan sınanmadı.

[Plan](PLAN.md) · [Eşik ve kaynak kaydı](KILIT.json) · [Sayımlar](SONUC.json) · [Ağ](devre.py) · [Akış üretimi](kaynak.py) · [Deney](deney.py)

## Bulgular

Her grupta 24 başlangıcın her birine bir karşıt ikiz eklendi. 240 sabit ve 240 değişen adres var. Hücrelerde önce 17–64. turlarda en az bir kez yanlış okunan sabit adres, sonra 48 ve 64. turlarda birlikte doğru okunan değişen adres sayısı gösterilir. Birinci sayı düşük, ikincisi yüksek olmalıdır.

| Koşul | Dört devre A | Dört devre B | Son itiraz A | Son itiraz B |
|---|---:|---:|---:|---:|
| Tam kopya | 0 / 0 | 0 / 0 | 238 / 235 | 239 / 232 |
| Üç açık yol | 2 / 174 | 0 / 184 | 13 / 176 | 17 / 187 |
| Tek açık yol | 8 / 128 | 4 / 129 | 27 / 215 | 52 / 217 |
| Açık yol değişiyor | 26 / 129 | 16 / 122 | 43 / 214 | 67 / 213 |
| Eski açık yol ters yanıt veriyor | 57 / 39 | 50 / 35 | 105 / 136 | 131 / 121 |
| Üç açık yolda seyrek yanıt | 5 / 86 | 1 / 98 | 7 / 96 | 5 / 101 |

Tam kopyada ağ hiçbir sağlam adresi bozmadı ve hiçbir gerçek değişimi çift yönlü izleyemedi. İkizlerin görünen girdileri aynı, 48. turda gerçek sınıfları farklıdır. Aynı karar iki taraftan en çok birinde doğru olabilir. Bütün yöntemler için 48. tur isabeti en fazla 240/480 olur. Bu koşulda görünür işareti çok iyi öngörmek gerçeği bulmaya yetmedi.

Üç açık yolda basit itiraz sayımı A’da 3 / 212, B’de 1 / 218 verdi. Dört devre birer sabit adresi daha iyi korurken 38 ve 34 çift yönlü başarı kaybetti. Yolların açık olması ve ağın tek başına ek katkı sağlaması ayrı sorulardır.

Önceden seçilen karşılaştırma, QHM 113’te son itiraz eden kaynağı izleyen basit yöntemdir. Çift yönlü doğru sayısı eksi hasar açısından ağın farkı devirde A’da −68 [−87, −49], B’de −40 [−63, −17] oldu. Sahte yanıtta farklar −49 [−73, −25] ve −5 [−28, 19] oldu. Köşeli parantezler ikizleri ayırmadan 24 başlangıçla 10.000 kez yapılan eşli yeniden örneklemenin %95 aralıklarıdır. Önceden belirlenen üstünlük gösterilmedi. Her kol aynı sayıda duyu ve yanıt kullandı. İşlem süresi ve parametre sayısı eşitlenmedi.

## Ortak hata nasıl öğrenildi?

Öğrenme ve ayar işlevlerine sınıf doğrusu, dünya kimliği veya hangi adresin değiştiği verilmedi. Gözlenen ilk işaret ile adayın beklediği işareti karşılaştırdık. İlk adres ile aday farklı eylemler bekliyorsa, teslim edilen ek sonucun adayı desteklemesi +1, reddetmesi −1 sayıldı. Birincil sorunun seçimi ve ödeme akışı mevcut T170 sistemindendir. Kopya dışındaki yolun farklı sonuç vermesi, simülatörün %4 hata olasılıklı ek ölçümüdür. Aynı duyusal kayıt tekrar okunarak yeni bilgi elde edilmedi.

Dört nöronun ayrı katsayı kümeleri toplam 26 parametre içerir. Aynı gecikmiş sonuç hatası dört kümeyi de günceller.

- **Önem I** eski ve yeni gözlem sıklığıyla yerel geçmişin etkisini belirler.
- **Doğruluk D** duyusal teklifi, ilk yanıtı ve önceki sonuçları kullanarak işaretin yönünü tahmin eder. Bu adlandırma gizli gerçekliğe erişim anlamına gelmez.
- **Güven R** kaynakların önceki itiraz oranı, yakınlığı ve sayısı üzerinden ek yanıtın ilk işaretten bağımsız olma ihtimalini temsil edecek şekilde eğitilir. Bu yorumu doğrulayan bir güven etiketi yoktur.
- **Plastisite P** geçmiş destek, uyuşmazlık ve tekrar sıklığıyla belleğin ne kadar değişeceğini belirler.

İstek anında özellikler kaydedilir. Ulaşmış eski sonuçlarla oluşmuş aday belleği m ve görünür ilk işaret h kullanılır. Ağ, ulaşan y işaretini belleğe yazmadan önce şu beklentiyle puanlanır.

```text
μ = 0,985 × [(1 − R) h + R (I m + (1 − I) D)]
kayıp = −log((1 + y μ) / 2)
m_yeni = m + P R [I y + (1 − I) D − m]
```

Bağlantı belleği her ziyarette 0,93 ile, duyusal birikim 0,74 ile çarpılır. En sık yakın aday için bellek 0,5’i aşınca o aday okunur. Aksi durumda ilk adres okunur. Bu çarpanlar, eşik ve güncelleme denklemi araştırmacı seçimidir. Tekrarlayan belleğin önceki sonuçları üzerindeki türevler aynı adayın geçmişine yayılır. İlk 26 sayısal türevde en büyük fark 5,43 × 10⁻⁸ oldu.

20 eğitim başlangıcında 12.234, 12 ayar başlangıcında 7.422 ayırıcı yanıt vardı. Üç açık, tek açık ve devir koşulları kullanıldı. Dört adayın görünür kayıplarından 0,23337 veren ayar seçildi. Testte ortak 26 katsayı sabitti. Yerel aday belleği ve yol istatistikleri değişmeye devam etti. Karşılaştırmalarda son itiraz, sayım ve eşit oy yöntemlerinin eski sabit eşikleri 0,25, 1 ve 2 olarak korundu. Yeni dünyaların gizli cevaplarıyla hiçbir eşik seçilmedi.

A ve B’de seyrek koşul hariç bütün kollarda 5.628 ve 5.648 ek yanıt vardı. Açık yanıtların %35 olasılıkla saklandığı seyrek koşulda 2.062 ve 2.034 yanıt kaldı. 400. olaydan sonra gelecek yanıtlar ters çevrildiğinde önceki 40 turun bellek değerleri ve seçimleri aynı kaldı. Seri okuma denetimi 23.040 basit kontrol kararında toplu hesapla eşleşti.

## Bir devreyi nötrlemek

Katsayıları yeniden eğitmeden her seferinde yalnız bir çıkışı nötrledik. Önem, güven ve plastisite için 0,5, doğruluk için 0 kullandık. Üç açık yolda güven nötrken sonuç A’da 0 / 103 ve B’de 0 / 106 idi. Sahte yolda güven nötrken 30 / 33 ve 18 / 24 oldu. Tam modele göre net ölçü her iki grupta 21 adres iyileşti. Güven devresinin varlığı her durumda yararlı olmadı. Diğer nötrlemeler de toplu sayımlarda yer alır.

## Sonuçtan sonra incelenen güven çıkışı

Ana kayıtlar kilitlendikten sonra her ayırıcı yanıt için hesaplanmış güven çıkışını, yalnızca değerlendirme sırasında kaynak rolüne göre grupladık. Değişimden sonraki ortalamalar aşağıdadır. Bunlar nöron çıkışlarıdır, kalibre edilmiş doğruluk olasılığı olarak değerlendirilmemelidir.

| Sonradan gözlenen yol | Devir A | Devir B | Eski yol ters A | Eski yol ters B |
|---|---:|---:|---:|---:|
| Yeni açık yol | 0,860 | 0,855 | 0,712 | 0,698 |
| Önceki açık yol | 0,283 | 0,238 | 0,932 | 0,930 |
| Diğer kopya | 0,137 | 0,126 | 0,256 | 0,247 |

Sıradan devirde ağ, yeni açılan kaynağa yüksek değer verdi. Eski kaynağın yanlış işareti özellikle ters ürettiği koşulda en yüksek çıkış o kaynağa geçti. Ayrışma, doğruluğa dair yeterli kanıt sunmuyor. [Tanı](TANI.json) tek başına bir nedensellik testi değildir. Sonuçlar görüldükten sonra ağ veya seçim değiştirilmedi.

## Yerel tekrar

Bu klasörde hızlı kayıt denetimi yalnız Python gerektirir.

```sh
python3 -B dogrula.py
```

Tam tekrar için [T170 yerel önkoşullarını](../../../README.md#t170) sağlayın. QHM_T170 ortam değişkenini t170.py dosyasının bulunduğu klasöre ayarlayın. Python 3.12.16, NumPy 2.3.5 ve SciPy 1.17.0 ile denendi. QHM 113 aktarım üreticisinin bu sınamaya uyarlanmış kopyası bu pakettedir. Eski QHM 113 dizinine ihtiyaç yoktur.

```sh
python3 -B dogrula.py --akis
python3 -B deney.py sec
python3 -B deney.py sinama
python3 -B tani.py
```

Betikler mevcut ölçümlerin üzerine yazmadan tekrarı denetler. Kaynak ve sayısal kütüphane farklılıkları tam eşleşmeyi etkileyebilir. Ham gözlemler, öğrenilmiş katsayılar ve eski AVUL arşivi ekin dışında tutuldu. Deney, dış dünya veya canlı cihaz başarısı göstermez.

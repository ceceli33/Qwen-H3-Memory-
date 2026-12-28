# QHM 81–90 · Hangi bağlantı yeniden öğrenmeli?

28 Aralık 2026 · Bağımsız C11 CPU araştırması · 96 ana dünya, 16 ve 64 grup, 7 ortam, 13 yöntem · 104.832 ana kayıt · 64 yeni kontrol dünyası

**En değerli sonuç, aramanın doğru yerde ve doğru zamanda yapılması.** 64 gruplu ağda aynı arama sayısını farklı gruplara dağıtmak yerine kimin arayacağını kendi sonuçlarına bırakmak, eş değişip geri döndüğünde doğruluğu %83,96’dan %88,31’e taşıdı. Bir yedek bağlantı da korunduğunda doğruluk %90,08 oldu.

**Her grubun kendi kararını vermesi yararlıydı. Her grubun bu kararı vermek için ayrı eğitim almasının ek getirisi gösterilemedi.** Yalnızca dört ön bağlantısı bulunan, bağ başına ayrı puan tutan gruplar kullandık. Bu çalışma gerçek model ağırlığı veya QHM ana ağı üzerinde çalışmadı. QHM 80’in dört çıkışına karşılık bu deneyde her grup her tur bir ikili cevap veriyor. Doğruluk yüzdeleri iki seri arasında doğrudan karşılaştırılamaz.

## 1. Ağ ihtiyacını kendisi öğrenebildi mi?

Her gruba geçmiş deneylerinde bağlantıyı korumanın ve alternatif aramanın kaç doğru cevap getirdiğini ölçme fırsatı verdik. 96 küçük denemeden hangi uzunlukta bir geçmişi okuyacağına ve başarı ne kadar düştüğünde uyanacağına karar verdi. Gruba ölçüm sırasında arıza anı veya doğru eş verilmedi. Eğitim önce ayrı bir simülasyonda yapıldı. Aday geçmiş uzunluklarını, 16 turda bir kontrolü ve doğru yanıtın ödül olduğunu biz belirledik.

Önemli bir tasarım hatası pilotta ortaya çıktı. Bir anlık başarısızlığa göre eğitim, aynı denetim uzun süre tekrarlandığında gereğinden çok alarm üretti. Eğitim sırasında 512 tur içinde bir kez bile alarm çıkıp çıkmayacağını hesaba kattık. 64 gruplu sabit ortamda tek bakışlı sürüm zamanın %15,83’ünü aramada geçirirken yeni sürümde oran %0,26 oldu.

| 64 grup, tüm ağ | Eski kısa kural | Öğrenilen kural | Kısa kuralda arama | Öğrenilende arama |
|---|---:|---:|---:|---:|
| Sabit | %93,90 | %93,90 | %0,26 | %0,26 |
| Zayıf ama geçerli | %85,75 | %86,69 | %10,02 | %5,15 |
| 40 turluk geçici gürültü | %92,41 | %93,55 | %3,40 | %0,29 |
| Eş değişti ve geri döndü | %91,02 | %90,08 | %6,03 | %5,99 |
| Üçüncü eş geldi | %88,42 | %87,60 | %10,88 | %10,50 |
| Göndericinin algılayıcısı değişti | %91,03 | %90,06 | %6,03 | %6,04 |
| Faydalı sinyal kayboldu | %82,95 | %82,93 | %17,23 | %16,25 |

**Daha uzun iz, geçici yanıltmayı süzdü ama gerçek değişime tepkiyi geciktirdi.** Öğrenilen kural eş değişip döndüğünde iki kümede sırasıyla −0,94 ve −0,92 puan geride. Yaklaşık %95 eşli aralıklar −1,02 ile −0,86 ve −0,99 ile −0,85. Kısa kural son 16 isabette 8’in altını sınar. Kontrol sıklığı ve yedek kullanımı iki kolda aynıdır. Kaybolan sinyalde etkilenen dörtte birin isabeti şans düzeyindedir. Tüm ağ ortalaması bu başarısızlığı gizleyebilir.

## 2. Hangi gruplar uyanmalı?

Ağın rastgele seçilen dörtte birinde komşu değişip sonra geri geldi. Her grup tur başına bir soru sordu. Uyandırma, normal sorusunu yeni adayları değerlendirmek için kullanmak anlamına gelir. Her düğüm yanıt vermeyi sürdürür.

| Yöntem | 64 grup doğruluğu | Aramadaki grup-turlar |
|---|---:|---:|
| İlk öğrenileni dondur | %86,81 | %0 |
| Bir alarmda tüm ağı uyandır | %68,20 | %64,39 |
| Soruyla birlikte karşı tarafın aramasını da aç | %87,35 | %13,18 |
| Yalnız kendi ihtiyacına göre, tek yedekle | %90,08 | %5,99 |
| Yedeksiz, kendi arama zamanını seç | %88,31 | %10,27 |
| Yedeksiz, başkasının arama zamanını kullan | %83,96 | %10,27 |

Toplu alarm kasıtlı olarak sert bir kontrol. **En adil karşılaştırma son iki satırdır.** Arama turları tek tek aynı sayıda ve aynı anda, farklı gruplarda gerçekleşti. Fark iki kümede +4,30 ve +4,40 puan. Yaklaşık %95 aralıklar +4,11 ile +4,49 ve +4,19 ile +4,62. 16 gruplu ağda da yön aynı. Yerel yedekli yöntem 16 grupta %90,06, toplu yöntem %76,08 verdi. Bu iki boydan daha büyük ağların davranışına dair kesin sonuç çıkarılamaz.

64 grupta sağlam kalanların arama oranı yerel yöntemde %0,28, karşı tarafı da uyandırınca %9,49, toplu alarmda %65,47 oldu. Sadece hasarlı grupların uyanması garanti edilmedi. Sağlam gruplar gereksiz aramaya çok daha az zaman ayırdı.

## 3. Eski beceri ve geri dönüş

Yeni bağlantı seçilince öncekini tek bir yedekte tuttuk. Alarmda güncel ve eski bağlantı sırayla 16’şar cevap verdi. Eski üstünse yeniden etkinleşti. Aksi halde yeni arama başladı.

| Etkilenen 16 grup, eski eş geri gelince | İlk 128 tur | 512 turluk dönüş |
|---|---:|---:|
| Yedek yok | %51,02 | %66,15 |
| Doğru eski komşu, yanlış algılayıcı | %50,38 | %58,91 |
| Gerçek eski bağlantı | %60,81 | %83,93 |

Yedeksiz yönteme göre ilk 128 turun farkı iki kümede +9,81 ve +9,76 puan. Ancak üçüncü, hiç görülmemiş bir eş geldiğinde son evrede yedekli yöntem %59,13, yedeksiz %66,09 verdi. Saklanan seçeneğin uygunluğunu sınamak zaman alıyor. İlişkinin gerçekten geri geldiği durumda bile kısa sabit alarmın yedekli hali %88,51 ile daha hızlı toparlandı.

Ayrı koruma tanısında aynı 56 bayt ve altı aday puanlaması ile eski kuralın geri geldiği ilk 128 turda isabet %51,42’den %70,60’a yükseldi. Geçici yanıltıcı dönüşte ve üçüncü kuralda toplam kayıp vardı. KORUMA90.md sonuçları ana ağ oranlarıyla toplanmamalı.

## 4. Sadece bir tarafı onarmak mümkün mü?

Sadece göndericinin algılayıcısı değiştiğinde önce o komşunun dört algılayıcısını sınamak, 64 grupta doğruluğu %90,06’dan %91,52’ye yükseltti. Arama oranı %6,04’ten %2,21’e indi. Komşunun kendisi değişip geri geldiğinde aynı öncelik doğruluğu %90,08’den %86,48’e düşürdü ve aramayı %8,41’e çıkardı. Tek bir onarım sırası her durumda iyi sonuç vermedi.

Kırmızı takım aynı yerel hata dizisini üreten iki arıza kurdu. Pasif seçim doğru ucu %50 buldu. Dört yolun 64 tur yoklanması güçlü tek uç hasarında %95,92 isabet sağladı. Aynı yöntem saf gürültüde %61,43 gereksiz değişim yaptı. Ayrıca bütün müdahalelerin aynı sonuçları verdiği ikizlerde başarılı onarım bile sebebi ispatlamıyor. Ayrıntılar RED90.md içinde.

### Uzak bağlantılar

Ana ağda iki yakın ve iki uzak doğrudan komşu başlangıçta verildi. 85. oturumun bağımsız tanısında bir alıcı yalnız yerel tercihlerle altı adım ilerleyen yollar aradı. 64 düğümde yararlı uzak eş geri gelince 12 bitlik yolun yedekte tutulması ilk doğru kullanımı ortalama 58,61 turdan 13,18 tura indirdi. Doğruluk %89,23’ten %92,57’ye çıktı. Yeni bir kaynakta sonuç −0,199 puandı. Merkezi tarama yapılmadı fakat üç evrede ortalama 63,27 farklı uca ulaşıldı. Bu, tüm eşleri hiç yoklamadan bulunan bir çözüm veya tam birleşik çok adımlı ağ kanıtı değildir.

## 5. Daha ucuz ortak kural kontrolü

Ana ölçümlerde 6.144 ayrı öğrenicinin 6.108’i 64 gözlem seçti. En sık seçim 64 gözlemde 33’ten az doğruysa alarm vermekti. Bunu herkese vermenin sonucunu görmek için 64 yeni dünyada ayrı bir deney yaptık. Eşik ana sonuçlardan seçildi, yeni kontrol dünyalarına bakılarak ayarlanmadı.

| Ortam | Kişisel eğitim | Ortak 64/33 | Kısa 16/8 |
|---|---:|---:|---:|
| Zayıf ilişki | %86,73 | %86,79 | %85,78 |
| Geçici parazit | %93,56 | %93,57 | %92,41 |
| Eş değişimi ve dönüşü | %90,11 | %90,16 | %91,07 |
| Üçüncü eş | %87,65 | %87,66 | %88,46 |

Yedi ortamda kişisel eğitim ile ortak 64/33 arasındaki en büyük mutlak fark 0,060 puandan küçük. Başka bir grubun öğrenilmiş eşiğini vermek de büyük fark oluşturmadı. Bu bir eşdeğerlik ispatı değildir. Gruplar aynı türden geçmiş deneylerle eğitildiği için farklı ihtiyaçlara göre uzmanlaşmanın getirisi bu tasarımda sınırlı olabilir. **En ekonomik aday, ortak bir karar kuralını her grupta kendi yerel geçmişiyle çalıştırmak.** Ortak eğitimin maliyeti bir defa ödenir. Ölçüm sürücüsü kişisel kolla karşılaştırabilmek için ön deneyleri yine üretir.

## Maliyet ve güvenilirlik

- Düğüm başına ayrılan kalıcı durum 52 bayt, 64 grup için 3.328 bayt. Dört komşu ve dört gönderici tablosu dahil. Yığın, geçici durum, deneme verileri ve çalışma süreci dahil değil. Tüm ana yöntemlerde aynı alan ayrıldı. QHM 80’in 27 baytlık dondurulmuş işleviyle aynı görev değildir.
- Doğrudan 64 grup koşusunda yerel yedekli sürüm grup ve tur başına 12,35 ve 14,05 ns, toplu alarm 11,07 ve 12,27 ns kullandı. Yerel tekrar da süre üstünlüğü göstermedi. Yerel yöntem daha az arama yaptı fakat tüm gruplar her tur mesajlaştı. İşlemci zamanı ve enerji tasarrufu gösterilmedi.
- Ön deneylerin doğrudan ölçümü yaklaşık 370 ve 430 mikrosaniye/grup. Deney üretimi ve üç aday kuralın hesaplanması dahil. Kısa kullanımlarda bu maliyet göz ardı edilemez.
- Önceki adaylar geliştirme dünyalarında sınandı. 48’er başlangıçlı iki ana küme ve ortak kural için ayrı 64 dünya kullanıldı. Aralıklar yaklaşık ve çoklu karşılaştırma düzeltmesi yok. Aynı dünyadaki düğümler bağımsız örnek sayılmadı.
- Ana tablolarda 182 boyut, senaryo ve yöntem birleşimi için karar sırası denetlendi. İki yeni başlangıçta UBSan ile sonuçlar aynı. Defter H seçeneğiyle yerel CPU’da çalıştırıldı. İki kaydın ana ve ek deneylerinde süre dışındaki ham sonuçlar aynı. GPU ya da gerçek Colab oturumu kullanılmadı.

## Sonraki bilimsel soru

Bir grup kısa ve uzun geçmişi ne zaman kullanacağını, tüm ağı uyandırmadan ve her grup için pahalı bir eğitim yapmadan belirleyebilir mi? Önerilen yeni sınama, birbirinden farklı hızlarda değişen grupları aynı ağda tutmak, küçük bir yoklama ile önce hangi ucu sınayacağını seçmek, üçüncü eşin gelişini gerçek geri dönüşten ayırmak ve gereksiz mesajları gerçekten durdurup süreyi ölçmektir.

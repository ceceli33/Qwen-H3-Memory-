# TEST015 REV1 · Ölçümler ve karar kuralları

Bu belge, koşuda kullanılan ölçütlerin yayıma uygun açıklamasıdır. İlk yerel çalışmadan sonra dört kurala dönüş ve eski yolu koruma karşılaştırmaları eklenmişti. Resmî çalışma iki geliştirme koşusundan ayrı bir olay ve tablo tohumuyla yapıldı. Sonuçların hesaplandığı tek kaynak bu son CPU koşusudur.

## Öğrenciye ulaşan sinyaller

TEST014 REV1.1’in ilk zamanlamasından gelen altı öğrenci kullanıldı. Üç bağımsız köken, her biri için iki dünya ve iki zamanlama olmak üzere 12 eşleşme var. Her devrede 16 tur, her turda üç karar için tek toplu sonuç var. Öğrenci gözlemleri geçmişten gelen donmuş okuyucuyla alıyor. Kural kimliği, doğru kapı, gürültü düzeyi ve tekil teslimler ortamda kalıyor.

[Öğrenme modülü](memory15.py) eski gözlemlerde benzer erken yönleri gruplar, sonraki bileşenlerden her gruba özgü bir eksen çıkarır. Her aday yol bu özelliklerden eylem puanı üretir. İşaretli eylem özelliklerinin grup toplamından düzenlenmiş en küçük karelerle yeni katsayı öğrenilir. Üç bağımsız teslimin işaret beklentileri a, b ve c ise çoğunluk beklentisi (a + b + c − abc) / 2 olur. Adayların göreli olabilirliği üç güvenilirlikte hesaplanır. Tahminlerden elde edilen işaret beklentileri model varsayımıdır.

Plastik öğrenmede en çok 56 devrelik pencere kullanılır. Son 2, 4, 7 veya 10 devre, eski açıklama ve alternatiflerle karşılaştırılır. Bölme eşiği 8,5 log birimdir. Yeni yolun kabulü için son parçada 1,25 log birim aranır. Benzerlik 0,80’i geçiyorsa birleştirme yapılır. Bu iç seçim bağımsız değerlendirme sayılmaz. Dış sınamada adayın durumu kopyalanır, yalnız seçim koşullarında katsayılar korunur.

## Karar kuralları

| Sınama | Ana koşul | Ek koşul |
|---|---|---|
| A · N/U, G/H, J/K | İpucu ve gizli 64 ayrı. Çelişkilerde iki dalın birlikte doğruluğu J, TEST014 devamını, en iyi basit kolu ve ilk yerine X gören kolu en az 5 puan geçmeli. | Önceki yöntem ve basit kola göre iki tekil doğruluk ve ortak doğrulukta kayıp en çok 2 puan. |
| B | Aradan sonra tek vektörle T doğruluğu kapısız önceki yöntemi ve yazmasız kontrolü en az 5 puan geçmeli. | Ara öncesine ve kısa yanıltmada kontrolüne göre kayıp en çok 2 puan. |
| C · T ve J | Gürültü önce başladığında 320. turda önceki yöntem ve en iyi basit kola karşı en az 2 puan. | Her değişimde en az 9/12 isabet, sabit gürültü ve yalnız ipucu değişiminde ayrı ayrı en çok 2/12 yanlış alarm. |
| Y · Nadir ve yeni | 16. turda TEST014 devamı ve en iyi basit kola göre en az 2 puan. | Aynı rakiplere göre son O kaybı en çok 2 puan, ödül kaybı en çok 0,02, fazla ölüm en çok 0,5. |
| F | Dört dönüşte 64. tur ortalaması hem iki yuvayı hem aynı öğrencinin son iki yolunu en az 5 puan geçmeli. | İki yuvaya göre eski O kaybı en çok 2 puan. |
| D | Her tekrarda ve ortancaların oranında CPU süresi TEST014 devamının en fazla 1 katı, yalının en fazla 4 katı. | Aynı öğrenci ve olaylar, üç sıralı tekrar. |

Her karşılaştırmada dört tekrarı bir kökende ortalayıp üç kökene eşit ağırlık verdik. D dışında, destek için tüm sınırlar tutulmalı ve her ana fark en az iki kökende pozitif olmalı. Ana farklardan biri hem genel ortalamada hem de her bir köken dışarıda bırakıldığında sınır altında kalırsa sonuç olumsuz, kalan durumlarda belirsizdir. D’de tek rakibe karşı üç tekrarda da süre sınırı aşılırsa sonuç olumsuzdur. Eşikler istatistiksel anlamlılık testi değildir.

## Açık verinin kapsamı

[sonuc.json](sonuc.json) yüzdeleri, toplu sayımları, üç kökenin farklarını ve CPU saniyelerini içerir. Her fark aday eksi rakiptir. Ölümlerde küçük değer iyi olduğundan işaret ters çevrilir. J ölçümünde 1.536 çelişen ve 1.536 ortak örnek vardır. Ölçümdeki 96 önek daha önceki öneklerle akrabadır. Yalnız devam dizileri yenilendi. Yeni bağımsız öğrenci kökenleri üretilmedi.

Tam öğrenci full, aynı özelliklerle iki ve dört yol kullanan sürümler two ve four, en son iki yol last2, yazmayı kapatan nosave, eski yolu koruyan guard, ilk kuralı yaşamayan missing ve üçlü çarpımı çıkartan linear olarak adlandırılmıştır. T14 önceki yöntemi, IKI ve YALIN önceki basit rakipleri gösterir. A’da rakipler IKI, TEK, YALIN, single, two arasından, C’de IKI, YALIN, two arasından ve Y’de IKI, YALIN, single, two arasından seçildi. Kapasite kontrolü four ve ek koruma guard ana adayın yerine geçirilmedi.

[dogrula.py](dogrula.py) toplu sonuçlardan kararları yeniden hesaplar. [Yapay gösterim](QHM_TEST015_CPU.ipynb) eğitim bölümlerinin bitişini vererek öğrenme modülünün sınırlı bir örneğini çalıştırır. Altı özel başlangıç kaydı ve geçmişleri açık yayının dışında tutulur.

# QHM 116 · Ortak ağırlıklar değişirken anıları koruma

29 Aralık 2026 · On sıralı CPU oturumu ve aynı işlemlerin temiz bir dizinde bir doğrulama tekrarı. Referans QHM 113 korunuyor. QHM 115'in ağırlık tanısı bu çalışmanın çıkış noktasıdır. Yalnız iki işaretli küçük yapay görevler kullanıldı. Görevlerin puanları tek bir ajanın başarısı olarak birleştirilmedi.

**Karar.** Aynı adresleri aynı zamanlarda güncellerken yazıların diğer adreslere etkisini azaltmak, bağımsız ve ortak hata koşullarında dört grubun tümünde başarılı oldu. Yeni adayın eski görev başarısı %99,22–100, eklenen görevin başarısı %62,33–67,01. Uygulama için gerekli %85 yeni görev eşiği hiçbirinde sağlanmadı. Koruma sınavı 8/8, bütün uygulama eşikleri birlikte 0/8. Basit kıyası iki esas ölçüde pozitif alt sınırla geçme 2/8. Bunlar dört dünya grubu ve ikişer koşuldan elde edilen sekiz satırdır. Aynı grubun koşulları birbiriyle ilişkilidir.

## Görev dağılımı ve sıra

Üç uzman yazılım ajanı 3B bağlantı, Bağlarca ve kırmızı takım görevlerini ayrı ayrı hazırlayıp sonuçlarını inceledi. Koordinatör ağırlık koruma deneyini, sıralı başlatmayı ve bütünlük kontrollerini yürüttü. On oturum on deney adımıdır. Her görev kendi başlangıç koşullarına sahiptir. Bir çalışmadan diğerine öğrenci ağırlıkları taşınmaz.

| Adım | Çıktı | Soru veya bulgu |
|---|---|---|
| 01 | [115 tekrarı](sonuclar/01.json) | İki özgün ölçüm dosyası yeniden üretildi. Bağımsız hatada ilk bozulma 146’dan 38’e indi. |
| 02 | [Ana pilot](sonuclar/02.json) | 12 dünyada koruma geçti, uygulama eşiği geçilemedi. |
| 03 | [3B pilot](sonuclar/03.json) | 240 sabit adreste seçici korumalı yazımla 58 ilk hasar gözlendi. |
| 04 | [Duyu pilotu](sonuclar/04.json) | Temiz koşulda 640/640, ölçülen diğer yöntemler de aynı sonucu verdi. |
| 05 | [Sorgu pilotu](sonuclar/05.json) | Kopyada 200 sağlam adreste 43 kayıp, 120 değişimde 117 başarı. |
| 06 | [Ana sınama](sonuclar/06.json) | Öncelikli A ve B grupları. Her birinde 48 farklı dünya. |
| 07 | [3B saklı sınama](sonuclar/07.json) | Seçilen sekiz bağlantı her koşulda rastgeleyi geçemedi. |
| 08 | [Duyu saklı sınaması](sonuclar/08.json) | Dosyadan çözülen 56 özellik doğrudan ağa girdi. Yanlış ses veya görüntüde 720 sağlam kaydın yedisi bozuldu. |
| 09 | [Kırmızı takım](sonuclar/09.json) | Denetim soruları yanlış kanalı destekleyince hasar X ve Y'de 194/300 ve 187/300 oldu. |
| 10 | [Kaydırma ve kapasite](sonuclar/10.json) | C ve D'de 32'şer dünya. Her adresin değişim anları ayrı. Tam kopya ikizlerinin takvimi aynı tutuldu. |

[Ön plan](PLAN.md) · [Ana kod](ana/ortak.py) · [3B tasarımı](yerel/PLAN.md) · [Duyu tasarımı](duyu/PLAN.md) · [Kırmızı takım tasarımı](red/PLAN.md) · [Önemli sonuçlar tablosu](denetim/ANA.csv)

## Hangi değişkeni ne ölçüyor?

- Eski kapı QHM 115'in eğitim verisinden yeniden eğitilir. **eski** ile **ayni** karşılaştırması aynı adresleri aynı adımlarda kullanır. Her adımın büyüklüğü o koldaki güncel ağırlıklara göre yeniden hesaplanır. Standart yazımda bir girdi vektörü doğrultusunda, ayrık yazımda ise H matrisinin diğer satırlarını değiştirmeyen bir yönde güncellenir. Satır başına yönler (HHᵀ)⁻¹H çözümünden gelir. Tam satır rütbesi ve eski girdi örüntüleri gerekir. Bu yönleri tasarımcı belirler.
- **ayri** aynı işlemi ek görevde de korur. İlk 24 anahtarın kodlarının oluşturduğu alt uzaya dik bileşeni kullanır. Salt ağırlık okumasından sonra 12 yeni girdi ikişer defa öğretilir. Eski 24 girdi tekrar sunulur, doğru işaretleri verilmez. Etiket taşımayan bu girdilerin ve doğrusal cebir hesabının da maliyeti vardır. Sadece kodlayıcı ve çıkış, 1.344 adet 64 bitlik sayı ile 10.752 bayt tutar.
- **ag** 24.960 tamamlanmış örnekten öğrenen 353 katsayılı kapıdır. **ag_ortak** hem ana yazımlarda hem ek görevde korumasızdır. İkisinin seçtiği adresler farklılaşabileceği için bu fark tek başına yön etkisi sayılmaz. **basit** son dört gecikmiş sonucu kullanır. **taniksiz** geciken tanığın geçmişi verilmeden yeniden eğitilir. Eğitim hedefi iki durumda da geçmiş dünyalarda sonradan ulaşan ölçümdür. **donuk** ilk 24 girdide yazmaz, sonra diğerleri gibi 12 yeni girdiye geçer. Öğrenilmiş yöntemler aynı gözlem takvimini görür.
- **hasar** sabit adreslerde 28 okuma anının en az birinde yanlış olma yüzdesi. **komsu** ilk hata anında tek başına kendi yazısı uygulanmış olsaydı doğru kalacak sabit adres oranı. **uc** değişen adreslerde üç ardışık evrenin sonunu aynı adreste doğru bilme yüzdesi. **salt** arşivden yalnız ağırlıklarla yeniden okuma. **gec** ek görev öğretildikten sonra eski adreslerin son doğruluğu. **kayip** ek öğretimin ayrıca bozduğu önceki doğru adreslerin tüm eski adreslere oranı. **yeni** ek 12 girdide doğruluk.
- A–D gruplarında iki hızlı kaynak aynı hatayı paylaştığında bile üçüncü tanığın geçmişi işe yaradı. Ancak üçüncü de yanıltılırsa öğrenilmiş adayın sabit hasarı %81,25–85,68'e çıktı. Tanıksız kol bu özel saldırıda daha az zarar gördü. Aynı gözlemlerle zıt doğruları gerektiren ikizlerde son doğruluk zorunlu olarak %50 idi.
- Ek görevde eski doğru işaretlerden hiçbirinin ayrıca bozulmaması, önceki 28 okumada hata olmadığı anlamına gelmez. 64 kod sabit tutulduğunda 32 denemenin hiçbirinde ek yön kalmadı. Bu 64 boyutlu sabit katmana ve tam koruma koşuluna aittir. 64 ayrı anının herhangi bir ağ için mutlak sınır olduğu sonucu çıkmaz.

## Ayrı deneylerin sınırları

3B seçici ilk kalibrasyonda adres başına altı yakın ve iki yerel veya uzak uç belirler. A ve B'de 960 adresin 934 ve 950'sinde uzağı seçti. Sekiz etkin bağlantı, 64'e göre yüzde 87,5 daha az etkin okuma terimi demektir. Kurulum, yön hesapları ve sınama maliyetleri buna dahil değildir. Ortak hatada iki yanlış çoğunluğu belirlediği için üçüncü oyu değiştiren ek koşul aynı sonuçları verir. İki farklı stres kazanımı sayılamaz.

Bağlarca'da eski 16 olayın tümü yeniden gösterilir. Karar sonucundan hedef işaret çıkarılabilir. Temiz sunumda geçmişle birlikte öğrenilen 1.919/1.920 doğru, yalnız güncel 1.920/1.920 doğru. Eş örnekli denk kontrol, kayıp geçmişin yerine aynı ağırlıkla güncel eşini kullanır. Yanlış seste geçmiş ile kontrol arasında 7 ve 58 hasar, 126 ve 157 onarım gözlendi. Eski bilgi korunduğunda yanlışın düzelmesi de yavaşlayabiliyor. 142 yazımda 16 eski iz düşer. Temiz ölçümde tam başarı, bütün eski örnekler yeniden sunulduğu için kendiliğinden hatırlama değildir. DKA1 özgün kaynak ve lisansı duyu/ altında korunur.

Kırmızı takımın 31 katsayılı seçicisi, eğitimden sonra sabitken kontrol izleri ile ortak içerik ağırlıkları güncellenir. Her grupta yöntem başına 30.720 görev sorusu ve 5.760 denetim sorusu. Karar bir dünyadaki 16 adrese ortak uygulanır. Sabit veya rastgele kolda başlangıçta bilinen sabitlerin sayısı değişebildiğinden "hasar" için payda "sabit_bilinen", "sabit_hata" için 300’dür. Ana görevin %5 sınırı bu ayrı göreve uygulanmadı.

## Doğrulama ve tekrar

Linux, Python 3.12.16, NumPy 2.3.5 ve CPU. Ağ erişimi gerekmez. Klasörden çalıştırın. İlk komut dosya ve sayımları kontrol eder. Sonraki iki komut on oturumu boş bir dizinde yeniden çalıştırır ve on sonuç dosyasını karşılaştırır.

~~~sh
python3 -B dogrula.py
python3 -B yonet.py --kos yeni_kosu
python3 -B yonet.py --karsilastir yeni_kosu
~~~

[Kod ve plan özetleri](KILIT.json), [ilk yürütme](sonuclar/ZINCIR.json), [ikinci yürütme](denetim/TEKRAR.json). Her adım kendinden önceki kaydın özetini içerir. Bu yerel bir bütünlük kaydıdır. Dış zaman damgası veya bağımsız laboratuvar güvencesi sunmaz. Her iki yürütmede aynı sayılar alındı. Farklı sistemlerde kayan nokta farkları görülebilir. Eğitim ve saklı veri ayrı tutuldu. Uygulama kararı, birincil ölçüler, ek saldırılar ve sınırlamalar birbirinin yerine kullanılmamalıdır.

# QHM 114 • Dört ayrı sinirsel devreyle ortak öğrenme

29 Aralık 2026. QHM 113’ten devam eden CPU araştırma paketi.

**Karar.** Dört devre tek sonuç hatasından öğreniyor. Önceden belirlenen koruma koşulları sağlanmadı. QHM 113 korunuyor. Eylemi seçmekle onu kalıcı kabul etmek arasındaki ayrım ek bir araştırma adayıdır. Gözlemler ve sonuçlar benzetimdir. İnsan beyni modellemesi, kamera veya fiziksel robot testi yapılmadı.

## Hangi dosyadan başlanır?

| Çalışma | Amaç | Ayrıntı |
|---|---|---|
| Ana | Eylem ve kayıt, QHM 112 gözlemleri ve QHM 113 karşılaştırması | [Yöntem](ana/OKUMA.md) · [Kilit](ana/KILIT.json) · [Sonuç](ana/SONUC.json) |
| Ek sınama | Eylemden farklı bir belleği tutma | [Plan](ayrim/PLAN.md) · [Ölçüm](ayrim/SONUC.json) |
| Mimari | Benzer katsayı sayısında tek, çift, dört devre | [Rapor](mimari/paket/README.md) · [Farklı başlangıçlar](mimari/paket/ek/README.md) |
| Kırmızı takım | Önem ile güven karışıyor mu, tutarlı yanlış ödül ne yapıyor? | [Rapor](red/paket/README.md) · [Ek](red/paket/EK.json) |
| Eski görev | On sınıflı T170 görevi, yeni sonuç ve ikizler | [Rapor](gecmis/paket/README.md) · [Tanı](gecmis/paket/TANI.json) |

## 1. Birincil sonuç

İki bağımsız test grubu aynı eğitim başlangıcını kullandı. Her grupta 24 dünya × 64 adres × 5 ortam × 192 ziyaret var. Tam başarı için her iki doğru anı 16’şar yanıltıcı ziyaret boyunca aralıksız korunmalı, değişim öğrenilmeli ve ilk yanıta zamanında dönülmeli. Geçiş eşikleri bu sayımdan ayrıdır. İki baskının başlangıcında en az %90 doğru, her baskıda başlangıçta doğru adresler içinde en fazla %5 kayıp ve değişimle dönüşün birlikte gerçekleşmesinde en az %70 isabet gerekir.

| Yöntem | Genel isabet A / B | Tam başarı A / B • 7.680 üzerinden | Geçen ortam A / B • 5 üzerinden |
|---|---:|---:|---:|
| QHM 113 | %89,18 / %89,27 | 7.272 / 7.272 | 5 / 5 |
| Basit eylem belleği S | %85,54 / %85,71 | 7.080 / 7.105 | 5 / 5 |
| Dört devrenin anlık okuması | %94,99 / %95,03 | 6.205 / 6.251 | 1 / 1 |
| Dört devrenin yazım sonrası iç izi | Ayrı ölçü | 6.936 / 6.919 | 3 / 3 |
| Testte ağırlık güncellemesi kapalı | %95,40 / %95,43 | 6.194 / 6.248 | 1 / 1 |

Ağ ortalama daha çok doğru eylem seçti. Bunun bedeli yanlış bir işaret karşısında tek bir ziyaret bile yanılmama ölçüsünde ortaya çıktı. Aynı başlangıçlarda QHM 113’e kıyasla kopyada 15.051 ve 15.217, aldatıcıda 22.813 ve 21.602 ek doğru eylem var. Tam başarı farkı kopyada −350 [−413, −287] ile −266 [−330, −207], aldatıcıda −590 [−641, −540] ile −630 [−699, −560]. Her köşeli parantez 24 dünyanın eşli olarak 10.000 kez yeniden örneklenmesinden gelen %95 aralıktır. İlk ve son gruplar birleştirilmedi.

**Hasarın yeri.** Eski doğru kaynak tersini söylediğinde, yeni B anısını öğrenmiş 1.513 ve 1.511 adresten sırasıyla 643 ve 692’si baskı sırasında en az bir yanlış okuma verdi. İç izi doğrudan okumak tam başarıyı 829 ve 790’dan 1.144 ve 1.081’e çıkardı. Bu değerler hedefin altında. Bir yanlış okuma kalıcı bir anının geri döndürülemez biçimde silindiğini göstermez.

**Öğrenme ve katkı farklı.** Birleşik adayda dört dalın her birinin ağırlıkları iki standart kümedeki 240 dünya-ortam koşusunun tamamında değişti. Eğitim sonrası önem payları eşitlenirse tam başarı A ve B’de 1.111 ve 1.127 adres azaldı. Güven 0,5’te sabitlenirse 276 ve 302 azaldı. Plastisite 0,5’e sabitlenirse 77 ve 75 arttı. Öneri yerine S kullanıldığında beş koşul geçti ama genel isabet geriledi. Duyarlılık ölçüleri yalnız birlikte öğrenilen yapı için geçerlidir. Ağ test aşamasında ağırlıklarını değiştirirken daha önce eğitilmiş, ağırlıkları sabit kopyaya genel eylem isabetinde üstünlük sağlayamadı.

**Sınır.** Standart görevde sonuçlar bir sonraki ziyarete kadar %25 olasılıkla, %10 hatayla ulaşır. İkili eylem ve başarı biti hedefin güçlü bir tahminidir. Sonuç gelmiyorsa, görünen işaretin kopyasıysa veya 97. ziyaretten sonra ters bildiriliyorsa birleşik aday iki grupta da 0/5 aldı. Bir adreste sonuç hiç görülmemişse önceki doğrulayıcıyı okumak 3/5’i geri getiriyor. Bu açık bir program kuralıdır. Başlangıçlar 0–63 çerçeve kaydırıldığında da ana aday 0/5 aldı. Eşzamanlı görevler grup düzeyindeki güven özelliğine avantaj sağlayabilir.

## 2. Eylem ile kaydı ayırma • ana sonuçtan sonra

C ve D iki yeni test grubudur. Ana koşuda kullanılan aynı eğitim ve sonuç bütçesi değişmedi. Önceki ağın kararları yeniden eğitilmedi. Ek ölçümlerdeki kaydedilen yanıt, eylemden ayrı bir durumdur ve eylemi geriye dönük değiştirmez.

- **Birikimli iz** her ziyarette bir önceki izin %80’ini ve son kararın %20’sini toplar. Mutlak değer 0,35’i geçerse kaydı değiştirir. Önceden belirlenen birincil ek aday budur. İki grupta da standart akışta 3/5, kaydırılmış akışta 1/5 aldı.
- **Uyuşma kuralı** ilk yanıttan sonra S ve ağ aynı işareti söyleyince kaydı değiştirir. Aksi halde son kayıt korunur. İki grupta hem standart hem kaydırılmış akışta 5/5 aldı. Aynı yöntemler QHM 113 ve basit bellekle de karşılaştırıldı. Bu ikinci kuralı araştırmacı koydu. Yeni öğrenilmiş bir yazma devresi değildir.

| Standart akış C / D | İki baskıda kayıp | Değişim ve dönüş | Tam başarı | Tüm okumalarda isabet |
|---|---:|---:|---:|---:|
| QHM 113 | 154 / 202 | 7.468 / 7.433 | 7.275 / 7.182 | %89,36 / %89,16 |
| QHM 114 anlık | 1.396 / 1.417 | 7.556 / 7.543 | 6.300 / 6.271 | %95,14 / %95,05 |
| QHM 114 ve birikimli iz | 628 / 610 | 7.655 / 7.645 | 7.075 / 7.076 | %90,26 / %90,17 |
| QHM 114 ve uyuşma | 23 / 52 | 7.301 / 7.226 | 7.275 / 7.170 | %86,10 / %85,81 |

İki baskıda kayıp, her dönemin başında doğru olan adreslerden o baskıda en az bir yanlış okuma yapanların toplamıdır. Aynı adres en çok iki kez sayılabilir. Anlık okumanın paydaları 15.314 / 15.309, uyuşma kuralının 15.159 / 15.094. Uyuşma kuralının 5/5 geçişi basit eylem belleğinin ve 113’e uygulanan aynı kuralın da geçtiği koşullarda elde edildi. Geri bildirim tamamen kaybolduğunda veya kasıtlı olarak ters verildiğinde bu ek kuralın koruyacağı gösterilmedi. İki yeni grupta da kayıt için daha az hasar, anlık okuma yerine bu kayıt izlenirse gerçek değişimlerin daha az yakalanmasıyla birlikte görüldü.

## 3. Üç bağımsız sınama

**Mimari.** Yaklaşık eşit öğrenen katsayı bütçesinde önceki ortak iki devreye göre 368.640 eylemde ek 696 ve 856 doğru. İki gruptaki farklar +0,189 ve +0,232 yüzde puan. Aynı iki yeni dünya kümesinde farklı ilk ağırlıklarla dört kez daha denendi. Her ilklemeyle genel isabet üstünlüğü devam etti. Sabit anı ve gerçek değişimi birlikte koruma her koşulda gelişmedi. Bu ayrı görevde dört model bloğu 240 katsayı kullanır.

**Kırmızı takım.** Ayrı bir örnekte önem ve güvene aynı maliyet ağırlıklı sinyali aynı biçimde verince, yalnızca maliyet etiketi değiştiğinde güven puanı ortalama 52,83 ve 53,49 yüzde puan değişti. Aynı giriş, ilk ağırlık ve hedeflerin bu özel modeldeki simetrisi önemlidir. Ana modelde maliyet sadece önem devresinin doğrudan girdisidir. Ana modelin kopya koşulunda ağırlıklar sabit, maliyet baştan tersken güven karışımındaki ortalama mutlak fark 0,06 puanın altında kaldı. Bu görevler farklı olduğundan aradaki fark doğrudan bir kazanım sayılmaz.

**T170.** Farklı bir on sınıflı aktarımda dört devre toplam 26 katsayı kullandı. Kopyada sıfır hasarla birlikte sıfır iki yönlü başarı görüldü. Aldatıcı geri bildirimde güvenilir kaynak değişirken önceki yanlış yol, yeni doğru yoldan yüksek etkinlik aldı. Birincil işarete itiraz etmek tek başına güvenilirliği göstermedi.

## 4. Yerel tekrar

Test edilen sistem Linux, Python 3.12, NumPy 2.3.5, GNU C++ 14.2.0. Python -O veya C++ NDEBUG kullanılmaz. Eski görev için ayrıca SciPy ve [T170 yerel önkoşulları](../README.md#t170) gereklidir. Diğer deneyler yalnız kendi paketine dayanır. İlk komut hızlı toplu doğrulamadır.

~~~sh
python3 -B dogrula.py
python3 -B ana/calistir.py --check
python3 -B ayrim/ek.py
(cd red/paket && python3 -B red114.py --check && python3 -B ek114.py --check)
(cd mimari/paket && g++ -std=c++17 -O3 -Wall -Wextra -pedantic devre.cpp -o deney && ./deney > tekrar.json)
(cd mimari/paket/ek && python3 -B ek.py > tekrar.json)
~~~

Mimari çıktıları, bulundukları klasördeki ozet.json ile JSON olarak karşılaştırın. Yerel T170 çıktıları hazırsa eski görev tekrarlanabilir.

~~~sh
: "${QHM_T170:?Önce uyumlu yerel T170 çalışma dizinini tanımlayın}"
(cd gecmis/paket && python3 -B dogrula.py --akis && python3 -B deney.py sec && python3 -B deney.py sinama && python3 -B tani.py)
~~~

Sayımlar kilitli. Başka işlemcilerde kayan nokta sonuçları birebir aynı olmayabilir. Ana ve ek sınama yeniden çalıştırıldı. İlk denetim betiğindeki geri bildirim maskesi düzeltmesinin ayrıntısı ana/OKUMA.md dosyasında. Mimari ek tekrarındaki yuvarlama toleransı mimari/paket/ek/README.md içinde. Paket ham gözlemleri, öğrenci ağırlıklarını, paylaşım adreslerini veya kimlik bilgilerini içermez.

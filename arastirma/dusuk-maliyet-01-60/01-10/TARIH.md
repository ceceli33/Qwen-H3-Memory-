# Daha az bağlantıyla hangi bilgiyi koruyabiliriz?

Araştırma notu · 28 Aralık 2026

**En somut fikir, bir bağlantının ne yaptığını ve en son hangi durumda işe yaradığını ayrı tutmak.** İki farklı durumda aynı işlem gerekebilir. İşlemi bir kez saklayıp her durum için küçük bir seçim sayacı tutabiliriz. Bir durum değiştiğinde diğerinin öğrenilmiş kararını silmemiz gerekmez. Bu ayrımın bedeli, doğru durumu bulmak ve geç gelen sonucun hangi karara ait olduğunu saklamaktır.

## Üç projeden gelen ihtiyaç

- [Dibekgoz 4L REV1.1](https://github.com/ceceli33/Dibekgoz/blob/b959c1bfda4035effb2ceca5090be2506e3905ae/okul/006B/Ders4L_REV1_1/README.md) çalışmasında ikinci akışın dört yuvası dolunca üç ayrı zamanda üretilen öneriler için yer kalmadı. Saklanan bir hareket devresine geri dönmek ek eğitim geçişi gerektirmedi. Yeniden kurma 65.536 geçiş kullandı. Uzun akışta basit karar kuralı ortalama 482,65 adım, geçmişini kullanan yönetici 442,90 adım yaşadı. Bu yüzden en ucuz ve güçlü basit seçenek ayrıca sınanmalı.
- [AVUL T40](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/5A/SONUC.md) ana sınamasında yeni çift kurmaya izin vermek güçlü ilişkide +10,620 puan, zayıf ilişkide +1,514 puan, karma görevde −0,006 puan getirdi. Her duruma aynı arama bütçesini vermenin karşılığı belirsiz.
- [QHM TEST015](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST015/REV1/memory15.py) üç eylem için tek geri bildirim alıyor. Zayıf sonuçtan hangi eylemin sorumlu olduğunu çıkarabilmek temel güçlük. Doğru eylemi ya da gerçek değişim anını eğitim koduna vermek bu soruyu ortadan kaldırır.

## Tarihî ipuçları ve güncel karşılıkları

Aşağıdaki kaynaklar, araştırmacıların kendi metinlerine bağlantı verir. Sağ sütundaki uyarlamalar bu araştırmanın önerileridir.

| Kaynak | Gösterilen veya tartışılan ilke | Bizim sınayabileceğimiz uyarlama |
|---|---|---|
| [C. E. Shannon, 1938, A Symbolic Analysis of Relay and Switching Circuits](https://www.paradise.caltech.edu/ist4/lectures/shannon38.pdf) | Eşdeğer anahtarlama işlevleri farklı sayıda kontakla kurulabilir. | Aynı dönüşümü paylaş. Çalışan iki kapının etkisini sadeleştirmeden önce tüm olası girişlerde eşitliği kontrol et. |
| [A. M. Turing, 1948, Intelligent Machinery](https://intelligentmachinerycourse.com/wp-content/uploads/2018/08/turing-intelligent-machinery-1948.pdf) | B tipi makinede sıradan bir bağlantının yerine küçük bir devre gelir. Bağlantıyı kontrol etmenin ek giriş maliyeti de tartışılır. | Bir bağlantıda kısa süreli izin durumu tut. Kontrol bilgisinin bellek ve işlem maliyetini de say. |
| [C. E. Shannon, 1952, Presentation of a Maze-Solving Machine](https://www.jonglage.net/theorie/notation/siteswap-avancee/refs/books/Claude%20Shannon%20-%20Collected%20Papers.pdf#page=717) | Her kare için iki röle dört yönden birini tutar. Daha önce öğrenilen bölüme varınca kayıtlı yol izlenir. Hedefe ulaşamayan makine yeniden keşfe geçebilir. | Kararın verildiği gözlem sınıfı için son yararlı yönü sakla. Aynı gözlemde kanıt tersine döndüğünde yalnız o sınıfı yeniden araştır. Makinenin kare adresi doğrudan belliydi. Bizde adresin gözlemden öğrenilmesi de sınanmalı. |
| [J. E. Smith, 1981, A Study of Branch Prediction Strategies, strateji 7](https://www.engineering.iastate.edu/~zzhang/courses/cpre585-f03/reading/smith-isca81-bpred.pdf) | Küçük doygun sayaçlar arada ters gelen tek bir sonucun etkisini azaltır. Daha uzun sayaç eski koşula fazla bağlı kalabilir. | Tek bitlik son karar, iki bit ve dört bitlik sayaçları aynı toplam bellek bütçesinde kıyasla. |
| [A. G. Barto, R. S. Sutton ve C. W. Anderson, 1983, denklem 3](https://www.derongliu.org/adp/adp-cdrom/Barto1983.pdf) | Girdi ve seçilen eylem arasındaki işaretli ilişki, azalan bir yerel iz olarak saklanır. Sonraki sonuç ağırlığı bu iz üzerinden etkiler. | Bütün geçmişi taramak yerine yalnız katılan bağlantıların kısa izlerini sakla. İz sürelerini değişken gecikmede sına. |
| [A. Soltoggio, 2014, Short-term plasticity as cause-effect hypothesis testing in distal reward learning](https://arxiv.org/pdf/1402.0710) | Geçici ağırlık olası bir sebep-sonuç ilişkisidir. Tekrarlanan gelecek ödüllerde işe yarıyorsa kalıcılaştırılır. | Yeni adayı kuran sonuç ile adayı doğrulayan sonuçları zamansal olarak ayır. Rastgele sonuçta kalıcılaşan adayları say. |
| [U. Evci ve çalışma arkadaşları, 2020, Rigging the Lottery](https://proceedings.mlr.press/v119/evci20a.html) | Sabit parametre bütçesinde etkin bağlantıların yerini değiştirerek seyrek bir ağ eğitilebilir. | Bir ekleme için bir yuva tahliye et. Yerel örneklemeyle yapılan aramanın, tüm adayları taramaya göre kaybını ve tasarrufunu ayrı ölç. RigL’in gradyan seçimini aynen kullanmış olmuyoruz. |

Bu kayıtlar yöntemlerin bütünüyle unutulduğunu göstermiyor. Özellikle kısa iz ve geçici bağlantının daha sonra kalıcılaştırılması için doğrudan öncüller var. Çalışmamızın olası katkısı, hangi parçaların birlikte daha az kaynakla işe yaradığını aynı zayıf geri bildirim altında göstermektir.

## İki tür değişikliği karıştırmamak

Dibekgoz [denetle.py](https://github.com/ceceli33/Dibekgoz/blob/b959c1bfda4035effb2ceca5090be2506e3905ae/okul/006B/Ders4L_REV1_1/denetle.py) içindeki `composition()` işlevinde peş peşe gelen aynı iki yön dönüşümü birbirini geri alabiliyor. İkisinin de açık olduğu durumda tek-çift hesabı aynı etkiyi koruyor. Dört kapının 16 maskesi ve 17 komutun 272 birleşiminde ara ve son komutlar tutuyor. Bu eşdeğerlik, mantıksal sadeleştirmenin gerçekten hızlandığı anlamına gelmez.

İki etkin kopyadan birini atlamak ise 22 birleşimin sonucunu değiştiriyor. Bu ikinci müdahale 256 yaşamın 100’ünü uzatmış, 45’ini kısaltmış. Bu nedenle bir dönüşümü iki kez uygulayan ağda iki kopyayı tek kopyaya indirerek her durumda kazanç beklenemez. Arada başka bir dönüşüm varsa sıra korunmalıdır. Doğrusal olmayan genel sinir bağlantılarında tek-çift hesabı kullanılmaz.

## Ek sınama önerisi

Bu bölümde bir tasarım önerisi var. Ölçülen deneyler ve benimsenen yöntemler için çalıştırma kayıtları esas alınmalıdır.

1. Birincil yol ile adayın yalnızca farklı karar önerdiği örnekleri kaydet. Tek bir sonuçla üç eylem puanlanıyorsa eski yol ile adayın üçlü sonuç için önceden verdiği beklentileri karşılaştır. Tekil doğru eylem uydurma. Tahminler aynıysa bu gözlem iki yolu birbirinden ayırmaz.
2. Geri bildirim gecikiyorsa her bekleyen seçime yuva numarası, o yuvanın sürümü ve karar yönünü ekle. Cevap gelmeden yuva yeniden kullanılmışsa eski iz yeni adaya yazılmasın. Sürüm sayacı taşmadan önce eski bekleyen kayıtları temizle veya o yuvayı kullanımda tut. Reddedilen geç cevapların sayısını raporla.
3. Kalıcı kabul için ayrı ileri veride eski aday ve rastlantı açıklamasına karşı iyileşme ara. Hiç yararlı sonuç olmayan ortam, kısa kesinti, yavaş değişim ve eski kurala dönüş ayrı akışlar olsun. Dönüş sırasında sonuç güvenilirliğini artırmadan da ölç.
4. Düz sayacı, gecikmesiz sürümü, sürüm koruması olmayan kopyayı ve tüm çiftleri gezen rakibi aynı olaylarla karşılaştır. Gözlem dağılımı değiştiğinde adres çakışmalarını ve sonraki doğru seçime kadar geçen süreyi ölç.

**Yaklaşık alt sınır.** 32 farklı adresin her biri iki seçenek arasında karar veriyorsa, paketlenmiş iki bitlik sayaçlar toplam 8 bayt tutar. 32 yuvadan birini işaretlemek için 5 bit, 16 sürümden birini belirtmek için 4 bit ve karar yönü için 1 bit gerekir. Bu durumda 24 bekleyen seçim 30 bayt daha ister. Bunlar yalnız tarif edilen alanların bit hesabıdır. Girdilerin adreslenmesi, bağ kimlikleri, bekleyen sonucun kimliği, saklanan tahminler, belirteçler, çalışma belleği ve hizalama ayrıca sayılmalıdır. Değişikliği aramak için tüm çiftler yine taranırsa iki bitlik sayaç toplam hesap maliyetini çözmez.

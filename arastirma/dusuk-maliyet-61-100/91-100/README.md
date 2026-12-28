# QHM · 91–100 · Olayla çalışan ikili ağ

Hızlı sonuç için SONUC.md, koşudan önce belirlenen ölçütler için PLAN100.md dosyasını okuyun. Sentetik deneyde 16, 64 veya 256 grup vardır. Bir grubun seçtiği iki adımlı yol, öğrendiği beş ikili ağırlık ve en çok iki yedek bağlantı vardır. Ağ öğrenmeyi sürdürürken değişmeyen hesapları atlayabilir. Büyük dil modeli, model ağırlıkları, üçüncü taraf öğrenme kütüphanesi, ağ erişimi veya GPU gerekmez.

## Tekrar

GCC, UBSan çalışma zamanı, sh, awk, GNU coreutils ve binutils bulunan Linux üzerinde yeni bir dizin adı kullanın. Defter her koşuda yeni bir çalışma dizini oluşturur. H yerel çalışır. E Colab üzerinden kullanıcının Drive alanında yeni bir alt klasör açıp dosyaları karşılaştırır. Tar arşivini oturum kapanmadan alın.

```sh
sh verify.sh
sh execute.sh tekrar
sh extra/run.sh tekrar
cmp final01/raw1.csv tekrar/raw1.csv
cmp final01/raw2.csv tekrar/raw2.csv
```

İşlem veya bütünlük hatasında yürütme durur. Bilimsel ölçütün tutmaması FAIL olarak yazılır ve sıradaki aşama çalışır. Sonuçlar grafiksiz CSV olarak saklanır. final01 doğrudan, final02 defterin yerelde H ile çalıştırılmasıdır. Aynı verilerin iki yürütmesi bağımsız örnek sayısını artırmaz. Kaynakların sağlaması ve süre dışındaki sayısal tekrar verify.sh ile kontrol edilir. Hash dosyaları yerel bütünlük içindir.

| Oturum | Ne yapar? | Başlıca kayıt |
|---|---|---|
| 91 | Başlıksız C çekirdeğini derler, harici simgeyi denetler | engine.h, core.c, imports.txt |
| 92 | Altı yürütmenin her tur çıktısını, öğrenme durumunu, aboneliğini ve tam sessizliği sınar | study.c, checks.csv, ubsan.txt |
| 93 | Gizli değişim ve yoklama aralığını araştırır | red100.c, RED100.md, red.csv |
| 94 | A, B ve C ile kapasite taşmasını inceler | skills100.c, BECERI100.md, skills.csv |
| 95 | Bağımsız sabit katmanda olay üretim maliyetini ölçer | sleep100.c, UYKU100.md, sleep.csv, isolated.csv |
| 96–97 | İki kez 24 bağımsız başlangıç kullanır | raw1.csv, raw2.csv |
| 98 | Aynı veride altı yürütme türünü zamanlar | time ve cpu tabloları |
| 99 | Evre başına sonuç ve eşli aralık üretir | summary ve diff tabloları |
| 100 | 13 ölçütü üç boy için ayrı değerlendirir | verdict tabloları, flow.log |
| 100 ek | Her tur çıktı tüketimi dahil canlı arayüzü sınar | extra/stream100.h, stream.csv, speed.csv |

## Canlı C arayüzü

Arayüz bir deneyin bütün girdilerini RAM’de tutmak zorunda kalmaz. Grup sayısı 12–256 olabilir, paket 16 bağımsız örnek için beş adet 16 bit sözcük içerir. order sıfırdan başlayan düğüm numaralarının bir permütasyonudur. Düğümlerin sırası oluşturulurken hangi kaynakla ilişki kurulacağı bilinmez. Her karar turunda önce qhm_predict, sonucun öğrenildiği anda qhm_feedback çağrılır. İlk dönem ağırlıklar henüz öğrenilmediği için çıktılar sıfırla başlar. Açma ve geri bildirim başarıda 1, yanlış sırada 0 döndürür. Tahmin yanlış sırada boş işaretçi verir. Dizi boylarını çağıran sağlar. Tahmin görünümü bir sonraki tahmin çağrısına kadar kullanılmalıdır. Girdileri, çıktıları ve gerçek sonucu ayrı tamponlarda tutun.

```c
#include "extra/stream100.h"
static Qhm100 model;
int begin_model(void) {
    B order[64];
    for (int d=0; d<64; ++d) order[d]=d;
    return qhm_open(&model,64,QHM_EVENT,order);
}
const Bits *predict_tick(const Packet x[64]) {
    return qhm_predict(&model,x);
}
int teach_tick(const Bits actual[64]) {
    return qhm_feedback(&model,actual);
}
```

QHM_EVENT verilen girişleri önceki satırla karşılaştırır ve yalnız etkilenenleri kuyruğa alır. QHM_POLL her alıcının gereksindiği kaynağa bakar. QHM_FULL etkin tahminleri yeniden hesaplar. Bellek alanı derleme sırasında 256 düğüm için ayrılır. Arayüz geçmişteki tek giriş ve sonuç satırını tutar. Gerçek sonuçlar gecikirse bu örnek arayüz sonraki kareye geçmez. Asenkron ağ taşıması veya etiketin hiç bulunmadığı bir hizmet için doğrudan hazır değildir. Çalışan çağırıcı ve sınama extra/stream.c içindedir.

## Birleşik deneyin işleyişi

1. Rastgele sıralı halkada ilk adım bir ileri veya geri gider. İkinci adım aynı yönde iki veya dört ilerler. Her düğümün adayları halkada ±3 ve ±5 uzaklıktadır. Düğüm, dört yol arasından seçer. İki yerel sıçramalı okuma global adres taraması gerektirmez. Bütün ağın bütün yollarını keşfetme iddiası yoktur.
2. Her grup aynı zamanda bir kaynak olarak beş bağımsız ikili girdi üretir. Bir bitlik ağırlık girişin düz veya ters işaretle okunacağını belirler. Beş işaretli girişin en az üçü doğruysa eşik nöronu 1 verir. Aynı sözcüğün 16 biti bağımsız örneklerdir. Gerçek sonuç üreteci ayrı bir döngüyle aynı aileden gizli bir nöron kullanır. Hedef gösterimi böylece öğrenicinin ifade kapasitesi içindedir. Genel görevler için doğruluk tahmini değildir.
3. Çekirdek önce mevcut ağırlıklarla çıktı üretir. Çıktı puanlandıktan sonra sonuçları alır. Girdi değişmişse etkin yola abone alıcılar, kural değişmişse sonraki turda ilgili alıcı, sonuç veya tahmin değişmişse geri bildirim işleyicisi çalışır. Kuyruklar tekrar eden kayıtları tekilleştirir. Herhangi bir değişiklik yoksa ağın önceki çıkışı geçerlidir. Aktif olmayan grupların geri sayan saatleri veya periyodik taramaları yoktur. Dış giriş taraması hangi yürütmenin kullanıldığına bağlıdır.
4. Mevcut kural 16 kararda en az üç hata yaparsa ya da henüz yoksa onarım başlar. Ardışık aynı başarısız hedefi yeni kanıt saymaz. İki yedeği son kullanılandan başlayarak sınar. Tam eşleşen varsa geri yükler. Yoksa önceki aday yeni sonuçta kusursuzsa onu kurar. Her kurulum etkisini sonraki turda gösterir. Yedekler daha önce doğrulanmış kabul edildiğinden tek yeni tam eşleşme ile geri döner.
5. Yeni aday gerektiğinde giriş ile hedefin her bitinde farklılık için +1, uyum için −1 toplanır. Toplam pozitifse işaret ters çevrilir. Bu basit yerel ilişki öğrenmesi beş ağırlığı seçer. En çok altı farklı ardışık hatalı hedef paketi boyunca birikim yapılır. Adaylar içinden en az hata yapan seçilir. Eşitlikte önce güncel yol, sonra döngüsel sıra. İlk yoklamada mevcut uç tam uyuyorsa diğerlerini aramaz. Uç değişiyorsa yeni bağlantı, uç aynıysa ağırlık onarımı sayılır. Bu sınıflama nedensel bir iç arıza ispatı değildir.
6. Kaynak paketi, sonucu ve değişen satır adresleri simülatör tarafından oluşturulur. Dış dünya üretecinin gizli yolu ve işareti öğrenicinin seçimine verilmez. Hesaplar aynı CPU belleğindeki adresler üzerinde yapılır. İleti, ağ kablosunda gönderilmiş bir paket değildir.

## Koşullar

Başlangıçta tüm gruplar ortak 128 tur öğrenir. Bu sırada kaynak her tur %25 olasılıkla yenilenir. Ardından 256 turluk altı evre gelir. Sabit dörtte üç grup tüm evrelerde aynı ilişkiyi taşır. Kalan dörtte bir ölçüm grubudur. İlk evre A'dır. Bir ana deneyin ortalama puanı aksi belirtilmedikçe evre 1–5'i kapsar. Kaynaklar bağımsız %6,25 olasılıkla yenilenir. İşaretler ve kaynaklar başlangıçta rastgeledir. Sonraki becerilerin rotaları döngüsel, ağırlıkları ilk işaret deseninin 0, 7, 25 ve 30 ile XOR'udur. Dört maskeyi bilen bir algoritma kullanılmaz.

| Ortam | Akış |
|---|---|
| stable | A sabit |
| cycle | A B C A B C, yol ve ağırlıklar birlikte değişir |
| recode | A B C A B C, yol sabit, ağırlıklar değişir |
| fourth | A B C D A B |
| glitch | A sabit, her evrenin 33. turunda bir turluk tam tersleme |
| silent | cycle, ayrıca her evrenin başında ilk 64 tur girdiler donuk |

## Yürütmeler ve maliyet

Full çıktıları her tur hesaplar, gerçeğin değişimini tarar. Poll her alıcının kullandığı girdiyi yoklar. Scan bütün girişleri bir kez karşılaştırıp olay çıkarır ve hedefi tarar. Ready hazır giriş değişim ve sonuç değişim indekslerini kullanır. Feed her tahmini hesaplar fakat ready ile aynı hazır sonuç akışını alır. Auto hazır girişlerin en az yarısı değiştiğinde tam hesaba döner. Bu sabit geçiş eşiği öğrenilmemiştir. Bu altı yöntem aynı öğrenme kuralını uygular.

Diğerleri hazır olaylıdır. Forget yedekleri kapatır. One tek yedek tutar. Broad önce mevcut uçta tam uyum bulsa bile dört adayı dener. Eager yeni adayın hatası en fazla birse sonraki doğrulamayı beklemez. Blind ortak başlangıçtan sonra gerçek sonuçtaki değişimi bildiren olayları kapatır. Kendi çıkışı değişince o turun gerçek sonucunu yine görür.

Süre ana deneyde clock() ile, her ağ boyunda 256/N kez oynatılan 1.536 tur başına ölçülür. Isınma dışında dokuz tekrarda sıra döner. Her kümenin ilk başlangıcı kullanılır. Hız oranları ortancaların oranıdır. Kaynak üretimi, başlangıç eğitimi, ölçüm sayaçları ve her tur dışarıya tüm çıktıların kopyalanması hariçtir. Son durum özeti dahildir. Hazır olay üreten dış devrenin maliyetini feed ve ready ödemez. Full, poll ve scan değişimleri kendileri bulur. Süre ölçümü sırasında hiçbir öğrenci değerlendirme için yapılan tam ağ taramasını çalıştırmaz.

Ek canlı sınaması ana sonuç görüldükten sonra yapılmıştır. 93100001–93100006 arasında her denemede 256 grup, üç yoğunluk ve dönen sırayla yedi zamanlama vardır. Yapı kurulumu, 128 tur öğrenme, 1.536 ölçüm turu, giriş ve gerçek sonuç tamponları, her tur bütün çıktıların okunup özete katılması süreye dahildir. Simülatör veriyi önceden üretir. Referans tam ağla her tur bit düzeyinde eşlik zamanlama dışında doğrulanır.

## CSV alanları ve sınırlamalar

- raw içinde slots toplam grup-tur, wins toplam doğru bit sayısıdır. fresh yalnız ölçüm grubunda doğru kaynağın yenilendiği grup-turlar, fresh_wins bu turlardaki doğru bit sayısıdır. marked_wins ölçüm grubundaki bütün doğru bitlerdir. first ve first_wins her evrenin ilk 64 turunu gösterir. exact doğru yol ve beş işaretin birlikte bulunduğu ölçüm grubu tur sayısıdır.
- compute tahmin işlevi çalıştırma, probes aday veya arşiv sınaması, post geri bildirim işleyicisi çağrısı, alarms yeni kanıt işleme sayısıdır. restores, installs ve wrong/bad geri yükleme, kurulum ve yanlış kurulumlardır. near ve far doğru kurulumun aynı veya farklı yolda olmasıdır. first_diag ve first_key değişim evresindeki ilk kurulumda doğru türü ve doğru tam kuralı sayar. Önceki kural doğru olmalı, yeni gizli kural eskisinden farklı olmalıdır. Bunları stable ve glitch için teşhis oranı olarak kullanmayın.
- quiet o turda tahmin, öğrenme çağrısı, aday yoklaması, yanıt veya ara yol görevi olmayan grup sayısıdır. Dış sensörün kendisi ve tarama maliyeti ayrı tutulur. Tüm çağrıların eşit bedelde olduğu varsayılmaz. Checksum yalnız son duruma ait hızlı özet, bütün zaman serisi için eşlik ispatı değildir. Ayrı denetimde tüm çıktı, öğrenme ve abonelik dizileri birebir karşılaştırılır.
- summary evreleri ayrı gösterir. diff dünyaların eşit ağırlıklı ortalamalarıdır. earlyback son üç evrenin ilk 64 turlarına, back son üç evrenin tamamına aittir. Fresh doğruluğu önce dünya içinde hesaplanır. Oran farkları yüzde puan, yanlış kurulum farkı adet cinsindendir. Gruplar ve evreler bağımsız örnek değildir.
- Çekirdeğin algoritmik uyku testi, fiziksel bir işlemciyi uyku kipine sokmaz. Enerji, ağ gecikmesi ve GPU zamanı ölçülmedi. Boyutlar derlenen C yapılarının alanlarıdır, süreç RAM'i değildir.

# QHM düşük maliyetli öğrenme kolu · 01–50 deney dizini

**41–50'nin bıraktığı soru** Bir grup uzak eşini merkezi bir tarayıcı olmadan bulabiliyor. Ancak yerel adres alışverişiyle, bir evrede 120 olası çiftin ortalama 118,76’sı deneniyor. Eşle görüştükten sonra onu tutmayı öğrenmekle, görüşmeden önce yararlı eşi önceliklendirmek ayrı problemler. 51–60 için kritik karşılaştırma aynı koşul, aynı iletişim bütçesi ve aynı doğrulama kuralıyla yapılan eş seçimi.

Bu dizin, beş bağımsız CPU deney paketinin aşamalarını ve hangi sonuçla bir sonraki soruya geçildiğini gösteriyor. Deneyler sentetik. Özel veri veya model ağırlığı gerekmiyor. Gerçek Qwen çalıştırması, doğal dil becerisi veya donanım enerji ölçümü yapılmadı. Aşama numaraları yürütme sırasını gösterir. Aynı numara grubunda farklı bağımsız öğrenciler ve yalnız denetim yapan aşamalar bulunabilir.

## Hızlı başlangıç

İlgili paketin dizininde önce `SONUC.md`, sonra deney planı ve `README.md` okunabilir. CSV dosyalarının ilk satırları ölçü adlarını verir. Kayıtlı koşul ve başlangıç sayıları için aşağıdaki tablolara ve sürüme ait çalıştırma betiğine bakın. Dosya adları açılmış paket içindeki göreli yollardır.

| Paket | Ana plan | Çalıştırma | İlk kayıt ve yerel tekrar |
|---|---|---|---|
| 01–10 | PLAN.md, TRI_PLAN.md | `sh chain.sh` | run01, run02 |
| 11–20 | PLAN20.md | `sh chain.sh` | run01, run02 |
| 21–30 | PLAN30.md, sonradan EK30.md | `sh chain.sh` | final01, final02 |
| 31–40 | PLAN40.md | `sh execute.sh` | final01, final02 |
| 41–50 | PLAN50.md | `sh execute.sh` | final01, final02 |

Linux, C11 destekli GCC, GCC tanımsız davranış denetimi, binutils, POSIX kabuğu, awk, sed ve GNU coreutils yeterli. Derleyici kaydı her koşuda `compiler.txt` içinde. Her betik yeni bir dizin açar. Verilen ilk argüman kullanılmamış bir dizin adı olabilir. Başarılı aşama bir sonrakini başlatır. Teknik hata yürütmeyi keser. Bilimsel eşiğin kaçırılması araştırma bulgusu olarak kaydedilir. Özgün süreleri kendi makinenizden birebir beklemeyin. Ölçüm için aynı işlemciyi kullanan ağır işleri durdurun.

Paketlerdeki CPU defterleri ana hattı gömülü kodla çalıştırır. 01–10 defteri bir Bash hücresiyle oturumda arşiv oluşturur. 11–50 defterlerinde H seçeneği sonuçları oturumda tutar. E seçeneği Google izniyle çalıştıran kişinin kendi Drive alanına yazar. Sonradan eklenen 31–40 güç taraması için `sh ek.sh`, 41–50 temas kaydı için `sh audit/run.sh` kullanılır. Bunlar ana zincirin dışındadır.

### Kayıtların bütünlüğü

01–30 için her kayıt klasörünün içinden `sha256sum -c results.sha256` çalışır. 01–10 paket kökünden `sha256sum -c run01/sources.sha256 run02/sources.sha256`, 11–20 ve 21–30 köklerinde `sha256sum -c plan.sha256 code.sha256` kullanılır. 31–40 ve 41–50 köklerinde `sh verify.sh` tüm karşılaştırmaları uygular. Özetler dosya bütünlüğünü denetler. Dış ön kayıt veya tarih kanıtı sağlamaz.

İkinci çalıştırma aynı başlangıçların tekrarıdır. İki çalıştırmanın satırlarını yeni dünyalar gibi toplayıp örnek sayısını artırmayın. Aynı dünyadaki karşılaştırmaları eşleştirin. Aşağıdaki CSV adlarında yıldız, o ölçünün iki küme için ayrı dosyalarını gösterir. `flow.log` aşama sırasını kaydeder.

## 01–10 · Sıkıştırılmış kanıt ve uyuyan bağlar

| Aşama | Soru ve kayıt |
|---|---|
| 01 | AVUL, Dibekgöz ve QHM gözlemlerinin araştırma notlarını ve çekirdek bağımlılıklarını denetle. TARIH.md, KIRMIZI.md, QHM.md, imports.txt |
| 02 | Bitlerle ve ayrı sayaçlarla aynı puanlar üretiliyor mu? equality.csv |
| 03 | Daha fazla adayda ölçek, işlem süresi ve çalışma alanı nasıl değişiyor? scale.csv, scale_plain.csv, fused.csv, fused_native.csv |
| 04 | Güçlü ve zayıf ilişkilerde başlangıç başarısını ölç. fixed.csv |
| 05 | Kısa ve uzun aradan sonra eski bağ ne zaman yeniden işe yarıyor? return.csv |
| 06 | İkinci beceriyi ve dönmeyen bağın yanlış uyanmasını denetle. stress.csv |
| 07 | Tek işaret ve ikili ilişki aynı tahmini yaptığında yanlış bağları ara. red.csv, alias.csv |
| 08 | Üç eyleme ait tek geri bildirimi paylaşma kurallarını karşılaştır. tri.csv |
| 09 | Yeni başlangıçlarla bağlantı ve üç eylem deneylerini tekrarla. repeat.csv, tri_repeat.csv |
| 10 | Öğrenme dahil işlem süresini ve kabul koşullarını değerlendir. cpu.csv, edges.csv, triples.csv, verdict.csv |

2.856.960 puanda hesap farkı çıkmadı. 64 girdide 2.080 adayın karşılaştırıldığı tek geçişli denemede çalışma alanı 2.080 bayttan 260 bayta düştü. Uzun aradan sonra güçlü tek bağ iki kümede de 96/96 geri geldi. Sürekli açık karşılaştırmaya göre ilk 128 seçimde 8,84 ve 9,39 puan kaybedildi. Böylece geri dönüşün **zamanı** ayrı bir hedef oldu.

## 11–20 · Eski öneriyi erken kullanmak ve ayırıcı örnek seçmek

| Aşama | Soru ve kayıt |
|---|---|
| 11 | Kaynağı ve başlıksız çekirdeğin dış bağımlılığını denetle. source.log, imports.txt |
| 12 | ACTIVE ile CACHED kararlarının eşliğini sına. equality.csv |
| 13 | Aynı keşif bütçesini farklı seçeneklere harcayan kolları ilk 192 dünyada sınayarak c1.csv üret. |
| 14 | İkinci 192 dünyada tekrarla, karar satırlarını karşılaştır. c2.csv, choice*.csv |
| 15 | Sık ödül ve özdeş işaretlerle sahte ilişkiyi ölç. red.csv |
| 16 | Tek veya iki becerinin uzun aradan dönüşünü iki ayrı 96’lık kümede sına. r*.csv, return*.csv |
| 17 | Öğrencinin bir kopyasında yalnız uyuyan bağı sil, erken ödülü ve gecikmeyi ölç. drop*.csv, extra*.csv, latency*.csv |
| 18 | Keşif ve geri dönüş kollarının sürelerini ve durum boyutlarını ölç. ct*.csv, rt*.csv, cpu*.csv |
| 19 | Aynı başlangıçta yöntem farklarını hesapla. diff*.csv |
| 20 | Keşif ve geri dönüş ölçütlerini ayrı değerlendir. verdict*.csv |

FAST, uzun tekli dönüşün ilk 128 seçiminde PACK’e göre 7,70 ve 8,45 puan kazandı. İki kümede de 16/16 ölçütü geçti. Ayrı keşif kolu ACTIVE hız ölçütünü kaçırdı. Kayıtlı karar tablosunu kullanan CACHED ek deneydi. Eski öneri işe yarayabildiğine göre, sıradaki sorun geri dönmeyen bir becerinin oyunu ne zaman kesmek gerektiğiydi.

## 21–30 · Eski hafızaya ne zaman güvenmeli?

| Aşama | Soru ve kayıt |
|---|---|
| 21 | Plan, kaynak ve çekirdek bağımlılıklarını kontrol et. source.log, imports.txt |
| 22 | FAST ve OFF kararlarının önceki deneyle eşliğini ölç. unit.csv, replay.csv |
| 23 | On koşul ve 13 kolla ilk 192 başlangıcı çalıştır. raw1.csv |
| 24 | İkinci 192 başlangıçta tekrarla. raw2.csv |
| 25 | Eski oyun kararları ne sıklıkla değiştirdiğini ve ödül farkını hesapla. summary*.csv, diff*.csv |
| 26 | İlişkili işaretler ve sık ödülde geçici ve kalıcı kanıtı denetle. red_dev.csv, red.csv, stress.csv, evidence.csv |
| 27 | Ayrı derleme ve tanımsız davranış denetimiyle kayıtları karşılaştır. ubsan.txt |
| 28 | 4–256 işarette yerel adresleme ve seyrek erişim maliyetini ölç. scale.csv |
| 29 | Seçim ve güncelleme sürelerini kaydet. clock*.csv, cpu*.csv |
| 30 | Ana ve sonradan eklenen yöntemlerin hükümlerini ayır. verdict*.csv, extra_verdict*.csv |

LEARN 17/17 ana ölçütü karşıladı. Tek ilişki dönmediğinde eski oyun değiştirdiği karar sayısı dünya başına 223,18’den 17,51’e indi. Ancak başka bir işareti taklit eden aday 192/192 dünyada kalıcı belleği yanlış uyandırdı. Sonradan geliştirilen CLOCK yönteminde %93,75 örtüşme koşulunda gerçek ilişki 189/192 kez son durumda doğruydu. Aynı benzerlikte sahte ilişki hiç etkinleşmedi. Bu serinin LOCAL adı 41–50’deki farklı mekanizmayla karıştırılmamalı.

## 31–40 · İki uzak ucun keşfi

| Aşama | Soru ve kayıt |
|---|---|
| 31 | Kaynağı, bağımsız derlemeyi ve çekirdek boyutunu doğrula. source.log, size.txt |
| 32 | 2.016 ikilinin iki işaret yönünü, eşliği ve görünmeyen bilgi kontrollerini sına. unit.csv, ubsan.txt |
| 33 | İlk 192 başlangıçta gizli uzak ilişkileri ara. raw1.csv |
| 34 | İkinci 192 başlangıçta tekrarla. raw2.csv |
| 35 | Bir ucu yerel olan kolda kopya işaretlerin doğurduğu yanlış inancı araştır. red*.csv |
| 36 | Ayrı bir öğrencide unutma hızını ve güven eşiğini birlikte seç. adapt*.csv |
| 37 | CLOCK ve QUICK için karar, durum ve süre eşliğini denetle. clock*.csv, native*.csv |
| 38 | Karma ve iki uçlu hareketli iş yüklerini ayrı zamanla. time*.csv, moving*.csv |
| 39 | Bağ, ödül, gecikme ve maliyet farklarını özetle. bridge*.csv, effects*.csv, learn*.csv, cpu*.csv |
| 40 | İki kümenin kabul koşullarını uygula. verdict*.csv |

WEAVE önceden tasarlanmış dörtlülerle arama yaptı. Güçlü hareketli ilişkinin üç evre sonunu 381/384 dünyada doğru bitirdi. 96 baytlık durum, tam taramanın 276 baytından küçüktü. Hareketli iş yükünde daha uzun sürdü. İlk zamanlama sürümünde yanlış yöntem çağrısı vardı. Eski kod worlds.pre içinde, düzeltilmiş sürüm worlds.c içinde. Ek güç taramasında iki uzak ucun %64 uyumu için hem WEAVE hem tam tarama üç evrede 0/192 aldı. Ölçüm `extra/extra.csv` içinde.

## 41–50 · Merkezi tarama olmadan tanışma

| Aşama | Soru ve kayıt |
|---|---|
| 41 | Yerel düğüm çekirdeğini ayrı derle. source.log, imports.txt |
| 42 | Ters sıra, yeniden adlandırma ve bağlantısız halkaları denetle. checks.csv, ubsan.txt |
| 43 | Salt ilk temas deneyinde 16, 64 ve 256 grubu karşılaştır. contacts.csv |
| 44 | Eşler zaten tanışmışsa zayıf ve geçici kanıtı ayırmayı sına. evidence.csv |
| 45 | 16 gruplu ana ağı sekiz koşul, dokuz yöntem ve 192 başlangıçta çalıştır. raw1.csv |
| 46 | Yeni 192 başlangıçla tekrarla. raw2.csv |
| 47 | Kopya işaret ve yalnız yerel bilgi durumunda yanlış uzak bağ iddialarını ölç. red.csv |
| 48 | Sekiz koşul karmasında ve iki bağda giderleri ayrı ölç. time*.csv |
| 49 | Aynı başlangıçlardaki davranışları, bağları ve süreleri karşılaştır. summary*.csv, diff*.csv, cpu*.csv |
| 50 | Önceden seçilen davranış ve maliyet ölçütlerini uygula. verdict*.csv |

LOCAL değişim evresi sonunda güçlü tek bağda 384/384, zayıf bağda 322/384, iki eşzamanlı bağda 284/384 doğruydu. Üç evre sonunda da doğru olan sayılar 378, 217 ve 123. Önceki WEAVE ile aynı zayıf girdilerde 12/384, kısa doğrulamayla 65/384 elde edildi. Yeni uzun doğrulama da kazanca katkıda bulunuyor. Toplam ağ durumu 912 bayt. Tek bağla sınırlı WEAVE 96 bayt kullanıyordu.

Ayrı iletişim gözlemi `audit/pilot/stats.csv` içinde. İlk temas hâlâ rastlantısal. Bir blokta ortalama 16,51 farklı grup çiftine bakılırken evre boyunca neredeyse tüm çiftler deneniyor. Dolayısıyla hedefi hiç görmeden aramayı daraltma ve doğru bağlantıları üç evre boyunca sürdürme iddiaları açık kalıyor.

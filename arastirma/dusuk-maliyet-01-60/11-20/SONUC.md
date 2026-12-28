# QHM 11–20 • Eski beceriyi kullanmak ve yanıltıcı bağlantıyı ayırmak

28 Aralık 2026 · Dört görevli · On ardışık CPU aşaması · Bağımsız araştırma

**Araştırma kararı:** Eski kaydı geçici olarak kullanan FAST, iki kümede de 16 ölçütün 16'sını geçti. Tek baskın bağlantı arayan ACTIVE 10 ölçütün 9'unu geçti. ACTIVE için hız koşulu iki kez kaçtı. Aynı seçimleri tablodan üreten CACHED daha hızlıydı. İki ayrı deneyin sonuçları birleşik ağ başarısı olarak yorumlanamaz. Ana QHM, Dibekgöz ve AVUL sürümlerini değiştirmedik.

## Eski kaydın gerçekten yararı var mı?

Bir zamanlar işe yarayan bir işaretin etkisi uzun süre kaybolsun. Öğrenci eski bağlantıyı saklar. Güçlü başka bir bağlantı varsa geçici eski oy o kararı ezemez. Eşitlikte veya daha iyi bir yol olmadığında eski oy seçime katılabilir. Bu geçici oy kalıcı bağlantı açma eşiğini değiştirmez. Dört ikili işaretin 16 durumundaki kararlar iki kısa bit dizisine sığar. İki diziyi yalnız 32 gözlemde bir yeniden hazırladık.

Her kümede 96 dünya, dünya başına 4.096 karar var. Kesintinin başlangıcı ve bitişi gizlidir. Yalnız seçilen eylemin sonucu kullanılır. Aşağıdaki değerler, uzun kesintiden sonra **ilk 128 seçimde kazanılan ödül yüzdesi**. Tek ilişkide yalnız R geri gelir. İkilide R dönerken Q da çalışmayı sürdürmelidir.

| Durum | Önceki uyku yöntemi PACK | Yeni FAST | Sürekli açık KEEP | FAST − PACK |
|---|---:|---:|---:|---:|
| Tek, küme 1 | %50,53 | %58,23 | %58,98 | +7,70 puan |
| Tek, küme 2 | %51,29 | %59,73 | %60,53 | +8,45 puan |
| İkili, küme 1 | %58,24 | %62,08 | %62,41 | +3,84 puan |
| İkili, küme 2 | %58,21 | %62,67 | %63,00 | +4,46 puan |
| Kural tersine döndü, küme 1 | %50,49 | %53,98 | %40,28 | +3,49 puan |
| Kural tersine döndü, küme 2 | %50,50 | %54,00 | %40,28 | +3,50 puan |

- Hem PACK hem FAST, her kümede uzun tek ilişkide 96/96 tam dönüş, ikilide Q'yu da koruyarak 96/96 tam dönüş sağladı. İyileşme ilk kararlarda. İki kümede ortalama erken kayıp KEEP'e karşı yaklaşık 0,78 puan ve ikilide 0,33 puan. Kabul ölçütü ortalama kayıptı. Tekli farkın yaklaşık %95 aralığının alt ucu −1,07 ve −1,12 puan olduğundan 1 puanlık istatistiksel eşdeğerlik gösterilmedi.
- Uzun tekli görevde PACK'a karşı erken farkın yaklaşık %95 aralıkları +7,09…+8,31 ve +7,83…+9,06 puan. İkilide +3,38…+4,30 ve +4,01…+4,91 puan. Tüm 4.096 adımda kazanç tekli görevde +0,31 ve +0,32 puana, ikilide +0,14 ve +0,14 puana iner.
- Kuralın tamamen tersine dönmesi, eski yönü hep açık tutmanın bedelini gösterdi. FAST iki kümede de 96/96 kökte ters yönü kalıcı olarak etkinleştirdi. Tüm dönüş sonrasında ödül yaklaşık %59,3 oldu.
- Yalnız geçici oyu devre dışı bırakan OFF ve aynı tabloları kullanıp hiç uyumayan RANKKEEP ayrı çalıştı. Uzun dönüşlerin erken ortalamalarında OFF ile PACK, RANKKEEP ile KEEP aynı sonuçları verdi. OFF geçici oyu kapatır, kalıcı arşivi korur.

### Aynı öğrencide silme sınaması

Denetçi dönüşten hemen önce iki eş kopya aldı. Birinde yalnız uyuyan R'nin yön kaydını sildi. Birikmiş kısa iz ve Q korundu. İki kopya da aynı seçenek ve ödül kuralarıyla ilerledi. Her biri kendi seçiminin sonucundan öğrenmeyi sürdürdü. Uzun dönüşlerde her kümenin 96 kökünün tamamında silinebilen uyuyan R vardı.

| İlk 128'de saklamanın katkısı | Küme 1 | Küme 2 |
|---|---:|---:|
| Tek, yalnız yön kaydı silindi | +8,59 puan | +9,49 puan |
| İkili, yalnız yön kaydı silindi | +4,28 puan | +4,90 puan |
| Tek, yön ve kısa iz birlikte temizlendi | +8,71 puan | +9,57 puan |
| İkili, yön ve kısa iz birlikte temizlendi | +4,36 puan | +4,92 puan |

Son iki satır ilk ölçümden sonra eklenen açıklayıcı kontroldür. Erişmeyene 128 adım yazarak, tekli koşulda kalıcı erişim için ortalama bekleme saklanan kolda 114,1 ve 116,6, yön kaydı silinen kolda 125,7 ve 126,6 adımdı. Yine de 50 ve 47 kök ilk 128'de kalıcı olarak dönmemişti. Başlangıçtaki yararın büyük bölümü geçici erişimden geliyor. PACK'a kıyasla kalıcı dönüş belirgin biçimde hızlanmadı.

### Kırmızı takımın itirazı

R geri gelmediğinde kalıcı yanlış etkinleşme tekli koşulda 0/96 ve 0/96, ikilide 1/96 ve 0/96. Buna rağmen geçici eski oy, dönüşsüz eşte denetim sınırından sonra dünya başına ortalama **221 ve 224** kararı, ikili eşte **115 ve 117** kararı değiştirdi. Bunlar aynı durum ve kurada geçici oy kapatılınca farklılaşan seçimler. Kaybedilmiş ödül sayısı olarak okunmamalı. Yön kaydı silinen ayrı yaşamla kıyaslandığında dönüşsüz eşte sınır sonrası ortalama ödül farkları −0,09 ile +0,12 puan arasında. Dört yaklaşık aralık da sıfırı kapsıyor. Önceden seçilen eşikler geçici müdahale sayısına sınır koymuyordu. Bu kusur giderilmeden ana sisteme aktarmayı önermiyorum.

## Hangi deney gerçekten bilgi veriyor?

İkinci sınama sabit ve tek baskın kurallı. Örneğin birinci işaret ile iki işaretin çarpımı çoğu zaman aynı sonucu söyleyebilir. Öğrenci her 32 adımda iki güçlü açıklamayı seçer. Onay için mutlak oy 112 veya üstü olmalı, rakibe fark en az 16 olmalı. Düşük güvende geçici karar yalnız iki görüş aynı yöndeyse kullanılır. Onay sonradan geri alınabilir. Keşif hakkı geldiğinde ve onay yoksa öğrenci görüşlerin ayrıştığı seçeneği arar. Bu fırsat yoksa ortak kura kullanılır.

Her kümede 192 dünya × 1.024 karar. Her kolda ortak 102 keşif, geri kalan 922 adımda aynı kuralı kullanan RANDOM ve ACTIVE eşleri. Aşağıda iki kümenin ayrı sonuçları yer alıyor.

| Ölçü | RANDOM | ACTIVE |
|---|---:|---:|
| Çok nadir gerçek çift, doğru son bağ | 67 ve 82 | 77 ve 96 |
| Aynı koşulda keşifte seçilen ayırıcı örnek ortalaması | 1,52 ve 1,64 | 2,72 ve 2,65 |
| Aynı koşulda 16 girdiye eşit ağırlıklı son puan | %83,72 ve %85,68 | %85,03 ve %87,50 |
| 1/8 ayrışma, güçlü gerçek çift, doğru son bağ | 192 ve 192 | 192 ve 192 |
| 1/8 ayrışma, tekli gerçekken herhangi bir sahte çift | 0 ve 0 | 0 ve 0 |
| 1/8 ayrışma, zayıf gerçek çift, doğru son bağ | 187 ve 183 | 188 ve 182 |
| Ayırıcı örnek hiç sunulmadığında herhangi bir onay | 0 ve 0 | 0 ve 0 |
| Adil gürültüde herhangi bir onay | 4 ve 1 | 4 ve 2 |

Ayrışma olasılığı seçenek başına 1/64 iken iki seçenekten en az biri ortalama yalnız 3,10 ve 2,93 keşifte yararlıydı. Ek 24 doğru son bağ, toplam 384 dünyanın 149'undan 173'üne çıkış demek. Eşli fark +5,21 ve +7,29 puan. Yaklaşık %95 aralıklar +1,18…+9,24 ve +3,33…+11,25. Kazanç ödüle taşınmadı. Tüm seçimlerde fark 0,000 ve −0,004 puan. İki kümede toplam 211 dünya hâlâ kesin bağı bulamadı. Çok seyrek örneklerde fırsat sayısı sınırlı.

Güçlü 1/8 koşulunda eski PACK gerçek tekli yanında sahte çifti iki kümede de 192/192 kez etkinleştirdi. RANDOM ve ACTIVE ikisi de bunu önledi. Bu başarıdaki ana değişiklik adayların birbirini elemesi. Keşfi yönlendirmenin ek etkisi seyrek koşulda görülüyor. Eski PACK birden çok bağlantı tutar, yeni seçim modeli tek baskın aday varsayar. Bu nedenle bu sistem tek başına eşzamanlı iki beceriyi taşıyamaz.

## Ödül zaten sık geliyorsa

Kırmızı takım bağımsız bir üreticide bir çiftin işaretini çoğunlukla aynı yönde tuttu. Ödül eylemden bağımsızdı, dünyanın yönüne göre %72 veya %28 olasılıkla geliyordu. Yönlendirilmiş yöntem iki kümede de 96/96 yanlış sonuç verdi. Ödülün sadece kendi yönünü sayan bir rakip ekledik. Bağ onayı bu rakibi de 16 oyla geçmek zorunda.

- Sahte bağlantılar iki kümede **0/96 ve 0/96** oldu. Gerçek ama yanlı çiftte 95/96 ve 96/96 başarı korundu. Dengeli güçlü çiftte 96/96 ve 96/96.
- Bu sınama adil gürültüden farklıdır. Yeni rakip kesin onayı kontrol eder. Geçici oyları bütünüyle durdurmaz. 44 baytlık öğrenci 48 bayt oldu. Hızlı tablolarla birlikte ayrı ana deney kolu 52 bayt.
- Bir üçüncü işaret ilk ikisinin çarpımına birebir eşit olduğunda dört işaret birleşimi de gözlense bile ayırt etmek mümkün olmadı. Kesin bağ seçilmedi. Erişilemeyen sekiz girdide eşitliğe yarım puan verildiğinde son puan %50. Seçilmeyen sonucu ters çevirme, ayna ve kopyadan devam kontrollerinde 589.824 adım eşleşti.

## Maliyet

AMD EPYC 9V74, GCC 14.2, -O3. run01 içinde seçim ve güncelleme birlikte, ortam üretimi ve tanı kopyaları hariç. Döngü başına ortanca nanosaniye. Süreler donanım ve derleyiciye bağlıdır. İki görev ailesinin giriş dağılımı farklıdır.

| Öğrenci | Değişken durum | Küme 1 | Küme 2 |
|---|---:|---:|---:|
| Keşif PACK | 56 B | 11,72 | 10,80 |
| ACTIVE | 44 B | 12,89 | 12,12 |
| CACHED | 52 B | 9,11 | 8,11 |
| GUARD, tablolu ve sabit rakipli | 52 B | 9,09 | 9,21 |
| Dönüş KEEP | 56 B | 15,01 | 14,27 |
| Dönüş PACK | 56 B | 13,28 | 12,78 |
| FAST | 52 B | 9,39 | 9,05 |
| RANKKEEP | 52 B | 9,25 | 9,08 |

ACTIVE hedefinden yavaştı. Pilot sırasında eklenen CACHED 16.777.216 karşılaştırmada aynı kararı üretti. İki kümedeki tüm ACTIVE ve CACHED gözlem satırları kol adı çıkarıldığında eşleşti. CACHED ek ölçümdür. Önceden belirlenen ACTIVE hükmü değiştirilmedi. FAST, KEEP'ten yaklaşık %37 daha az işlemci süresi kullandı. Aynı tabloyla çalışan RANKKEEP'e göre tutarlı bir hız üstünlüğü yok. Bu nedenle hız kazanımını tabloya bağlıyoruz. Uykuya atfedemeyiz.

Durum baytlarına sabit doğruluk tablosu (20 B), program kodu, yığın ve ortam dahil değil. Toplam bellek veya elektrik tüketimi iddiası yok. Dört işareti tüm durumlarıyla önceden hesaplamak küçüktür. Daha çok girişte tam tablo üstel büyür. Hızlandırma daha büyük ağlara doğrudan genellenemez. Çekirdek C dosyası standart başlıklar olmadan derlendi. Nesne dosyasında çözümsüz dış simge bulunmadı. Tanı, saat, derleme ve dosya işleri sistem araçlarını kullanır.

## Ne aktarılabilir?

Küçük yerel gruplarda iki adayın cevabını bitler halinde saklamak, sabit ödül yönünü rakip yapmak ve belirsizlik sürerken ayırıcı fırsatı seçmek ilerletilmeye değer. Tarihsel öncüller ve birincil kaynaklar TARIH20.md içindedir. Dünya çapında ilk olma iddiası yoktur.

Bir sonraki araştırma sorusu, geçici eski oy kullanıldığında değişecek kararlara küçük bir bütçe koyup ilk 128'deki kazancı koruyabilmek. Yeni sınamada ayrıca dönüşsüz eşte zararlı bir çeldirici, ikiden çok etkin bağ ve daha geniş girişler gerekli. Bu turda gerçek T40 veya Qwen ağı eğitilmedi. Deneyler [AVUL 5A](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/5A/SONUC.md) ve [QHM TEST015](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST015/REV1/SONUC.md) sorunlarından yola çıkan kontrollü CPU sınamalarıdır.

## Tekrar

run01 ile defterin yerel H seçeneğinden oluşan run02, işlemci sürelerini içeren altı CSV dışında bütün CSV dosyalarında birebir eşleşti. Aynı tohumların tekrarı ek istatistiksel örnek değildir. Defterin uzaktaki Colab çalışma zamanı ve Drive bağlama hücresi ayrıca yürütülmedi. Her iki çalışmanın ham kayıtları, ön plan, rapor, kırmızı takım ve kaynaklar arşivde. Özel ağırlık, kişisel veri ve Drive anahtarı yoktur.

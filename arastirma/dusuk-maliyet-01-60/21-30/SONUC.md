# QHM 21–30 • Eski hafıza ne zaman susmalı?

28 Aralık 2026 · Dört görevli · On otomatik aşama · Bağımsız CPU araştırması

**Kısa yanıt, sınırlı bir ortamda evet.** Ağ kendi seçtiği eylemlerin sonuçlarından, eski bir öneriye ne zaman güveneceğini öğrendi. İlişki geri gelmediğinde eski oyun değiştirdiği kararları yaklaşık %92 azalttı. Gerçek dönüşte erken kazancın %76–78'ini korudu. Güven puanının nasıl güncelleneceğini ve eşiğini biz belirledik. Öğrenciye eski kuralın döndüğü söylenmedi.

**Karar:** Basit LEARN yöntemi iki bağımsız kümede de ana 17 koşulun tamamını geçti. Yanıltıcı işaretlerin olduğu bağımsız stres sınamasında kalıcı bellek yanlış uyandı. Ek CLOCK yöntemi bu soruna güçlü bir çözüm adayı. İşlemci maliyeti istenen sınırı istikrarlı biçimde karşılamadığı için ana QHM ve AVUL sürümleri korunuyor.

## 1 • Karar nasıl öğreniliyor?

Bir işaretin eskiden yiyeceği gösterdiğini düşünün. İşaret bir süre anlamını kaybediyor. Öğrenci bağlantıyı saklıyor. Her sekiz seçimden sonra, yaptığı seçimlerde eski işaretin sonucu kaç kez doğru tahmin ettiğini sayıyor. Eski puanın dörtte üçüne doğru sayısı eksi yanlış sayısını ekliyor. Puan 6'ya ulaşınca eski öneri tekrar kullanılabiliyor. Başka bir güçlü bilgi tek başına kararı belirliyorsa eski oy onu geçersiz kılamıyor.

Ağ eski öneriyi susturduğu sırada da yeni sonuçlardan kanıt toplayabiliyor. Önerinin kimliği veya yönü değişirse önceki güven sıfırlanıyor. Girdinin sonuçla ilişkisini ölçmek, o eylemin sonuca neden olduğunu kanıtlamıyor. Bu ayrım özellikle üçüncü bölümde önem taşıyor.

## 2 • Az konuştuğu için mi başarılı görünüyor?

Her ana kümede 192 ayrı başlangıç, her yaşamda 4.096 karar, 10 koşul ve son sürümde 13 kol var. Gerçek dönüş ile dönüşsüz eş aynı geçmişi paylaşıyor. Her öğrenci yalnız kendi seçtiği eylemin sonucuyla güncelleniyor. Aşağıdaki ortalamalar iki kümeyi birleştiriyor. İkili durumda ikinci bir yararlı ilişki Q kesintisiz sürüyor.

| Ölçü | Önceki FAST | Öğrenen LEARN | Rastgele kanıt SHAM |
|---|---:|---:|---:|
| İlişki dönmedi, tekli görevde değişen karar / dünya | 223,18 | 17,51 | 15,87 |
| İlişki dönmedi, ikilide değişen karar / dünya | 112,31 | 8,89 | 7,82 |
| İlişki döndü, tekli ilk 128 ödülü | %59,10 | %57,29 | %51,76 |
| İlişki döndü, ikili ilk 128 ödülü | %62,35 | %61,47 | %58,69 |

SHAM aynı saatte aynı hesapla güven oluşturuyor ama ek puanına rastgele işaretler veriliyor. Ana belleği gerçek sonuçlardan öğrenmeye devam ediyor. SHAM dönüşsüz durumda benzer düzeyde sessiz kaldı. Beceri döndüğünde LEARN ilk 128 kararda tekli görevde 5,53, ikilide 2,78 puan daha yüksek ödül aldı. Ek puanın gerçek geri bildirimle ilişkisi önemli.

- İlk 128'de eski oyun kararı değiştirebileceği fırsatlarda LEARN, tekli gerçek dönüşte %76,43, dönüşsüz eşte %6,96 oranında müdahale etti. İkilide oranlar %76,65 ve %8,10. Bunlar tüm fırsatların toplamı üzerinden hesaplandı.
- Geçici öneri tümden kapalıyken tekli ve ikili erken ödül %51,16 ve %58,41. LEARN'in buna göre tekli puan farkı iki kümede +6,01 ve +6,26. Eşli yaklaşık %95 aralıklar +5,62…+6,39 ve +5,85…+6,67. İkilide farklar +3,18 ve +2,95.
- FAST'a göre gerçek dönüşte ilk 128'de tekli kayıp 1,81, ikili kayıp 0,87 puan. Dönüşsüz durumda müdahalenin azalması benzer oranda ödül artışı sağlamadı. Dönüşsüz tekli koşulda LEARN ve kapalı yöntemin son evre ödülleri %49,96 ve %49,95. Bir kararın farklı olması onun zararlı olduğunu göstermez.
- İki kümenin toplamında 384/384 uzun tekli tam dönüş ve 384/384 ikili tam dönüşle birlikte kesintisiz Q görüldü. Dönüşsüz eşte yanlış kalıcı etkinleşme tekli 0/384, ikili 2/384.
- Eski kural bütünüyle terslendiğinde ilk 128 ödülü LEARN için %53,78, eski izin büyüklüğüne bakan TRACE için %55,38. Zayıf ters ilişkide son evre ödülü LEARN %53,55, FAST %54,72. Çok kısa dönüşlerde de LEARN bazı yararlı fırsatları kaçırdı. Tek yöntem bütün durumlarda üstün değil.

## 3 • Kırmızı takımın bulduğu açık

Eski önerinin o anki seçimi etkilemesini durdurmak kalıcı hafızaya yazılan kanıtı düzeltmiyor. Ödül zaten sık geliyorsa veya eski işaret asıl etkili işaretle birlikte görünüyorsa, eski bağlantı haksız yere güçlenebiliyor.

Kırmızı takım ayrı bir üreticiyle her biri 96 dünyadan oluşan iki yeni küme kullandı. İlk iki satırda eski R'nin gerçek katkısı sıfır. Son satırda güçlü benzerliğe karşın R gerçekten yararlı.

| İki kümenin toplamı | LEARN | Yalnız geçici puanı düzelt | Geçici puanı ve kalıcı izi düzelt |
|---|---:|---:|---:|
| Sık ödülde yanlış kalıcı dönüş | 192/192 | 192/192 | 0/192 |
| Başka işareti taklit edince yanlış kalıcı dönüş | 192/192 | 192/192 | 0/192 |
| Bağımsız gerçek dönüş | 192/192 | 192/192 | 192/192 |
| İlişkili gerçek dönüşte sonda etkin R | 192/192 | 192/192 | 173/192 |

Düzeltme, en güçlü işaret aynıyken eski adayın hâlâ ek bilgi taşıyıp taşımadığına bakıyor. Tüm adaylara uygulayan CENTER ve öğrenilmiş ikincil bağlarla sınırlayan LOCAL bu tablodaki sayımlarda aynı sonucu verdi. Gerçek ilişkide son etkinlik 87/96 ve 86/96 kaldı. Belirlenen alt sınır her kümede 90/96 idi. İlk çözümlerin hiçbiri bütün ek kontrolleri geçmedi.

## 4 • Ek bulgu, ayırıcı kanıt azaldıkça daha yavaş unutmak

Bu bölüm ilk sonuçları gördükten sonra tasarlandı. Yeni iki 96'lık kümede aynı anda iki öğrenci sınandı. LOCAL önceki izin sekizde birini her 32 örnekte siliyor. CLOCK ise gerçekten ayırıcı veri varsa bu miktara kadar siliyor. İki işaret sürekli birbirini kopyalıyorsa eski kanıtı daha uzun koruyor. Durum boyutu aynı kaldı. Formül ve önceden yazılmış beklenti EK30.md içinde.

| Yeni köklerde son durum | LOCAL | CLOCK |
|---|---:|---:|
| 7/8 benzerlik, gerçek R sonda doğru | 169/192 | **192/192** |
| 15/16 benzerlik, gerçek R sonda doğru | 0/192 | **189/192** |
| 7/8 benzerlik, R gerçek değilken herhangi bir kalıcı açılış | 0/192 | 0/192 |
| 15/16 benzerlik, R gerçek değilken herhangi bir kalıcı açılış | 0/192 | 0/192 |

15/16 benzerlikte CLOCK sonda 95/96 ve 94/96 doğru bağ tuttu. Son evre ödülü yaklaşık %67,38'den %67,97'ye yükseldi. Bağ kimliğindeki büyük farkın ödüle etkisi sınırlı, çünkü çoğu örnekte Q zaten aynı seçimi öneriyor. 7/8 ve 15/16 aynı kökleri paylaşır. Tam çakışma halinde bu yöntem eski hatalı bir inancı da gereğinden uzun koruyabilir. Ek deney bağımsız dağılımlarda genel başarı kanıtı sağlamıyor.

## 5 • Daha küçük ve daha ucuz mu?

FAST durum gövdesi 52 bayt. Bir işaretli baytlık öğrenilen puan ve derleyici hizalamasıyla LEARN, CENTER, LOCAL ve CLOCK 56 bayt. Bu sayılara kod, sabit tablolar, yığın ve deney ortamı dahil değil.

| Seçim ve güncelleme, ortanca ns/adım | Küme 1 | Küme 2 | Defter tekrarında 1 / 2 |
|---|---:|---:|---:|
| FAST | 9,57 | 11,04 | 8,64 / 8,61 |
| LEARN | 10,05 | 10,88 | 8,52 / 8,38 |
| CENTER | 17,38 | 20,46 | 16,84 / 16,51 |
| LOCAL | 13,64 | 14,68 | 12,95 / 12,60 |
| CLOCK | 14,52 | 14,83 | 12,62 / 13,20 |

LEARN önceki yönteme yakın işlem süresinde kaldı. CLOCK için izin verilen üst sınır FAST'ın 1,35 katıydı. Ana çiftte 1,52 ve 1,34, tekrarda 1,46 ve 1,53 kat ölçüldü. Dört ölçümün üçünde süre sınırını kaçırdı. Diğer 16 ölçütü geçti. Bu değerler 15 sıra dönüşümlü ölçümün ortancasıdır. GCC 14.2 ve yerel CPU kullanıldı. Elektrik tüketimi ölçülmedi.

Ölçek kolunda 256 işaret 64 yerel gruba ayrıldı. Hangi grubun kullanılacağı girişte görünüyordu. En fazla 16 grubun kullanılacağı bilindiğinde, yalnız erişilen gruplara yer ayırmak durumu 3.584 bayttan 961 bayta indirdi. Kararlar doğrudan adreslemeyle aynıydı. Bunun bedeli ilk çalışmada 18,01 yerine 19,82 ns/adım. Tüm gruplar gerekirse havuz 3.649 bayta çıkar. Bir işaret komşu gruptaysa yerel öğrenci %49,89'da kalırken önceden bağlanmış köprü %55,60'a ulaştı. Aynı köprü yerel görevde gerekli bir işareti kaybetti. Ağ gruplar arası bağı kendisi keşfetmedi.

## Kapsam ve araştırma kararı

Ana hipotez için LEARN'i, yanılgılara dayanıklılık çalışması için CLOCK'u koruyun. Ana sürüme taşımadan önce yalnız az kanıtlı durumlarda düzeltme maliyetini ödeyen bir yöntem, tam çakışmadan sonra yanlış izi bırakma ve yeni işaret gruplarında genelleme birlikte sınanmalı.

Çalışma bağımsız, küçük ve sentetik CPU deneyidir. Qwen ağı veya orijinal T40 eğitilmedi. Özel ağırlık kullanılmadı. Ana iki kümenin toplamı 49.920 yaşam satırı içeriyor. Aynı köklere bağlı yöntem ve koşullar bağımsız tekrar değildir. Nihai defter H seçeneğiyle yerelde yürütüldü. Ham davranış kayıtları ve kırmızı takım sonuçları birebir eşleşti. İşlemci süreleri ve bunlara bağlı hükümler değişebildi. Uzak Colab ve Drive bağlama adımı bu sınamanın parçası değildi.

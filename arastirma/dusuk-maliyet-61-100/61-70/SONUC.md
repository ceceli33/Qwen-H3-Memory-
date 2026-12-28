# QHM 61–70 · Ağ ne zaman yardıma ihtiyacı olduğunu öğrenebilir mi?

28 Aralık 2026 · Bağımsız C11 CPU araştırması · İki ayrı 256 dünya kümesi · 45.056 ana kayıt

**Evet, yerel tahmin hataları tekrarlanan bir yapı taşıyorsa ve geçmişte neyin işe yaradığı gözlenebiliyorsa.** TRACE, güçlü ilişki koşulunda yardımın mümkün olduğu turların %94,83’ünde istekte bulundu. Doğru eşi ilk istekte bulma oranı %90,29. Hiç istekte bulunulmayan fırsatlar da bu ikinci oranın paydasında. Yardımın mümkün olmadığı turların %24,65’inde de gereksiz yere uyandı.

Dört çıkışın toplam doğruluğu %68,71’den %72,87’ye yükseldi. Kazanç iki kümede +4,16 ve +4,16 yüzde puan. Yaklaşık %95 eşleştirilmiş güven aralıkları sırasıyla 4,11–4,22 ve 4,10–4,22 puan. **%90,29 eş seçimini ölçüyor. Ağın genel doğruluğu %72,87.**

## 1 · Ağ ihtiyacını nasıl çıkardı?

51–60’ta %85 güvenilir bir ihtiyaç ipucu ve sabit aracı tablosu vardı. Burada ihtiyaç kimliği veya doğru adres verilmiyor. 16 grubun rastgele dizildiği halkada yardım isteyen grup yalnız iki komşusunu tanıyor. Diğer 15 grup kendi ikili işaretlerinden oluşan bir geçmişe sahip. İsteyen, çağırdığı grubun bildirdiği bir komşu adresini kendi kayıtlarına ekliyor. Hangi adresi arayacağına kendisi karar veriyor. Yardımcılar sabit davranıyor. 51–60’taki aracıların da öğrendiği iki kademeli tabloyu aynen bağlamadık. Bu araştırma, öğrenilen yönlendirmeyi doğrudan keşfedilmiş adreslere uyguluyor.

Her tur önce dört çıkış için 64 girdi ve gözlenen sonuç var. Öğrenci her çıkış için yerel girdinin kendisini mi tersini mi kullanacağını geçmiş uyumdan seçiyor. Geriye dört hata dizisi kalıyor. Güçlü koşulda gerçek yönün hata olasılığı her kanalda %31,25. İki çıkışın hataları bazen aynı dış kaynaktan geliyor. Bazen de erişilemeyen ortak neden var. Tek başına çok hata yapmak ya da birlikte yanılmak yardım çağrısı için yeterli olmayabiliyor.

TRACE, bu dört dizinin altı ikili uzaklığını hesaplıyor. Her eşin altı küçük tamsayı ağırlığı ve bir güven sayacı var. İlk 192 tur ve ara keşifler dışında kanıt yetersizse iletişim uyuyor. Uyandığında en çok iki eşten yanıt alıyor. Hangi çıkışlarda düzeltme yapacağına önceki 64 örneğe göre karar veriyor. Sonraki 64 örnekteki gerçek hata azalması seçilmiş eşlere ait ağırlıkları güncelliyor. Gelecekteki sonuçlar ilk seçimi yönlendirmiyor.

Tasarımcı dört kanal, ikili hata uzaklıkları, sabit pencere, eşik ve güncelleme biçimini belirledi. TRACE hangi hata örüntüsünün hangi eşi yararlı kıldığını öğreniyor. Gözlem türünü veya amacını kendiliğinden icat ettiği gösterilmedi. İki aday da çağrıldığı için ikisinin sonraki sonuçlara katkısı ölçülebiliyor. Davranışın dünyayı değiştirdiği bir görevde bu değerlendirme doğrudan geçerli olmayabilir.

## 2 · Adres keşfi ve karar kalitesi

Her dünya 512 öğrenme ve 256 ölçüm turu içeriyor. Ölçümde de güncelleme sürüyor. Aşağıdaki sayılar tekrarlanan güçlü ilişki koşulunda dünya başına oranların ortalaması. İlk isabetin paydası yardımın mümkün olduğu turlar. Gereksiz uyanmanın paydası diğer turlar.

| Yöntem | İlk isabet | Gereksiz uyanma | Dört çıkışta doğruluk | Ölçümde çağrı |
|---|---:|---:|---:|---:|
| Yalnız yerel tahmin | %0 | %0 | %68,71 | 0 |
| Yalnız ilk iki komşu | %0 | %100 | %68,65 | 512 |
| Rastgele adres | %6,72 | %100 | %69,26 | 512 |
| En hatalı kanala göre seçim | %13,71 | %100 | %69,56 | 512 |
| LOCAL, yedi ön tanımlı hata sınıfı | %90,14 | %16,42 | %72,86 | 283,07 |
| TRACE, öğrenilen eş ağırlıkları | **%90,29** | %24,65 | **%72,87** | 305,88 |
| TRACEALL, sürekli sorgu | %95,04 | %100 | %73,06 | 512 |

Denetçi aynı uyanma anlarında ve aynı adres defterinde rastgele iki eş seçse ilk isabet %6,44, doğruluk %69,26 olacaktı. Bu anlık karşılaştırma öğrenmeye aktarılmadı. Rastgele yöntem kendi geçmişiyle ayrıca çalıştı. Sonuçlar adresleri sıfırdan hiç yoklamadan bulma iddiasını desteklemiyor. Ölçümde ortalama 15 farklı eşin tamamıyla temas edildi. Kazanç doğru zamanda doğru adrese öncelik vermekten geliyor.

## 3 · Sınırlar ve başarısızlıklar

| TRACE koşulu | Yardım fırsatını yakalama | İlk isabet | Yerel doğruluğa katkı |
|---|---:|---:|---:|
| Tekrarlanan güçlü yapı | %94,83 | %90,29 | +4,16 puan |
| Zayıf yapı | %17,34 | %5,63 | +0,15 puan |
| Eski eşlerin yer değiştirmesi | %65,46 | %36,53 | +1,76 puan |
| Yalnız tek çıkış etkileniyor | %12,84 | %1,09 | +0,04 puan |
| Her tur bağımsız hedef | %17,61 | %1,21 | +0,10 puan |
| İlişki 0–64 adım içinde kopuyor | %30,12 | %18,85 | +0,22 puan |

Son satırda potansiyel kaynak kaydı, yeni pencerede sıfır adım sürenler dahil sayılıyor. Zayıf koşulun %50 ilk isabet hedefi iki kümede de geçilmedi. Uyku kapatıldığında bu koşul %18,46’ya çıktı. Uyanmayı sıklaştırmak tek başına çözmedi. İpucu olmadan rastgele bir hedef öngörülemedi. Hiç uyanılmayan turlar da kaçan fırsat olarak sayıldığı için az çağrı yapan yöntemin isabeti sürekli rastgele seçimin altına düşebiliyor.

Aynı yerel geçmişi koruyup dışarıdaki yardımcı ilişkiyi giderdiğimizde TRACE %12,47 oranında uyandı. İlişki yalnız geçmişte geçerliyken de oran %12,47 idi. Bunlar devam eden keşfin maliyeti. Bağımsız kırmızı takım deneyinde yalnız hataya bakan seçici ikiz dünyalarda 3.145.728 kararda aynı davranışı gösterdi. Sonraki gerçek yararı izleyen yöntemin son evredeki çağrı oranı yararlı eşte %99,56, rastgele eşte %12,58 oldu. Kırmızı takım tanısında tek eşin adresi hazırdı.

## 4 · Unutma ve uyku

LOCAL hata çiftini yedi durumdan birine yerleştiriyor. Her durum için hızlı ve yavaş güven izlerinin önceki tahminlerini yeni veride karşılaştırıyor. Eşler değişince ilk isabet yavaş sabitte %26,26, uyarlanan LOCAL’da %40,87, hızlı sabitte %44,42 oldu. LOCAL yavaş yöntemi iki kümede de geçti, hızlı sabiti geçemedi. Ayrı unutma deneyinde uygulanan ödül de en iyi sabit yöntemi geçmedi. Tek bir unutma hızı önermiyoruz.

TRACE değerlendirme süresinde sürekli etkin karşılığına göre %40,26 daha az çağrı yaptı. Öğrenme dönemi de dahil edildiğinde 1.536 yerine ortalama 1.064,27 çağrı, yaklaşık %30,71 azalma var. Ölçümde doğruluk kaybı 0,19 puan. Her yanıt 64 bit geçmiş, 64 bit yeni işaret dizisi ve bir komşu adresi içerirse yaklaşık 17 bayt eder. Bu mantıksal hesap paket başlıklarını, talep adresini ve fiziksel iletim giderini içermez. Yardımcıların geçmiş üretme maliyeti ortadan kalkmıyor. Uyuyan bölüm dış sorgu ve düzeltme yoludur.

| Yöntem | Durum | Küme 1 ns/tur | Küme 2 ns/tur |
|---|---:|---:|---:|
| SELF | Ek yönlendirme yok | 23,54 | 22,17 |
| LOCAL | 247 B | 76,06 | 79,92 |
| FULL | 247 B | 93,39 | 92,01 |
| TRACE | 122 B | 102,95 | 103,37 |
| TRACEALL | 122 B | 115,40 | 110,84 |

Yerel GCC 14.2.0, 11 tekrarın ortancası. İki kümede TRACE kendi sürekli etkin karşılığına göre süreyi %10,79 ve %6,74 düşürdü. LOCAL daha fazla durumla daha hızlıydı. Durum boyutları bağımsız yapının kalıcı alanı. Zamanlama sürücüsü ortak geniş alan kullanır. Dünyalar önceden üretilir. Hesaplama, karar, yönlendirme, istenen veriye erişim, güncelleme ve sağlama dahil. Sistem belleği, sensörler, gerçek uzak iletim, fiziksel uyku ve enerji tüketimi ölçülmedi.

## 5 · Ek araştırma · Zayıf kanıtı nasıl kurtarabiliriz?

Ana koşuların ardından 128 yeni dünyada aday taraması yapıldı. Sonra 256 ayrı dünyada beş ayar tekrar sınandı. Bu bölüm ana kabul kuralını değiştirmez. Karşılaştırmada bir ihtiyacın dört geçmiş pencere boyunca aynı kalabileceğini varsaydık.

İlk yöntemde hata çiftlerinin uzaklığı sabit bir sayıya göre ölçülüyordu. Yeni yöntemde her çiftin uzaklığını aynı turdaki altı uzaklığın ortalamasıyla karşılaştırıp farkı ikiyle çarptık. Merkez ve ölçek birlikte değişti. Hangisinin ne kadar katkıda bulunduğu ayrıştırılmadı.

| Yerel geçmiş | Eş geçmişi | Hesap | İlk isabet | Doğruluk | Tur başına geçmiş yanıtı |
|---|---:|---|---:|---:|---:|
| 64 | 64 | Sabit referans | %4,98 | %62,09 | 2,52 B |
| 64 | 64 | Yerel ortalama | %15,90 | %62,38 | 4,68 B |
| 256 | 64 | Yerel ortalama | **%60,30** | **%64,03** | 6,53 B |
| 256 | 256 | Yerel ortalama | %66,26 | %64,50 | 27,81 B |
| 256 | 64 | Yerel ortalama, uykusuz | %85,07 | %64,58 | 16,00 B |

Bayt sütunu yalnız geçmiş yanıtlarını sayıyor. 256/64 ayarı tam geçmişli 256/256’ya göre bu veriyi yaklaşık %76,5 azalttı. Başlangıçtaki 64/64 ayarından daha fazla iletişim kullandı. Yerel 256 gözlemin birikmesi de ek süre ve bellek istiyor. Uzun geçmişin tek başına katkısı sınırlıydı. İlk 128 dünyada sabit referansla 64’ten 256’ya çıkmak ilk isabeti %5,22’den %5,43’e taşıdı.

**Araştırma kararı** 256 yerel ve 64 uzak gözlem ayarını aday olarak tutmak. Sonraki sınama sabit pencere ve kalıcı ihtiyaç varsayımını kaldırmalı. Aynı fiziksel süre, iletişim bütçesi ve gerçek değişim gecikmesiyle iki ayar karşılaştırılmalı. Bu kanıt sentetik CPU deneyine ait. Qwen, AVUL T40, doğal dil veya gerçek ağ donanımı üzerinde doğrulama yapılmadı.

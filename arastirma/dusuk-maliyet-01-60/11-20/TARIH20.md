# 11–20 · Aynı 102 keşifte daha çok bilgi, daha çok yanlış alarm mı?

**Yöntem notu · 28 Aralık 2026.** Buradaki sayısal öngörü, iki sabit açıklamayı karşılaştıran bir hesap. Ana deneylerin sonuçları ve kabul ölçütleri ayrıdır. Bu ek hesap mevcut planın eşiklerini değiştirmez.

## 1. En eski ipucu

Birinci işaretin sonucu belirlediğini düşünelim. İkinci işaret hep artıysa iki işaretin çarpımı da aynı sonucu verir. Öğrenci bu koşulda bin kez daha deneme yapsa bile hangi açıklamanın geçerli olduğunu öğrenemez. En değerli gözlem ikinci işaretin eksi olduğu bir seçim olabilir.

Bu mantığın izini en az 1620'ye sürebiliyoruz. Francis Bacon birlikte görülen iki etkeni ayıracak özel bir örneğin özellikle aranmasını önerdi. Burada sinir ağına uygulanacak ders, deney hakkını rakip açıklamaların **farklı sonuç beklediği** örneğe harcamaktır. Ödül gürültülü olduğunda tek örneğe güvenilmez. Aynı ayrımın tekrar sınanması gerekir.

### Birincil kaynaklar ve sınırları

| Tarih ve doğrulanan metin | Metindeki fikir | QHM için çıkardığımız ders |
|---|---|---|
| 1620 · Francis Bacon, [Novum Organum, II. kitap, XXXVI](https://www.gutenberg.org/files/45988/45988-h/45988-h.htm) · [ilk baskı kaydı](https://catalogue.etoncollege.com/B46950) | Sıkça birlikte görülen açıklamaları ayıran gözlemi özellikle ara. | Farklı sonuç öngörülmeyen seçim bir rakibi öne geçiremez. Bu bir yöntem öncülüdür. Bacon'a modern bir öğrenme algoritması atfetmiyoruz. |
| 1885 · Hermann Ebbinghaus, [Memory: A Contribution to Experimental Psychology, bölüm VII, §28](https://psychclassics.yorku.ca/Ebbinghaus/memory7.htm), 1913 İngilizce çeviri | Hatırlamayı, aynı malzemeyi yeniden öğrenirken tasarruf edilen emekle de ölçer. | Eski yolun değerini aynı beceriye dönmek için gereken gözlem sayısı ve hesap maliyetiyle ölç. İnsan belleğindeki sayısal sonuçlar yapay öğrenciye taşınamaz. |
| 1926 · R. A. Fisher, [The Arrangement of Field Experiments, s. 512–513](https://pdixon.stat.iastate.edu/stat571/readings/Fisher%201926.pdf) | Etkenleri birlikte değiştirerek aynı deneyde birden çok karşılaştırma yapar ve etkileşimleri sınar. | İki işaretin dört birleşimini gözlemek değerlidir. Üçüncü bir işaret çarpımı aynen taklit edebildiğinden bu tek başına yeterli olmaz. |
| 1952 · Claude Shannon, [Presentation of a Maze-Solving Machine](https://www.jonglage.net/theorie/notation/siteswap-avancee/refs/books/Claude%20Shannon%20-%20Collected%20Papers.pdf#page=717) | Öğrenilmiş bir alana girince depolanan yerel yöne döner. Eski yolun işlemediği durumda yeniden keşfe geçebilir. | Arşivdeki bir kuralı doğrudan karara bağlamadan önce geçici okumayı ayrı ölç. Shannon'ın makinesinde konum hazır bir adres sağlar. QHM'de bu adresin hatası ve maliyeti de var. |
| 1959 · Herman Chernoff, [Sequential Design of Experiments, s. 758–759](https://scispace.com/pdf/sequential-design-of-experiments-35s4z9r8a6.pdf) · [DOI](https://doi.org/10.1214/aoms/1177706205) | Geçmiş bulgulara göre eldeki hipotez ile güçlü alternatifini ayırt edecek bir sonraki deneyi seçer. | Bizde olası deneyler o anda sunulan iki seçenek. Tek bir anlaşmazlık biti, Chernoff'un olasılık modelini ancak kabaca temsil eder. |
| 1992 · Yoav Freund, H. Sebastian Seung, Eli Shamir ve Naftali Tishby, [Information, Prediction, and Query by Committee](https://papers.nips.cc/paper/1992/file/3871bd64012152bfb53fdf04b401193f-Paper.pdf) | İki modelin anlaşamadığı girdileri rastgele akıştan süzerek sorgulamayı inceler. | En çok oy alan iki açıklama bir tür küçük kurul gibi kullanılabilir. QHM'de her seçimin ödüle etkisi var ve kurul üyeleri Bayes dağılımından örneklenmiyor. Makalenin kazanç garantisi doğrudan geçerli olmaz. |

Bu tarama bir tarihsel öncelik iddiası taşımaz. Ayrıştırıcı örnek seçimi, yerel yön saklama ve yeniden öğrenme tasarrufu için açık öncüller var. Bu kola özgü araştırma sorusu, sınırlı işaret ve sayaçlarla hangi koşulda yanlış bağlantının önüne geçilebildiğidir.

## 2. Bağımsız yöntem denetimi

İlk hattın `KIRMIZI.md` kaydında çarpımın tekli işareti taklit ettiği ortamda basit sayacın yanlış bağlantıyı öğrendiği görülüyor. Dört birleşimi ayrı puanlayan RESIDUAL bu hatayı önledi. Ancak yanlı gerçek çiftte iki kümenin 96'şar kökünden yalnız 5 ve 1'inde doğru işaretle bağlantı kurabildi. Her ortamda yüksek kanıt istemenin maliyeti yüksek. `TARIH.md` içindeki ucuz sayaç önerisinin önüne hangi kanıtı satın alacağımız sorusu yerleşiyor.

- **Aynı bütçe.** Ortak kura 1.024 konumun tam 102'sini seçmeli. Geri kalan 922 adım aynı seçim kuralını izlemeli. Geçmişleri ayrışan iki öğrencinin aynı eylemi yapması beklenmez. Her kol yalnız kendi sonucunu görür. Gerçek hedef ve ters işaret bilgisi sadece denetçide kalır.
- **Fırsat ile kullanım ayrı.** `active.h` içindeki `act_pick` henüz birincisi belirlenmemişken ve bir yol onaylıyken kuraya döner. Ek seçim etkisi yalnız iki seçenekten birinde görüş ayrılığı varsa oluşur. 102 keşif hakkının kaçı böyleydi, kaçında seçim ortak kuradan farklıydı, bunların kaçı gerçek rakibi ayırdı? Bunları ayrı saymak mekanizmayı açıklar.
- **Yanlış çift kontrolü.** Tekli ya da çift hedefi değiştirip seçilebilir tüm girdilerde sonucu aynı bırakan iki dünya kur. Örneğin üçüncü işaret her zaman ilk ikisinin çarpımı olsun. Dört birleşim de görülebilir. Bu iki dünyadaki seçimin ve model durumunun aynı kalması gerekir. Üçüncü işaretin eşitliği bozabildiği yeni girdilerde iki açıklamayı ayırt edebilmek artık ölçülebilir.
- **Rakip eksikliği.** Hep artı sonuç veren bir ortamda hep artıya yakın bir çift, diğer değişkenlerden daha güçlü görünebilir. Sabit artı ve eksi tahminlerini de onay sınamasına ekleyen bir kontrol kur. Bunun gerçek fakat dağılımı yanlı çiftteki bedelini göster.
- **Dönüşün bedeli.** `fast.h` içindeki iki bitlik sıralamada yüksek bit farklıysa alt bit kararın yönünü değiştiremez. Geçici aday yalnız alt bite yazıldığından, güncellemeden önce aynı anda adayı kapatıp ortak eşitlik kurasıyla sınamak mümkündür. Yüksek bitler farklıyken değişen tercih sayısı tam sıfır olmalı. Ayrıca aday kapalıyken baştan yürütülen eşin 128 seçimlik ödülüne bak. Tek adımlık denetim sonraki deneyimin değişmesini kapsamaz.

## 3. Sayısal öngörü ve yanlışlanma koşulu

Bir denetim örneğinde iki **sabit** işaretli açıklamanın, tek bir seçenekte ayrışma olasılığı p olsun. İki bağımsız seçenek sunulduğunda rastgele seçimde bu olasılık p, ayrışan seçenek varsa onu seçen kolda 2p − p² olur. Kazanç p(1 − p). Seçenekler bağımlıysa daha genel ve doğrudan ölçülebilir kazanç, yalnız bir seçeneğin ayrıştırıcı olduğu adımların oranının yarısıdır. Karşılaştırma aynı iki açıklama ve eşit olasılıklı kura gerektirir.

**Örnek varsayım.** p = 1/8 ve 102 keşif fırsatının her birinde hedefleme açık. Rastgele seçim ortalama 12,75, hedefli seçim 23,91 ayrıştırıcı örnek getirir. İki seçenek de aynı ölçüde ayrıştırıcıysa o adımda yönlendirmenin yararı sıfır olur. Bağımsız bir iki-aday denetiminde bu örnek sayıları çok sayıda tekrarda yaklaşılacak beklentilerdir.

İki adayın işaretleri sabitken uyuştukları örnekte oy farkı değişmez. Ayrıldıklarında doğru adayı destekleyen sonuç farkı 2 artırır, karşı işaret 2 azaltır. Dolayısıyla 16 oy üstünlüğü için en az 8 net ayrıştırıcı destek gerekir. Aşağıdaki tablo yalnız keşif örneklerinin sonundaki **bir yönlü** farkı verir.

| Doğru adayı destekleme olasılığı | Rastgele seçimde fark ≥ 16 | Hedefli seçimde fark ≥ 16 |
|---|---:|---:|
| %72 | %29,12 | %73,59 |
| %60 | %8,21 | %28,71 |
| %50, bilgi yok | %1,78 | %6,21 |

Hesapta D farkın yarısı, q seçilmiş örnekte ayrışma olasılığı, r destek olasılığıdır. Başlangıçta D sıfırdır. Aşağıdaki yineleme üç olasılığı her adımda dağıtır. Sonunda D ≥ 8 olan kütle toplanır.

```text
P_yeni(d) = (1−q) P(d) + qr P(d−1) + q(1−r) P(d+1)
```

**1/64 koşulu.** Aynı bağımsızlık varsayımlarıyla 102 keşifte ortalama 1,59 yerine 3,16 ayrıştırıcı gözlem elde edilir. %72 destekle yalnız keşiflerden +16 oy üstünlüğüne ulaşma olasılığı %0,00152'den %0,11063'e çıkar. Kusursuz yönlendirmenin bile getirdiği ortalama ek kanıt yalnız 1,57 gözlemdir. Bu koşulda ana deneyin başarı şansı 922 normal adımın da ne kadar ayrıştırıcı örnek sağladığına bağlıdır.

Bu birim hesapta eşik **son adımda** değerlendirilir. Asıl uygulamada tüm 1.024 örnek puan getirir, aday sırası ve işaretler değişebilir, değerlendirme her 32 gözlemde yapılır ve onay için ayrıca 112 mutlak oy gerekir. Dolayısıyla tablo deneydeki kalıcı kabul yüzdesini tahmin etmez. Bilgisiz ortamda bile sabit bir fark eşiğinin aşılma olasılığının neden yükselebileceğini gösterir. Çözüm adayı, bir çifti önerdikten sonra işaretini sabitleyip yalnız sonraki ayrıştırıcı örneklerde ayrı doğrulamaktır. Yeni eşiği mevcut sonuca bakıp değiştirmemek gerekir.

## 4. Eski bilgiye en ucuz dönüş için ek öneri

Dönüş anında yalnız denetçi iki kopya ayırır. Birinde saklanan yol korunur, diğerinde yalnız o yolun öğrenilmiş izi ve yönü temizlenir. İkinci sürekli bağ, geri kalan öğrenci durumu, kura ve seçenek dizisi korunur. İki kopya da yeni deneyimden yeniden öğrenebilir. Öğrenciye evre bilgisi verilmez.

İlk 128 adımda aynı işaretle yeniden erişime kadar geçen adım sayısını her iki kolda 128 ile sınırla. Hiç dönmeyenlerin sayısını ayrıca ver. Dönüş anında uyuyan bir izi bulunan ve bulunmayan köklerin sonuçlarını da ayrı göster. Silinmiş kopyanın bekleme süresinden korunanınkini çıkar. Pozitif fark yeniden öğrenmeden kazanılan adımlardır. **Bu tasarrufu yalnız başarılı kopyalar üzerinden hesaplama.** Dönüşsüz eşte hatalı geçici tercih sayısı, ilk 128 ödülü, ikinci bağın korunumu ve toplam CPU maliyeti birlikte değerlendirilmelidir. Bu ek öneri, önceden belirlenmiş deney kararının yerine geçmez.

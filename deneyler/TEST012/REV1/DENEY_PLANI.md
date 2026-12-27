# TEST012 REV1 · Deney planı

Amaç, yeni hücrelerin geçmiş deneyimlerden öğrendiği payı, hücre elemenin maliyetini, gürültüde değişim algılamayı ve uyku sırasında kayıt seçimini birbirinden ayırmak.

## Deney düzeni

Donmuş ağ işaretleri okur. Öğrenci üç kararın ardından tek bir toplu stok sonucu alır. Öğrenciye doğru eylem, gizli kural, değişim zamanı ve seçilmeyen eylemin sonucu verilmez. Dış ölçümdeki önekler eğitimde kullanılmaz. Özellik ölçeklemesi iki ortamın da etiketsiz örneklerini görür. Yalnız eski ortamla ölçekleme kontrolü ilk zamanlamada yer alır.

O eski, N yeni görevdir. N1 ilk yeni görev bölümüdür. O2 yeni görevin ardından eski göreve dönülen bölümdür. O2 sırasında hem eski hem yeni görev doğruluğu ayrı ölçülür. Bir devre 16 turdur.

| Soru | Akış ve karşılaştırma | Birincil ölçüt |
|---|---|---|
| A · Büyüme | O1 → N1 → O2. Yeni hücre açma ve geçmişi yeniden işleme ayrı ayrı açılır. Kullanıma göre olgunlaşma iki kontrolle karşılaştırılır. | O2 sonunda yeni görevde hem dar bütçeli hemen büyümeye hem eş zamanlı rastgele doğuma karşı en az +2 puan |
| B · Budama | 256 hücreli ağ 32 etkin hücreye iner. 768 tur O ardından 256 tur N gelir. | N dönüşünden 16 tur sonra küçük katsayıları elemeye karşı en az +2 puan |
| C · Değişim | Aynı geçmişten 704 turluk dallar başlar. Gürültü gerçek değişimden 96 tur önce, aynı anda veya 96 tur sonra gelir. | Gürültüde en az %70, temiz değişimde en az %85 yakalama. Sabit gürültüde en çok %15 açık süre. SABIT48’e göre bekleme artmamalı |
| D · Uyku | O1 → N1 → uzun O2 → N2. Düz akış, N1 sonunda 80 turluk tersleme ve kalıcı kural değişimi. | Geçici bozulmadan sonra izsiz O2 puanında rastgele ve tekrarsız yönteme en az +2 puan. Düz ve kalıcı akışta tekrarsız kola göre en fazla 1 puan kayıp |

Uyku sırasında her sekiz devrede bir kayıtlar yeniden değerlendirilir. Yeni çevre sonucu gelmez. Deneyim seçimi, diğer kayıtların gözlenen sonucu ne kadar iyi öngördüğüne dayanır. Rastgele ve eş sayılı ödül kontrolleri her uykuda seçici kolla aynı sayıda yazım yapar.

## Değerlendirme

- 76 aşama, üç ön kontrol, dört deneyin on sekizer eşli koşusu ve bir zaman ölçümünden oluşur. Her deneyde üç bağımsız köken, ikişer dünya ve üçer zamanlama kullanılır.
- Bir kol farkı önce aynı dünya ve zamanlamada hesaplanır. Dengeli tasarımda her köken için altı değer ortalanır. Sonra üç kökene eşit ağırlık verilir. Aynı kökenin farklı akışları bağımsız kanıt sayılmaz.
- Geçerli bir davranış sonucu için birincil eşikler, yan koşullar ve koruma sınırları birlikte aranır. Yön koşulu konmuş ölçütlerde en az iki köken olumlu yönde olmalıdır. Mutlak oranlarda olumlu yön, o kökenin eşiği karşılamasıdır. Başarısız birincil ölçüt tek tek köken çıkarıldığında da düzelmiyorsa hüküm olumsuzdur. Sınırda kalan veya tanımsız sonuçlar belirsizdir.
- Koruma sınırları eski görevde ve ölçüldüğü yerde erken doğrulukta en fazla 2 puan kayıp, ödülde en fazla 0,02 düşüş, koşu başına en fazla 0,50 ek ölümdür. Erken doğruluk 16, 64, 128 ve 256. tur ölçümlerinin ortalamasıdır.
- A verimliliğinde tam büyümeye göre en çok 1 puan kayıp ve 0,75 CPU oranı aranır. D tasarrufunda B deneyindeki kanıtla eleme, budamasız kola karşı en çok 2 puan kayıp ve 0,85 CPU oranıyla sınanır. Ölçüm tek işçide aynı akışta üç kez tekrarlanır. Oran her iki kolun en küçük sürelerinden hesaplanır.
- C’de 320 tur içinde ilk alarm yakalama sayılır. Kaçan dala 320 tur yazılır. Gürültülü bekleme yalnızca üç 0,60/0,40 dalını içerir. 0,80/0,20 temiz dalı ayrı tutulur. 0,55/0,45 zor koşulu hükme girmez. Ödüle göre ek üstünlük için iki yöntem de ana hedefleri tutturduğunda en az 32 tur kısa bekleme ve en çok 5 puan ek açık süre gerekir.

## Açık veri düzeni

`sonuc.json` içinde üç elemanlı ölçüm dizileri anonim üç kökenin aynı sıradaki özetleridir. İstisna olan `cpu_s` dizileri üç süre tekrarını saniye cinsinden verir. A, B ve D tablolarında doğruluk değerleri yüzde cinsindendir. `C_akis` her dalda köken başına altı eşleşmenin yakalama sayısını ve bekleme toplamını verir. `koruma` alanı eşli farkları taşır. A’da büyümesiz kol, B’de küçük katsayıları eleme, C’de SABIT48, D’de rastgele yazım, tasarruf ölçümünde budamasız kol referanstır.

`python dogrula.py` veya `python dogrula.py sonuc.json` ile özet hesaplarını denetleyebilirsiniz. [Sonuçlarda](SONUC.md) bekleme düzeltmesi ve yorum sınırları yer alır.

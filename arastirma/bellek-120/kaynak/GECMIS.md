# QHM 120 · Eski deneylerden gelen denetim soruları

**Kapsam.** Aşağıdaki sayılar QHM 117–119'a aittir. Bu belge yeni çalışmanın öncesindeki risk incelemesidir. Önerilen karşılaştırmaların hangilerinin yapıldığını 120'nin çalışma planı ve sonuç kayıtları gösterir.

## Beş yetenek için ayırt edici sınamalar

| Yetenek | Eski deneyde görülen risk | Yeni deneyde sorulacak soru |
|---|---|---|
| Bağın yararını öğrenme | QHM 119'da, iki ipucunun 16 olaydan birinde ayrıştığı koşulda yalnız ayrışmada puan güncellemek sabit dünyada 2.700 yerine 2.950 doğru verdi. Güvenilir kaynak değişince 2.624 yerine 2.443 doğru verdi. | Bağ açık ve kapalıyken tahminler ayrışıyorsa o adımda gelen rapor hangisini destekliyor? Puanın seçimi etkilediğini görmek için yalnız yarar etkisini kaldırıp aynı akışı yeniden kullan. |
| Kullanılmayan bağı zayıflatma | Geçmiş ödül geleceği haber verdiğinde 384 nadir kaydın 281'i, son kullanım kuralıyla 127'si korundu. Ödülün anlamı dönünce sayılar 5 ve 120 oldu. | Sessiz dönemde kaç bağ kayboluyor? Geri dönüşte, henüz ilk yeni raporu görmeden kaç yanıt doğru? Yalnız zayıflamayı kapatınca bu iki sayı nasıl değişiyor? |
| Yanlış bağı yerel olarak geri çekme | Tek tek olumsuz görülen 83 bağı birlikte kapatmak 84 yanlışı düzeltti, 27 doğruyu bozdu. 119'un ayrı ana deneyinde 503 bağ kapanırken 561 bağ açıldı. | Gerçekte uygulanan değişimden sonra aynı bölgenin diğer yanıtları ve korunan eski işaretler ne oldu? Açma, kapama, net büyüme ve sonraki doğruluk ayrı sayılmalı. |
| Uykuda pekiştirme | 119'un bağımsız rapor koşulunda 691 / 1.024 doğru, uyku tekrarıyla 856'ya çıktı. Aynı işlemleri aynı sırayla uyanıkken yapmak da 856 verdi. Eski 49 doğru bozuldu, 40 yanlış düzeldi. | Pekiştirme kapatılınca ne değişiyor? Aynı raporlar daha erken veya eşit sayıda uyanık güncellemede işlenirse yarar sürüyor mu? Tekrar sırasında eski rapor yeni oy sayılmamalı. |
| Gereksiz hesabı azaltma | 119'da yerel çözümü gerektirmeyen bölgeleri atlamak aday çözümü sayısını 17.280'den 11.024'e düşürdü. Bütün bölgeler değişince süre kazancı yoktu. | Aynı kuralları tam tarayan kolla her adımda aynı karar ve öğrenme durumu korunuyor mu? Daha az çözüm, daha kısa süre ve daha az elektrik tüketimi ayrı ayrı ölçülmeli. |

## Süreklilik sınaması

1. Her adımda tahminleri geri bildirimden önce kaydet. Rapor gelmeyen adımda belirli bir cevabı ödüllendirme. Doğru sonuçlar, değişim zamanı ve gelecek bildirimler yalnız değerlendiricide kalsın.
2. Aynı dünyada ağın puanları, etkin bağlantıları, bekleyen öğrenme izleri ve tüm sayaçları ertesi güne taşınsın. Arada kaydedip yüklenen sürüm, aynı akışın kesintisiz sürümüyle sonraki her adımda eşleşsin. Kalıcı ağırlıkların tek başına eşitliği bu sınama için yeterli olmaz.
3. Sabit ilk beş yanıtla değişebilir son dört yanıtı her bölgede ayrı say. Sabitleri korumak, gün içinde öğrenilen doğru bir yanıtı korumayı garanti etmez. Son gün ortalamasına ek olarak geçici kayıpları ve değişimden sonraki ilk kararları da göster.
4. Her dünyada aynı bildirimler tüm karşılaştırmalara verilsin. Deneyler, farklı yapay dünyalar üzerinden eşli karşılaştırılsın. Aynı dünyada yinelenen adımlar bağımsız tekrarlar gibi kullanılmamalı.
5. İlk öğrenme tamamlandıktan sonra sabit doğrularla gereksiz değişimi kontrol et. QHM 117'de tüm yanıtlar başlangıçta doğru olmasına rağmen 64 dünyanın 63'ünde büyüme yaşandı. QHM 118'de durgun 128 dünyanın hiçbirinde zorunlu büyüme görülmedi.
6. Altı adım boyunca aynı yanlış raporu almak ve altı adımlık gerçek değişim yaşamak aynı gözlemleri verebilir. Ayrışan bir rapor gelmeden bu iki durumu kesin ayırma iddiası desteklenmez. Yanılma süresini ve dürüst bildirimler dönüşündeki toparlanmayı ayrı ölç.

## Birikimli sayısal hata

QHM 119'un tek yazım için hesapladığı güvenlik payı her gün yeniden harcanırsa toplam yuvarlama hatasını sınırlamayabilir. Sabit temel katsayılar **b**, koruma yönleri **D** ve güncel dört ek katsayı **z** kullanılarak ilk beş ağırlık her seferinde **b + Dz** olarak kurulabilir. Bu durumda ilk beş girdiye ait katsayı değişimi her adımda aynı başlangıca göre sınanır. Diğer seçenek, art arda yapılan değişimlerin hata sınırlarını toplamak ve kalan pay tükenince ilgili bölgeye yazmayı durdurmaktır. Her iki durumda da eski işaretleri her adımda ayrı bir değerlendiricinin yeniden okuması gerekir.

**Veri boyutu.** Bağlarca 24 görüntü ve 32 ses bileşenini dörder bitle toplam 28 baytta saklar. Koruma yönleri, sayaçlar, yedekler ve ağın kendisi bu sayıya dahil değildir.

## İncelenen kaynaklar

- QHM 117 ve QHM 118 ana çalışma notları, büyüme ve durgunluk kontrolleri.
- QHM 119, GECMIS.md, PLAN.md, yerel.py, akis.py, uyku.py ve zayiflama.py.
- QHM 119, denetim klasöründeki CLOCK, ZAYIFLAMA, YARAR, UYKU, OZET ve SURE tabloları.

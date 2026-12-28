# QHM 21–30 · Eski oy ne zaman susmalı?

**Bağımsız yöntem notu, 28 Aralık 2026.** Bu not bir denetim önerisi ve matematik hesabıdır. Buradaki örnek ızgara ve algılama hedefi deneme sonuçları ya da ana deneyin kabul ölçütleri değildir. Dayanaklar 11–20 sonuç raporu ile bu kolun `arena.c`, `fast.h`, `gate.h` ve `return.c` dosyalarıdır.

## Neyi ayırmak istiyoruz?

FAST, önceki iki kümede R geri gelmediğinde denetim sınırından sonra tekli görevde ortalama 221 ve 224, ikilide 115 ve 117 seçimi değiştirdi. Bunların her biri karara bir müdahaledir. Ödüle etkisi aynı yönde olmak zorunda değildir. Yeni yöntemin öğrenerek sustuğunu söylemek için aynı eski oyu daha seyrek kullanan basit kurallara karşı getirisi ölçülmelidir.

### Bir kararın sınanması

1. Güncellemeden hemen önce aynı öğrenci durumunda, aynı iki seçenekle ve aynı kurayla iki karar hesapla. Birincide mevcut FAST geçici önerisi serbest, ikincide yalnız bu öneri kapalı olsun. Geçici öneri yoksa kalıcı ikinci yolu kapatma. Yeni yöntemin engellediği öneriyi bu denetim için **engellemeden önce** kaydet.
2. İki karar farklıysa bir fırsat vardır. Yüksek bitler farklıyken veya zorunlu keşifte fırsat sayısı sıfır olmalı. Sadece geçici adayın varlığını saymak etkiyi abartır.
3. Fırsatta geçici öneri gerçekten kullanıldıysa bir müdahale say. Engellenen fırsatlar, toplam fırsat eksi müdahaledir. Yeni yöntem başka bir öneri de üretiyorsa bu üçüncü yolu ayrı kaydet. Bir yöntem daha az fırsat üreterek de toplamı azaltabilir.
4. Yalnız yapılan seçimin ödülüyle öğren. İki karar hesabı bir adımın açıklamasıdır. Toplam ödül için her kol başlangıçtan itibaren kendi deneyimini yaşamalı.

## Kör karşılaştırmalar

Bütün kollarda kalıcı etkinleştirme, yön değişimi, geçici adayın üretimi ve güncelleme aynı kalır. Sadece geçici öneriye izin verme kuralı değişir. Sabit ve rastgele kollar FAST'in mevcut iz bilgisini zaten kullanır. Böylece **ek** susma kuralının değeri sınanır.

- **Düzenli kısma.** Her fırsatta bir sayaca a ekle. Sayaç b'ye ulaştığında bir kez izin ver ve b çıkar. İlk değeri 0 ile b−1 arasında tohumdan seç. a/b oranı sabittir. Sayaç gizli dönüşte sıfırlanmaz.
- **Rastgele kısma.** Aynı a/b olasılıkla her fırsatta bağımsız izin ver. Kurayı seçeneğe, ödüle, keşif ve eşitlik kuralarına bağlama. Aynı kökte aynı adım için kontrol kollarının ortak bağımsız kura akışı olabilir. Eyleme göre ortamın rassal sayı akışı kaymamalı.
- **Uçlar.** 0 ve 1 izinleri, aynı kalıcı öğrenci kullanıldığında OFF ve FAST kararlarını birebir üretmeli. Örnek ara oranlar 1/8, 1/4, 1/2 ve 3/4. GATE için aynı sekiz adımlık takvimde bütün bir bloğa izin veren kör kollar da yararlıdır. Böylece müdahalelerin kümelenmesi ayrıca sınanır.

Sayıları sonradan eşitlemek için fazla müdahaleleri geri almak, her öğrencinin sonradan göreceği ödülleri de değiştirir. Son toplamı önceden bilen kota geleceği sızdırır. İzin oranını belirlemek için ayrı geliştirme kökleri kullanılabilir. Doğrulama köklerine bakarak en uygun kontrolü tek başına raporlama.

### Tam eşleşme aramayan karar kuralı

Her kök için X, dönüşsüz eşte sınırdan sonraki 1.000 karar başına müdahale sayısı, Y ise dönüş eşinde ilk 128 kararın ödül yüzdesi olsun. Tekli ve ikili görevleri ayrı tut. X düşük, Y yüksek olmalı. Karşılaştırmada şu iki yöntemden biri baştan seçilebilir.

1. Müdahale başına maliyet önceden gerekçelendirilebiliyorsa her kolda Y − λX hesapla. λ birimi, binde bir ek müdahale için ödenen ödül yüzde puanıdır. Aynı kökün öğrenen ve kör kolları arasındaki farkı al. Maliyet tartışmalıysa birden fazla λ için duyarlılığı ver. Sonuç görüldükten sonra kazandıran tek λ seçilmez.
2. Maliyet belirlenemiyorsa kör kolların erişebildiği en iyi ödülü göster. İki kör kolun ortalamaları X₁ ≤ X* ≤ X₂ ise ikinciyi kök başında w = (X* − X₁)/(X₂ − X₁) olasılıkla, ilkini kalan olasılıkla seçen bir karışımın beklenen ödülü (1−w)Y₁ + wY₂ olur. X₁ = X₂ ise yüksek Y'yi kullan. Öğrenenin X* bütçesini aşmayan tek kolları ve tüm çevreleyen çiftleri karşılaştır. En yüksek Y kör sınırdır. Hiçbir tekil yaşamın müdahale sayısını eşitlemek gerekmez. Karışım oranı doğrulama verisinden hesaplanırsa bu, sınırı betimleyen ek analizdir. Bağımsız doğrulama için oranı geliştirmede dondur ve gerçekleşen X farkını da yayımla.

Bir kör kol hem daha az müdahale edip hem en az aynı ödülü alıyorsa o karşılaştırmada öğrenilmiş seçiciliğin yararı gösterilmemiştir. Kör sınırın üzerindeki bir nokta da tek başına yeterli kanıt sağlamaz. Belirsizliği, aynı kökün bütün kollarını ve dönüş eşlerini birlikte yeniden örnekleyerek hesapla. Sınır kullanılan her tekrarda sınırı yeniden kur. Bir kökün binlerce adımını bağımsız gözlem sayma. Kümeleri ayrı ver. Geçici müdahale maliyetine ek olarak dönüşsüz ödül, terslenme ödülü, kesintisiz Q ve kalıcı dönüş denetlenmelidir.

## Geçmiş aynıyken dönüş bilinebilir mi?

`arena.c` içinde uzun tekli ile dönüşsüz tekli, uzun ikili ile dönüşsüz ikili aynı kökte eşlenebilir. Bu çiftlerde R geri gelene kadar seçenekler ve seçilen sonuçlar aynıdır. İlk dönüş kararında henüz dönüşe ait ödül görülmemiştir. Aynı geçmişe ve kuraya sahip öğrenen her iki dünyada aynı kararı vermelidir. Bu anda farklı davranış sızıntıya veya eşleme hatasına işaret eder.

FAST oy tablosunu yalnız 32 ödülden sonra yeniler. Sıfır tabanlı dönüş konumu h ise ilk 32 − (h mod 32) karar boyunca iki eşin seçimleri aynıdır. İlk ödül bile ayrışabilir. GATE krediyi sekiz ödülde bir yenilediğinden, onda ilk 8 − (h mod 8) karar aynı olmalı. Sınırı geçen blokta dönüş öncesi örnekler de olabileceği için ilk güncelleme her zaman 32 yeni kanıt getirmez.

### Sekiz gözlemle bağımsız birim denetimi

`gate.h` içinde bir aday sıfır krediyle başlayıp sekizli blok boyunca değişmezse k uyumdan gelen ilk kredi 2k − 8 olur. Sonraki adımda açılmak için en az 6 kredi, dolayısıyla en az 7 uyum gerekir. Adayı koruyan bir blokta 256 ödül dizisinin tam 9'u geçmelidir. Bağımsız uyum olasılığı p kabul edilirse ilk açılma olasılığı p⁸ + 8p⁷(1−p) olur. p = 0,50 için %3,516 ve p = 0,72 için %29,691 bulunur. Sonraki bloklarda önceki kredinin dörtte üçü sıfıra doğru yuvarlanarak taşınır. Aynı sayılar daha sonraki açılma oranları için geçerli değildir. Aday veya yön değişirse kredi sıfırlanmalıdır. Denetimde yedi eski bit ile seçilmiş son ödülün her birini ayrı ayrı tersleyerek sıra ve sayım hataları da aranabilir.

### Gürültülü ödülden algılamanın bilgi sınırı

Aşağıdaki hesap bağımsız ve ideal ödül kuraları için geçerlidir. Kodun deterministik tohumunu çözmeye çalışan bir gözlemciyi modellemez. Ölçülen olay sabit bir n yeni ödül sonunda verilmiş bir alarm ya da o ana kadar en az bir alarmdır. İki dünyada da aynı olay kullanılmalıdır.

Denetçinin R yönünü, Q katkısını ve geçici S işaretini bildiğini varsayalım. Bu ek bilgi öğrencinin işini ancak kolaylaştırır. Seçilen ödül işaretinin doğru R yönlü özellikle uyuşması dönüşsüz dünyada b, dönüşte b + 0,22 olasılıklı bir ikili gözlemdir. Tekli görevde b, 0,50 ± 0,06 değerlerini alır. İkilide ayrıca ±0,17 vardır. İdeal ortamda adım başına en yüksek bilgi, aşağıdaki d fonksiyonunu izin verilen b değerleri üzerinde ençoklayarak bulunur.

```text
d(u,v) = u ln(u/v) + (1−u) ln((1−u)/(1−v))
```

| Görev | Dönüşsüz b değerleri | En büyük d(b+0,22,b), nat | %90 yakalama, en çok %5 yanlış alarm için gerekli gözlem |
|---|---|---:|---:|
| Tekli | 0,44 ve 0,56 | 0,105966 | ≥23 |
| İkili | 0,27, 0,39, 0,61 ve 0,73 | 0,165927 | ≥15 |

Aynı geçmiş verildiğinde önerilen seçeneklerin ve politikanın dağılımı iki dünyada aynıdır. Bilgi farkı seçilen ödülden gelir. Koşullu göreli entropiler zincir kuralıyla toplanır. n gözlemde toplam en fazla n kat tablo değeridir. Bütün geçmişi tek alarm bitine indirmek bu bilgiyi artıramaz. Bu yüzden n kat üst sınırın en az d(0,90,0,05) = 2,376205 nat olması gerekir. Tablodaki sayılar yukarı yuvarlanmış gerekli alt sınırlardır. İkilinin daha küçük alt sınırı onun pratikte daha kolay olduğunu göstermez.

**Müdahale yapmadan da kanıt gelebilir.** Eski oy kapalıyken bile her seçilmiş ödül R hakkında bilgi taşır. Bu hesap 23 veya 15 müdahale gerektiğini söylemez. Daha zayıf bir R, başka çeldiriciler veya farklı ödül üreticisi için b ve 0,22 yeniden hesaplanmalıdır. Gizli dönüşü bilmeyen öğrencinin aralıklı yanlış alarmları ayrıca bütün dönüşsüz yaşamda ölçülmelidir.

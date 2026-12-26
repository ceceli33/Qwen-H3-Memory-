# QHM TEST008 raporu

Deney `4447c3997a871db5` · Koşu `K0001-af7b0f6c` · Kaynak TEST007 `f7ba2596fc417f30/K0001-4e4e4bed`

## Karar: OLUMSUZ

- Seçilen: **aday 1: olgunlaşan bellek**. Taramada geçen aday: yok.
- Tarama: N 6 ara N1 %77,9, O2 %74,0, N2 %81,5; HEPSI'de %81,0, %74,7, %78,0. O2'deki kayıp -3,9 puan (HEPSI -6,3); O2 farkı -0,8 puan.
- Bağımsız doğrulama: N 6 ara N1 %79,2, O2 %75,6, N2 %82,5; HEPSI'de %81,8, %75,4, %78,0. O2'deki kayıp -3,6 puan (HEPSI -6,4); O2 farkı +0,3 puan.
- Rastgele geçiş zamanlı doğrulama: N 6 ara N1 %75,5, O2 %72,7, N2 %78,3; HEPSI'de %77,9, %71,4, %76,8. O2'deki kayıp -2,9 puan (HEPSI -6,6); O2 farkı +1,3 puan.
- Ölçümler O2 bitince, hiçbir yeniden eğitim yapılmadan, yalnız ağırlık dosyası gören yeni süreçte alındı. Banka, eski pay ve iyileştirici yoktu.
- Ağır zarar: yok.

**Kilitli kapılar**

| Kapı | Tarama | Doğrulama 1 | Doğrulama 2 |
|---|---|---|---|
| O2'de N kaybı en çok 3 puan | **geçmedi** (-3,9) | **geçmedi** (-3,6) | geçti (-2,9) |
| kayıp HEPSI'den en az 3 puan az | **geçmedi** (+2,3) | **geçmedi** (+2,9) | geçti (+3,7) |
| O2 sonunda N, HEPSI'den en az 3 puan yüksek | **geçmedi** (-0,8) | **geçmedi** (+0,3) | **geçmedi** (+1,3) |
| N'yi öğrenmede en çok 2 puan geri | **geçmedi** (-3,1) | **geçmedi** (-2,6) | **geçmedi** (-2,4) |
| O, başlangıçtan en çok 3 puan geri | geçti (+5,7) | geçti (+5,5) | geçti (+3,4) |
| O, HEPSI'den en çok 3 puan geri | geçti (+1,0) | geçti (+2,6) | geçti (+0,7) |
| yaşam, HEPSI'den en çok 5 tur geri | geçti (-1,6) | geçti (-1,2) | geçti (-0,9) |
| TEST001 her öğrencide en az 60/64 | geçti (64) | geçti (62) | geçti (64) |

- D1'de her köken O2'de HEPSI'nin üstünde: **hayır**
- D1'de her kökende kayıp daha az: evet
- D2'de (rastgele geçiş) O2 farkı ve kayıp aynı yönde: evet
- Bir köken çıkarılınca doğrulama 1: 1013 çıkınca geçmez (O2 farkı -0,4, kayıp -3,6); 431 çıkınca geçmez (O2 farkı +0,6, kayıp -4,0); 719 çıkınca geçmez (O2 farkı +0,6, kayıp -3,0).

**Öğrenci çiftleri: O2 farkı ve kayıp (puan)**

| Öğrenci | Tarama O2 farkı | Tarama kayıp | Tarama HEPSI kaybı | Doğ. 1 O2 farkı | Doğ. 1 kayıp | Doğ. 1 HEPSI kaybı | Doğ. 2 O2 farkı | Doğ. 2 kayıp | Doğ. 2 HEPSI kaybı |
|---|---|---|---|---|---|---|---|---|---|
| 431-A | -3,1 | -6,7 | -2,4 | -0,6 | -3,2 | +6,4 | +9,4 | +2,2 | -5,2 |
| 431-B | +9,7 | -0,8 | -18,6 | -0,2 | -2,1 | -12,6 | +1,6 | -8,8 | -15,4 |
| 719-A | +3,5 | -5,4 | -3,9 | +8,9 | -7,2 | -3,4 | +2,3 | -5,5 | -5,7 |
| 719-B | -8,8 | -2,2 | +0,4 | -9,7 | -2,1 | -11,6 | +1,1 | +1,5 | -6,2 |
| 1013-A | -2,3 | -0,2 | -4,8 | +0,1 | -5,7 | -10,5 | -8,2 | -6,6 | -0,6 |
| 1013-B | -3,7 | -8,4 | -8,5 | +3,1 | -1,1 | -6,8 | +1,5 | 0,0 | -6,3 |

**Köken ortalamaları ve belirsizlik**

| Küme | köken: O2 farkı / kayıp | O2 farkı, %95 betimleyici aralık | en kötü öğrenci kaybı |
|---|---|---|---|
| Tarama | 1013: -3,0 / -4,3; 431: +3,3 / -3,7; 719: -2,7 / -3,8 | -7,6; 6,0 | -8,4 |
| Doğrulama 1 | 1013: +1,6 / -3,4; 431: -0,4 / -2,6; 719: -0,4 / -4,6 | -6,1; 6,6 | -7,2 |
| Doğrulama 2 | 1013: -3,3 / -3,3; 431: +5,5 / -3,3; 719: +1,7 / -2,0 | -4,6; 7,2 | -8,8 |

## Beceri neden kayboluyor?

- Gözlemde çelişki yok: O ve N üçüncü işarette ayrılıyor ve N'nin doğru kapısı gözlenen beş işaretten çıkarılabiliyor. Kayıp bilgi eksikliğinden değil, ağırlıkların değişmesinden.
- N 6 ara: adım atılmayan kopya %78,6, HEPSI %69,6. Geçişin kendisi, güncelleme olmadan, kayıp üretmedi.
- Yalnız eski tekrar %75,4; yalnız taze O öğrenmesi %58,6 (O 6 ara %70,1). Baskın zarar taze O güncellemelerinden; eski tekrar bunu frenliyor ama N'yi temsil etmediği için durduramıyor.
- Aynı HEPSI kayıtlarıyla çevrimdışı: yalnız eski %75,4, yalnız taze %52,0. Canlı ve çevrimdışı sonuç arasındaki fark, öğrencinin kendi kararlarının değişmesinden gelir.
- Sıfır gradyanla bile N 6 ara %68,4: momentler ağı oynatıyor ve temiz ağırlık (yavaş ortalama) daha oynak olan hızlı ağırlığa yaklaşıyor. Hızlı ağırlığın N1'deki başarısı %73,6, temiz ağırlığınki %79,3.
- Moment sıfırlanınca %68,4, geçici banka boşaltılınca %70,8, hız yarıya inince %73,5.
- Gradyan boyu ortanca: taze 0,74, eski 1,13; aralarındaki açı kosinüsü -0,02. Kırpılan adım payı %77,3. N'yi koruyacak yönle kosinüs: taze -0,10, eski 0,31 (dış tanı, öğrenciye verilmez).
- N1'de doğru olan N kararlarından O2 boyunca hiç bozulmayanlar %68,6; O2 sonunda yanlış olanlar %21,1. Kaybedilen kararların N1'deki güveni ortanca 1,63, korunanların 2,50.

**Dallar: O2 sonunda, aynı N1 tam durumundan (A kümesi, altı öğrenci)**

| Dal | N 6 ara | N1'e göre | O 6 ara | N yaşam | O yaşam |
|---|---|---|---|---|---|
| adım atılmadı | 78,6 | 0,0 | 85,1 | 125,6 | 127,8 |
| HEPSI, TEST007 kuralı | 69,6 | -9,0 | 84,0 | 119,7 | 127,8 |
| yalnız taze öğrenme | 58,6 | -20,0 | 70,1 | 93,3 | 120,0 |
| yalnız eski tekrar | 75,4 | -3,1 | 85,0 | 123,3 | 127,9 |
| sıfır gradyan (yalnız moment) | 68,4 | -10,2 | 75,0 | 117,9 | 126,1 |
| HEPSI, momentler sıfır | 68,4 | -10,2 | 83,4 | 118,0 | 127,7 |
| HEPSI, geçici banka boş | 70,8 | -7,7 | 83,9 | 123,3 | 127,9 |
| HEPSI, yarım hız | 73,5 | -5,1 | 84,6 | 121,5 | 127,8 |

**O2 boyunca N 6 ara % ve N1'de doğruyken o anda yanlış olan kararlar (12 kopya)**

| Tur | 0 | 16 | 32 | 64 | 128 | 256 | 512 | 1024 |
|---|---|---|---|---|---|---|---|---|
| N 6 ara | 79,3 | 78,9 | 78,4 | 77,1 | 75,3 | 74,6 | 73,1 | 70,2 |
| o anda yanlış % | 0,0 | 2,1 | 4,3 | 8,0 | 12,7 | 15,2 | 16,8 | 21,1 |

**Ağırlık okuma (12 kopya): katman değiştirme ve ara noktalar**

| Ağ | N 6 ara | O 6 ara |
|---|---|---|
| 0.25 N1 + 0.75 O2 | 73,4 | 85,7 |
| 0.50 N1 + 0.50 O2 | 76,0 | 85,9 |
| 0.75 N1 + 0.25 O2 | 78,2 | 85,3 |
| N1 | 79,3 | 84,8 |
| N1 içine N1 (kontrol) | 79,3 | 84,8 |
| N1 içine O2 düzeltici yol | 79,1 | 84,8 |
| N1 içine O2 giriş | 79,2 | 85,0 |
| N1 içine O2 tekrarlayan çekirdek | 71,2 | 85,5 |
| N1 içine O2 çıkış | 78,5 | 84,8 |
| N1, hızlı ağırlık | 73,6 | 83,4 |
| O2 | 70,2 | 85,4 |
| O2 içine N1 düzeltici yol | 70,8 | 85,5 |
| O2 içine N1 giriş | 70,6 | 85,2 |
| O2 içine N1 tekrarlayan çekirdek | 78,7 | 85,3 |
| O2 içine N1 çıkış | 70,4 | 85,4 |
| O2, hızlı ağırlık | 68,4 | 83,6 |

- Katman okumasında en büyük etki: tekrarlayan çekirdek. O2 ağına N1'in bu katmanı takılınca N %78,7, N1 ağına O2'nin bu katmanı takılınca %71,2.
- N1 ile O2'nin tam ortasındaki ağ N'de %76,0, O'da %85,9. İki beceri aynı ağırlıklarda birlikte durabiliyor; kayıp kapasite sınırından çok sürüklenmeye benziyor.

## Hangi parça işe yaradı?

**Tarama akışı, bütün kollar (N 6 ara %, altı öğrenci)**

| Kol | N1 | O2 | N2 | kayıp | O2 farkı | N1 farkı | O'da en kötü fark (HEPSI'ye) | TEST001 |
|---|---|---|---|---|---|---|---|---|
| HEPSI, TEST007 kuralı | 81,0 | 74,7 | 78,0 | -6,3 |  |  |  |  |
| kontrol: rastgele akış örneklemesi | 71,8 | 66,6 | 77,2 | -5,2 | -8,2 | -9,3 | -1,6 | 64 |
| aday 1: olgunlaşan bellek | 77,9 | 74,0 | 81,5 | -3,9 | -0,8 | -3,1 | +1,0 | 64 |
| aday 2: olgunlaşan bellek + hataya bağlı hız | 74,8 | 73,5 | 83,1 | -1,3 | -1,2 | -6,2 | +0,3 | 64 |
| aday 1 + sabit yarım hız | 74,0 | 72,2 | 81,6 | -1,7 | -2,5 | -7,1 | +0,3 | 64 |
| aday 2, yanlış eşlenmiş hedef | 60,4 | 55,4 | 65,0 | -5,1 | -19,4 | -20,6 | -23,7 | 63 |
| yalnız hataya bağlı hız | 78,7 | 72,1 | 79,4 | -6,7 | -2,7 | -2,3 | -0,7 | 64 |

- Rastgele örneklemeden aday 1'e geçince (olumlu sonuç + olgunlaşan hedef): N1 +6,1, O2 +7,4 puan.
- Aday 1'e hataya bağlı hız eklenince: N1 -3,1, O2 -0,5 puan.
- En güçlü karşı açıklama: yalnızca daha yavaş öğrenmek. Sabit yarım hızlı aday 1'e göre aday 2: N1 +0,9, O2 +1,3 puan. Fark küçükse zamanlamanın ek yararı gösterilmiş sayılmaz.
- Aynı kayıtlar yanlış hedeflerle eşlenince O2 -18,2 puan, O 6 ara farkı -24,0 puan değişti; yarar kaydın varlığından değil içeriğinden geliyorsa bu sayıların belirgin eksi olması beklenir.
- Yalnız hataya bağlı hız: kayıp -6,7 puan (HEPSI -6,3).

## İlk karar ve yeniden öğrenme (ayrı sonuçlar)

**N'ye dönüş**

| Küme | Kol | yaşarken ilk 48 karar % | ilk 192 karar % | kendi N1 düzeyine / HEPSI'nin N1 düzeyine (3 puan altı) dönüş turu, öğrenciler |
|---|---|---|---|---|
| T | HEPSI, TEST007 kuralı | 76,7 | 71,2 | 0/0; -/-; 256/256; 0/0; 256/256; -/- |
| T | aday 1: olgunlaşan bellek | 73,3 | 73,0 | 512/256; 0/256; 256/0; 0/512; 0/256; 256/512 |
| D1 | HEPSI, TEST007 kuralı | 69,8 | 73,0 | 0/0; 256/256; 32/32; -/-; 512/512; 512/512 |
| D1 | aday 1: olgunlaşan bellek | 72,9 | 71,8 | 64/0; 0/-; 128/0; 0/-; 256/512; 0/0 |
| D2 | HEPSI, TEST007 kuralı | 70,8 | 67,8 | 256/256; 256/256; 256/256; 256/256; 0/0; 512/512 |
| D2 | aday 1: olgunlaşan bellek | 75,7 | 71,8 | 0/0; 256/512; 256/128; 0/512; 256/512; 0/512 |

Yaşarken verilen kararlar hızlı ağırlıkla ve %10 keşifle verilir; panel sonuçları temiz ağırlıkladır. 0: güncellemesiz; -: ulaşılmadı.

**HEPSI ile N'ye dönüş, banka ve iyileştirici bağımsız (A kümesi, N 6 ara %)**

| Durum | 0. tur | 16. tur | 32. tur | 64. tur | 128. tur | 256. tur |
|---|---|---|---|---|---|---|
| banka boş | 69,3 | 69,0 | 68,9 | 67,8 | 69,3 | 75,1 |
| hızlı ağırlık = temiz ağırlık | 69,3 | 69,4 | 69,3 | 69,3 | 71,9 | 74,7 |
| ikisi de | 69,3 | 69,4 | 69,1 | 68,5 | 69,5 | 74,8 |
| moment sıfır | 69,3 | 69,2 | 69,0 | 68,6 | 69,4 | 72,0 |
| tam | 69,3 | 69,2 | 68,8 | 68,3 | 69,3 | 72,7 |

- TEST007'nin 'banka boş' (%61,2) ve 'yalnız ağırlık' (%75,5) kolları 256. turda 'banka açık' (%72,6) ile kıyaslanmıştı. O iki kolda yalnız banka değişmiyordu: eski tekrar da kapatılmış, kapasite 64'ten 160'a, taze sunum 16'dan 24'e çıkmıştı. 'Yalnız ağırlık' kolunda ayrıca momentler, stok, sonuç ortalaması ve hızlı ağırlık sıfırlanmıştı. Yukarıdaki tablo tek değişkenlidir.

## Yaşam ve düşük stok (doğruluktan ayrı)

**O2 sonunda**

| Küme | Kol | N yaşam turu | O yaşam turu | N susuzluk / açlık ölümü (128 bölüm) | N düşük stok % | TEST004 6 ara % |
|---|---|---|---|---|---|---|
| T | HEPSI, TEST007 kuralı | 122,9 | 127,7 | 5,5 / 1,8 | 1,0 | 100,0 |
| T | kontrol: rastgele akış örneklemesi | 117,0 | 127,9 | 9,8 / 6,5 | 2,3 | 100,0 |
| T | aday 1: olgunlaşan bellek | 124,0 | 127,8 | 2,2 / 3,3 | 0,9 | 99,9 |
| D1 | HEPSI, TEST007 kuralı | 125,5 | 127,9 | 0,7 / 2,8 | 0,8 | 99,8 |
| D1 | kontrol: rastgele akış örneklemesi | 118,2 | 127,9 | 6,3 / 8,7 | 2,3 | 100,0 |
| D1 | aday 1: olgunlaşan bellek | 124,2 | 127,9 | 2,5 / 3,3 | 1,1 | 100,0 |
| D2 | HEPSI, TEST007 kuralı | 120,7 | 127,8 | 3,0 / 6,7 | 1,4 | 100,0 |
| D2 | kontrol: rastgele akış örneklemesi | 118,3 | 127,9 | 11,0 / 4,3 | 2,4 | 100,0 |
| D2 | aday 1: olgunlaşan bellek | 123,2 | 128,0 | 4,7 / 3,0 | 1,2 | 100,0 |

## Maliyet

**Tarama, öğrenci başına**

| Kol | eski pay bayt | geçici banka | iyileştirici | hızlı ağırlık | ek sayaç | temiz dosya | öğrenen sayı | sunum (taze / eski) | olgunlaştırma dizisi | etkin birim x tur | işlemci sn |
|---|---|---|---|---|---|---|---|---|---|---|---|
| HEPSI, TEST007 kuralı | 40704 | 27136 | 234720 | 78240 | 0 | 78240 | 9780 | 53248 / 26624 | 0 | 6656 | 16,5 |
| kontrol: rastgele akış örneklemesi | 40704 | 27136 | 234720 | 78240 | 536 | 78240 | 9780 | 53248 / 26624 | 735 | 6656 | 17,8 |
| aday 1: olgunlaşan bellek | 40704 | 27136 | 234720 | 78240 | 536 | 78240 | 9780 | 53248 / 26624 | 15973 | 6656 | 18,1 |
| aday 2: olgunlaşan bellek + hataya bağlı hız | 40704 | 27136 | 234720 | 78240 | 536 | 78240 | 9780 | 53248 / 26624 | 15980 | 6656 | 17,8 |

## TEST007'nin yeniden hesabı

- N 6 ara kaybı N1'den O2'ye: -9,1 ve -8,9 puan. O 6 ara D0'dan N1'e: +4,5 ve +2,4. PAY'ın ilk N öğrenimindeki bedeli: -2,4 ve -3,2.
- Yazılı sonuca göre +19,1, tekrarsız kola göre +24,6 puan (N2 sonunda O 6 ara). Süren kararlar: başta doğru olanlardan %89,1, yanlış olanlardan %41,4.
- 66 birim doğrulandı; 18 aşama REV1'den aktarılmıştı. 12 HEPSI kopyası yeniden kuruldu: kararlar, N1 ağırlıkları ve O1, N1, O2 panelleri arşivle aynı. TEST007 O2 ağırlığını dosyaya yazmamıştı; 'son durum' dosyaları N2 sonudur.
- Öğrenci satırları: `test007_yeniden_hesap.csv`.

## Yenilik ve sınırlar

- **Mevcut yöntemlerin uygulaması:** rastgele akış örneklemesi (reservoir), eski çıktıya bağlı tekrar (dark experience replay), hataya bağlı öğrenme hızı (Pearce-Hall türü).
- **Bu projedeki bileşim:** yalnız olumlu sonuç almış turların saklanması ve hedefin 512 tur boyunca öğrencinin güncel kararını izleyip sonra donması. Amaç, ham kararı erken dondurmamaktır.
- Yeni ağ kurulmadı; aynı GRU kaldı. Literatür taranmadı ve ilk olma iddiası yoktur.
- Üç eğitim kökeni vardır. İki dünya, yeni akış ve farklı başlangıç kopyası yeni köken değildir. Aralıklar yalnız betimleyicidir.
- Olgunluk süresi (512 tur) ve hata sınırları (0,6-1,0) 24 tasarım ağında elle seçildi; ağın bulduğu kurallar değildir. 512 tur, N1 ve O2 bölümlerinin yarısı kadardır; çok daha uzun veya kısa dünyalarda işe yaradığı gösterilmedi.
- Hataya bağlı hız, ödül gürültüsü yüksek bir dünyada hatayı yanlışlıkla 'öğrenilecek şey var' diye okur. Bu durum burada sınanmadı.
- Bellek O ve N'yi yaşandıkları sıklıkla örnekler. Uzun süre görülmeyen beceri sonunda bellekten de düşer.
- O ve N üçüncü işarette gözlemden ayrılır. Aynı gözlemin iki karar istediği bir dünyada bu sonuç geçerli olmayabilir.
- Karma ağ okumaları (katman değiştirme) tek başına neden kanıtı değildir.

## Dibekgöz'e ne taşınabilir?

Hiçbir şey doğrudan taşınmaz. Ayrı bir deneyle sınanabilecek iki fikir var: yeni becerinin de korunan bellekte yer alması ve hedefin erken dondurulmaması. Ders 4H'de benzer ödüle karşın yaşam belirgin düşmüştü; bu yüzden yaşam ve su içme davranışı ayrı kapı olmalıdır.

Eğriler: `ogrenme_unutma.svg`, `kaybin_kaynagi.svg`. Süre 1387 sn (yalnız son oturum), aşama başına en yüksek bellek 147 MB. Ertelenen dal: yok. Python 3.13, NumPy 2.4.6. Qwen çağrılmadı; hiçbir ağırlık ana öğrenciye aktarılmadı.

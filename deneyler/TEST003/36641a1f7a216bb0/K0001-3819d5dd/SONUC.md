# QHM TEST003 raporu

Deney `36641a1f7a216bb0` · Koşu `K0001-3819d5dd` · Kaynak TEST002 `58edbad9bb9584b1/K0001-e50fe246`

Öncelikli ağ: 1013-B. Bütün sayılar yüzde (pay/payda).

## Hangi adımda ne kayboldu?

- En büyük doğruluk düşüşü 5. nötr işarette: %93,3 (1910/2048) > %59,5 (4872/8192).
- p (ihtiyaç ile ilk işaretin birleşimi) son işaretten önce doğrusal sondayla 4 arada %100,0 (1024/1024), 6 arada %100,0 (16384/16384) okunuyor.
- 4 arada öğrenilip dondurulan okuyucu 6 arada %67,0 (10977/16384).
- İhtiyaç çevrilince iki kararı da doğru çiftler: 4 arada %86,5 (886/1024), 6 arada %0,3 (44/16384).

## Hangi müdahale neyi geri getirdi?

- Son iki geçişi atlamak (diziyi dört araya kısaltmaktır): doğruluk 50,1 > 93,3; yanlışlardan kurtulan %86,5 (14132/16340), doğrulardan bozulan %0,0 (0/16428).
- Tek geçiş atlamak: doğruluk 50,1 > 59,5; yanlışlardan kurtulan %18,7 (3060/16340), doğrulardan bozulan %0,0 (0/16428).
- 6. ara durumunu öteki öneklerden öğrenilen doğrusal eşlemeyle 4. ara biçimine çevirmek: doğruluk 50,1 > 92,0; yanlışlardan kurtulan %83,9 (13712/16340), doğrulardan bozulan %0,0 (0/16428).
- Yalnız ortalama kaymayı düzeltmek: doğruluk 50,1 > 59,1; yanlışlardan kurtulan %17,9 (2923/16340), doğrulardan bozulan %0,0 (0/16428).
- Aynı büyüklükte rastgele kayma (kontrol): doğruluk 50,1 > 50,2; yanlışlardan kurtulan %0,3 (48/16340), doğrulardan bozulan %0,1 (11/16428).
- Erken durumu sıfırlamak (negatif kontrol): doğruluk 50,1 > 50,0; yanlışlardan kurtulan %0,0 (0/16340), doğrulardan bozulan %0,3 (44/16428).
- 4 arada yalnız p yönündeki bileşeni karşı p taşıyan eşten aktarmak: kararların %91,5 (1874/2048) değişti; aynı büyüklükte rastgele yön %6,4 (131/2048), aynı p taşıyan eş %10,7 (219/2048).
- 6 arada yalnız p yönündeki bileşeni karşı p taşıyan eşten aktarmak: kararların %0,1 (44/32768) değişti; aynı büyüklükte rastgele yön %0,6 (182/32768), aynı p taşıyan eş %0,0 (13/32768).
- 6 arada ağın kendi p bileşenini iki kat büyütmek: kurtarılan %0,8 (134/16340), bozulan %0,0 (0/16428); rastgele yönde kurtarılan %0,5 (85/16340), bozulan %0,1 (15/16428).

## Hangi açıklama hâlâ açık?

- Açık: Son güncelleme veya çıkış ağırlıkları: çıkış ağırlıkları incelenmeli.
- Açık: Pekiştirme sırasında kısa eğitime uyum: kısa eğitime uyum olası.
- Bu kurallarla yanıtlandı: Geçişler boyunca bilgi zayıflaması: desteklenmedi.
- Bu kurallarla yanıtlandı: Kodlama değişimi (bilgi duruyor, biçimi değişiyor): desteklendi.
- Bu kurallarla yanıtlandı: Son işarete bağımlılık (davranış betimi): gözlendi.
- Bu kurallarla yanıtlandı: Devamın içeriği ve uzunluk: uzunluk.

**Geçişler boyunca bilgi zayıflaması: desteklenmedi**

- Destekleyen: Son iki geçiş atlanınca doğruluk: %50,1 > %93,3.
- Ters: Durum uzaklığı 4. aradan 6. araya 0,6 katında kaldı.
- Ters: 6. arada yeniden öğrenilen p sondası: doğrusal %100,0, eğrisel %100,0.
- Belirsiz: Geçiş atlamak diziyi kısaltmaktır; tek başına bilgi kaybını kodlama değişiminden ayırmaz.
- Belirsiz: Durumlar gürültüsüzdür; sonda çok küçük ayrımı da okur. Ölçeğin beşte biri gürültüyle p: 4 arada %100,0, 6 arada %100,0.

**Kodlama değişimi (bilgi duruyor, biçimi değişiyor): desteklendi**

- Destekleyen: 6. arada yeniden öğrenilen okuyucu %100,0, dört arada öğrenilip dondurulan okuyucu %67,0.
- Destekleyen: Etiketsiz öğrenilen doğrusal geri çevirme (6. ara durumu > 4. ara durumu) doğruluğu 41,8 puan değiştirdi.
- Belirsiz: Geri çevirme p etiketini kullanmaz, ama 4. ara durumlarından öğrenildiği için p'yi dolaylı taşır; bilginin orada ve başka biçimde olduğunu gösterir, ağın onu neden okuyamadığını tek başına göstermez.
- Belirsiz: Yalnız ortalama kaymayı düzeltmenin etkisi 8,9 puan; eş normlu rastgele kaymanın 0,1 puan.

**Son güncelleme veya çıkış ağırlıkları: çıkış ağırlıkları incelenmeli**

- Destekleyen: Son işaretten önce p %100,0; sonra doğru kapı doğrusal %98,9, eğrisel %100,0 okunuyor; ağın kararı %50,1.
- Belirsiz: Çıkış, durum dört aradaki yerinde olsaydı doğru okuyabilirdi; bu yüzden çıkışın yetersizliği ile durumun yer değiştirmesi aynı olayın iki yüzü olabilir.

**Son işarete bağımlılık (davranış betimi): gözlendi**

- Destekleyen: Karar son işaretle %99,7, ihtiyaçla %0,3 değişiyor. Son Y'de kapı 1, son X'te kapı 0: p=0 için %99,5, p=1 için %100,0.
- Belirsiz: Bu bir davranış betimidir; iç nedeni açıklamaz.

**Devamın içeriği ve uzunluk: uzunluk**

- Destekleyen: On altı devamın doğruluk aralığı 2,1 puan; en iyi devam bile dört aradan 41,1 puan düşük.
- Destekleyen: Aynı iki işaretin sırası değişince en büyük fark 0,0 puan; aynı sayımlı altılılarda sıranın payı %80,2.

**Pekiştirme sırasında kısa eğitime uyum: kısa eğitime uyum olası**

- Destekleyen: 0 > 300 güncelleme: 3 ara +25,0, 4 ara +18,3, 6 ara -24,7 puan.
- Belirsiz: Eğri tek eğitimden gelir. Hangi örneğin veya bağlantının gerilettiği ayrılmadı.

## Altı ağ yan yana

**Doğruluk %, nötr işaret sayısına göre (7-8 örneklem)**

| Ağ | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| 1013-A | 100,0 | 100,0 | 100,0 | 100,0 | 97,5 | 92,3 | 86,8 |
| 1013-B | 96,1 | 100,0 | 93,3 | 59,5 | 50,1 | 50,0 | 50,0 |
| 431-A | 100,0 | 100,0 | 100,0 | 100,0 | 100,0 | 98,8 | 90,2 |
| 431-B | 100,0 | 100,0 | 100,0 | 99,2 | 91,2 | 84,4 | 77,0 |
| 719-A | 92,2 | 98,2 | 99,7 | 99,5 | 97,1 | 94,0 | 82,8 |
| 719-B | 100,0 | 100,0 | 100,0 | 96,7 | 88,3 | 79,4 | 70,3 |

**İki dünyada birlikte doğru**

| Köken | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|
| 1013 | %96,09 (123/128) | %100,00 (512/512) | %93,26 (1910/2048) | %59,47 (4872/8192) | %47,63 (15608/32768) |
| 431 | %100,00 (128/128) | %100,00 (512/512) | %100,00 (2048/2048) | %99,19 (8126/8192) | %91,19 (29881/32768) |
| 719 | %92,19 (118/128) | %98,24 (503/512) | %99,66 (2041/2048) | %96,12 (7874/8192) | %86,69 (28408/32768) |

**p okunabilirliği ve ağın kararı %**

| Ağ | p, 4 ara | p, 6 ara | eğrisel, 6 | 4'ten taşınan, 6 | doğru kapı son işaretten sonra, 6 | ağın kararı, 6 | karışık etiket | sentetik |
|---|---|---|---|---|---|---|---|---|
| 1013-A | 100,0 | 100,0 | 100,0 | 100,0 | 100,0 | 97,5 | 50,1 | 100,0 |
| 1013-B | 100,0 | 100,0 | 100,0 | 67,0 | 98,9 | 50,1 | 50,0 | 100,0 |
| 431-A | 100,0 | 100,0 | 100,0 | 100,0 | 100,0 | 100,0 | 49,9 | 100,0 |
| 431-B | 100,0 | 100,0 | 100,0 | 100,0 | 100,0 | 91,2 | 50,0 | 100,0 |
| 719-A | 100,0 | 100,0 | 100,0 | 99,7 | 100,0 | 97,1 | 51,2 | 100,0 |
| 719-B | 100,0 | 100,0 | 100,0 | 98,6 | 100,0 | 88,3 | 50,0 | 100,0 |

**İhtiyaç çevrilince iki durumun uzaklığı (ortanca)**

| Ağ | 0 ara | 1 ara | 2 ara | 3 ara | 4 ara | 5 ara | 6 ara | son işaret |
|---|---|---|---|---|---|---|---|---|
| 1013-A | 5,27 | 5,13 | 6,07 | 6,86 | 6,89 | 6,59 | 6,30 | 6,82 |
| 1013-B | 5,20 | 5,25 | 6,39 | 7,22 | 7,07 | 5,85 | 4,08 | 2,50 |
| 431-A | 4,25 | 5,17 | 6,72 | 7,70 | 7,66 | 7,24 | 6,76 | 6,48 |
| 431-B | 4,24 | 4,84 | 6,33 | 7,46 | 7,44 | 7,05 | 6,54 | 6,14 |
| 719-A | 4,36 | 4,69 | 6,16 | 6,98 | 6,78 | 6,27 | 5,85 | 5,85 |
| 719-B | 5,29 | 5,51 | 6,60 | 7,68 | 8,00 | 7,80 | 7,35 | 6,79 |

**6 arada p yönüyle müdahale: değişen karar %**

| Ağ | karşı p, sonda yönü | rastgele | karşı p, sınıf farkı | rastgele | aynı p, sınıf farkı | sıfır |
|---|---|---|---|---|---|---|
| 1013-A | 11,9 | 3,7 | 72,8 | 5,1 | 2,5 | 0,0 |
| 1013-B | 0,0 | 0,0 | 0,1 | 0,6 | 0,0 | 0,0 |
| 431-A | 2,9 | 0,1 | 100,0 | 1,3 | 0,0 | 0,0 |
| 431-B | 2,7 | 2,0 | 89,1 | 4,2 | 8,9 | 0,0 |
| 719-A | 1,3 | 1,3 | 95,3 | 6,9 | 4,1 | 0,0 |
| 719-B | 1,8 | 2,3 | 84,1 | 9,5 | 5,8 | 0,0 |

**Pekiştirme boyunca doğruluk %: 4 ara / 6 ara (eski beceri)**

| Ağ | 0 | 25 | 75 | 150 | 300 |
|---|---|---|---|---|---|
| 1013-A | 75,0 / 75,0 (64) | 76,0 / 75,0 (64) | 88,3 / 82,6 (64) | 100,0 / 99,7 (64) | 100,0 / 97,5 (64) |
| 1013-B | 75,0 / 74,8 (64) | 86,0 / 72,8 (64) | 99,9 / 56,0 (64) | 99,0 / 52,5 (64) | 93,3 / 50,1 (64) |
| 431-A | 50,0 / 50,5 (64) | 69,5 / 69,9 (60) | 100,0 / 99,2 (64) | 100,0 / 100,0 (64) | 100,0 / 100,0 (64) |
| 431-B | 57,9 / 59,4 (60) | 77,2 / 72,6 (63) | 99,0 / 78,6 (64) | 100,0 / 87,1 (64) | 100,0 / 91,2 (64) |
| 719-A | 73,4 / 71,4 (64) | 73,8 / 71,9 (64) | 93,7 / 83,8 (64) | 99,3 / 99,4 (64) | 99,7 / 97,1 (64) |
| 719-B | 75,0 / 74,6 (64) | 75,0 / 75,0 (64) | 97,8 / 83,5 (64) | 99,6 / 85,3 (64) | 100,0 / 88,3 (64) |

**Hükümler, bütün ağlar**

| Ağ | Zayıflama | Kodlama | Son/çıkış | Son işaret | İçerik/uzunluk | Pekiştirme |
|---|---|---|---|---|---|---|
| 1013-A | uygulanmaz, belirgin kayıp yok | uygulanmaz, belirgin kayıp yok | uygulanmaz, belirgin kayıp yok | uygulanmaz, belirgin kayıp yok | uygulanmaz, belirgin kayıp yok | uygulanmaz, belirgin kayıp yok |
| 1013-B | desteklenmedi | desteklendi | çıkış ağırlıkları incelenmeli | gözlendi | uzunluk | kısa eğitime uyum olası |
| 431-A | uygulanmaz, belirgin kayıp yok | uygulanmaz, belirgin kayıp yok | uygulanmaz, belirgin kayıp yok | uygulanmaz, belirgin kayıp yok | uygulanmaz, belirgin kayıp yok | uygulanmaz, belirgin kayıp yok |
| 431-B | desteklenmedi | desteklenmedi | BELİRSİZ | gözlenmedi | BELİRSİZ | desteklenmedi |
| 719-A | uygulanmaz, belirgin kayıp yok | uygulanmaz, belirgin kayıp yok | uygulanmaz, belirgin kayıp yok | uygulanmaz, belirgin kayıp yok | uygulanmaz, belirgin kayıp yok | uygulanmaz, belirgin kayıp yok |
| 719-B | desteklenmedi | desteklenmedi | BELİRSİZ | gözlenmedi | BELİRSİZ | desteklenmedi |

## Sınırlar

- 1013-B, başarısızlığı görüldükten sonra seçildi; bulgular keşifseldir.
- Üç köken üç ayrı eğitimdir. Binlerce dizi bağımsız eğitim tekrarı değildir. 2-6 ara tam evrendir, örnekleme hatası yoktur; 7-8 ara örneklemdir.
- Tam evrende 5. veya 6. geçişi tek başına atlamak aynı beş aralı kümeyi verir; toplamlarının eşit çıkması bulgu değildir.
- Durumu önceki zamana döndürmek diziyi kısaltır. Tam durum nakli vericinin kararını tanım gereği üretir.
- p yönü nakli, büyütme ve kayma düzeltmesi ağın hiç üretmediği durumlar oluşturabilir.
- Sondanın okuyabilmesi ağın o bilgiyi kullandığını, okuyamaması bilginin olmadığını kanıtlamaz.
- Qwen yüklenmedi, hiçbir ağ eğitilip terfi ettirilmedi. Pekiştirme yalnız kayıtlı eğitimi kopyada yeniden kurmak için çalıştı.

Süre: 253 sn, yalnız CPU.

# QHM TEST003 deney planı

Mekanizma ölçümleri gerçek ağlarda yapılmadan önce kilitlendi. Metin kodun içindedir ve deney kimliğine girer. Koşu, planı ve kuralları ilk ölçümden önce diske yazar.

## Soru

TEST002'de YENI_AG, nötr işaret sayısı dörtten altıya çıkınca doğruluk kaybediyor. En ağır kayıp 1013-B'de. Kaybolan bilgi mi, bilginin biçimi mi, son karar mı? Amaç yüzdeyi yükseltmek değil, kaybın basamağını bulmaktır. 1013-B başarısızlığı görüldükten sonra seçildi; bu yüzden sonuç keşifseldir.

Kaynak: TEST002 `58edbad9bb9584b1/K0001-e50fe246`, salt okunur. Yeni eğitim, yeni öğrenci, Qwen ve GPU yoktur.

## Tanımlar

n ihtiyaç, i ilk X/Y, s son X/Y. A'da doğru kapı n XOR i XOR s, B'de tersi. Son işaretten önce gereken en küçük bilgi p = n XOR i. Bu formül yalnız değerlendirme ve eşlemede kullanılır; ağın girdisine girmez.

Evren: 2, 3, 4, 5 ve 6 nötr işaretli bütün ara diziler ve sekiz birleşim. 7 ve 8 işaret için uzunluk başına sabit tohumlu 256 farklı ara dizi x 8 (keşif). Eşlenmiş çiftler (ara dizi, n, i, s) anahtarıyla bulunur.

## Başlangıç denetimi

Eski görev 384/384; uzun panel ortak doğru 491, 481, 364; dört ve altı ara tam taraması ile 1013-B çevirme oranları görev belgesindeki iki basamaklı değerlerle aynı olmalı. Tarama, özgün ileri geçişle 1e-9 içinde aynı puanı vermeli. Uyuşmazsa tani.json yazılır ve mekanizma hükmü verilmez.

## Ölçümler

**Önek.** 256 dört işaretlik önek x 16 devam. Kararın dört, beş ve altı işarette ne zaman döndüğü; son iki işaretin kimliği, sırası ve tekrarı; aynı işaret sayılarıyla farklı sıra.

**A. Bilgi.** Durum uzaklıkları her adımda. n, i ve p için ridge sonda; p için sabit rastgele 128 tanh özellikli eğrisel sonda. Beş sabit kat; grup, dört ve üstü uzunlukta ortak dört işaretlik önek, kısalarda ara dizinin tamamı. Ölçekleme eğitim katında, düzenlileştirme (1e-6, 1e-4, 1e-2) eğitim katı içindeki üçlü gruplu bölmede seçilir. Sıfır nötr işarette tek grup olduğundan sonda kurulmaz. Dört aradan taşınan dondurulmuş okuyucu, altıda yeniden öğrenilenle karşılaştırılır. Denetimler: rastgele etiket, eklenmiş bilinen sinyal, durum ölçeğinin 0,05 ve 0,2 katı gürültü. Son işaretten sonra doğru kapının okunabilirliği ayrıca ölçülür.

**B. Geçişler.** Altı aralı aynı girdide: normal, yalnız 5'i, yalnız 6'yı, ikisini atla, dört ara sonrası durumu geri yerleştir, kendine nakil, erken sıfırlama. Tam evrende yalnız 5'i ve yalnız 6'yı atlamak aynı beş aralı kümeyi verir; toplamların eşit çıkması bulgu sayılmaz. İki atlama ile geri yerleştirme aynı işlemdir.

**B, ek denetim.** Kodlama kaymasını sınamak için p etiketi kullanmadan, yalnız öteki öneklerden: ortalama kaymayı düzeltme, eş normlu rastgele kayma, altıncı ara durumunu dördüncü ara durumuna çeviren doğrusal eşleme. Eşleme, dördüncü ara durumundan öğrendiği için p'yi dolaylı taşır.

**C. Son işaret.** Aynı durumdan X ve Y sonları. Karşı p (yalnız ihtiyaç çevrili) ve aynı p (ihtiyaç ve ilk birlikte çevrili) vericilerle tam durum nakli. Yalnız eğitim katından iki p yönü: sonda ağırlığı ve sınıf farkı. Bu yöndeki izdüşümün nakli; denetimler eş normlu dik rastgele yön, aynı p vericisi, sıfır müdahale. Ek olarak ağın kendi p bileşeni 2, 4 ve 8 kat büyütülür; doğru etiket kullanılmaz. Kurtarılan yanlışlar ve bozulan doğrular ayrı sayılır.

**D. Pekiştirme.** Altı ağın hepsinde özgün kodla T1, banka ve 300 güncelleme kopyada yeniden kurulur. T1 özeti, yaşam kayıtları, banka, öğrenme eğrisi ve son ağ kayıtla eşleşmeli (ağırlık farkı en çok 1e-6). Eşleşmezse o ağ için D doğrulanamadı yazılır. 0, 25, 75, 150 ve 300. adımda doğruluk, p sondası, ihtiyaç çiftleri ve eski beceri ölçülür. Hiçbir ara adım yeni öğrenci sayılmaz.

## Hüküm kuralları

Bütün eşikler yüzde puandır. Dört aradan altı araya kayıp 5 puandan azsa hüküm verilmez.

| Hipotez | Kural |
|---|---|
| Bilgi zayıflaması | altıda iki sonda da en çok %60, ihtiyaç çifti uzaklığı 4'ten 6'ya en çok 0,5 katı, iki atlama en az 20 puan kazandırıyor: desteklendi. Sonda veya uzaklık koşullarından yalnız biri: kısmi |
| Kodlama değişimi | altıda yeniden öğrenilen en az %80 ve taşınandan en az 15 puan iyi; ayrıca doğrusal geri çevirme en az 20 puan kazandırıyor: desteklendi. Biri: olası |
| Son güncelleme veya çıkış | önce p en az %80, karar en çok %60. Sonra doğru kapı doğrusal en az %80 okunuyorsa çıkış; iki sonda da %80 altındaysa son güncelleme; yoksa belirsiz |
| Son işarete bağımlılık | altıda son işaret çiftlerinin en az %90'ında, ihtiyaç çiftlerinin en çok %10'unda karar değişiyor. Yalnız betimdir |
| İçerik ve uzunluk | içerik: 16 devamın aralığı en az 20 veya sıra farkı en az 10 puan. Uzunluk: en iyi devam bile dört aradan en az 10 puan düşük |
| Pekiştirme | 0'dan 300'e altı arada en az 5 puan gerileme ve üç arada en az 5 puan artış: kısa eğitime uyum olası. Yalnız gerileme: belirsiz |

Birincil karşılaştırma 1013-B'de dört ve altı ara arasında p okunabilirliği, ihtiyaç çiftlerinde doğru karar ve geçiş müdahalesidir. Öteki beş ağ aynı kurallarla yanında verilir. Bir açıklama ötekini dışlamak zorunda değildir.

Tam evren sayımlarına örnekleme hatası eklenmez. 7-8 işarette ara dizi grupları 2.000 kez yeniden örneklenir. Üç köken ayrı gösterilir.

## Kurallar nasıl hazırlandı

Kod ve eşikler TEST002'nin prova ağlarında (9001, 9002, 9003) geliştirildi. Kilitli ağlarda kilitten önce yalnız başlangıç denetimi yapıldı; bu sayılar görev belgesinde zaten vardı. Prova ağlarında p altı arada tam okunuyordu; bunu görmek eşikleri kolaylaştırmak için kullanılmadı. Aynı küme sonucunu verdiği görülen "her adımı tek tek atla" ölçümü çıkarıldı; kodlama kayması denetimleri ve p büyütme eklendi.

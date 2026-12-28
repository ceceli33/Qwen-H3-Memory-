# QHM · Düşük maliyetli ağ araştırması · Oturum 71–80

Önce SONUC.md, sonra PLAN80.md okunabilir. Bu paket yalnız sentetik CPU deneylerini içerir. Ağırlık dosyası, kişisel klasör adresi, model indirme veya başka bir QHM paketine bağımlılık yok. Deneyde yerel beklenen yanıt ve gerçek sonuç bitlerdir. Çevrim içi seçim tablo ve tamsayı hesaplarıyla yapılır. Model eğitim kütüphanesi kullanılmaz.

## Tekrar

Linux, GCC ve UBSan çalışma zamanı, sh, awk, binutils ve GNU coreutils yeterli. Kaydedilen çalışmada GCC 14.2 kullanıldı. Yeni ve boş bir çıktı adı seçin. Ana aşamalar sıralıdır. Ek komut sonradan tasarlanan sıkıştırma kontrolünü yapar.

```sh
sh verify.sh
sh execute.sh tekrar
sh extra/run.sh tekrar
cmp final01/raw1.csv tekrar/raw1.csv
cmp final01/raw2.csv tekrar/raw2.csv
cmp final01/small.csv tekrar/small.csv
```

Defter aynı kaynakları içinde taşır ve ek deneyi de çalıştırır. E seçilirse kişisel Drive alanında yeni bir dizin oluşturur, H ile çalışma dizininde kalır. Oturum arşivinde kaynaklar, deney protokolü ve sonuçlar bulunur. Buradaki ZIP ayrıca yorum raporunu ve iki tekrar kaydını içerir. Aynı çalışma dizinini eşzamanlı paylaşmayın. Her koşu sıfırdan başlar.

## Kod ve kanıt haritası

| Oturum | Dosya | Görev |
|---|---|---|
| 71 | learn.h, core.c, source.log, imports.txt | İstek, gönderme seçimi ve öğrenme işlevlerini başlıksız ve kütüphanesiz derle. Çözümlenmemiş simge bulunmamalı. Bu koşul deney sürücüsüne uygulanmaz. |
| 72 | check.c, checks.csv, ubsan.txt | 7 × 19 × 5.632 turda alıcı sırasını ters çevir, karar sırasında hedef ve gizli verileri boz, gerçek güncellemeyi karşılaştır. Ayrı üç başlangıçta iki derleme aynı olmalı. |
| 73 | red80.c, RED80.md, red.csv | Yansıma ve onay yanılgısı |
| 74–75 | study.c, raw1.csv, raw2.csv | İki kümede aynı yöntemleri eşleştir |
| 76 | window80.c, PENCERE80.md, window.csv | Ayrı bellek süresi sınaması |
| 77 | grow80.c, YAPI80.md, grow.csv | Ayrı dal kurma ve sökme sınaması |
| 78 | time ve cpu tabloları | Dokuz zamanlama tekrarının ortancası |
| 79 | summary ve diff tabloları | Doğruluk, isabet ve dünya bazında farklar |
| 80 | verdict tabloları, flow.log, results.sha256 | Ölçütler ve kayıt |
| 80 ek | extra/compact.c, compact.csv, small.csv, speed ve smalltime tabloları | Dağıtım durumunu küçültme, karar eşliği, gerektiğinde yeniden öğrenme |

final01 doğrudan çalıştırma, final02 defter kodunun yerel H koşusu. İkisi aynı başlangıçları kullanır. Bağımsız tekrar kümeleri raw1 ile raw2'dir. Süreler değişkendir. verify.sh kaydedilen özetleri, sonuç bütünlüğünü, karar izlerini ve tekrar eşliğini kontrol eder. Değişiklik yapıyorsanız ayrı bir kopyada çalışın ve değişmiş protokolü yeni bir deney olarak işaretleyin.

## Ana düzen

Her grubun dört yerel ikili tahmini ve her karşı çıkışa ait dört özel algılayıcısı var. Başlangıçta her algılayıcı bağımsız olarak dörtte bir olasılıkla 1 üretir. Yardımın anlamlı olduğu anlarda karşıdaki doğru algılayıcı %92 olasılıkla yardım öncesi hata bitini belirler. Kalan durumda ve yardım yokken hata bağımsız olarak dörtte bir olasılıkla 1. Yerel tahmin ile hata bitinin XOR işlemi gerçek sonucu verir. Yardım olanağı, seçilen iki gecikmedeki hata bitlerinin eşitliğine veya farklılığına bağlı. İki adres ve işaret başlangıçta rastgele, grup içinde çıkışlar arasında ortak. Tek hatanın sıklığı iki durumda da aynıdır. Bu üretim düzeni kasıtlı olarak denetlenebilir bir gizli kural oluşturur.

Soru önce iki yönde kilitlenir. Yanıtlayıcı sorulan çıkışın adresi için bir algılayıcı seçer, karşıdan o tur aldığı yanıtı kullanamaz. Bir yanıt biti 1 ise ilgili yerel tahmin çevrilir, 0 ise korunur. Kabul kararı yalnız önceki kayıtlardan verilir. Çevre sonucu değişmez. Sonuç açıklandığında çevirmek yerel hatayı düzeltiyorsa +1, doğruyu bozuyorsa −1, bit 0 ise 0 geri beslenir. Uygulanmayan yanıtın etkisi de bu çevrede hesaplanabilir. Soru adresi 2 bit, yanıt 1 bit ve üç değerli geri dönüş yön başına en çok 2 bit daha gerektirir. Taşıma, uyandırma ve zamanlama giderleri dahil edilmedi.

Alıcı her kanalın son sekiz yardım öncesi hata bitini tutar. Sıfır, bir veya iki bit seçen 1 + 8 + 28 aday yapıyı dener. Her hücrede net yararın mutlak değerlerini toplar, seçilen bit başına 1 blokta 5, 2–4 blokta 10 ve sonrasında 20 indirir. Seçtiği yapının hücre değeri 64 × net yarar / (örnek + 4), sıfıra doğru yuvarlanır. Yalnız sıfırdan farklı geri dönüşler kullanılır. Her 64 yeni örnekte en çok 1, 4, 16 blok için yerel tarama yapar. Doğru işaret öngörüsüne +8, yanlış olana −8, eski puana 63/64 katsayısı uygulanır. Puan sonuçtan önceki tahminle hesaplanır. Eşitlikte uzun pencere seçilir. Talep en yüksek hücre değerli çıkışa gider. Gönderici seçilen algılayıcının gücüne geri dönüşü ekleyip −12 ile 12 arasında tutar. Her iki seçimde 1/16 rastgele keşif ve rastgele başlangıçlı döngüsel eşitlik çözümü vardır. Tahmin işareti, arama ailesi, geri bildirim ve sınırlar tasarımın parçasıdır.

## Kontroller

- self yalnız yerel tahmin. random iki rastgele rol. ask iki grupta yalnız soruyu, give yalnız gönderimi öğretir. onlyA ve onlyB yalnız bir grupta iki rolü birlikte öğretir. joint iki grupta iki rolü öğrenir ve tüm yanıtları kabul eder. sham gerçek etki yerine bağımsız, dörtte bir olasılıkla olumlu geri dönüşle öğrenir.
- single tek gecikmeyle sınırlı. fixed ilk iki biti kullanır. short, mid, long sırasıyla 64, 256, 1.024 örneklik kararı zorlar, hepsi üç pencerenin hesap yükünü taşır.
- gate ilk blok ve keşif hariç yarar beklemiyorsa sormaz. listen her tur sorar ve yalnız işaret pozitifse uygular. blind bunun sıfır gecikmeli biçimidir. guard ayrıca olumlu beklenti taşıyan son 16 etkili öneride en az 8 kazanç arar. 16 örnek dolmadan engellemez. Bu güvenlik koşulu elle tanımlanmıştır.
- frozen ilk 4.096 tur iki rolü beraber eğitir, sonra parametreleri sabitler. split ilk 2.048 tur yalnız gönderimi rastgele sorularla, sonraki 2.048 tur sabit göndericiyle yalnız soruları eğitir. Ölçümde iki yöntem de listen gibi davranır. Gözlem ve mesaj sayısı aynı, rol başına güncelleme fırsatları farklı. İkisi de anlık kısa geçmişi yeniler.
- pair güçlü sabit ilişki. shift ölçüm başında iki gecikmeyi değiştirip doğru algılayıcı adresini bir kaydırır. weak kopya olasılığını %60'a düşürür. triple üç bit kullanır. hidden ihtiyacı bağımsız yazı turayla belirler. none yardımsızdır. shrink ölçüm başında yardımı kaldırır. Üreteç aynı başlangıçta yöntemler arasında değişmez.

## Ham veri

Her satır bir başlangıç, ortam, yöntem ve yön. steps ölçüm turu, sent istek, possible en az bir çıkışa yardımın mümkün olduğu tur, needed uygun çıkışa istek, port doğru algılayıcı, joint ikisinin birlikte doğru olduğu tur. rescue düzelen ve harm bozulan çıkış sayısı. local dört çıkışta yerel doğru toplamı. early ve late ilk ve son 256 turdaki net düzeltme. live en az bir gecikme, two iki gecikme, exact gizli iki adresle tam eşleşme olan tur sayıları. exact işareti veya hücreleri sınamaz, yalnız pair, shift ve weak için yorumlanır. short, mid, long seçilen pencerenin tur sayılarıdır. checksum iki yönün karar izidir. accepted izin verilen yanıt sayısıdır, yanıt sıfırken karar değişmez. İstek başına tanımsız oran −1. Özet tabloda oranlar iki yön birleştirilerek hesaplanır. Doğruluk paydası her satırda 4 × steps. diff içindeki joint-A ve joint-B ilgili yönün yerele farkı, target_joint-random uygun çıkışa yönelme farkı, diğer farklar doğruluk farkıdır.

## Ek denetim

Her grup için 7 baytlık seçilmiş tablo, 16 baytlık gönderici ve 4 baytlık yerel iz saklanır. Korumalı sürüm 3 bayt daha ayırır. Ölçüm başlangıcında güven sayacı boştur. İki taraftan biri olumlu beklentili son 16 etkili önerinin yarısından azında yarar görünce iki grup aynı anda öğrenmeyi açar. İlk 4 yerel geçmiş baytı aktarılır, diğer öğrenme alanları boş başlar, yeniden uyku yoktur. İlk tetikleyenin eşine haber verdiği varsayılır. Uyanma için bir merkezi ağ taraması gerekmez. Bu kural ana deney sonrasında seçildi. Mean payload grup başına 30 + 1.208 × açık tur oranıdır. Deney sürücüsü, eski referanslar, geçici kopyalar ve ayırıcı giderleri bu muhasebenin dışındadır. Zaman kontrolünde iki sabit dünya × dokuz tekrar × 64 tekrar oynatma vardır, uyanmalı sürüm zamanlanmadı. Ana zamanlamada dört dünyada iki grubun bir tam turu, ortam üretimi ve sonuç kaydı hariç clock() ile ölçülür. Karar izi hesabı dahildir. Zamanlama için hiçbir derlemede hız garantisi verilmez.

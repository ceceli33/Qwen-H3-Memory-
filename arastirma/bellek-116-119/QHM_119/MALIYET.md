# QHM 119 · Değişen bölge ile işlem süresi

Bu kontrolün sorusu, yeniden çözüm gereken bölge sayısı düştüğünde aynı sonuca daha az işlemci süresiyle ulaşılıp ulaşılmadığıdır. QHM 112’deki değişmeyen kararları yeniden hesaplamama yaklaşımını, bu kez 27 bölgenin bağlantı adaylarını çözme aşamasına uyguluyoruz.

## Eşlik

İkinci turdaki tek örnek ağda 27 bölgenin her birine dört ipucu düşer. Her çağrı aynı başlangıç modelini, koruma yönlerini ve 108 adet 28 baytlık kodu kullanır. Önce ağın geçerli yanıtı hesaplanır. Sabit bir rastgele sıradaki ilk 0, 1, 4, 13 veya 27 bölgede bildirim bu yanıttan farklı kılınır. Kayıtlı bildirimler zaten ayrışıyorsa aynen kullanılır. Diğer seçili bölgelerde rastgele bir işaret çevrilir. Seçilmeyen bölgelerin bildirimleri geçerli yanıtla aynıdır. Bu, sentetik bir yük değişimidir. Bildirime uyum, gizli doğruya göre başarı sayılmaz.

- **Tam tarama** her bölgede 16 aday ağırlık kümesini çözer. Yanıtı zaten uyan bölgelere yazmaz.
- **Yerel** yalnızca uyuşmazlık bulunan bölgelerin aynı 16 adayını çözer. Her iki yolun ürettiği modelin bütün baytları aynı olmalıdır. Aksi halde tur durur.
- **Tek değişiklik** mevcut bağlantı maskesi ve birer bağlantı değişikliğiyle dört komşu maskeyi dener. Beş adayla daha az çözüm yapabilir. Farklı model ve yanıt üretmesine izin verilir. Yanıt farkları ayrıca raporlanır.

Çözüm sayısı 4 × 4 doğrusal sistemlerin adedidir. Aynı çağrı içinde toplu hesap yapılabilir. Sayım, tüm aritmetik işlemlerin veya enerji tüketiminin toplamı değildir.

## Ölçüm

Çekirdek ölçümü, ipuçları ağ etkinliklerine dönüştürüldükten sonraki karar ve aday çözümünü kapsar. Uçtan uca ölçüm, bellekteki modelin açılması, ipuçlarının çözülmesi, yönlendirme, çekirdek ve yeniden paketlemeyi içerir. Dosya indirme, disk, deney hazırlığı, doğrulama ve önceden hesaplanmış koruma yönlerinin üretimi dışarıdadır.

Her yöntem üç defa ısıtılır. Üç yöntemin altı olası sırasının her biri önce ileri, sonra ters sırada bir kez kullanılır. Bu 12 blokta her yöntem her konuma eşit sıklıkta gelir. Blok başına aynı girişle yedi çağrı yapılır. Python’un döngüsel çöp toplayıcısı ölçüm sırasında durdurulup önceki durumu geri yüklenir.

İşlemci süresi process_time_ns ile, geçen süre perf_counter_ns ile ölçülür. Sonuçlar blok başına çağrı ortalamalarının ortancasıdır ve mikrosaniye cinsindendir. Q25 ve Q75 işlemci süresi dağılımının çeyrekleridir. Hız oranı tam tarama işlemci süresinin yerel süreye bölümüdür. 1 üzerindeki değerler yerel yöntemin daha az işlemci süresi kullandığını gösterir. Ölçülen süreler makineye ve anlık yüke bağlıdır. Tekrarlar aynı dünyada yapıldığı için bağımsız örnekler gibi değerlendirilemez. Ortamda doğrudan enerji sayacı bulunmadığından joule sonucu yoktur.

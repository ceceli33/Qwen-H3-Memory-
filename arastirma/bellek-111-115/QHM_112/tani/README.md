# İtiraz eden kaynak doğru mu?

Ana deneyi gördükten sonra kilitli çekirdeğin değiştirilmediği bir tanı çalışması yaptık. Yeni iki grup 112300–112323 ve 112400–112423 aralıklarında. Her grupta 1.536 adres var. Birincil puana eklenmez.

Eski güvenilir uçlar artık gerçeğin tersini verdiğinde müdahaleli soruya dürüst uçların itiraz oranı iki grupta da yaklaşık %50,29 oldu. Ters cevap verenlerde %50,16 ve %50,20 görüldü. Bir soruya rastgele işaret gösterilmesi, kopyalamayan her iki kaynak türünde de yaklaşık yarı yarıya uyuşmazlık üretiyor. Bu ölçüm iki kaynağın doğruluğunu ayıramadı. Karşı çıkmak güvenilir olmayı kanıtlamadı.

## Yeni bilgiyle denetim

Eylem ağın seçtiği işarettir. Olayların %25’inde, bir sonraki ziyarette bu eylemin doğru olup olmadığı %10 hata ile görülür. İki seçenekli görevde eylemin sonucundan işaretin kendisi çıkarılabilir. Bu varsayım ciddi bir ek bilgi sağlar. Hiçbir kolda gelecek sonuç aynı ziyarette okunmaz.

| Yöntem | Olağan | Seyrek | Rol değişimi | Tam kopya | Aldatıcı |
|---|---:|---:|---:|---:|---:|
| Ana ağ | 1527 / 1524 | 1362 / 1353 | 1423 / 1401 | 0 / 0 | 55 / 41 |
| Sonuçla kaynak düzeltme | 1147 / 1143 | 1106 / 1105 | 864 / 799 | 52 / 40 | 791 / 743 |
| Rastgele sonuçla düzeltme | 45 / 58 | 189 / 210 | 42 / 45 | 11 / 23 | 28 / 25 |
| Ters sonuçla düzeltme | 0 / 0 | 3 / 4 | 0 / 1 | 5 / 0 | 0 / 0 |
| Yalnız eylem sonucu | 1319 / 1295 | 1319 / 1295 | 1319 / 1295 | 1319 / 1295 | 1319 / 1295 |

Tablo tam başarı sayısıdır. Düzeltmede aynı olaya ait yanıt ve eylem sonucu görüldüğünde o kaynağın güven izi öncekinin %45’i ve uyum işaretinin %55’iyle güncellenir. İz −0,2’den düşük ve q 0,12’den büyükse yanıt ters işaretle işlenir. Bu, q güncellemesini ve sonraki kaynak seçimini de değiştirir. Basit karşılaştırma ilk karardan başlar, yalnız eylem sonucunun gösterdiği işareti önceki izinin %75’ine ekler. Mutlak değer 1,15’i geçerse işareti kullanır. Bu kol uzak kaynağa bakmadığından aynı yerel başlangıç ve sonuç dizisiyle tüm ortamlarda aynı puanı alır. Tüm eşikler elle seçildi.

Aldatıcı ortamda karmaşık düzeltme iki grupta da basit bellekten geride kaldı. İkinci yanıltma sırasında yeni anıların 279/1244 ve 290/1207’si bozuldu. Basit bellekte bu sayı 3/1431 ve 4/1415’ti. Hem doğru hem yanlış sonuçların yıkıcı olabileceği görüldü. Bu ek yöntemi ana sisteme aktarmıyoruz.

[ozet.csv](ozet.csv) içinde world 0–4 ve method 0–4 tablodaki ortam ve yöntem sırasını izler. available, son ziyaretten önce alınan veya son ziyarette kullanılan sonuçların toplamı, corrections yanıt terslemeleri. honest ve liar ile disagree sütunları aldatıcı ortamın rol değişiminden itibaren dönen gerçek ve yanıltıcı uç yanıtlarını ve bunların soruyla uyuşmayanlarını sayar. Yalnız puanlama için hesaplanırlar. Diğer alanlar kök açıklamasındaki gibidir. Kökten python3 -B tani/tekrar.py çalıştırıldığında geçici çekirdek başlığı kilitli ana dosyadan üretilir, 50 toplu satır ve ana kolla eşitlik doğrulanır.

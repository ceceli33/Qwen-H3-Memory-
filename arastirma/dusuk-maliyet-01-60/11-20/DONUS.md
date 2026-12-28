# Geri çağırma deneyi • ön kayıt

Uzun kesinti sonrası ilk 128 seçim asıl sınav. İki yeni 96'lık kümenin **her birinde** tek ve ikili dönüşte FAST'ın ilk 128 ortalaması PACK'ı geçmeli ve hem KEEP hem DENSE'in en fazla 1 yüzde puan gerisinde kalmalı. En az 72/96 dünyada imzayı koruyarak tam dönüş, ikilide ise aynı anda kesintisiz ikinci bağ da gerekli. Dönmeyen tek ve ikilide en çok 9/96 dünyada ilgili bağın herhangi bir kalıcı etkinliği, ilk 128'de PACK'a karşı en çok 1 puan kayıp. Terslenmede aynı 1 puan sınırı. Depolanan durum en fazla 56 bayt ve ortanca seçim + öğrenme CPU süresi KEEP'ten az olmalı. Bir kapının kaçması aktarımı engeller. Ek olarak dönmeyen eşte geçici seçimi değiştirme sayısı açıklanmalı. Bu sayı 0'ın üstündeyse kaynak sessizken kararın tamamen etkisiz kaldığı iddia edilemez. Bunlar mekanizma seçimi için pilot eşikleridir. İstatistiksel üstünlük kanıtı sağlamaz.

## Mekanizma

Dört işaretten oluşan bir girdi yalnız 16 değer alır. Her tekli ve ikili aday için 16 bitlik bir doğruluk tablosu yeterlidir. Bu tabloların kaynağı işaretlerin sözleşmesidir. Hiçbir görev cevabı kodlanmaz. Başlangıçta iki yön dahil 320 değerin tamamı yeniden hesaplanıp denetlenir. Kalıcı etkin adaylar 32 örneklik her blok sonunda sıralanır. En güçlü ikisinin işaretli tabloları ödül beklemeden önce okunabilecek iki maskeye dönüşür. Her kararda yalnız bu maskelerin iki girişe denk gelen bitleri karşılaştırılır. Birinci maskenin oyu 2, ikincinin 1, eşitlikte ortak kura geçerlidir. Aynı güçte öndeki küçük dizin kazanır. İkiden fazla bağı veya eşit gücü olan özgün ağırlıklı toplamdan farklı sonuçlar çıkabilir. Bu sınırlı kodu çok sayıda işarete büyütmek doğrudan mümkün değildir. Tam tablonun boyu giriş sayısıyla üstel büyür.

**FAST.** İki yer dolu değilse kalan zayıf oya, eski yönüyle en yüksek işaretli izi taşıyan uyuyan aday geçici olarak katılabilir. İşaretli iz, kalıcı yön ile biriken izin çarpımıdır. İz −6 veya üstündeyse o yön, −18 veya altındaysa ters yön geçici görülür. Arada çekimser kalınır. Bu seçimin etkin birinci oyu yenmesi mümkün değildir. Tek başınayken seçimi etkileyebilir. Kalıcı yön değişimi ve etkinleşmenin eşikleri PACK ile aynıdır. Değişmeyen kimlik 42'de uyanır, ters yön −64'te öğrenilir. Tüm öğrenme her adımda yalnız seçilmiş girdinin gerçekleşen sonucunu kullanır. Gizli sınır, bağ adı, iki seçenekten seçilmeyenin sonucu ve eski ağırlıklar öğrenici işlevlerine geçmez.

Bu deney eski yönü kısmen tercih eden bir ön kabulü sınar. Gerekçe, kesinti sırasında beklenen izin sıfıra yakın olmasıdır. Bu bölgede geçici oy açıktır. Dolayısıyla model gerçekten geri gelmiş bilgi ile artık yararsız bilgiyi bu yoldan kesin olarak ayırmaz. Erken kazanç **kalıcı olarak daha çabuk uyanma** diye yorumlanmamalıdır. Geçici bir yol ödüle etki etmese bile kararları değiştirebilir. Bu yüzden ilk 128 kazancı tek başına yeterli değildir. Kısa ara ve değişken tekli gürültü koşulları ayrıca raporlanır. Buradaki noise sonucu tamamen rastgele değildir. Çift katkısı yoktur, yönü değişen tekli etki 0,30'dur.

- OFF aynı sıralamayı kullanır, geçici oy yoktur. Ayrı yaşam sürdürür. FAST ile farkı geçici oyu açmanın sonraki seçimlere de taşınan etkisini verir.
- RANKKEEP iki maskeyle en yüksek mutlak izleri önceliklendirir, uyutmaz ve yön değiştirmez. Uyutma olmadan hızın ne kadarının kazanılabildiğini gösterir. İki maskeli uygulama özgün KEEP ile her girdide eşdeğer değildir.
- DENSE, KEEP ve PACK birinci serinin aynı yürütücüsünden gelir. Kaynak dosya `arena.c` içeri alındığı için onu ve `edge.h` dosyasını birlikte tutun.

## Çalıştırma

```sh
gcc -std=c11 -O3 -Wall -Wextra -Werror return.c -o return
for seed in 3901101 4901101
do
  ./return eval "$seed" 96 > "raw$seed.csv"
  awk -f return.awk "raw$seed.csv" > "sum$seed.csv"
  ./return time "$seed" > "cpu$seed.csv"
done
```

Geliştirme kökleri 918101'den itibaren 192 dünya. Bu ilk pilotta beş kol vardı. CPU ayrıştırması için RANKKEEP eklendikten sonra ilk 20 pilot dünyasında -O3 ve tanımsız davranış denetimli -O2 ham çıktıları birebir karşılaştırıldı. Eşikler pilotta değiştirilmedi. Son onay için PLAN20'deki iki ayrı 96'lık küme kullanılmalıdır.

## Çıktıları okuma

- Ödüller 0–100 ölçeğinde. reward tüm 4096 adım, early gizli ikinci sınır sonrası ilk 128, late bu ilk 128 dahil sınır sonrası tamamı, gap iki sınır arası. Uzun ve kısa, tek ve ikili ayrıdır. never ve dualnever aynı öneki paylaşan dönüşsüz eşlerdir.
- cycle aynı işaretle kesinti başında etkin, dönüşten hemen önce uyuyan ve ardından bir kez etkinleşip sonuna kadar etkin kalan bağın dünya sayısıdır. qkeep ikili görevde ikinci bağın kesintisiz kaldığı, both her ikisinin birlikte sağlandığı dünya sayısıdır. İki maskeli kolda etkin sayılmak için kalıcı yolda ilk ikide olmak gerekir. Geçici ikinci maske sayılmaz. anyreturn, işareti ne olursa olsun hedefin dönüşten sonra herhangi bir karar öncesinde kalıcı olarak açık olmasıdır. Dönmeyen eşte yanlış uyanma ölçüsüdür. reverse ters etkinliğin görüldüğü dünya sayısıdır. delay_if_seen aynı işarette tekrar etkin olduğu gözlenenlerin ortalama gecikmesidir. KEEP için bağ hiç uyumadan sıfır görülebilir.
- probes ikinci sınırdan sonra keşif harici geçici maskenin bulunduğu ortalama adım sayısıdır. changes aynı adım, aynı durum ve aynı kura ile bu oy kapatılsa değişecek kararların dünya başına ortalamasıdır. earlychanges ilk 128, gapchanges kesinti döneminde aynı denetimdir. Bu sayılar kaybedilen ödül sayıları değildir. Ham dosyada ölçülemeyen durum −1, özet tabloda boş alandır.
- CPU sürelerinde bir ısınma ve 11 sıra dönüşümlü geçiş vardır. Sabit 16 dünya 8 kez kullanılır. Bunlar yeni doğrulama dünyası sayılmaz. Eşlenik seçim, öğrenme, tablo yenileme, girdi okuma ve sağlama toplamı dahildir. Ortam üretimi ve denetleyici hariçtir. Gövde boyutu `sizeof` ile ölçülür. FAST için iki kısa maske gövdeye dahildir, sabit 20 baytlık doğruluk tablosu ile derleyicinin geçici kayıt ve yığın kullanımı bu sayıda yoktur. Bu bir tüm RAM veya enerji ölçümü değildir.

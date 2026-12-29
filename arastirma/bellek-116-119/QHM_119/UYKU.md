# QHM 119 · Sekiz izden pekiştirme

Bu yardımcı deney 56 ağırlıklı doğrusal bir işaret ağı kullanır. Eski ağırlıkları yüklemeden ve olayların hepsini yeniden çözmeden, ilk raporu sonradan doğrulayacak kadar küçük bir iz tutmanın etkisini ölçer. 3B ağdan ayrı değerlendirilir.

## Ortak temsil ve sınır

Her sentetik olayın 56 özelliği, Bağlarca'nın gerçek dört bitlik encode ve decode yordamlarıyla 28 bayttan geçer. Özellikler düzgün dağılımdan örneklenir. Kamera veya mikrofon kullanılmaz. Öğreniciye yalnız ileri okunan bir olay akışı verilir. Puanlayıcı gerçek etiketler ile test sorgularını ayrı tutar.

- Model 56 adet float32 ağırlıkla 224 bayttır.
- Sekiz geçici izin her birinde 28 bayt özellik, 1 bayt oylama kodu ve 4 bayt öncelik vardır. Tampon toplam 264 bayttır. 28 baytlık biçim değişmez.
- Beş güven katsayısı 20 bayttır. Bu üç sayısal alan toplam 508 bayttır. Python çalışma alanı, geçici hesap dizileri, veri üretici ve puanlayıcı bu tutara dahil edilmez.
- 16 eski, 32 yeni, 12 çeldirici olayda birer ağırlık güncellemesi yapılır. Tekrarlı koşullarda sekiz ek güncelleme vardır. Sayaçlar işlemci süresi veya enerji tüketimi ölçmez.

## Öğrenilen bölüm

719200–719231 aralığındaki 32 eğitim dünyasında, üç veya beş ayrı kaynak için çoğunluğun sonraki bağımsız bildirimle uyuşma sıklığı hesaplanır. Sonraki bildirim %5 hata olasılığına sahiptir. Her oy farkı için bir düzleştirilmiş katsayı öğrenilir. Bu beş katsayı test süresince sabittir. Kaynak kimliği çevre tarafından sağlanır, bilinen kopyalar bir kez sayılır. Güvenilirliğin olaylar arasında taşınabileceği varsayımı ortak hata koşulunda bozulabilir.

Birim uzunluğa dönüştürülen her girdi için ilk rapora doğru doğrusal hata düzeltmesi yapılır. Öğrenme oranı 0,75’tir. İlk rapor %25, her bağımsız ek rapor %10 olasılıkla yanılır. Güncellemeden sonra çoğunluğun yönünde eksik kalan çıktı, güven katsayısından çoğunluk işaretiyle çarpılmış ağ çıktısı çıkarılarak hesaplanır. En yüksek sekiz öncelik saklanır. Saklanan örnekler birer kez çoğunluğun işareti ile güven katsayısının çarpımına doğru güncellenir. Bu seçim formülü ve tampon sınırı tasarım kararıdır. 909110–909113 ön denemesinde ilk yazım öncesi ve sonrası öncelikler denendi. Sonraki öncelik ana sınamadan önce seçildi. Bu dört dünya test sonuçlarına katılmadı.

## Koşullar

| Anahtar | İşlem |
|---|---|
| yok | 60 ilk yazım. Ek raporlarla pekiştirme uygulanmaz. |
| rastgele | Aynı güven tablosu ve rastgele öncelikle sekiz iz kullanılır. |
| oy | Güven büyüklüğü daima 1 seçilir. |
| erken | Sekiz iz çeldiricilerden önce oynatılır. |
| uyanik | Çeldiricilerden sonra aynı izler aynı sırada uygulanır. |
| uyku | Çeldiricilerden sonra sekiz iz birer kez yeniden oynatılır. |

Son iki kol kasıtlı olarak aynı işlemdir. Ağırlıkların eşitliği her defasında denetlenir. Uykuya özgü bir üstünlük sonucuna varılamaz. Erken ve geç karşılaştırması aynı güncelleme sayısıyla zamanlamayı sınar. Bilinen ve gizli kopyada ilk rapor iki kez yinelenir, iki bağımsız bildirim eklenir. Gizli kopyalar farklı kaynak diye sunulur. Ortak hata koşulunda tek bir ek rapor dört ayrı kimlikle görünür. Bağımsız koşulda dört ayrı ek rapor vardır.

## Sayımları okuma

İlk sütunlar, çeldiricilerden sonraki tekrarsız koşula aittir. Son sütunlar seçilen yöntemin sonucudur. Yeni kayıtlarda düzelme ile bozulma, eski kayıtlarda kayıp ile kazanç ayrı sayılır. Pekişen doğru, doğru yöne işaret eden seçilmiş bir izin tekrarsız koşula göre doğru yöndeki çıktı payının artmasıdır. Pekişen yanlış bunun tersidir. Bu ölçütler tek bir bağlantının nedensel etkisini göstermez. Gürültülü sorgularda açılan kodlara 0,10 standart sapmalı normal gürültü eklendikten sonra tekrar dört bite dönülür. Eşli farklar uyku eksi ilgili kontrol olarak yüzde puanla verilir. %95 aralıklar 5.000 kez dünya örneklemesiyle hesaplanır.

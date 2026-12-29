# QHM 118 · Tek ipucundan hatırlama

Soru, yalnızca görüntü ya da yalnızca ses verildiğinde aranan **olayın** doğru bulunup bulunamadığıdır. Her kayıtta 24 görüntü ve 32 ses değeri dörder bitle saklanır. 28 baytlık özete 4 bayt zaman ve duyu bilgisi eklenir. DKA1 v2 dosyası 64 bayt başlıkla birlikte 4.096 bayttır. Arama iki duyusu da mevcut kayıtlarla sınırlıdır.

## Nasıl ölçülür?

QHM 117 üreticisi bir dünyada 27 bölgede dokuzar sentetik RGB ve PCM çifti üretir. İki ayrı anda ilk kayıtlar ve son kayıtlar dosya biçimine dönüştürülüp yeniden okunur. Zaman, aramada kullanılmaz. Dönen olayın kimliğini puanlamak için kullanılır. Doğru olayın bulunması, önceden saklanmış diğer duyunun özetini getirir. Deney, sesin görüntüyle ilk kayıtta gerçekten uyuştuğunu veya ağın görevde doğru karar verdiğini kanıtlamaz.

| Grup | Dünya ve yön başına sorgu | Beklenen |
|---|---:|---|
| eski | 108 | İlk 108 yazımdan hemen sonra aynı kaydı bul |
| yeni | 126 | 243 yazımdan sonra bellekte kalan yeni kaydı bul |
| dis | 117 | Üstüne yazılan 108 eski ve 9 yeni olayı reddet |
| benzer | 27 | Hiç yazılmamış yakın bir örneği reddet |

Benzer örnek, aynı bölgenin son iki olayının özelliklerini %65 son ve %35 önceki olacak şekilde karıştırır. Bu yapay sınama, birbirine çok benzeyen gerçek sahnelerin tümünü temsil etmez. Bellek dışı ve benzer sorgularda eşleşme yanlıştır. Güvenli sonuç rettir. Tüm gruplarda doğru, yanlış ve ret sayıları ayrı verilir. Eski grubu ilk andaki hatırlamayı ölçer. Sonradan silinen kayıtların sonuçları ayrı gruptadır.

Aynı sorgu üç yöntemle sınanır. Özellikler dört bite çevrilmeden önce 0, 0,03 veya 0,1 standart sapmalı bağımsız normal gürültü eklenir ve değerler [−1, 1] aralığına alınır. Gürültü ham görüntü ve ses yerine çıkarılmış özelliklere uygulanır.

## Karar kuralı

Tek duyu için dört bitlik tamsayı kodlarında farkların kareleri toplanır. En küçük iki toplam D1 ve D2, karşılaştırılan değer sayısı n olsun. İki geçerli kayıttan az varsa veya en yakında eşitlik varsa üç yöntem de reddeder.

- **Katı** yalnız D1 = 0 ise kabul eder.
- **Oran** QHM 117 belleğindeki D1 / D2 < 0,65 kuralını uygular.
- **Esnek** aynı oran testinden sonra 96 × D1 / n değerinin ortak sınırı aşmamasını ister. 96, 24 ve 32'nin ortak katıdır. Ek sınır tüm banka için tek sayıdır. Dosya boyutu değişmez.

`calibrate()` 118801–118804 tohumlarında her iki yönü birlikte kullanır. Oran testinde 0,03 gürültüde doğru bulunan etkin kayıtların ölçekli uzaklıklarının %99 yüzdeliğini seçer. Üst sınır ayrıca tüm kalibrasyon koşullarında oran testinden geçen ilk yanlışın uzaklığından bir birim düşük tutulur. Negatif sınır sıfıra çekilir. Sıfır uzaklıkta özdeş bir yanlış kayıt bu yöntemle ayırt edilemez.

`evaluate(cal, seed, n_worlds)` ardışık dünyaları işler ve kalibrasyonla çakışan tohumları reddeder. `match(bank, query, sense, cal)` açık bir RelativeRing nesnesine uygulanır. `image` için 24, `audio` için 32 değer alır. Sonuç, zaman ile eksik duyunun kayıtlı özeti veya ret durumunda `None` olur. Sınır dışı bir gürültü düzeyinde çok sayıda ret beklenebilir. Bu nedenle yalnızca kabul edilen yanıtların isabet oranını kullanmak yanıltıcıdır.

# Bağlarca ve QHM 117 • Çalıştırılabilir 3B birleşimi

> **İlk çalıştırma** · Bu dizinde önce `python3 -B ../uret.py` çalıştırın. [Yerel üretici](../uret.py), üç deney için gereken sentetik ağları, örnekleri ve öğrenilmiş katsayıları özgün deney kodundan hesaplar. Kayıtlar yalnızca bilgisayarınızda oluşur. [Tüm deneyleri denetleyin](../README.md).

29 Aralık 2026 • QHM 118 öncesi ara deney

Bağlarca DKA1 v2 kayıtları artık 27 bölgeli ağın girdisidir. Bu klasör, örnek ağ ve olay dosyasını üreten kodu, okuma işlevlerini ve on oturumun sonuçlarını içerir. Üç uzman ajan duyusal akışı, 3B bağlantıları ve kırmızı takım sınamalarını hazırladı. Koordinatör aynı veri hattını kurdu, kilidi ve otomatik yürütmeyi yönetti. On oturum, ayrı CPU süreçleridir.

## Hazır örneği açma

Linux CPU üzerinde Python 3.12.16 ve NumPy 2.3.5 ile doğrulandı. Dosyaları açın ve QHM_117_Baglarca_3B dizininde çalıştırın. Ağ hizmeti, GPU veya başka bir modele ihtiyaç yok.

~~~sh
python3 -B dogrula.py
python3 -B kopru.py
~~~

İlk komut bütünlük ve sonuç sayımlarını doğrular. İkinci komut 3. oturumun iki dosyasını yükler. 126 kararın 67’si pozitif, 59’u negatiftir. Bu sayılar isabet değildir. Örnek yalnızca sentetik bir işaret belleğidir. Gerçek dünyadaki bir eylem için kullanılmaz.

- `sonuclar/ornek/ag.b3d` 7.759 bayt. 27 kaynak vektörü, 180 etkin bağlantı ve ağırlıkları, 27 adet dört bitlik prototip ve başlıklar. 135 bağlantıdan 180’e çıkıldı, 25 bölge büyüdü.
- `sonuclar/ornek/olay.avb` 4.096 bayt. Son 126 olayın kısa özetleri. Kayıtların her biri 24 görsel ve 32 işitsel özellik içeren 28 bayt ile zaman ve duyu için 4 bayt taşır. Başlık 64 bayt.
- İki dosya birlikte 11.855 bayt. Duyusal kaydın her olayı 4 KB tutmaz. 4.096 bayt 126 yuvanın tamamıdır. Eğitimde ayrıca 54.432 bayt açılmış girdi, 6.048 bayt açılmış prototip, ilk örnekler, hedefler ve geçici matrisler kullanılır. Bu sayılar tepe RAM ölçümü değildir.

## Python üzerinden okuma

~~~python
from pathlib import Path
from kopru import oku_dka, yeni_olay, tamamla, sor, bellek

p = Path("sonuclar/ornek")
ag = (p / "ag.b3d").read_bytes()
kayit = (p / "olay.avb").read_bytes()
kararlar = oku_dka(ag, kayit)
print(kararlar.shape, kararlar[:8])

# Yalnız görsel ipucuna karşılık gelen sesi tam eşleşmeyle bul.
halka = bellek.RelativeRing.load(kayit)
_, _, olay = halka.rows()
olay[:, 24:] = 0
birlikte, bulundu = tamamla(halka, olay, "image")
print(bulundu.sum(), sor(ag, birlikte)[:8])

# rgb: (320,400,3) uint8. pcm: (8000,) küçük uçlu int16.
# karar = yeni_olay(ag, rgb, pcm)
~~~

Eksik ses veya görüntüyü tamamlama isteğe bağlıdır. Bulunmayan duyunun değeri sıfır kalır. Tamamlama maskesi yanlış olduğunda karşı duyunun bulunduğu varsayılmamalıdır. Tekil kayıt için yeni_olay görüntü ve sesi özgün kodlayıcıdan geçirir. Örnek ağın dış dünya için anlamlı bir sınıf sözlüğü yoktur.

## On oturumun tekrarı

~~~sh
python3 -B yonet.py --kos yeni_kosu
python3 -B yonet.py --karsilastir yeni_kosu
~~~

Yeni dizin önceden var olmamalı. Önceki sonuç doğrulanınca sonraki işlem otomatik tetiklenir. Bilimsel bir eşiği geçememek olağan sonuçtur. Dosya veya yürütme hatası zinciri durdurur. İkinci yürütmede on JSON dosyası ve iki örnek dosyası tamamen eşleşti. Farklı kitaplık ve işlemcilerde kayan nokta sonuçları değişebilir. Bütünlük kaydı harici laboratuvar denetimi değildir.

[Ön plan](PLAN.md) · [Kaynak kilidi](KILIT.json) · [İlk koşu](sonuclar/ZINCIR.json) · [Tekrar](denetim/TEKRAR.json) · [Dünya ve yöntem bazında 480 satır](denetim/ANA.csv)

| Oturum | İçerik |
|---|---|
| [01](sonuclar/01.json) | Özgün Bağlarca kodu ve QHM 117 yerel sonucunun yeniden üretimi |
| [02](sonuclar/02.json) | Pilot ve DKA1 disk gidiş dönüşü |
| [03](sonuclar/03.json) | Yüklenebilir örnek model ve halka |
| [04](sonuclar/04.json), [05](sonuclar/05.json) | İki ayrı 24 dünyalık ana sınama ve on yöntem |
| [06](sonuclar/06.json) | İki, dört ve sekiz bit saklama |
| [07](sonuclar/07.json) | Tek duyu, karşı duyu tamamlama ve sapma |
| [08](sonuclar/08.json) | Kırmızı takım dosya ve eşleştirme denetimleri |
| [09](sonuclar/09.json) | Tekrarlı ve hatalı geri bildirim |
| [10](sonuclar/10.json) | Yeni süreçte tekrar yükleme, sıra ve bozulma denetimleri |

## Sonucu yorumlama

A ve B için sırasıyla 3.234 ve 3.233 yeni doğru, her birinde 3.240 sorgu. İlk 2.592 eski doğrunun her grupta tamamı korundu. Her dünyanın halkasından 108 eski ve 9 yeni olay düştü. Bu dokuzun iki grupta toplam 431/432’si, aynı duyusal ipucu yeniden verildiğinde doğru okundu. Ağ ipucu olmadan asıl medyayı yeniden üretmez. Aynı bölgeden başka bir olayı sormak toplam 3.271/6.480 doğru verdi.

Birleşik yöntem başlangıçta QHM 117’nin öğrenilmiş seçicisini kullanır. Ek deneme, uyku, eski etkinliklere dik yazma ve olası geri alma açık kurallardır. Eski çıktıları korumak kendiliğinden öğrenilmiş bir yetenek sayılmaz. 48 dünyada ortalama 53,79 ek bağlantı açıldı. Sıralı kuralın 71,29 bağlantısına göre %24,55 daha az ek bağlantı kullanıldı. Toplam model boyutu farkı ortalama 87,5 bayttır. Hesap maliyeti eşitlenmedi. Sıralı yöntemle 47 dünyada aynı yeni doğru sayısı, bir dünyada bir fazla doğru elde edildi. İstatistiksel üstünlük gösterilemedi.

Yöntemler ve alanlar için [kafes notu](src/KAFES.md), [duyu notu](src/DUYU.md) ve [kırmızı takım notu](src/RED.md) okunabilir. ag önceki seçiciyi, birlesik ek denemeli yöntemi, denk_basit ve denk_rastgele her bölge için aynı sayıda bağlantıyı kullanan kontrolleri ifade eder. uyarlanir sıralı serbest büyür. korumasiz önceki seçicinin maskesini korur, çözücüyü de değiştirir. Bu yüzden farkı tek başına bir işleme bağlamayın. CSV’de bayt iç kafes, toplam_model prototip ve dış başlık dahil B3D1 dosyasıdır. Kayıt halkası her iki değerin dışındadır. atilan_yeni halkadan düşen yeni kayıtların doğru sayısıdır.

## Sınırlar

27 prototip ve dengeli 4 eski + 5 yeni örnek düzeni kontrollü deney için tasarlandı. Üretim kodu mevcut veri dağılımı için serbest çevrimiçi eğitim sağlamaz. Gelişigüzel gerçek kayıtlar bu koşulu sağlamıyorsa ogren hata verir. ANA örneklerinde reddedilen dünya yok. Girdiler sentetiktir. Temiz geri bildirim hedefi açığa çıkarır, sınama aynı ipuçlarıyla yapılır. Kaynak koda kişisel medya, erişim bilgisi ve özel bulut bağlantısı eklenmedi. Bağlarca lisansı [temel/LICENSE.md](temel/LICENSE.md) altındadır.

Aynı olayı söyleyen kaynakların aynı yanlışı yapması doğruluğu düşürüyor. Kesin eşleşme sahte tamamlamaları azaltıyor, az gürültüde bile çoğu gerçek eşleşmeyi reddedebiliyor. Bir sonraki araştırmanın hedefi, kopya kanıtı bağımsız kanıttan ve yakın bir duyusal izi yanlış bir eşten ayırmak olabilir. Sonraki adım için [QHM 118](../QHM_118/README.md) sonuçlarına bakın.

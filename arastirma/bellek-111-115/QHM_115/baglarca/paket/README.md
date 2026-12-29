# QHM 115 · Bağlarca olay belleği

**Özgün Python ve C okuyucuları 1.014 sorguda aynı kararı verdi.** Her kabulde zaman ve karşı duyunun kodu da aynıydı. İki okuyucunun aynı yanlışı yapabildiği dört ses sorgusu bulundu. Bu test, bir bellek kaydının taşınmasını ve geri çağrılmasını inceler. Sinir ağının karar iyileşmesini ölçmez.

## Bağımsız tekrar

Linux x86-64 üzerinde Python 3.12.16, NumPy 2.3.5 ve GCC 14.2.0 ile sınandı. Python, NumPy ve `cc` adlı bir C99 derleyicisi kuruluysa bu dizinde çevrimdışı çalışır.

```sh
python3 -B denetle.py > tekrar.json
cmp olcum.json tekrar.json
```

Denetleyici kaynağın özetlerini sınar ve C okuyucusunu geçici dizinde derler. Yeni bellek dosyası, derlenmiş program ve bozulan kopyalar işlem sonunda silinir. Çalışmada kişisel kayıt, canlı kamera veya mikrofon kullanılmaz. Farklı NumPy ve işlemci sürümleri kayan nokta yuvarlamasını etkileyebilir.

## Değiştirilmeden alınan dosyalar

Bağlarca deposu `ceceli33/Ba-larca`, kaynak commit `8a01d3631db1eb71b6342ba522337463574c8ac9`. İlk üç satırın ortak kaynak dizini `kayitlar/0001-0100/BAG-0001/`. Yol değişikliği dışında içerikler aynıdır. SHA-256 özetleri `olcum.json` içindedir.

| Buradaki dosya | Depodaki yol | İçerik |
|---|---|---|
| `bellek.py` | `bellek.py` | RGB ve PCM özütleyicisi, niceleme, DKA1 v1 ve v2 |
| `oku.c` | `okuyucu/oku.c` | DKA1 v2, 4 bit, C99 okuyucusu |
| `oran_4096.avb` | `sonuc/oran_4096.avb` | Yayımlanmış sentetik örnek, 125 dolu yuva ve bir boş yuva |
| `LICENSE.md` | Depo kökünde `LICENSE.md` | AkbasCore Araştırma Yazılımı Lisansı — Bağlarca, telif hakkı © 2026 Mustafa Akbaş |

Yeni `denetle.py` dosyası uyaran üretimi ve karşılaştırma için yazıldı. Özgün kodların lisans metni ve kullanım koşulları `LICENSE.md` içindedir.

## Bellek biçimi ve sınanacak özellik

DKA1 v2 belleği 64 bayt başlık ve 126 × 32 bayt olaydan oluşur. Her olayda bir bayt duyu bayrağı, üç bayt yarım saniyelik zaman sayacı, 12 bayt görüntü ve 16 bayt ses izi bulunur. Dört bitlik 24 görsel ve 32 işitsel sayı, her baytta önce yüksek dörtlü gelecek biçimde paketlenir. Bayrak 1 yalnız görüntü, 2 yalnız ses, 3 her iki duyu demektir. Eksik duyu alanına kodlamadan önce sıfır yazılır. Dört bitlik ölçek sıfırı tam temsil edemediğinden geçerlilik bayraktan okunur.

Yalnız iki duyusu da mevcut olan kayıtlar ipucuyla çağrılabilir. En küçük karesel uzaklık ikinci en küçüğe bölünür. Eşitlik, ikiden az aday veya oranın eşikten küçük olmaması ret doğurur. Özgün dosyadan alınan görüntü eşiği yaklaşık 0,33333 ve ses eşiği 0,66026 idi. Yeni veriye göre değiştirilmedi.

**Bayt eşliği kodlanmış belleği kapsar.** Özgün örneği okuyup yeniden yazınca 4.096 baytın tümü aynı kaldı. Yeni halkada zaman, bayrak, fiziksel sıra ve kod son 126 satırın 126’sında aynı kaldı. Tam olayların kırpılmış özelliklerinde nicelemenin ortalama mutlak hatası 0,032969, en büyük hatası 0,066667 oldu. Özgün fotoğraf veya ses kaydı bu özetten yeniden üretilemez. Dosya boyutu kodu, bellekteki geçici dizileri ve QHM durumunu içermez.

BAG-0004 kısa parmak izi farklı bir gösterimdir. Aynı commit altında `kayitlar/0001-0100/BAG-0004/ortak/deney.py` satır 111–146, B=16 ve ayrı iz kipinde iki bayt sınıf tahminleri ve bayraklar, yedi bayt görsel işaret ve yedi bayt ses işareti saklar. Karar Hamming uzaklığına ve tekil en iyi adaya dayanır. DKA1 satırındaki zaman ve dört bitlik büyüklükler bu 16 bayttan geri çıkarılamaz. Biçimler arasında kayıpsız dönüşüm veya performans karşılaştırması yapılmadı.

## Ölçüm düzeni

İlk 150 tohumla 115700–115849 aralığında 150 olay üretildi. Her olay 320 × 400 RGB8 renkli mozaik ve 16 kHz tek kanallı 8.000 PCM16 örneğinden oluşur. Her mozaiğin 8 × 10 bağımsız renk hücresi vardır. Ses beş ayrı parçada frekans dağılımı değişen gürültüdür. Girdiler toplam 60.000.000 bayttır. Yazılan bilgilerin bir bölümü eksik duyulu olduğu ve 24 olay halkanın dışında kaldığı için bu sayı kayıpsız sıkıştırma oranı vermez.

Sıfırdan başlayan indis yediye bölünüyorsa yalnız görüntü, diğer indislerden on bire bölünenlerde yalnız ses yazıldı. Kalanlar iki duyuludur. Son 126 olayda 98 tam, 18 yalnız görüntü, 10 yalnız ses satırı kaldı. Yazıcı silinip yalnız dosya açıldı. Beklenen baytlar öğrenciye veya okuyucuya verilmeden karşılaştırma için ayrı tutuldu. 115850–115899 arasındaki 50 yeni olay belleğe yazılmadı.

Gürültü koşulunda piksel ve PCM standart sapmaları sırasıyla 12 ve 120 idi. Zor koşulda yatay 24 piksel ve ses için 240 örnek döngüsel kaydırma, ardından sırasıyla 25 ve 900 standart sapmalı gürültü uygulandı. Bunlar rastgele mozaik ve ses sınamalarıdır. Konuşma, gerçek sahne ve çok uzun süreli saklama başarısı çıkarılamaz.

| Sorgu | Doğru zaman ve karşı iz | Yanlış eş | Ret |
|---|---:|---:|---:|
| Özgün v2 örneği, iki yön | 250 | 0 | 0 |
| Yeni halka, temiz, iki yön | 196 | 0 | 0 |
| Yeni halka, gürültülü, iki yön | 196 | 0 | 0 |
| Kaydırma ve gürültü, görüntüden sese | 60 | 0 | 38 |
| Kaydırma ve gürültü, sesten görüntüye | 97 | 0 | 1 |
| Üzerine yazılmış 24 olay, iki yön | — | 1 | 47 |
| Tek duyulu olay, yalnız eldeki duyu | — | 1 | 27 |
| Hiç yazılmayan 50 olay, iki yön | — | 2 | 98 |

Son üç satırda doğru davranış rettir. Dört yanlış eşin tamamı ses ipucundan geldi. Tek duyulu bir kayıt doğrudan dönmedi, ipucu başka bir tam kayda yanlış bağlandı. Eski bir adresi güncellemek için salt benzerlik yeterli güvence sağlamaz. Zamanı ve hangi kayıt sürümünün hâlâ etkin olduğunu ayrıca denetlemek gerekir.

## Biçim ve bozulma denetimleri

- Yeni dosyada her baytın en düşük biti ayrı bir kopyada çevrildi. Python ve C 4.096 kopyanın hepsini reddetti. Kısa ve fazladan bir bayt taşıyan dosyalar da reddedildi.
- DKA1 v1 örneği kendi okuyucusuyla birebir döndü. İki Python sınıfı karşı sürümü, C okuyucusu da v1 dosyasını reddetti. Aday yokluğu, tek aday, aynı en iyi uzaklık ve eşiğe tam eşit oran iki okuyucuda da ret verdi.
- Ayrılmış alan, geçersiz iki bayrak ve dolu görünen boş yuva olmak üzere dört hatalı dosyada CRC yeniden hesaplandı. Özgün Python yükleyicisi dördünü de kabul etti. C okuyucusu ve yeni `denetle.tam_yukle` dördünü de reddetti. Özgün Python kaynağı korundu. Ek işlev yalnız v2 ve dört bit için tasarlandı.
- CRC32 kazara bozulma denetimidir. İçeriğin kim tarafından yazıldığını doğrulamaz. Bu denetimler tüm olası hataları kapsamaz.

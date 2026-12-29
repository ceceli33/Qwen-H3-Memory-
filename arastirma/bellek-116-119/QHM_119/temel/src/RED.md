# DKA1 v2 • Birleşim için bağımsız kayıt ve okuma denetimi

`red.sinama(ham, blob)` mevcut `temel/bellek.py` dosyasındaki `RelativeRing` sınıfını kullanır. Girilen olaylar 27 × 9 × 56 boyutlu temiz float32 özellikler, ikinci girdi diskten okunan dosyanın baytlarıdır. Başka dosya yazılmaz. Çıktı yalnız toplu sayımlardır. Duyu özetleri özgün fotoğraf veya ses dalgasını geri kurmaz.

## Disk ve taşma

64 bayt başlık ve 126 × 32 bayt satır toplam 4.096 bayttır. Her satırda 4 bayt zaman ve duyu işaretleri, 28 bayt içinde 56 dörder bitlik alan vardır. İki duyu da mevcut olmalı. Olay sırası duyu.akis ile aynıdır. Her zaman diliminde önce 27 bölge gezilir, ardından sonraki zaman dilimine geçilir. 243 yazımın sonunda 0–116 silinir, 117–242 kalır. Fiziksel yuvayı ve üst-alt dörder bitlik alanları okuyucudan bağımsız açarız. Zaman dizisinin, işaretlerin ve 7.056 kodun temiz akıştan beklenenle aynı olması gerekir. Yüklemeden sonraki kayıt ve akışı yeniden yazarak oluşturulan dosya ayrı ayrı ilk baytlarla eşleşmelidir.

- `bozulma` 4.096 ayrı kopyanın her birinde bir farklı baytın düşük bitini değiştirir. `tek_bit_ret` CRC ve biçim kaynaklı bütün retleri, `crc_ret` yalnız CRC’ye kadar ulaşıp reddedilenleri sayar. Bu deneme her bit konumunu kapsamaz.
- Uzunluk 0’dan 4.095’e kadar bütün kısaltmalar ve bir fazla bayt ayrıca denenir. Başarılı yükleme ve CRC, kaynağın kimliğini veya iki duyunun gerçekten aynı olaya ait olduğunu doğrulamaz.

## İki yön

`gorsel_ses` ilk 24 görsel özelliği verip 32 ses özelliğini ister. `ses_gorsel` tersini yapar. Her çağrı özgün `recall` işlevi üzerinden yapılır. Eşikler verilen dosyadan alınır, yeniden ayarlanmaz. Olayın doğru olması için hem zaman hem dönen karşı duyu özetinin dört bitlik bütün kodları temiz hedefle eşleşmelidir. Aynı anlama gelen farklı bir olay da yanlış adres sayılır. `n` bütün soruları kapsar. Çekimserlik `ret`, yanlış teslim `yanlis` olarak ayrı tutulur.

| Alan | Her yönde soru | Yorum |
|---|---:|---|
| `canli` | 243 | Her eklemenin hemen ardından nicemlenmemiş ipucuyla sorgu. İlk kayıtta ikinci aday bulunmadığı için v2 çekimser kalır. |
| `temiz` | 126 | Diskten yüklenen son 126 olay, kendi temiz ipuçlarıyla çağrılır. Adres ve karşı içerik ayrı ayrı da sayılır. |
| `silinmis` | 117 | Başta bulunup üstüne yazılmış olaylar. Her teslim `sahte` sayılır. Aynı dört bitlik ipucu hâlâ varsa `ipucu_cakisan` içinde de sayılır. `ayni_bolge`, olay yanlışken dönen kaydın aynı bölgeden olduğu sayıdır. |
| `kaymis_es` | 126 | Son 126 ses bir sıra döndürülerek görsellerle yanlış eşlenir. Geçerli CRC’li bu ayrı kopyaya özgün ipuçlarıyla sorulur. |
| `ikiz` | 27 | İlk kalan 27 ayrı bölgeden aynı ipucunu ve farklı karşı içeriği taşıyan iki eşit yakın kopya kurulur. Her yanıt belirsiz kabul edilir. |
| `eksik_hedef` | 27 | Hedefte sorgulanan duyu kalır, karşı duyu çıkarılır. Diğer 125 çift geçerlidir. Bir başka adrese yönelme de yanlış teslimdir. |
| `tek_satir` | 27 | Tek tam satırlı kopyada ikinci yakınlık yoktur. |
| `eksik_sorgu` | 3 | İpucu yok, NaN veya sonsuz değer var. |

Yanlış eşleme, eksik duyu ve ikiz kopyaları ayrı deneylerdir. Bu sayılar ağın yeni bir örneği tanıma veya yanıltıcı bilginin kaynağını bulma yetisini göstermez.

# Bir hesaplama dalı ne zaman kurulup kaldırılmalı?

**Ayrı CPU tanısı.** Sekiz yerel ikili işaretten ilkinin tahmini yetersizse öğrenci iki işaretin çarpımını hesaplayan bir dal kurabilir. Aynı anda en çok bir ek dal var. İşlem ailesi, eşikler ve hesap bütçesi tasarım kararı. Hangi işaretlerin birleşeceğini, yönünü, kurma ve bırakma zamanını seçen öğrenci gizli hedefi görmez. Bu tanı ana ağ üzerindeki yapısal büyümeyi kanıtlamaz.

## Deney

71800101 ve 72800101 ile başlayan 128’er dünya. Aynı dünya ve koşuldaki bütün yöntemler aynı girdi, sonuç ve aday kuralarını alır. Dört evre 1.536’şar adım. Her adımda önce tahmin, sonra yerel sonuç gelir. Sonuç eylemden bağımsızdır. Girdiler her turda yenilenen sekiz dengeli bittir. Etkin dal varsa tahmin ondan, yoksa sıfır numaralı işaretten gelir.

- strong başlangıçta tek işaret, sonra gizli çift A, farklı çift B, sonunda ilk tek işaret. İşaret yönüyle sonuç uyumu %78.
- weak aynı sıra, orta iki evrede uyum %64.
- noise dört evre boyunca adil rastgele sonuç.
- flash orta evrelerin ilk 192 adımında ilgili çift yararlı, ardından sonuç rastgele.
- triple orta evrelerde iki işaretin yanına farklı üçüncü işaretin çarpımı da girer. Bu ilişki mevcut çift ailesiyle temsil edilemez.

Her 64 gözlemde 28 olası çiftten dört farklı çiftin sonuçla işaretli uyumu hesaplanır. Birinci aday dünyaya başlarken rastgele seçilir ve aynı kalır. Öteki üçü her blokta yenilenir. Puan doğru sayısından yanlış sayısının çıkarılmasıyla elde edilir. Eksi puanda adayın yönü çevrilir. Uyum en az 18 ve tekli puanın en az 8 üstündeyse aday izlenir. İzleyen bağımsız blokta da bu koşullar sağlanır ve iki puanın toplamı en az 48 olursa yeni dal kullanılmaya başlar. Etkin dalın 64 adımlık puanı 4 altına düşerse veya tek işaretin 4 puandan daha fazla gerisinde kalırsa kaldırılır. Çevrim sonunda varsa kalan ayırma temizlenir.

| Kol | Aday seçimi | Dalın saklanması |
|---|---|---|
| grow | Dört adayda en yüksek uyum | Onaydan sonra malloc, bırakıldığında free |
| random | Aynı dört adaydan tek kura | Aynı dinamik ayırma |
| static | Daima birinci çift, yön öğrenilebilir | Sabit yuva |
| slot | grow ile aynı | Önceden ayrılan, tekrar adreslenebilen sabit yuva |
| base | Yalnız ilk işaret | Ek işlem veya yuva yok |

İlk dört kolun hepsi blok başına dört öneri puanlar. Etkin veya doğrulanan bağ için en fazla bir ek puan ve her tahminde en fazla bir ek dal çalıştırabilir. Gerçek kullanım aynı olmak zorunda değil. static ve random, diğer puanları aday seçerken kullanmaz. Eşit teklif hakkını ölçen bu düzen onların en ucuz uygulamalarını temsil etmez. base yalnız tekli başvuru noktasıdır.

## Sonuçlar

Ana tablo güçlü B ilişkisine geçilen üçüncü evreyi kapsar. Doğruluk bütün evre adımlarının yüzdesi, sonda tam eşleşme iki adres ve doğru yöndür.

| Kol | Doğruluk | Son 512 | Sonda doğru /256 | Dünya başına etkin dal çağrısı |
|---|---:|---:|---:|---:|
| grow | %66,07 | %74,02 | 236 | 974,50 |
| random | %58,14 | %63,13 | 143 | 498,50 |
| static | %51,41 | %51,65 | 13 | 73,75 |
| slot | %66,07 | %74,02 | 236 | 974,50 |
| base | %50,11 | %50,21 | 0 | 0 |

İlk çift A sonunda 238 doğru dal vardı. B evresinde 238 dal budandı, 236 dal kuruldu. İlk tek işarete dönüşte 236 dalın tamamı bırakıldı. Dönüş evresinde grow %76,93, son 512 adımda %78,05 doğru tahmin verdi. Saf gürültüde hiçbir dünyada dal açılmadı. Geçici ilişkide 112/256 dünyada en az bir kez dal açıldı, orta evre sonlarında hiçbiri kalmadı. Üçlü ilişkide 2/256 dünyada geçici açılış görüldü. Zayıf B evresinde yalnız 65/256 doğru dal ve %52,12 doğruluk vardı. Gürültüye direnç zayıf gerçek işaretlerde düşük duyarlılıkla birlikte geldi.

**Fiziksel büyüme şart mı?** Kod her adımda grow ve slot tahminini, güncelleme sonrasında etkinlik ve adres eşliğini karşılaştırıyor. 7.864.320 adımda fark olmadı. İki girdiyi ve yönü belirleyen adres seçimi işe yaradı. Ayrı bellek ayırmanın ek davranış kazancı görülmedi. Bu küçük bütçede sabit yuva daha basit bir uygulama.

## Maliyet ve yeniden üretim

Bu derlemede grow ve random için sabit durum 88 bayt. Buna işaret geçmişleri, geri bildirim, aday bilgisi ve işaretçi dahil. Dal etkinken yığından 3 bayt isteniyor. Ayırıcının hizalama, asgari blok, önbellek ve üstveri giderleri ölçülmedi. İstenen 3 bayt gerçek süreç artışı sayılmaz, free çağrısı işletim sistemine hemen bellek döndürüldüğünü de göstermez. B evresindeki ortalama istenen gövde ve dal toplamı grow için 89,90 bayt. slot ve static sabit yuva dahil 88 bayt tuttu. Ölçüm sayaçları, aday üretme kuraları ve geçici çalışma alanı dışarıda. grow için B evresinde 96 öneri ve ortalama 17,05 ek kontrol puanı hesaplandı. Fiziksel süre, enerji ve toplam RAM ölçülmedi.

```sh
gcc -std=c11 -O3 -Wall -Wextra -Werror grow80.c -o grow80
./grow80 > grow.csv
```

CSV başlığı sonrasında 25.600 satır. phase 0–3, wins tüm doğru kararlar, tail512 son penceredeki doğru sayısı, probes öneri ve tests ek puanlama sayıları, calls etkin dal kullanımı, opens ve prunes mantıksal etkinleştirme ve kaldırma, ever evrede güncelleme sonrası herhangi bir etkinlik, live son etkinlik. end_match güçlü ve zayıf orta evrelerde gizli çifti ve yönü, diğer durumlarda etkin dal kalmamasını denetler. Üçlü koşulda dal kalmaması üçlü ilişkiyi öğrenmek değildir. mean_bytes seçim öncesi kullanım ortalaması, fixed_bytes kalıcı durum, heap_per_node dinamik dal başına istenen boyut. Adres ve tanımsız davranış denetimli derleme aynı CSV’yi üretti. Bu ortamda bellek sızıntısı denetçisi çalışmadığı için sızıntı taraması hariç tutuldu.

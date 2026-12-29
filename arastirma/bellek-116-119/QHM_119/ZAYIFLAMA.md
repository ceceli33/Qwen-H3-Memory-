# QHM 119 · Seyrek kullanılan bağlantıyı ne kadar korumalı?

Bu iki yardımcı sınama Bağlarca’nın gerçek dört bitlik kodlayıcısını kullanır. Bir olayın 24 görsel ve 32 işitsel özelliği 28 bayttır. Sayılar sentetiktir. Kamera görüntüsü veya ses dosyası üretmiyoruz. Deneyler bağımsızdır ve 27 bölgeli ağın sonucu olarak toplanmamalıdır.

## Kullanılmayan bağın zayıflaması

Her dünyada 48 ayrı kodun birer işaret bağlantısı vardır. Eşleştirme, etkin prototipler içinde ortalama kare farkı en küçük olanı seçer. Fark 0,04’ün altındaysa bağlantının işareti okunur, aksi halde yanıt verilmez. İlk kaydın ardından giriş özelliklerine 0,025 standart sapmalı gürültü eklenir ve tekrar dört bite çevrilir. Her dalgada farklı anahtarlar birer defa görünür. Yanıt geri bildirimden önce alınır.

İlk üç dalgada her kod kullanılır. Sonraki sekiz dalgada yalnız sık kullanılan 12 kod gösterilir. Son testte her grup ayrı sayılır.

| Grup | Dünya başına | Beklenti |
|---|---:|---|
| Sık | 12 | Etkin kalsın |
| Nadir ve önemli | 12 | Uzun aradan sonra ilk seferde doğru hatırlansın |
| Geçersiz | 12 | Eski işareti yanlış biçimde vermesin |
| Geri dönen | 12 | İlk denemede hatırlansın veya tek yeni bildirimle tekrar öğrenilsin |

Geçersiz gruptaki hedefler sessizlik sırasında ters çevrilir. Ağ bu değişimi gözlemlemez. Eski bağlantıyı kaldırmak burada çekimser kalmayı sağlar. Yeni doğru işaretin öğrenildiği anlamına gelmez. Geri dönenlere ilk testten sonra yeni bildirim verilir. İkinci sınama yeni gürültülü bir sorgu kullanır. Silinen bir bağlantı ilk ağırlıklardan çağrılmaz. Kod ve yanıt tekrar sunulunca yeniden yazılır.

### Dört yöntem

- **koru** tüm etkin kayıtları saklar.
- **zaman** kullanımdan sonra gücü 4 artırır, en çok 12 olur. Kullanılmayan dalgada 2 düşürür. Sıfırda satır gerçekten kaldırılır.
- **yarar** aynı zayıflamayı uygular. Doğru kullanımlarda gözlenen ödülleri en çok 12’ye kadar toplar. Toplam en az 7 olunca her boş dalgada güç yalnız 1 düşer. Yanlışta önceki değer sıfırlanır. Ağırlığın işareti ve gücü yerel deneyimle değişir. Eşikler, artış ve azalış araştırmacı kararıdır.
- **esit** her dalgada yarar yönteminin tuttuğu sayıda en son kullanılan bağlantıyı tutar. Eşit etkin bağlantı sayısı sağlayan karşılaştırmadır. Yöntemin kendi başına ideal bütçeyi bulduğunu göstermez. İlk sınama sonrasındaki geri dönüş eğitiminde tüm yöntemlere 48 yuva açılır.

İlk üç dalgada bildirimden sonra ödül 1 veya 4 gelir. İlk gösterimde yanıt olmadığı için yarar puanı kazanılmaz. Sonraki iki doğru bildirim yüksek ödül verirse değer 8’e ulaşır. Uyumlu koşulda yüksek ödül olasılığı nadir grupta %85, geçersiz grupta %15’tir. İlgisiz koşulda iki grupta %50’dir. Ters koşulda olasılıklar yer değiştirir. Sık ve geri dönen gruplarda hep %50’dir. Gözlenen ödül, gelecekteki değeri ancak uyumlu ortamda haber verir. Grup adı veya test yanıtı karar vericiye verilmez.

### Ölçüm alanları

`evaluate(seed,n_worlds)` içindeki sayımlar dünya toplamlarıdır. `grup` tek grubun büyüklüğünü, `baslangic` ilk 48 × dünya sayısını verir. `aktif` ve `bayt` geri dönüşten önceki bağlantıları sayar. `silinen_yararli` ilk sınamada bulunamayan sık, nadir ve geri dönen bağlantı toplamıdır. `geri_kazanilan` geri dönenlerden ilkinde unutulup ikinci sınamada doğru bilinenlerdir. `tekrar_dogru` ikinci sınamadaki bütün doğrulardır. `deger_farki` yorum amaçlı olarak sık ve geri dönen doğrulara 1, nadir doğrulara 4 ekler, geçersiz yanlışa 1 düşer. Bu puan kararda kullanılmaz.

Her etkin satır kod için 28, işaretli güç için 1, son sıra için 2 bayt tutar. Yarar puanıyla 32 bayta çıkar. Bir dünyada en çok 1.536 baytlık bağlantı tablosu vardır. Bu ölçüm, geçici hesap matrisleri, veri üretimi, Python nesneleri veya toplam RAM’i içermez.

`sorgu_karsilastirma` ilk testteki 56 değerli uzaklık hesaplarının sayısıdır. `karsilastirma` tüm eğitim ve sorguları kapsar. `bakim_satiri` güç azaltma veya sıraya koyma için incelenen satırları ayrı sayar. `guncelleme` işlenen eğitim gözlemlerini sayar. Sıralama, kod çözme ve çalışma süresi eşitlenmemiştir. Bu sayaçlar doğrudan enerji ölçümü değildir. `nadir_fark_yuzde_puan` yarar eksi eşit bütçeli son kullanım farkını ve 5.000 eşli dünya örneklemesinden %95 aralığı verir.

## QHM 30’dan esinlenen CLOCK kontrolü

`clock(seed,n_worlds)` iki duyunun aynı işareti verdiği adımlarla etkilerinin ayrıldığı adımları karşılaştırır. Her 2, 16 veya 64 adımda bir iki duyu ayrışır. İki sinyalin farklı olduğu toplam 32 gözlem vardır. 1/16 koşulunda kalan 15 gözlemde işaretler aynıdır. Her dünyada doğru kaynak başlangıçta rastgele seçilir. Sabit koşulda aynı kalır. Değişim koşulunda 16. ayırt edici gözlemden sonra diğer kaynak üstün olur. Bildirimlerin bağımsız yanılma olasılığı %10’dur. Aynı 32 ayrışma, kaynak ve bildirim hatası tüm sıklıklarda korunur.

Görüntü ve sesin ilk özellikleri ±1, diğer 54 özellik sıfır olarak kodlanır. Yalnız iki işaret kullanılır. Bir skaler yarar farkı başlangıçta sıfırdır. Ayrışma olduğunda iki yöntemde de önce mevcut farkla tahmin alınır. Ardından farkın 7/8’i korunur ve bildirime daha iyi uyan kaynağa göre +1/8 veya −1/8 eklenir. Aynı yanıtı veren adımlarda **saat** her defasında farkı 7/8 ile çarpar. **kanit** o adımda farkı değiştirmez.

Yalnız ayrışan 32 olay puanlanır. Farkın işareti karar verir, tam sıfır çekimserdir. Görüntünün üstün olma olasılığı (1 + fark) / 2 kabul edilerek Brier kaybı ölçülür. Sıfır en iyi kayıptır. Daima 0,5 olasılık bildirmek 0,25 kayıp verir. `guven` mutlak fark ortalamasıdır. `son16_dogru` ve `son16_brier` kaynağın değişebildiği ikinci yarıyı ölçer. Güncelleme sayacı, sinyalleri okuma gideri hariç yalnız skaler durum güncellemelerini sayar. Bu test eski deneyin kavramsal uyarlamasıdır. Önceki sonuçların birebir tekrarı veya kaynağın bağımsızlığını öğrenen bir mekanizma değildir.

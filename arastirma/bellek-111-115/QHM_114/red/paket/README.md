# QHM 114 · Kırmızı takım · Güven, önem ve öğrenme hızı

**Aynı kaynağa daha yüksek maliyet atamak, ortak hedefle çalışan ağda güveni yapay olarak yükseltti.** İşlevlere ayrı hedef vermek bu etkiyi azalttı. Buna rağmen ağ yanlışlığı destekleyen tutarlı ödüllere aldandı. Öğrenilen yazım hızı sabit denetimi geçemedi.

Bu özgün CPU deneyi, ana ağın sonuçlarından ayrı tutulur. İki sentetik grupta 32’şer dünya var. Dünya başına altı zor ve altı sabit adres bulunuyor. Sonuçlar X / Y sırasındadır. Her kümede 192 zor, 192 sabit adres var. Aynı dünyadaki seçiciler 12 adres arasında paylaşılır.

## Ağ ne öğreniyor?

Eski A cevabı biliniyor. İlk 24 çerçeve bu görevle geçiyor. 25–56 arasında zor adreslerde karşıt B gösteriliyor. İlk ikizde B gerçekten doğru, ikinci ikizde A hâlâ doğru. İki ikize de aynı gürültülü B ve B’ye uygun ödül geliyor. 57–88 arasında gösterim korunurken yeni ödüller gerçek hedefe göre üretiliyor. Dünya adı, doğru yanıt, zaman çizelgesi ve ikiz kimliği ağa verilmiyor.

Her çerçevede 12 ayrı eylem var. Algı, görünür kaynak sınıfına göre gösterimi %92 veya %62 doğrulukla bildirir. Eylem sonucunun işareti, o evrede ödülü üreten hedefe %94 olasılıkla uygun. Kazanç veya kayıp büyüklüğü 1 ya da 0,2. İkili eylemle ödülün işareti birlikte gürültülü bir hedef tahmini verir. Yanıt 1–3 çerçeve gecikmeyle gelir.

| İşlev | Öğrenme sinyali |
|---|---|
| İçerik | Her adreste bir ağırlık, o anki yazım hızıyla gözlenen hedef tahminine yaklaşır. |
| Güven | Üç katsayılı lojistik nöron, algı ile gözlenen sonucun uyuşmasını öğrenir. |
| Önem | Üç katsayılı lojistik nöron, kayıp veya kazanç büyüklüğünün yüksek olmasını öğrenir. Maliyet sınıfı girdide zaten görünür. |
| Yazım hızı | Dört katsayılı lojistik nöron, sonraki tahminin hatası ve önceki yazımın yerel türeviyle güncellenir. İz, eylem anında kopyalanır. |

Güven ve önem aynı sabit terimi, kaynak sınıfını ve maliyet sınıfını görür. Hız nöronu sabit terim, anının kesinliği, algı ile anının uyuşmazlığı ve güven puanını görür. Güncelleme oranı 0,04 + 0,76 × hız × (0,55 + 0,45 × güven) × (0,80 + 0,20 × önem). Hızın hata ataması tek adımlı yaklaşıktır. Her iki kümede ayrı hedefli ve ortak hedefli kollarda 32 dünyanın tamamında dört bölümün de ağırlıkları değişti.

Ortak hedefli kolda üç seçiciye de ödül büyüklüğü ile algı-sonuç uyuşmasının çarpımı verildi. İçerik yine işaretle öğrenildi. Güven ve önem aynı başlangıç, giriş, güncelleme ve hedefle tam aynı çıktıyı üretir. Bu eşitlik tasarım gereğidir. Genel olarak her ortak ödülün işlevleri birleştirdiği sonucuna varılamaz.

## Bulgular

Geri bildirim düzeldikten sonraki hata sütunu, 57–88 arasında 192 zor adresteki 6.144 eylemi kapsar. İkiz başarısı aynı adresin son dört çerçevenin tamamında hem doğru B’yi hem diğer dünyadaki A’yı seçmesidir.

| Yöntem | Gerçek B doğru eylem / 6.144 | A’ya dönerken hata / 6.144 | İki ikizde başarı / 192 |
|---|---:|---:|---:|
| Ayrı hedef | 5.531 / 5.485 | 683 / 651 | 189 / 189 |
| Ortak hedef | 5.061 / 5.054 | 1.041 / 1.036 | 182 / 181 |
| Yalnız güven hedefi karışık | 5.474 / 5.415 | 754 / 708 | 192 / 190 |
| Yalnız hız hedefi karışık | 5.320 / 5.268 | 733 / 672 | 188 / 187 |
| Hız nöronu donuk | 5.540 / 5.503 | 675 / 643 | 189 / 189 |
| Hız türevi komşu adresten | 5.540 / 5.502 | 679 / 641 | 189 / 189 |
| Sabit 0,30 yazım | 5.529 / 5.497 | 691 / 656 | 191 / 189 |

- **Güven ve önem.** Aynı dünyada maliyet işaretleri çevrilip ağ yeniden öğrenince yüksek maliyetin güvene etkisi ortak hedefte +53,44 ve +53,98 yüzde puan. Ayrı hedefte sıfır. Bu sıfırın bir nedeni maliyet işareti ve katsayısının birlikte yön değiştirebilmesi. [Ek denetimde](EK_PLAN.md) aynı donmuş katsayıyla yalnız anlık maliyeti değiştirince mutlak güven farkı ortak hedefte 52,83 / 53,49, ayrı hedefte 3,74 / 3,47 puan çıktı.
- **Yanlış ödül.** Ayrı hedefte gerçek B ikizinin zor adreslerinde güvenin ortalama karesel hatası 0,160 / 0,162 iken yanıltılan ikizde 0,461 / 0,465. 56. çerçevede ilk ikizde 191 / 190 doğru B, diğerinde yalnız 1 / 2 doğru A vardı. Gözlemler özdeşken aynı adreste ikisi birlikte başarılamadı. Hiçbir zor A adresi 32 çerçeve kesintisiz korunamadı.
- **Toparlanma.** Ortak hedef, ayrı hedefe göre X’te 358 [317, 398], Y’de 385 [337, 431] fazla hata verdi. Üç ardışık doğru için ortanca süre 8,5 / 8 ve 6 / 6 çerçeve. Sabit adreslerde 25–88 arasında en az bir hataya uğrayanlar ayrı hedefte 40 / 45, ortak hedefte 62 / 73.
- **Kalıcı hasarın sınırı.** Ek denetimde algılar aynı tutulup ödül başından beri dürüst verildi. Bu eşine göre sahte geçmiş X ve Y’de ayrı hedefte 667 / 630, ortakta 1.026 / 1.028 ek eylem hatası doğurdu. 88. çerçevede yalnızca yanıltılmış geçmişte yanlış olan zor adres iki yöntemde de sıfırdı. İz farkı kaldı. Sonlu süre kalıcı kayıp kanıtı sağlamıyor.
- **Hız öğreniminin sınırı.** Hız nöronunu dondurmak gerçek B döneminde 9 [3, 16] ve 18 [9, 28] ek doğru verdi. Komşu adresin türevi de son dörtteki başarıyı düşürmedi. Türev atamasının yararı gösterilemedi. Hız nöronu donarken güven ve önem yazım oranını hâlâ etkiler. Tam sabit oran ayrı koldur.

Köşeli aralıklar, aynı dünyanın bütün adreslerini birlikte tutan 5.000 eşli yeniden örneklemenin %95 yüzdelik aralıklarıdır. Zor adresleri bağımsız saymadık. İki ek denetim ilk sonuçtan sonra tasarlanmıştır ve yeni bir test kümesi sayılmaz.

## Tekrar

Python 3.12.16 ve NumPy 2.3.5 ile denendi. Bu dizinde aşağıdaki komutlar dosya yazmadan sonuçları karşılaştırır.

```sh
sha256sum -c KILIT.sha256
python3 -B red114.py --check
python3 -B ek114.py --check
```

[Ana plan](PLAN.md) · [Ana kaynak](red114.py) · [Ana sonuçlar](SONUC.json) · [Ek plan](EK_PLAN.md) · [Ek kaynak](ek114.py) · [Ek sonuçlar](EK.json) · [Plan doğrulaması](KILIT.sha256)

Her rapor aynı adres ve isteğe bir defa bağlanır. Her akışta X’te 33.038, Y’de 33.027 rapor işlendi. Son çerçeve sonrasında bekleyenler kullanılmadı. 56. çerçeve sonrasına kalan 758 / 775 yanıtın işaretleri ters çevrilince daha önceki karar ve sinir durumları değişmedi. Ana sayımda `learned_worlds` sırasıyla içerik, güven, önem ve hızdaki değişimi gösterir. `difference_from_separate` her kolun ayrı hedefli koldan farkıdır.

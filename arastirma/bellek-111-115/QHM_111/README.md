# QHM 111 • Üç boyutlu ağ ve sağlam anılar

29 Aralık 2026 • CPU pilotu • Araştırma adayı korunuyor. Yeni sürüm kabulü yok.

Ana ağ 64 gruptan oluşuyor. Her gruba 6 yakın, 2 uzak aday tanımlanıyor. Seçilen iki hedef iki eşzamanlı geçişte kullanılıyor. Çalışma AVUL T170’in aynı karar akışında kalıcı okuma seçimini değiştiriyor. Her adreste ilk kayıt ve güncel aday arasındaki yerel belleğin yönü yeniden ayarlanıyor. QHM 100 ve 110 kaynak denetimi, C++ uyku sınaması ve 32 adresli kırmızı takım bağımsız alt çalışmalardır. Bunların sonuçları birleştirilerek tek ağın puanı çıkarılamaz.

## Sonuç

İlk deneme gelişim grubunda 3B ana kol için ilk beş ortamın hiçbirini birlikte karşılayamadı. Mevcut adaya ait sonuçların seçilmesi, eski cevaba dönülen örnekleri eksik temsil etti. Geliştirme sırasında eğitim örneklerinin seçimini ve özellikleri yeniledik. Yeni ayarlar son değerlendirmeden önce sabitlendi. İlk denemenin sonuçları [ilk taramada](ilk/OZET.md), kodu aynı dizinde bulunuyor.

Güncellenmiş ana 3B, iki ayrı grupta beşer ortam geçti. Her kümede 24 başlangıç × 6 ana ortam × 640 olay, toplam 92.160 olay. İlk 16 tur dışarıda kalınca 69.120 kalıcı okuma puanlandı. Tam kopya ve ikizi farklı gizli doğrularda aynı bilgiyi verir. Ana altı ortamın sonuncusu tam kopyadır. İkiz ve tek bağımsız yol ek karşılaştırmadır.

| Ölçü | A eski T170 → 3B | B eski T170 → 3B |
|---|---|---|
| Hasar / 720 | 113 → 86 | 119 → 83 |
| Hem değişim hem dönüş / 720 | 515 → 630 | 528 → 635 |
| Bütün kalıcı okumalar / 69.120 | 62.538 → 61.872 | 62.496 → 62.264 |
| Geçilen ortam | 2 → 5 | 3 → 5 |

Eşli farklara ait %95 aralıklar A ve B’de hasar için [−40, −14] ve [−50, −23], çift yön için [+80, +152] ve [+77, +142]. Tüm ara okumalar için [−1.085, −225] ve [−635, +168]. Her satırda 24 başlangıcın her birindeki ortamlar birlikte yeniden örneklendi. Bu keşif amaçlı aralıklar çoklu karşılaştırma düzeltmesi içermez. Bir başlangıçtaki 640 olay bağımsız deney sayılmaz.

2B, karışık ve yalnız yakın adaylı ağlar da iki kümede 5/6 aldı. 3B daha az eski anıyı bozarken 2B’den 14 ve 24 daha az gerçek değişim ve dönüşü birlikte izledi. Net iz ve gözlem sayısının tutulduğu kolda 72 ve 66 hasar, 584 ve 600 çift yönlü doğru görüldü. İki kanalın sönüm katsayıları ve sıralanmış girdiler farklıdır. Farkı yalnız iki dalın varlığına yükleyemeyiz. Tek yönde çalışan aşırı temkinli kollar çok az hasar üretirken değişimleri kaçırabilir.

**Asıl açık.** [Ek yanlışlama](EK.json) farklı bir simülasyon ipucunu ortaya çıkardı. Ek 24 başlangıçta tek kopya ve seyrek ortamlarda yanıltılan sabit adreslerde üç duyu 3.840 olayın tamamında aynı cevabı verdi. Değişenlerde 2.396 kez. Sahte aday çevresine doğal algılama gürültüsü taşınınca sayılar 2.438 ve 2.402 oldu. Hasar 6 ve 1’den 114 ve 113’e çıktı. Gözlemlerle birlikte soru rotaları da değişebilir. Bu sonuç bir dağılım bağımlılığı gösterir. Tek değişkenin nedensel katkısını kanıtlamaz.

**Sonraki ek koşu.** [Ayrı plan](EK_PLAN.md) ve [ayrı sonuç](EK_SON.json). 24 yeni başlangıçta doğal gürültülü tek kopya ve seyrek yanıtta ilk 3B sırasıyla 110/118 ve 108/114, yeniden eğitilmiş 3B 18/116 ve 4/79, ek doğrulama kullanan 3B 16/114 ve 8/81 verdi. Burada ilk sayı hasar, ikinci sayı çift yönlü doğrudur. Eşikler ≤6 ve ≥84. Tam kopyada ek doğrulama kolu 107/100, tüm yolların kendi bağımsız ölçümünü verdiği ayrı deneyde 0/106 üretti. Aynı veride 2B ek doğrulama sırasıyla 100/88 ve 0/93. Tam kopya hâlâ açık. Yeni eğitim yeni başlangıçları, girdi dağılımını ve ayarı birlikte değiştiriyor. Ekler ana deneye ek puan vermez.

## Kaynak ve öğrenme düzeni

- [Ana plan](PLAN.md), [ayar seçimi](GELISTIRME.json), [sabit kaynak ve ayarlar](KILIT.json), [iki son küme](SONUC.json) ve [oybirliği kontrolü](GOZLEM.json).
- [Gözlemler](deney/akis111.py) T170'in istek kimliklerini, karar öncesi sorgu seçimini, görüş ve kamera bütçesini korur. İki eylemli bu benzetimde eylem ile tek bitlik geri bildirim görünür işareti belirler. İlk eylem ve sekiz seçenekli davranışın iyileştiği iddia edilmiyor. Hedef, değişim takvimi, rol ve kopya kimliği öğrenciye verilmez.
- [Ağ](deney/ag111.py) adres bazlı aday sıklığı ve gözlem uyumu, anlık eylem sinyali ve üç gecikmiş yanıt kanalının artı/eksi izlerinden yararlanır. Gelen sonucun ilk adresten farklı yanıt öngören adayla uyumu işaretlenir. Bir olay ilgili adrese yanıt geldikten sonraki ilk ziyarette bir kez işlenir. Ek yöntemde tek gözlem, farklı öngörüde bulunan her adayın kendi izini ayrı günceller.
- Sabit rastgele giriş izdüşümü, iki adımlı tanh rezervuarı ve lojistik çıkış kullanıldı. Eğitimde görünür sonuçlarla ilişkili ve farklı bilgi taşıyan iki bağlantı seçildi. L2 düzenlemeli okuma ağırlıkları öğrenildi. Olumlu ve olumsuz iz sönümleri 0,93 ve 0,975. Bunlar tasarım parametreleri. Aynı bellek alanında her gözlemden sonra ilk cevap ile güncel rakip arasında yumuşak aktarım var. Tartışmalı durumda ilk cevaba geri dönüş mimariye gömülü. İlk kaydın ve sonradan öğrenilmiş her anının simetrik korunması gösterilmedi.
- [Seçim](deney/sec111.py) ilk beş ortamın özet ölçüleriyle 72 ayardan birini seçer. Eğitimde yalnız öğrencinin istediği sonuçlar kullanılır. Ana adayın aktarım hızı 0,18, logit eşiği 0,4 ve ek yerel katsayı öğrenme hızı 0. Dolayısıyla ana kolda rota ve okuyucu ömür boyu tekrar eğitilmedi. Canlı yerel düzeltme 0,45 olunca hasar 109 ve 115, çift yönlü doğru 666 ve 673 oldu. İkinci grupta geçiş sayısı dörde indi. Ek doğrulama kolunda bu hız 1,1 seçildi.
- Ana diziler 11.780 bayt, ek doğrulamalı modelin dizileri 14.596 bayt. Durum, günlük ve çalışma belleği ek yük getiriyor. 8.192 bayt hedefi gösterilmedi. Ana koldaki okuma süresi ilave kontroller içerdiği için yöntemler arasında süre kıyası yapılmamalı. Hız için yalnız ayrı [uyku çalışmasına](uyku/README.md) bakın.

## Tekrar

Önce paket kökünde `python3 -B dogrula.py` çalıştırın. Bu kontrol yalnız standart kitaplıkla dosya bütünlüğünü, iki planın kilitlerini ve geçiş toplamlarını denetler. Ağ eğitimi yapmaz.

Tam ana ve ek koşular Linux, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 ve Pillow 13.0.0 ile sınandı. Bu koşular [T170 yerel önkoşullarını](../README.md#t170) gerektirir. Yukarıdaki doğrulama ve bağımsız kırmızı takım ile uyku deneyleri bu kaynaklara ihtiyaç duymaz.

```sh
: "${QHM_T170:?Önce uyumlu yerel T170 çalışma dizinini tanımlayın}"
sh tekrar.sh
```

Betik seçilmiş ayarlarla okuyucuları yeniden eğitir, eski T170’i kendi dünyalarında yeniden hesaplar ve A, B ile iki ek grubun ölçümlerini karşılaştırır. Geçici girdiler ayrı dizinde üretilir. Süre, sayısal çözücü adımları ve kayan nokta amaç değeri karşılaştırmanın dışındadır. Önceden seçilen ayarlar değiştirilmez. Gelişim taramasının kodu ayrıca vardır. Ana tekrarda yeniden seçilmez.

**Alt çalışmalar ayrı tekrar edilir.** [QHM 100 ve 110](taban/README.md) eski depoları ve yerel başlangıç durumlarını gerektirir. QHM 110’da zaman dışındaki 336 kök satırı ve 14 özet satırı eşleşti. [Kırmızı takım](red/SONUC.md) özgün sentetik kısmi değişim sınamasıdır. TEST016'nın birebir tekrarı değildir. [Uyku ve uzak yol](uyku/README.md) bağımsız C++ düzeneğidir. Bu C++ uygulaması ana Python okuyucusuna gömülmedi.

**Araştırma kararı.** T90 ve eski karşılaştırma tabanları korunuyor. Bir sonraki adayda sabit sırayla denenmiş üç kaynaktan hangisinin bağımsız olduğunu, yeni gözlemin geçmiş hatalarla birlikte değişip değişmediğinden öğrenmek öncelikli. Bu ilk aşamayı [QHM 112](../QHM_112/README.md) izledi.

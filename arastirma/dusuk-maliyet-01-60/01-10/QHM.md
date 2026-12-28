# QHM incelemesi • Az bellekle zayıf geri bildirimden öğrenme

28 Aralık 2026 • İncelenen açık sürüm [TEST015 REV1](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST015/REV1/SONUC.md). TEST016 sayıları ayrı CPU pilotunun ikinci, 96 dünyalık ölçümüne aittir. Bu inceleme yeni kolun başlangıç gerekçesini kaydeder.

## Gözlenen sorun

[Öğrencinin güncellemesi](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST015/REV1/memory15.py#L158-L209) önceki katsayıların negatifini son pencerenin tamamında sınar. Kısmi değişime uyan yeni katsayıları aynı pencerenin başında öğrenip kalanında sınar. En geniş pencerede toplam 160 sonuç, yeni yolun sınanmasında yalnız 80 sonuç vardır. Kuralın tamamı ters dönünce 12/12 alarm, 32 yanıtın 14'ü değişince 1/12 alarm görüldü. Bu sayım üç kökenin iki dünya ve iki zamanlamadaki tekrarlarını kapsar.

TEST016 ikinci adayında, değişimden 320 tur sonra şu ayrım ortaya çıktı.

| Akış | Alarm / 96 | Kalıcı alternatif / 96 | Canlı doğruluk | Geçici izsiz son alternatif veya eski yol |
| --- | ---: | ---: | ---: | ---: |
| Sabit kural | 6 | 0 | %92,51 | %93,65 |
| Tam tersleme | 96 | 50 | %86,78 | %53,29 |
| 14/32 değişim | 86 | 0 | %67,19 | %55,11 |
| Bilgisiz geri bildirim | 93 | 1 | %48,86 | %92,61 |

Kaynaklar, pilot paketindeki `final2/summary.json`, `bench.py` ve `memory16.py`. Son sütunda doğrudan son aday okunur. Doğru yolu yardımsız seçme becerisi bu sütundan çıkarılamaz. Eski katsayılar değişmediği halde kısmi değişimden sonraki dönüşte eski becerinin doğruluğu %93,65'ten 64 turda %91,24'e düştü. Ek 192. turda %93,65'e döndü. Eski bilgiyi saklamak ve gerektiğinde etkinleştirmek ayrı hedeflerdir.

Ek 1.536 turdan sonra `final2/long.csv` satırlarında şu eşleşme görülür.

| Akış | Hem yazım hem dış teyit | Yalnız yazım | Yalnız dış teyit | İkisi de yok |
| --- | ---: | ---: | ---: | ---: |
| Zayıf kısmi değişim | 38 | 12 | 12 | 34 |
| Bilgisiz kontrol | 1 | 3 | 2 | 90 |

Zayıf akışta iki toplam da 50'dir. Bu toplamlar aynı 50 öğrenciyi göstermiyor. `confirm.py → long_probe` hareketli çalışma yolunu sonraki olaylardan önce puanlıyor. `memory16.py → update` ise sabitlenmiş adayın kanıtını topluyor. Dış denetim, kaydedilen yolun birebir teyidi olarak kullanılamaz.

## Bellek maliyetinin kaynağı

[TEST015 fit](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST015/REV1/memory15.py#L49-L53) üçlülerin toplam özelliklerinden normal denklemleri yeniden kuruyor. TEST016 da aynı çözümü çağırıyor. Yapay pilotta her etkin özellik satırında iki değer bulunuyor. Buna karşın bir devrenin 48 × 32 adet çift duyarlıklı özelliği, 48 eylemi ve 16 sonucu 12.800 bayt tutuyor. 40 devrelik aday tamponu dolduğunda yalnız bu diziler 512.000 bayta ulaşıyor. Python nesneleri, geçici çalışma belleği, kodlayıcı ve matris çözümü bu hesaba dahil değildir. Bu, kapasite hesabıdır. Yeni deneydeki C programının tepe belleğiyle doğrudan hız ya da tasarruf oranı çıkarılamaz.

## Ucuz alternatifin dayanağı

Her etkin bağlantı için hızlı ve yavaş doygun sayaçlar tutulabilir. Sonuç geldikten sonra o ana kadar değişmeyen tahminlerle önce iki yolu puanlayıp yalnız etkilenen sayaçları güncellemek yeterli olabilir. Üçlü geri bildirimde bir bağlantıya pay verirken öteki iki seçimin beklenen etkisini çıkarmak sınanabilir bir yaklaşımdır. Bu düzeltme, üçlü çoğunluğun doğrusal olmayan etkileşimini tam çözmez. Aynı adres yineleniyorsa katkıları bir araya toplamak güncellemenin sıralamaya bağımlılığını azaltır. Karşılaştırma için her seçime aynı ödülü veren daha basit bir kol tutulmalıdır.

- Öğrenci yalnız kendi seçimini, gözlemi ve ortak sonucu kullanmalı. Doğru yanıt, geçiş zamanı, gizli bağlam ve tekil teslim bilgisi değerlendirme tarafında kalmalı.
- Sonraki bağımsız örnekler üzerinde kaydedilen yolun sabit bir kopyasını sınamak, içerideki yazım ile dış teyidi ilişkilendirir. Zamanla değişen adayın başarısı ayrıca raporlanmalı.
- Aynı gözlem adreslerine eşit erişim verilmeli. Öğretmenden gelen doğru adres veya hazır bağlam kodu, maliyeti ve öğrenme zorluğunu görünmez kılar.
- Bellek için sayaçlar, indisler, gecikmiş sonuç kuyrukları ve geçici yedekler birlikte sayılmalı. Ölçüm sırasında eğitim için ayrılan bellek de bütçeye dahildir.
- Yeni sınama tekil sonuç, farklı adres alanı veya farklı gecikme kullanırsa TEST016 yüzdeleri yalnız bağlam verir. Nicel üstünlük ancak aynı sınama içindeki eşlenik rakiplerle değerlendirilebilir.

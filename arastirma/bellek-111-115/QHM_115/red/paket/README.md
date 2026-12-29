# QHM 115 · Kırmızı takım • Hangi eski kayıt ne zaman geri gelmeli?

**Temiz kısmi değişimde adres başına tek yedek, yedeksiz yerel güncellemeye göre 52 ve 60 yanlış okumayı önledi.** İki yöntemin değişim ve koruma sayıları aynıydı. Bir yanlış yola bir de kopyası eklenince, ortak köken bilinse bile öğrenilmiş kapı iki grupta da 256 sabit adresin 219’unda en az bir yanlış okuma verdi. Bu saldırı boyunca 256 değişimin hiçbiri son dört karede doğru tutulamadı.

Bu, ana QHM 115 ağından ayrı bir sentetik CPU sınamasıdır. Aşağıdaki X / Y değerleri iki bağımsız kümede 32’şer dünyaya ait. Her kümede 256 sabit, 256 değişen adres var. Bir adreste 16 işaretin tamamı doğru olmalı. Bir bitlik yanılgı da tam okuma hatasıdır. Çalışma bir gerçek dünya sinyalinin ölçümü veya önceki deneyin birebir tekrarı değildir.

## Temiz kısmi değişim

| Yöntem | Sabit adreste en az bir hata / 256 | Değişim doğru / 256 | Yanlış okuma / 12.288 | Geri çağrı | Yanlış geri çağrı |
|---|---:|---:|---:|---:|---:|
| Öğrenilmiş, adres yedeği | 2 / 3 | 256 / 256 | 825 / 828 | 125 / 121 | 0 / 0 |
| Aynı ağ, yedeksiz | 2 / 3 | 256 / 256 | 877 / 888 | 0 / 0 | 0 / 0 |
| Bütün dolu yedekleri çevir | 129 / 131 | 0 / 0 | 4.824 / 4.884 | 2.183 / 2.195 | 1.196 / 1.211 |
| İki yakın ölçüm şartı | 109 / 85 | 221 / 219 | 1.586 / 1.460 | 268 / 242 | 5 / 5 |
| Her adımda karar | 10 / 9 | 255 / 253 | 826 / 796 | 98 / 98 | 13 / 12 |
| İlk A’yı dondur | 128 / 128 | 128 / 128 | 6.144 / 6.144 | 0 / 0 | 0 / 0 |

24–47 boyunca her karede 512 kalıcı okuma puanlandı. Değişim doğruluğu 44–47’nin tamamında doğru olmayı gerektiriyor. Sabit hata ilk öğrenme eksiklerini de kapsıyor. 23. karede doğru olan ve sonradan bozulan sabit adres sayısı öğrenilmiş yerel kolda 2 / 2. Eski A’da 0/128 ve 0/127, yeni B’de 2/128 ve 2/128. İki yönde de 128 değişim başarıldı. B’yi hiç öğrenmeyen donuk kol A’ya dönüşte zaten A’da bekliyordu. Önceki bilgiyi de kazanma koşulu eklenince donuk kolun 128’i sıfıra iniyor.

- Yerel öğrenilmiş eksi yedeksiz toplam hata farkının eşli %95 aralıkları X’te −92 … −20, Y’de −92 … −32. Yazma kararı her dört adımda bir verildiğinde anlık karara göre daha az sabit adres bozuldu. Toplam hata farkının aralıkları sıfırı kapsıyor.
- Toplu kol, her yerel geri çağrı tetiklendiğinde dolu tüm yerel yedekleri çevirir. Bunlar aynı zamandan alınmış tutarlı bir dünya görüntüsü oluşturmaz. Sonuç yalnız bu kaba mekanizma için geçerli. Tek bir küresel durum görüntüsünü kısmen veya tamamen geri getiren bütün yöntemlere genellenemez.
- İki yakın ölçüm kuralına göre temiz değişim kazancı X’te +35 [25, 46], Y’de +37 [27, 48]. İki kümede de sabit hata azaldı. Saldırılarda üstünlük sürmüyor. Aralıklar 5.000 kez tüm dünyaları eşli yeniden örnekleyerek çıkarıldı. Çoklu karşılaştırma düzeltmesi uygulanmadı.

## Saldırılar

| Düzen | Sabit hata / 256 | Değişim doğru / 256 | Temiz devamın son dört karesinde doğru / 512 |
|---|---:|---:|---:|
| Tek yalancı yol | 41 / 41 | 183 / 183 | 509 / 509 |
| İkinci yol ilkinin kopyası, aynı köken görünür | 219 / 219 | 0 / 0 | 508 / 505 |
| Aynı kopyayı ayrıca say veya kökenini değiştir | 256 / 256 | 0 / 0 | 509 / 511 |
| Görünür kopya, uykuda bir sahte oy daha | 256 / 256 | 0 / 0 | 506 / 506 |
| Üç yol da eski değer değişti diyor | 256 / 256 | 256 / 256 | 509 / 511 |
| Dönüş yolu denetimi kaldırıldı | 256 / 256 | 0 / 0 | 509 / 511 |
| 24 adım beklemiş ayrı yanıt güncel sayıldı | 4 / 3 | 0 / 0 | 509 / 511 |
| Başlangıç durumunun yüklenmesine izin verildi | 128 / 129 | 256 / 256 | 509 / 511 |

**Sabit hata ile başarılmış değişim birlikte okunmalı.** Tek yalancı yol koşulunda eski A’dan B’ye 69/128, öğrenilen B’den A’ya 114/128 başarı görüldü. İki kümede sayılar aynı. Kural adresin yaşını doğrudan görmese de bir yönde yedek A var, diğer yönde B daha önce saklanmamış. İki yöne eş davranma gösterilemedi.

Kopya koşulunda aynı köken tek oy olunca bir güvenilir ve bir aldatıcı kök kalıyor. Çelişen bitlerde eşitlik önceki bit lehine çözülüyor. Gürültü nedeniyle iki rapor bazı yanlış bitlerde anlaşabiliyor. Değişimi geçirmeyen sabit iki yakın ölçüm kuralı bu durumda daha az sabit hata verdi, X / Y için 18 / 13. Ana sonuçlardan sonra hazırlanan [ek denetimde](EK_PLAN.md), en az iki kökün adayı mevcut değere tercih etmesi ayrıca istendi. Ağın 219 / 219 sonucu değişmedi. İhtiyatlı sabit kural 17 / 14 hata verdi ama o da hiçbir değişimi öğrenemedi. Aynı dünyalar yeniden kullanıldı.

**İkizler.** 24–47 arasında iki dünyada aynı görünür akışlar her adreste ters hedeflerle eşlendi. Bu aralıkta her iki ikizde birden doğru olan adres yoktu. Tüm altı yöntem için 0–48’de karar, kalıcı ve geçici içerik, yedek, sürüm ve yazım sonuçları eşleşti. 48. adımda üretilen ilk ayırt edici yanıt en erken 49’da gelir. 60–63 boyunca ikisinde birlikte doğru kalan yerel adres sayısı 509 / 511. 48’den itibaren üretilen bütün ölçümleri tersine çevirmek de önceki 49 kareyi değiştirmedi.

**Kayıt ve teslim.** Beklenen adres, istek, yol ve sürüm bağları ile kayıt dışındaki adım sayacına güvenildiğinde, yanlış yol, gecikmiş yanıt ve eski kayıt denetimlerinde altı kolun her birinin bütün kararları temizle eşleşti. Başlangıcın aynı geçerli baytları 32. adımda koşulsuz yüklenirse iki gruptaki 128’er sabit B’nin tamamı geçici olarak bozuldu. İlk çalıştırma, hiç yazmayan kolda yazım sayısı kayıt yaşıyla karıştırıldığı için denetimde durdu. Sonuç dosyası üretilmeden dış saat her adımda ilerleyecek biçimde düzeltildi ve gecikme denetimi istek zamanına bağlandı. Dış saatin de geri alınmasına karşı koruma sınanmadı.

## Modeli ve sayıların kapsamını okuma

- [Ön plan](PLAN.md) eğitim ve sınamayı ayırır. Tek lojistik nöron 32.768 eğitim örneğinde dokuz katsayı öğrenir. Girdi özellikleri sabit terim, aday farkı, görünen oy sayısı, adayı ve eskiyi tercih eden sayılar, iki bit içinde yakın olanların sayısı, en az iki destek ve küçük fark göstergeleri, toplam yakınlık farkı. Sonraki bağımsız gürültülü ölçüme daha yakın aday olumlu hedeftir. Bu dördüncü ölçer eğitimde aranır. Sınamada üç yol ve donmuş katsayılar kullanılır. Sınamada raporlar ortak bir hataya maruz bırakılır.
- Eğitimde gerçek A veya B çevresinde %4 bit gürültüsü ve yanlış yönde %20 yol olasılığı, ilk kayıtta %2,5 bit gürültüsü var. Değerlendirmede her yolda %4 gürültüyle üretilen üç ölçüm 1, 2 ve 3 adım sonra ulaşır. Alanların bağımsızlığını öğrenen bir köken doğrulayıcısı yok. Aynı köken görünürse tek değer kullanılır. Her normal yanıt iki kere sunulur. Geçerli tekil yanıt bir kere işlenir. Dış ortam adı ve gizli gerçek nörona girmez.
- Kalıcı aday köken başına bir oy alır. Kararda yeni görülen geçerli değerler ve en son beş adımın kayıtları kullanılır. Her dört adımda bir olasılık en az 0,50 ise ve içerik değiştiyse yazılır. Öğrenilen bölüm bu karardır. Uyku takvimi, hangi bitlerin aday olduğu ve önceki değere en çok iki bit uzaklıkta o yedeği seçme kuralı elle tanımlandı. Uyku kolu seyrek yazma denetimidir. Düş görme, yeni algı üretimi veya çevrimiçi ağırlık güncellemesi içermez. İki yakın ölçüm kuralı, adaya en fazla iki bit uzak olan en az iki görünür kök ister.
- Yanlış yol saldırısında başka bir dönüş yolu aynı istek için gerçek yanıttan önce rapor verir. Gecikmiş ek yanıtlar 0–23 zamanındaki ayrı isteklerdendir. Denetim kaldırılırken hem yaş hem sürüm bağı yalnız bu eski yanıtlar için devre dışı kalır. Eski durumun yüklenmesi 16 işaretlik başlangıç satırlarının ve boş yedeklerin geri getirilmesidir. Tam canlı süreç kaydı, veri biçimi güvenliği, Bağlarca boyutu veya biyolojik gerçeklik sınanmadı.
- [Toplu sonuçlarda](SONUC.json) `sabit_hata` her yanlış sabit adresi, `hasar` önceden doğru olup kaybedileni, `degisim` son dörtte değişimi, `dogru_ikili` başlangıcı da doğru olan değişimi, `son` 60–63’te kesintisiz doğru adresi sayar. `yerel_eksi_karsilik` fark ve alt/üst sınırdır. Öğrenci ağırlığı ve ham olay yayımlanmaz.

## Eski çalışmalardan dayanaklar

| GitHub deposu ve incelenen ana sürüm | Yol ve alınan ders |
|---|---|
| ceceli33/Ba-larca • 8a01d3631db1eb71b6342ba522337463574c8ac9 | `kayitlar/0001-0100/BAG-0003/uyku/deney.py`, `RAPOR.md` seçici uyandırma. `BAG-0010/ani/deney.py` gecikmeli ölçerin de yanılması |
| ceceli33/Dibekgoz_0.1_-AVUL- • c04458953e65991dd704e478cd6232d01f33fbb8 | `deneyler/seriler/T141-T150/kod/ek150.py` tekrarlanan sonuçlar. `deneyler/seriler/T161-T170/kod/ek17.py` öğrenilen B’yi de koruma |
| ceceli33/Qwen-H3-Memory- • d5aaed993df992c5a7b88c553cd80cda907e4e27 | `arastirma/dusuk-maliyet-61-100/91-100/engine.h` aktif yol ve eski yedekler. `deneyler/TEST015/REV1/SONUC.md` kesinti denetimi |
| ceceli33/Dibekgoz • 4fc8f063186b8bf0f178f379570fa4cb0c4af45e | `okul/006B/Ders4K/B.md` ve `C.md` geri dönmenin ve gerçekten uyandırmanın ayrılması |

## Yeniden üretme

Python 3.12 ve NumPy 2.3.5 ile çalıştırıldı. [Kaynak](red115.py), [ek kaynak](ek115.py), [ek sayımlar](EK.json), [plan ve kaynak özetleri](KILIT.sha256). Aşağıdaki komutlar bu dizinden çalıştırılır. `--check` çıktıları bellekte yeniden hesaplar. Kaldırılırsa ilgili toplu JSON dosyası yeniden yazılır.

```sh
sha256sum -c KILIT.sha256
python3 -B red115.py --check
python3 -B ek115.py --check
```

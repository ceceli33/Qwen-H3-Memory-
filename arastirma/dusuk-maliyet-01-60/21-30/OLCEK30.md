# Grupların seçici çalıştırılması

Bu yardımcı sınama, 4, 16, 64 ve 256 ikili işaretin **adres zaten görünürken** ne kadar ucuza işlenebildiğini ölçüyor. Her dört işaret bir yerel gruptur. Bir adımda yalnız bir grup öğrenir. 256 işaretin tüm çiftlerini birlikte öğrenmiyor. Adresi kendiliğinden keşfetme bu sınamanın kapsamı dışında.

```sh
gcc -std=c11 -O3 -Wall -Wextra -Werror scale30.c -o scale30
./scale30 8301201 > scale30.csv
```

Sıfırdan farklı bir başlangıç tohumu verilebilir. Varsayılan 8301201. Başlık dışında 54 satır üretilir. Geliştirmede 8341888 kullanıldı. O akışın zaman dışındaki tüm sütunları -O3 ve tanımsız davranış denetimli -O2 derlemelerinde eşleşti.

## Üç eşdeğer erişim ve bir olumsuz kontrol

- **SCAN** tüm grup adreslerini dolaşıp eşleşeni bulur. İlgisiz gruplar için tahmin veya güncelleme yapmaz. Bu, taramanın ek maliyetini ölçer.
- **DIRECT** görünen grup numarasını doğrudan dizi indisi olarak kullanır. Süre için temel rakip budur.
- **SLOT** karşılaştığı her yeni grubun kimliğine bir kez boş yer atar. Grup başına bir baytlık dizin ve tek baytlık doluluk sayacı kullanır. Silme veya yer değiştirme yoktur. Seyrek koşulda en fazla dörtte bir kadar farklı grup geleceği bilinir, grupların kimliği baştan verilmez. Kapasite aşılırsa program başarısız olur. Başlangıçta tek yerlik havuza iki ayrı grup yönlendirilen denetim, ikinci isteğin reddedildiğini ve ilk kaydın saklandığını doğrular.
- **BRIDGE** tüm senaryolarda aynı sabit kablo değişimini uygular. İkinci yerel işareti, sonraki grubun birinci işaretiyle değiştirir. Son grubun komşusu ilk gruptur. Böylece bir sorunu çözebilen bağlantının öbür koşulda kaybettirdiği bilgi de ölçülür. Bu kol bir bağlantı keşfi göstermez. Tek grupta komşu yoktur.

Her koşulda yüzeyde bir grup numarası ve iki seçenek için bitlere paketlenmiş tam işaret dizileri vardır. Adres rastgele seçilir. Grup içi öğrenici yalnız iki yerel değer, kura ve keşif bilgisi görür. `g_train` yalnız seçilen yerel değer ve seçilen ±1 sonucunu alır. Her grubun kendi öğrenme saati vardır. Gruptan uzun süre haber gelmemesi bu saati ilerletmez. Ortak bir saatle unutma varsayımı bu eşdeğerliği bozabilir.

## Akış

Her satırda 131.072 seçim. Grup başına 2.048 yerel ziyareti kapsayan çevrimin ilk 768 adımında ilişki etkin, sonraki 640 adımda sessiz, son 640 adımda yeniden etkindir. Süre ve evre öğreniciye verilmez. Başlangıç yönü gruba göre rastgele seçilir. Etkin dönemlerde sonuç doğru işaretle yaklaşık %72 olasılıkla, sessiz dönemde %50 olasılıkla uyuşur. Keşif olasılığı yaklaşık %10'dur.

- local koşulunda hedef ilk iki yerel işaretin çarpımıdır.
- sparse aynı yerel görevin farklı adres sayısı sınırlı sürümüdür. Toplam adreslerin rastgele dörtte biri ziyaret edilir. Dört işarette bu koşul yoktur.
- cross ilk yerel işaret ile komşu grubun ilk işaretinin çarpımını kullanır. Bağımsız örneklenen komşu işareti okuyan BRIDGE burada gerekli girdiyi görür. DIRECT, SCAN ve SLOT göremediğinden bu koşul bir bilgi eksikliği denetimidir.
- flip yerel ilişkiyi her kesintinin ardından ters yönde yeniden başlatır. Yeni yön bir sonraki kesintiye kadar korunur.

Aynı ölçekteki local, cross ve flip aynı adres, girdi ve kura dizisini paylaşır. Ek koşullar bağımsız tekrar sayılmaz. Toplam karar bütçesi sabitken adres başına eğitim miktarı değişir. Bu yüzden daha geniş dizide ödül düşüşünün tamamı hesap yöntemiyle açıklanamaz.

## CSV ve sınırlar

- `capacity` ayrılan öğrenci sayısı, `used` ziyaret edilen farklı adres sayısıdır. `state_bytes` öğrenci gövdeleri ve SLOT için indeks ile sayacın toplamıdır. Ortak salt okunur tablolar, geçici yığın alanı, giriş dizileri ve test sürücüsü hariçtir.
- 56 baytlık gövdede 64 grubun doğrudan dizisi 3.584 bayttır. En çok 16 grup gelirse SLOT için 16 × 56 + 64 + 1 = 961 bayt gerekir. Bu %73,2 tasarruf ayrı bir **kaynak sınırı** gerektirir. Her adres gelebiliyorsa aynı SLOT 3.649 bayta çıkar. Seyrek ve önceden bilinen kimlikler doğrudan sıkıştırılabiliyorsa bu üstünlük de kaybolabilir.
- `ns_per_step` bir ısınmanın ardından yedi geçişte sıra değiştirilerek ölçülen işlemci süresi ortancasıdır. Dizi sıfırlama, adres okuma, yerel seçim, güncelleme, ödül sayımı ve sağlama toplamı dahildir. Akışı üretme, tüm dış işaretleri algılama ve denetim hariçtir. Girdilerin tamamını baştan oluşturmanın maliyeti işaret sayısıyla büyür. Bu ölçü toplam sistem hızı veya enerji değildir.
- `differences` DIRECT ile farklı karar verilen adım sayısıdır. SCAN ve SLOT için her karar ve her adresteki son durumun bütün baytları karşılaştırılır. Eşitsizlikte program durur. Son durum karşılaştırması ziyaret edilmemiş adresleri sıfır kabul eder. Geçişlerde `checksum` ve ödül toplamı ayrıca kontrol edilir. BRIDGE farklı girdiler gördüğü için eşitlik şartı yoktur.
- `transient_steps` keşif harici geçici adayın mevcut olduğu adım sayısıdır. Birinci oy iki seçeneği ayırıyorsa geçici aday seçimi zaten değiştiremez. Dolayısıyla bu sayı müdahale fırsatlarını olduğundan fazla gösterebilir. `open_steps` bunların kaçında izin verildiğini, `changed_steps` izin verilince aynı kura ve durumda kaç seçimin değiştiğini gösterir. Üçü de tüm koşu boyunca sayılır. `reward_pct` tüm akışın ortalama ödülüdür. Karar değişimi tek başına ödül kaybı veya kazancı göstermez.

Ölçek açısından ana sonuç, küçük yerel tabloların adresi bilinen çok sayıda parçaya bölünebilmesidir. Doğrudan adresleme de aynı işi yapar. Havuz kullanmanın gerekçesi bellek sınırıdır. İlgili işaret başka grupta kaldığında adresleme tek başına o bilgiyi geri getiremez.

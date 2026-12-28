# Kopya işaret ayrışınca hangi bağ kalmalı?

Bir ödülü doğru tahmin etmek, o ödülün hangi uzak işaretten geldiğini her zaman belirlemiyor. İki işaretin yalnız 64 teklifte bir ayrışması halinde yanlış adres bile yaklaşık aynı ödülü verebiliyor. Bu nedenle kimlik, çekimserlik ve ödül ayrı ölçüldü.

## Sınama

`red40.c` kendi üreticisini kullanır. Her tohum ve koşulda 64 dünya vardır. Bir dünyada 16.384 seçim ve tam 1.638 rastgele keşif yapılır. İki kol aynı teklifleri, keşif anlarını, kuraları ve üretilmiş sonuçları paylaşır. Öğrenci seçimden önce iki girdiyi ve kurayı görür. Güncelleme çağrısı yalnız seçilen girdiyi ve onun ±1 sonucunu alır. Katılımcı yazılıma doğru adres, evre, olasılık ve diğer seçeneğin sonucu verilmez.

Dört yerel bitten biri A, farklı uzak gruplardan iki bit B ve C seçilir. Bağ işaretleri dengelidir. A ile B'nin işaretli çarpımı eski öneri, A ile C'ninki yeni öneridir. Hedef işaret pozitifse ödül olasılığı %78, negatifse %22. Kopya deneylerinde ilk 4.096 seçimde eski bağ doğrudur. Sonraki 4.096 seçimde iki öneri özdeştir. Son 8.192 seçimde şu koşullar kullanılır.

| Koşul | Son evrede sınanan durum | Beklenen kimlik |
|---|---|---|
| split | İki öneri 1/2 olasılıkla ayrışır | Yeni |
| rare_switch | 1/64 ayrışma, hedef değişti | Yeni |
| rare_stay | 1/64 ayrışma, eski hedef sürüyor | Eski |
| twins | Tam kopya sürüyor | Çekimser |
| triple | 1/64 ayrışan C'ye ek olarak daha küçük adresli üçüncü bir bit B'yi hep kopyalar | Yeni |

Diğer dört koşul tüm yaşam boyunca sabittir. `clean` tek gerçek yeni bağ içerir. `biased_null` koşulunda eski öneri tekliflerin 15/16'sında pozitif, ödül olasılığı girdiden bağımsız %84'tür. `noise` bağımsız %50 ödül verir. `remote_remote` iki uzak bitin çarpımını gerektirir ve yerel uç zorunluluğu nedeniyle temsil edilemez. Son üçünde beklenen kimlik çekimserliktir. Bu sayı, iki uzak bitin öğrenildiği anlamına gelmez.

## Aynı 52 baytta düzeltme

`patch40.h` içindeki Check, Bridge'in arama sırasında kullandığı dokuz sözcüğü canlı bağ varken başka amaçla kullanır. Canlı izleme bu sözcükleri okumaz. Arama tekrar başladığında her sözcük kullanılmadan önce 32 bit kaydırılarak tümden yenilenir. Ek kalıcı durum yoktur. Check, seçilmiş girdinin 64 bitini birlikte okur. Tüm uzak bitlerin böyle erişilebilir olması gerekir. Aynı durum boyutu aynı işlem süresini veya aynı veri aktarım maliyetini garanti etmez.

1. Eski önerinin pozitif ve negatif olduğu örneklerde ayrı ayrı doğru eksi yanlış sayılır. Her iki sayaç en az +4 olana kadar oy ve adres bildirimi durur. Sınırlar ±20'dir. Aynı yönde sık gelen ödül tek başına yeterli olmaz.
2. Uzak uç canlıyken 32 seçilmiş örneklik blokta onu kusursuz kopyalayan veya tersleyen uzak bitler iki 64 bitlik maskeyle bulunur. En küçük adresli tek rakip saklanır. Yerel uç değişmez.
3. Yalnız iki adayın ayrıştığı seçilmiş örneklerde rakibin doğru tahmini +1, yanlışı −1 yazar. İki öneri aynıysa oy kullanılabilir ama kimlik belirsiz kalabilir. Sayaç −8 veya altındayken eski adres desteklenir. +8 olunca rakip canlı adrese yazılır. Eski adres rakip olur ve iki yönün kanıtı yeniden toplanır. Arada kimlik bildirilmez.

Sabit ödül yanlılığında iç aday hâlâ saklanabilir. Dış bildirimi kesmek yanlış iç kaydı silmekten farklıdır. Uzak uç yerine yerel uç değişirse, birden çok rakip çıkarsa veya kopya tam 32 örnek sürmezse bu düzeltmenin güvencesi yoktur.

## Geliştirme koşusu

Pilot 470144, son iki tohumdan ayrıdır. GCC -O3 ve tanımsız davranış denetimli derlemeler aynı CSV'yi verdi.

| Pilot ölçütü | Bridge | Check |
|---|---:|---:|
| Seyrek değişimde doğru son adres | 0/64 | 64/64 |
| Seyrek değişimde sonda içeride hâlâ eski adres | 64/64 | 0/64 |
| Seyrek değişimde beklenen ödül | %62,24 | %62,61 |
| Bağımsız ayrışmada dört doğrulamaya kadar ortalama seçim | 957 | 163,5 |
| Seyrek ayrışmada eski doğru kalınca dört doğrulamaya kadar ortalama seçim | 128 | 975,5 |
| Tam kopya sürerken son evrede adres bildiren dünyalar | 64/64 | 0/64 |
| Sabit yanlı ödülde son evrede adres bildiren dünyalar | 64/64 | 0/64 |
| Üçüncü kopyada doğru son adres | 0/64 | 0/64 |

Üçüncü kopya tek rakip yuvasını işgal eder. Check son evrede bütün pilot dünyalarda çekimser kaldı. Bu durumda doğru C'yi bulamadı. Bir sonraki sınamada aynı işaret grubunu paylaşan tüm rakiplerin maskesini koruyup ilk ayrışanı seçmeyi deneyin. Yanlış inanca karşı korumanın diğer maliyeti, eski bağ doğru kalınca yeniden güvenmek için gereken ek bekleme süresidir. Saf gürültüde her iki kol da iki pilot dünyada kısa süreyle yanlış adres bildirdi.

## Tekrar ve CSV

```sh
gcc -O3 -std=c11 -Wall -Wextra -Werror red40.c -o red40
./red40 17311001 > red_a.csv
./red40 18311001 > red_b.csv
```

Her koşul ve kolun ilk sekiz dünyasında seçenekler ve kuralar aynalandı, seçilmeyen sonuç ters çevrildi ve dört ara noktadan durum kopyasıyla devam edildi. Karar ve durum eşliği, keşif sayısı ve bildirilen işaret denetlendi. PASS bu kontrolleri ifade eder.

- `warm_old` ilk evrenin sonunda, `mid_old` son evrenin başında eski adres bildiren dünya sayısıdır. `mid_claim` o anda herhangi bir adres bildirilen dünyaları sayar.
- `any_claim` ve `any_wrong` son evrede en az bir kez adres bildiren ve beklenen kimlikle çelişen adres bildiren dünyaları sayar. Tam kopyada yanlış sayılan şey kanıtsız tek adres iddiasıdır.
- `final_expected` son güncellemede beklenen yanıtı veren dünya sayısıdır. `internal_old_final` içteki eski adrese bakar. `old_steps` ile `unknown_steps` son evrede eski adres bildirilen ve kimlik bildirilmeyen ortalama adım sayılarıdır.
- `stable4` her 32 seçimde yapılan dört ardışık kontrolde beklenen kimliği veren dünyaları sayar. `wait_cap` dördüncü doğrulamaya kadar ortalama süredir. Doğrulamayanlara 8.192 yazılır. En düşük değer 128'dir.
- `reward_pct` son evrede gözlenen, `expected_pct` seçilen eylemlerin üretici olasılıklarından hesaplanan ödül yüzdesidir. `first1024_pct` aynı beklentinin son evrenin ilk 1.024 seçimine ait kısmıdır.

### Yürütücünün üçüncü kolu

İlk pilotta ek tam kopya en küçük adresi alıp asıl rakibin hiç sınanmamasına yol açtı. COMPARE, mevcut boş sözcüklerde saklanan aday maskesini korur. İlk farklı sonuç tahminini veren adaylardan birini esas rakip yapar. Bu seçim yalnız yapılan eylemin işaretlerini kullanır. Önceki oy durumu korunur. Aynı anda birçok aday ayrışırsa yine ilk adres seçilir. Bu nedenle daha karmaşık kopya kümeleri için genel çözüm olduğu gösterilmedi. Kod compare40.h içinde. Doğrulama her kümede üç kolla 27 satır üretir. Bu düzeltme ilk ucu yerel WIRE arayüzüne özeldir, iki serbest uçlu WEAVE'a henüz aktarılmadı.

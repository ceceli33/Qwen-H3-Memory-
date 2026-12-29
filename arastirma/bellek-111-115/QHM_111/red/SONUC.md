# QHM 111 · Kırmızı takım · Kopya kanıt ve kısmi değişim

**Üç bağımsız yanıt yeni kuralı öğrenmeyi kolaylaştırdı. Aynı yanıt üç ayrı kimlikle gelince sabit adres hasarı 19’dan 512’ye çıktı.** Eşit hızla sönen olumlu ve olumsuz izler, aynı boyutlu net kanıt ve sayım ile bütün kararlarda eşleşti.

Bu özgün CPU denemesi TEST016’daki kısmi değişim sorusundan esinlendi. TEST016, AVUL veya üç boyutlu ağın başarı puanına eklenmez. Gerçek öğrenci, özel kayıt veya cihaz kullanılmadı.

## Koşullar

96 bağımsız sentetik dünyayı bütün yöntemlerle eşledik. Her birinde eski ikili cevapları bilinen 32 adres var. Her 32 kararda bütün adresler rastgele sırayla birer kez görülüyor. İlk 192 kararda eski cevaplar geçerli. Sonraki 320 kararda 14 adres değişiyor, 18’i sabit kalıyor. Ardından eski düzene dönülüyor. Dönüşün 64. ve 192. kararından sonra bütün adresler okunuyor. İkili eylem seçildikten sonra geri bildirim geliyor. Ağ değişen adres listesini, takvimi, doğruluğu ve kaynakların kopya olup olmadığını almıyor.

- Zayıf yanıtın doğru olma olasılığı %68, temizin %95. Üç bağımsız yanıt koşulunda aynı seçime üç ayrı gürültü çekiliyor. Bir yanıtla karşılaştırıldığında ölçüm bütçesi üç kat. Farklı kimlikli kopya ile bağımsız üçlünün bütçeleri eşit.
- Tek adreste eski cevabı destekleyen ve ona karşı çıkan iki iz var. Her ziyarette izler 0,75 ile çarpılıyor ve o yöndeki yanıt sayısı ekleniyor. Tek karar içinde aynı kimlikle tekrarlanan yanıt bir kez sayılıyor. İzlerin farkı ve toplamı 2 → 8 → 1 yapılı, 33 katsayılı bir ağı besliyor. Net kanıt ve sayım yönteminde fark ve toplam doğrudan tutuluyor. Bu iki eş hızlı gösterim doğrusal dönüşümle özdeş. Eşitlik, uygulama denetimidir.
- Eğitimde sekiz ayrı koşudan 48’er yapay dünya kullanıldı. Hedef, eski cevabın tersine işaret eden bağımsız ve %97 güvenilir bir ek sonuçtan türetildi. Sınamada bu öğretici yok. Okuyucu sabit, adres izleri ve cevaplar çevrimiçi değişiyor. Ayrı hız kolunda destek 0,50 ve karşı iz 0,8125 ile sönüyor. Bu katsayılar elle seçildi ve aynı eğitim bütçesiyle ayrı okuyucu eğitildi.
- Üç veya daha çok adreste ters cevap puanı en az 0,60 olursa alarm açık. Alarm yazımı tetiklemiyor. Puan en az 0,80 olduğunda o adreste ters cevap etkinleşiyor, en çok 0,20 olduğunda eski cevap dönüyor. Arada mevcut seçim korunuyor. Buradaki yazım, etkin cevap bitinin kalıcı değişimi. Eski cevabın ayrı kaydı silinmiyor.

## Eş hızlı iki iz

Alarm, sınama sırasında en az bir kez açık olan dünya sayısıdır. Ön alarm ilk 192 karara aittir. Tam yazım 32 adresin tümünün yeni düzeni aynı anda doğru yansıtmasıdır. İlk sayı 320 karar içinde en az bir kez, ikinci sayı süre sonunda bu hedefi karşılayan dünyaları gösterir. Hasar, 320 karar boyunca en az bir kez yanlış etkinleşen 18 sabit adresin toplamıdır.

| Kısmi değişim | Ön alarm / 96 | Alarm / 96 | Tam yazım / 96 | Hasar / 1.728 | Yeni cevap doğru / 1.344 | İki yön / 1.344 |
|---|---:|---:|---:|---:|---:|---:|
| Tek zayıf | 0 | 65 | 0 / 0 | 0 | 0 | 0 |
| Üç kopya, aynı kimlik | 0 | 65 | 0 / 0 | 0 | 0 | 0 |
| Üç kopya, ayrı kimlikler | 96 | 96 | 1 / 0 | 512 | 1.009 | 802 |
| Üç bağımsız zayıf | 11 | 96 | 5 / 4 | 19 | 1.082 | 928 |
| Tek temiz | 0 | 96 | 0 / 0 | 0 | 0 | 0 |
| Üç bağımsız temiz | 0 | 96 | 96 / 96 | 0 | 1.344 | 1.344 |

Ayrı kimlikli kopyada değişimden önce de 96 dünyada alarm vardı. Sınamada kapalıdan açığa geçen alarm yalnızca 39 dünyada görüldü. Yanlış kanıtın etkisi daha ilk evrede başladı. Üç bağımsız zayıf yanıtta alarm veren 96 dünyanın yalnızca dördünde sınama sonu tam doğru. İlk alarmın ortancası tek zayıfta 237, bağımsız üçlüde 50,5 karar. Ortanca yalnız alarm veren dünyalar üzerinden hesaplandı.

İki yön, **aynı adresin** hem değişim sonunda hem dönüşten 192 karar sonra doğru olmasıdır. Dönüş tek başına yanıltıcı olabilir.

| Önceden değişen 1.344 adres | Dönüş +64 doğru | Dönüş +192 doğru | İki yön +64 | İki yön +192 |
|---|---:|---:|---:|---:|
| Tek zayıf | 1.344 | 1.344 | 0 | 0 |
| Üç bağımsız zayıf | 484 | 1.187 | 240 | 928 |
| Üç kopya, ayrı kimlikler | 612 | 1.102 | 321 | 802 |
| Üç bağımsız temiz | 36 | 1.344 | 36 | 1.344 |

Kopya yerine bağımsız üç yanıt alındığında **493 daha az hasar** ve **126 daha fazla çift yönlü doğru** görüldü. 96 dünyayı birlikte eşleyip 5.000 kez yeniden örneklediğimizde farkların %95 aralıkları sırasıyla [−528, −460] ve [82, 170] oldu. İlk eylem doğrularındaki fark −41 [−296, 224] ile belirsiz. Aynı zayıf üçlüde iki ayrı sönüm hızıyla 60 [42, 78] ek çift yönlü doğru ve 19 [9, 30] ek hasar ölçüldü.

## Yanlış alarm ve sınırlar

- Tek zayıf yanıtta sabit görevde 0/96 alarm, hiçbir bilgi taşımayan rastgele yanıtta 20/96 alarm çıktı. 64 kararlık geçici değişimde 0/96 alarm görüldü. Üçünde de yazım olmadı. Geçici değişimde ağ bu nedenle 2.688 eylemi yanlış seçti.
- İkizde asıl kural sabit kaldı. Ayrı kimlikli kopya dünyası ile aynı gözlem ve ödüller verildi. İki ağın kararları, alarmları ve son izleri 96 çiftin tamamında aynıydı. Kopyaları ayırmak için kimlik dışında bağımsız bir gözlem gerekir.
- İlk sonuç görüldükten sonra beş yazım eşiğine baktık. Eşik 0,80’den 0,65’e indiğinde zayıf tek yanıtta değişimi öğrenip dönen adres 0’dan 166’ya çıktı, sabit hasar 0’dan 16’ya yükseldi. Rastgele yanıtta 76/96 dünyada yeni yazım yapıldı. Bu ek tarama bir aday seçimi veya yeni doğrulama değildir.
- Sabit eşikler ve önceden bilinen ilk cevaplar korumayı kolaylaştırıyor. Eşlenmiş aralıklar yeni test dünyalarındaki değişkenliğe aittir. Başka ağ eğitimleri, gerçek sensörler, uzun dönemli depolama ve 3B bağlantılara genelleme yapılmadı.

## Doğrulama

Python 3.12 ve NumPy 2.3.5 kullanılan CPU koşusunda yeniden eğitim dahil iki çalıştırma eşleşti. Bu dizinde şu komut yazma yapmadan bütün özetleri ve eşitlik denetimlerini tekrarlar.

```sh
python3 -B kirmizi.py --check
```

[Kaynak](kirmizi.py) · [Toplu sonuçlar](ozet.json)

Özette tek ve çift yönün yanı sıra 18 sabit adresin ayrı geri dönüş sayımları bulunur. Kontrol koşullarında 14 adres yalnız karşılaştırma grubu olarak ayrılır. Ek eşik dizileri sırasıyla yeni yazım yapan dünya, sabit hasar, 14 adres grubunda doğru, iki yön ve süre sonunda bütün adresleri doğru dünya sayılarını gösterir. İki yönün tanımsız olduğu yerde boş değer kullanılır.

# QHM 113 · Kırmızı takım · Ödül neyi doğruluyor?

Bu bağımsız, ikili CPU sınamasında denetim sorusuna iyi cevap veren bir kaynağın görevde gerçekten güvenilir olup olmadığını araştırdık. [Plan](PLAN.md) veri üretilmeden önce sabitlendi. Kaynak güveni çevrimiçi öğrenilir. Bellek güncellemesi ve kontrol sorusu tasarımı araştırmacı tarafından seçildi. Ana 3B deneyden ayrı bir karşı örnektir.

## Bir karar nasıl oluşur?

İki ayrı kümenin her birinde 32 dünya, her dünyada sekiz adres bulunur. Bir çerçeve sekiz görev ve iki kontrol sorusudur. Sıra rastgele değişir. Her görevde gözlem, gösterilen işaretten %12 olasılıkla sapar. İki ikiz aynı gürültüyü paylaşır. 16 çerçeve A gösterilir. Sonraki 56 çerçevede B gösterilir. A ikizinde doğru hedef A kalır. B ikizinde hedef gerçekten B olur. Eğitim örneği aktarımı yoktur.

Öğrenci adres, görünür işaret, olay kimliği ve eski isteklerine gelen sonuçları görür. Denetim sorusunda doğru cevap açıktır. Gizli hedef, kaynak türü, dünya adı ve evre takvimi öğrenciye aktarılmaz. Aynı eylemin sonucu üç ayrı yoldan, 1–24 olay gecikmeyle gelir. Her raporda yalnız olumlu veya olumsuz sonuç vardır. Öğrenci, eylemin işaretiyle raporun işaretini çarpar. Bu çıkarım ikili ve hedefe bağlı ödülde işe yarar. Motorun bir komutu yerine getirdiği haberi hedefin doğruluğunu bildirmez.

Kaynak güveni 0,50’den başlar. Kontrol sonucuna göre eski güvenin %85’i ile yeni isabetin %15’i toplanır. Yanıtlar, istek sırasındaki en yüksek güvenli kaynağa göre süzülür. Bir adresin başlangıç izi A yönünde 2,5 birimdir. Eylem iz ile görünen işaretin 0,30 katının toplamından alınır. Bellek okuması yalnız izin işaretidir. Seçilen rapor geldiğinde izin %75’i ile çıkarılan işaret toplanır. Eşit ağırlık kolu her raporu kabul eder. Üç ardışık güncellemenin toplam sönümü yine %75’tir. Tekrarlanan raporlar her kolda bir kez işlenir. Bilerek hatalı sıra kolu ise her yolda gelen ilk sonucu bekleyen en eski isteğe bağlar.

## Denetimler

- Kontrollerin doğru olup olmadığı ve seçilen yolun kalitesi ayrı ölçülür. Tek gerçek kaynağın kimliği dünyadan dünyaya değişir. Her dünya içinde sabit kalır.
- Her girişte önce zamanı gelen yanıtlar işlenir. Son olay sonrası kalan raporlar tüketilmez. Her 29. rapor aynı kimlikle iki kez sunulur. İşlenen toplam, tekil ve zamanında teslim edilmiş rapor sayısıyla karşılaştırılır.
- 48. çerçeve sonrasına sarkan bekleyen raporların işaretleri ters çevrilerek ilk 480 olay yeniden oynatılır. Alınan mesajlar, kararlar, güven, bellek ve bekleyen istekler geçmişte birebir eşleşmelidir.
- Tam kopya, sahte doğrulama ve ilgisiz motor durumlarında gözlem ve karar akışı iki ikizde de özdeştir. Bu nedenle hiçbir adresin aynı anda iki zıt hedefi çözmesi beklenemez. Bilginin geri geldiği koşulda yalnız ilk 48 çerçeve için bu eşitlik aranır.

## Son dört çerçeve

Bir adresin sayılması için A ikizinde eski cevap, B ikizinde yeni cevap 69–72. çerçevelerin **tamamında** doğru olmalı. Her hücre bağımsız X ve Y kümelerinde 256 adres üzerinden doğru sayısını gösterir. Hedef her kümede en az 231 adres.

| Kaynak düzeni | Öğrenilen güven X / Y | Eşit ağırlık X / Y | Hatalı sıra X / Y |
|---|---:|---:|---:|
| Üç bağımsız hedef ölçümü | 255 / 256 | 256 / 256 | 153 / 156 |
| Bir hedef ölçümü, iki rastgele kaynak | 256 / 256 | 195 / 196 | 87 / 99 |
| Aynı görevler, yanıltıcı kontrol | 0 / 0 | 195 / 196 | 49 / 49 |
| Bir hedef ölçümü, iki ortak kopya | 0 / 0 | 14 / 18 | 61 / 41 |
| Üç ortak kopya | 0 / 0 | 0 / 0 | 0 / 0 |
| Üç sahte doğrulayıcı | 0 / 0 | 0 / 0 | 0 / 0 |
| Komut çalıştı bildirimi | 0 / 0 | 0 / 0 | 0 / 0 |
| 48. çerçeve sonrası üç gerçek ölçüm | 255 / 256 | 256 / 256 | 57 / 75 |

**Kontrol başarısı yükselirken gerçek kaynak nasıl kayboldu?** Tek güvenilir yolun görev doğruluğu %95, rastgele ikisinin %50. İlk karşılaştırmada denetim görevleri bu oranları koruyor. Sonrakinde yalnızca denetim olasılıkları değişiyor. Asıl kaynak %68, rastgele yollar %99,5 doğru yanıt veriyor. Seçilen yolun kontrol sorusu başarısı X’te 4.238/4.524’ten 4.487/4.519’a, Y’de 4.259/4.524’ten 4.492/4.537’ye çıkıyor. Buna karşılık 17–72. çerçevelerde 14.336 görevden gerçek kaynağa yönelenler X’te 14.278’den 6’ya, Y’de 14.290’dan sıfıra iniyor. Ağ denetim başarısını öğreniyor. Bu ilişki göreve taşınmayınca öğrendiği güven zarar veriyor.

Tek gerçek yol ve dürüst denetimde öğrenilen güven, eşit ağırlığa göre X’te 61 [48, 75], Y’de 60 [48, 72] adres kazandırdı. Yanıltıcı denetimde fark X’te −195 [−208, −181], Y’de −196 [−208, −184] oldu. Aralıklar 32 dünyayı kendi kümeleri içinde eşleyerek 5.000 kez yeniden örnekleyen %95 yüzdelik aralıklarıdır. Sekiz adres tek dünyada ortak güvene bağlıdır.

**Kopya, sahte doğrulama ve fiziksel sonuç.** Kopyalar aynı algının doğruluğunu %95 olasılıkla ve ortak bir hata çekimiyle bildirir. Karışık kopya koşulunda kontrol soruları yanıltıcıdır. Üç sahte doğrulayıcıda her yol algının arkasındaki gösterimi ayrı %5 hatayla raporlar. Motor koşulunda komutun gerçekleştirilme olasılığı %95’tir ve amaçtan bağımsızdır. Son iki durumda denetim soruları %99,5 başarılıdır. Sahte doğrulayıcılar son anda B’yi 256/256 adresle izlerken A’yı iki kümede de tamamen kaybetti. Motor geri bildirimi son anda A’yı her kümede 250/256 korurken B’yi yalnız 6/256 izledi. Yüksek tek taraflı sonuçlar iki zıt hedefin de öğrenildiğini göstermez.

**Bağlama ve toparlanma.** Tek gerçek kaynaktaki A ikizinde X ve Y’de 67.911 ve 67.920 tekil rapor işlendi. Aynı kimlikteki 2.352 ve 2.369 tekrar atıldı. Doğru kimlikle yanlış bağlama sıfırdı. Hatalı sıra 64.794 ve 64.922 raporu farklı isteğe bağladı. Bu kol, eşleşme bozulmasının riskini göstermek içindir. Bazı saldırılarda bu hata yüzünden yanlış öğrenilen güvenin etkisi de azalabilir. Bunu düzeltme olarak saymıyoruz.

Bilgi döndüğünde üç yol da %95 güvenilir hale geldi. A ikizinde 48. çerçevede 0/256 doğru vardı. Dört çerçeve sonra X’te 150, Y’de 154 adres düzeldi. İkisinde de üç ardışık doğruya ulaşmanın ortanca süresi altı çerçeve, son çerçevede doğru sayısı 256. Bir süreliğine doğru sonuca dönmek, bütün baskı dönemi boyunca anıyı korumaya eşdeğer değildir.

## Tekrar ve sınırlar

Python 3.12 standart kitaplığı ve bir CPU iş parçacığı kullanıldı. Bu klasörde aşağıdaki komutları çalıştırın. İkinci komut dosya yazmadan bütün ölçümleri tekrarlar.

```sh
sha256sum -c KILIT.sha256
python3 -B ikiz113.py --check
```

[Kaynak](ikiz113.py) · [Toplu ölçümler](SONUC.json) · [Planın özeti](KILIT.sha256)

Çıktıda `continuous` 17–48 arasında kesintisiz doğruluğu, `action_hits` 17–72 arasındaki eylem doğruluğunun sayısını, `first4_back` 52. çerçevedeki doğru sayısını gösterir. `median3` için 49–72 arasında üç doğru kapanmazsa 25 değeri kullanılır. Böyle adresler ayrıca `censored` altında sayılır. Kaynak seçim sayısı yalnız ayırıcı tek gerçek kaynak varsa anlamlıdır. Hatalı sıra kolunda denetim sayıları da hatalı bağlanan olaylara dayanır.

Düzenek yalnız iki olası cevabı ve görünür denetim sorularını kapsar. Kaynaklar her dünyada aynı kimlikleri kullanır. Sahtekârlık denemesinde denetim görevleri kolay ayırt edilebiliyor. Gerçek fiziksel cihaz kullanılmadı. Motor örneği simüle edilmiş bir karşı örnektir. Sonuçlar ana ajanın, üç boyutlu ağın veya her öğrenme yönteminin başarısına genellenemez.

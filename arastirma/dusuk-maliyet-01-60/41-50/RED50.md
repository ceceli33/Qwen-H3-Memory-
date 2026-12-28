# Kırmızı takım · Bir bağlantının işe yaraması onun tek açıklama olduğunu gösterir mi?

Bu **bağımsız tanı** bir başlangıç adayının adresi ve yönü verilmişken hangi iddianın savunulabileceğini ölçer. Ana öğrencinin kazancı veya serbest uçların bulunma oranı burada ölçülmedi. Kod yalnız bir yerel işaret ile her eşten bir işaret kullanır. Gözlemler dışarıdan geliyor, eylem seçimi yok. Bir blokta 64 gözlem, 256 blokta 16.384 gözlem var. Başlangıçlar 0–511 ve her koşulda aynı 512 başlangıç kullanılıyor. Eşikler bu tanıya ait, dış doğrulama yapılmadı.

## Özdeş iki dünya

Yerel A ve sıcak aday B ile onların eşitliğini öngören P olsun. B'nin tam kopyası C'nin adresi, geriye kalan 14 uzak adresten rastgele seçiliyor. İlk dünyada ödül A ile B'nin, ikincisinde A ile C'nin eşitliğini izliyor. İki dünyada aynı gürültü kullanılıyor. Her gözlemde B = C olduğundan ödüller de aynı. Geçmişi ve kurası aynı olan bir öğrenci iki dünyada aynı sorguları yapar, aynı cevapları alır ve aynı kararı verir. İki olası kimlik eşit önsel ağırlıktaysa tek adres seçmek en çok yarısında doğru olabilir. Ödül tahmini yine de yararlı olabilir.

`red50.c` her iki dünyada 512 başlangıç × 256 blok boyunca bütün öğrenci alanlarını karşılaştırıyor. Temel kolun sonda bildirdiği B adresi ilk dünyada 512, ikinci dünyada 0 kez gizli kimlikle eşleşti. Kopya çözülmediğinde savunulabilir yanıt çekimserlik.

## İki düzeltme

1. **Dört hücrede sınama.** Her örnek için aday doğru öngördüyse +1, yanlışsa −1. Toplamı gözlem sayısının dörtte birine ulaştığında B'yi bildiren ham kola karşı iki denetim var. İlkinde pozitif ve negatif tahminler için iki ayrı toplamın her biri en az 16 olmalı. İkincisinde yerel işaretin iki değeri ile tahminin iki değeri çaprazlanıyor. Dört toplamın her biri en az 16 olmalı. Bu eşikler genel bir nedensellik testi oluşturmuyor.
2. **Yerel itiraz.** A her blokta B'ye ek olarak yalnızca bir başka eşten 64 bitlik mesaj ister. İlk başta 14 adresten bağımsız kura çeker. B'den en fazla iki işarette ayrılan bir eş bulunca sonraki sorguları ona yapar. İki tahmin farklıysa rakip doğru çıkınca +1, B doğru çıkınca −1 yazar. İlk 64 bloğun sonuna kadar bekler. Rakip yoksa B, varsa +12 ile rakip veya −12 ile B bildirilebilir. Kazanan dört hücre koşulunu da sağlamalıdır. Diğer durumlarda adres bildirilmez. Bu yöntem adres aralığını biliyor. İsimlerin yerel tanışma yoluyla edinilmesi ayrı bir problemdir.

## Sınamalar

Tüm dünyalarda doğru işaret 7/32 olasılıkla çevrilir. Yanlı ödülde doğru işaret sabit pozitiftir. Yalnız yerelde doğru işaret A, B'nin pozitif olma olasılığı 15/16. Yanlı ödülde ve dengesiz gerçek ilişkide A ve B, 15/16 olasılıkla eşit. Seyrek ayrışmada ilk 128 blokta kopya tamdır. Sonraki bloklarda C, B'den 1/64 olasılıkla ayrılır.

| Koşul | Ham | İki yön | Dört hücre | Yerel itiraz |
|---|---:|---:|---:|---:|
| Tam kopyada sonda tek adres bildiren | 512 | 512 | 512 | 0 |
| Ödül girdiden bağımsız ve yanlıyken sonda adres bildiren | 512 | 0 | 0 | 0 |
| Ödül yalnız A'ya bağlıyken sonda uzak adres bildiren | 512 | 512 | 0 | 0 |
| Dengesiz gerçek ilişkide sonda doğru B | 512 | 512 | 512 | 512 |
| Seyrek ayrışma, hedef B kaldığında doğru B | 512 | 512 | 512 | 512 |
| Seyrek ayrışma, hedef C olduğunda doğru C | 0 | 0 | 0 | 512 |

**Kalan açık** tam kopyayı henüz sorgulamayan 3/512 dünyada itiraz kolu ilk yarıda en az bir kez erken adres bildirdi. Önceden seçilen C'yi 64 bağımsız istekte kaçırma olasılığı yaklaşık (13/14)⁶⁴ ≈ %0,87. Ayrıca ayrışmadan sonraki blokların %16,67’sinde itiraz kolu çekimser kaldı. Birden çok kopya ilk rakip yuvasını kilitleyebilir. İlk 64 blokta hiç rakip çıkmadığında sonuç yalnızca geçici aday sayılmalı. Aynı adayın tahmin oyu ile benzersiz kimlik iddiası ayrı tutulmalı.

## Mimari denetim

- Her düğümün sorgu adresi yalnız kendi durumu, yerel kurası ve edinilmiş adreslerle üretilmeli. Yönlendirici yalnız seçilmiş adrese taşımalı. Ortak birim çiftleri puanlar, aday listesini sıralar veya uygun eşi seçerse merkezi tarama geri gelir.
- Ödül ve teslim edilen mesajlar sabitken ilgisiz grupların bitlerini değiştirin. Başvurulmayan içerikler kararı etkilememeli. Bu tanıda her blokta istenmemiş bütün eşler ters çevrilip ikinci kopyanın alanları karşılaştırıldı. Bu kontrol ana modele ayrı uygulanmalı. Mesaj adresinin hedefe göre belirlenmediği ayrıca koddan denetlenmeli.
- Aynı başlangıç ve rastgele akışlarla düğüm işlemlerinin sırasını ters çevirmek eşzamanlı protokolü bozmamalı. Yalnız iletimden sorumlu katmanda bellek adreslerine ve ödülün dizi içindeki konumuna bakarak gizli etiket çıkarılamamalı.
- Ortak ödül dağıtımı, çıktı toplama ve çift seçimi farklı yetkilerdir. İlk iki mekanizma ayrıca raporlanmalı. Tüm adayları ortak bir tabloda izlemekten kaçınılmalı. Düğüm başına durum ile birlikte toplam durum, mesaj, adres, tekrar sorgu ve aktarım yükü de sayılmalı.

## Tekrar

```sh
gcc -std=c11 -O3 -Wall -Wextra -Werror red50.c -o red50
./red50 > red50.csv
```

`final_expected` tam kopyada ve ilgisiz uzak eşlerde çekimserliği, diğerlerinde doğru kimliği sayar. `final_hidden_hit` hakiki adres eşliğini sayar. `any_unsupported_late` son yarıda en az bir yersiz iddiayı, `any_twin_claim_early` aynı işaretin kopyalandığı ilk yarıda herhangi bir iddiayı sayar. `challenge_random_requests_mean` yalnız ilk rakip seçilene kadarki rastgele istek sayısıdır. Sonrasında da her blok bir rakip yanıtı alınır. `node_bytes` tüm kolların aynı tanı nesnesinin boyutu, burada 56 bayt. −1 uygulanamaz alanı belirtir. PASS yalnız eşlik denetimlerini ifade eder. GCC ile -O3 ve -O2 altında tanımsız davranış denetimli derlemeler aynı CSV'yi verdi.

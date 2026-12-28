# Yerel uyarıya göre uyanmak

Bu bağımsız sentetik CPU deneyinde tek bir düğümün kendi yerel uyarısını kullanarak doğru zamanda uyanıp uyanamadığı sınanıyor. Eş arama, iletişim ve ağırlık güncellemesi yok. Eşiği önceden koyduk. Bu sonuçlar, ana ağın uyumayı veya eş aramayı öğrendiği yönünde bağımsız kanıt sayılmaz.

## Düzen

Her ölçekte 128 dünya, dünyada 16, 64 veya 256 düğüm, her düğümde 24 ardışık pencere, her pencerede 16 adım var. Adım başına bağımsız 1/32 olasılıkla bir gereksinim doğuyor. Aynı adımda uyanık olan düğüm gereksinimi yakalıyor. Sonraki adımda telafi yok. Uykudaki küçük gözlemci, gerekiyorsa o ana ait dört biti okuyabiliyor. Gizli gereksinimi, ilerideki uyarıyı ve diğer düğümlerin durumunu görmüyor.

Sinyal koşulunda her bitin 1 olma olasılığı gereksinim varken 41/64, yokken 23/64. Bitler gereksinim verildiğinde bağımsız. Bu korelasyonu ortam üretiyor. Yarım kayıpta gereksinimlerin yarısı uyarısız, tam kayıpta bütün adımlar 23/64 taban gürültüsüyle geliyor. Ters koşulda iki olasılık yer değiştiriyor. Bir ölçekte bütün koşullar aynı gereksinimleri ve rastgele sayıları paylaşıyor.

- **fixed** her düğüm kendi sıra numarasının 16 ile bölümünden kalan adımda uyanıyor.
- **random** her pencere için bir adımı eşit olasılıkla seçiyor.
- **watch** ilk sekiz adımın herhangi birinde dört bitin tamamı, sonraki yedi adımın herhangi birinde en az üç bit 1 ise ilk fırsatta uyanıyor. Son adıma kalırsa uyarı okumadan uyanıyor. İlk uyanıştan sonra pencere sonuna kadar uyarı okumuyor.
- **always** tüm adımlarda uyanık olan bütçesiz üst sınır.

İlk üç yöntemin her düğüm için 16 adımda tam bir uyanışı var. Ağın aynı anda uyanabilecek düğüm sayısına ayrıca sınır konmadı. Düğümler pencere saatini paylaşıyor. Düğüm başına uyanış hakkı sabit tutulduğu için ağ büyüdükçe toplam uyanış sayısı doğrusal artar.

## Bulgular

Tablo, tüm gerçek gereksinimler içinde aynı adımda yakalananların yüzdesini veriyor.

| Düğüm | Sabit | Rastgele | Uyarılı | Yarım kayıp | Tam kayıp | Ters uyarı |
|---:|---:|---:|---:|---:|---:|---:|
| 16 | 6,28 | 6,45 | 22,71 | 14,51 | 6,25 | 0,90 |
| 64 | 6,17 | 6,30 | 22,43 | 14,58 | 6,30 | 0,86 |
| 256 | 6,28 | 6,29 | 22,56 | 14,58 | 6,21 | 0,85 |

256 düğümde uyarılı ve rastgele yöntemin farkı dünya başına ortalama +16,27 yüzde puan. Yaklaşık %95 aralık 16,13–16,41 puan. Tam kayıpta −0,08 puan ve aralık −0,19 ile +0,02 puan arasında. Ters uyarıda −5,44 puan. Sinyal güvenilirliği değişince sabit eşik zarar verebiliyor.

Uyarılı yöntemin 786.432 uyanışından 88.693’ü gereksinime denk geldi. 697.739 uyanış boşa gitti ve 393.211 gereksinimin 304.518’i kaçırıldı. Yakalama %22,56, uyanışların isabeti %11,28. Uyanışların son adımda yoğunlaşması sorun yaratıyor. Dünyadaki en yüksek eşzamanlı uyanış sayısının ortalaması uyarılı kolda 84,28, rastgele kolda 28,53 ve sabit kolda 16. Düşük ortalama, düşük tepe yükünü garanti etmiyor.

## Maliyet ve kayıt

Örnek hesapta uyanışa 64 birim, uyku politikalarında her düğüm adımına 1 zamanlama birimi, okunan her uyarı bitine 1 birim ve rastgele zaman seçimine 1 birim yazıldı. Sürekli uyanıklık karşılaştırması her düğüm adımına 64 birim tüketir. Örnek ağırlıklar değiştirilebilir. Ölçülen bir elektrik tüketimi veya CPU süresi yok. 256 düğümde uyarılı yöntem 35.373.504 bit okuyor. Örnek toplam maliyet sürekli uyanıklığın %12,21’i. Rastgele %7,91 ve sabit %7,81. Uyarı bitlerini üretme ve taşımanın gerçek maliyeti ağ tasarımına bağlı. Simülasyonda dört bit baştan üretiliyor, kullanım sayacı yalnızca gözlemci karar verirken okuduklarını sayıyor.

```sh
gcc -std=c11 -O3 -Wall -Wextra -Werror sleep60.c -o sleep60
./sleep60 > sleep.csv
```

Beklenen çıktı bir başlık ve 48 veri satırı. Her ölçekte ilk başlangıç 56130001 + 1000 × düğüm sayısı, sonraki 127 başlangıç ardışık. `recall_pct` ve `precision_pct` havuzlanmış sayımlardan geliyor. `paired_pp` yöntemin rastgeleye göre dünya içi yakalama farklarının ortalaması. `lo95` ve `hi95` bu 128 farkın örnek standart hatası ile ±1,96 çarpanından geliyor. Çoklu karşılaştırma düzeltmesi yok. `mean_peak` her dünyanın 384 adımındaki en büyük aynı anlı uyanış sayılarının ortalaması. `rng_draws` yalnız politika kurasını sayıyor. `bit_reads` ve `proxy_cost_pct` gözlemci yükünü ve örnek toplam maliyeti kaydediyor. Bütçe ve sayaç tutarlılığı program içinde denetleniyor. GCC ile O3 ve tanımsız davranış denetimli O2 çıktıları bayt düzeyinde eşleşti.

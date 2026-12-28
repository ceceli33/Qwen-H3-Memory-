# Kırmızı takım · İhtiyaç aynı kalıp doğru eş değişirse

**Bağımsız tanı deneyi.** Tek düğüm dört adayın adresini baştan biliyor. Dört gözlenebilir ihtiyaç işaretinin her biri için hangi eşe başvuracağını yalnızca çağırdığı eşin ikili ödülünden öğreniyor. Bu deney, yeni adres bulma veya çok düğümlü ana ağ başarısını ölçmüyor.

## Tasarım

60510101–60510612 başlangıçlarında her dünya için rastgele bir ihtiyaç–eş permütasyonu üretildi. Her yaşam üç kez 2.048 adımdan oluşuyor. Öğrenciye evre sınırı, doğru adres ve kazanma olasılığı verilmiyor. İhtiyaç her adımda dört seçenekten eşit olasılıkla üretiliyor. Her yöntem her adımda tam bir çağrı yapıyor. Denetçi aynı dünyanın her eşine ayrı bir ödül kurası ayırıyor. Yalnız çağrılan eşin sonucu güncellemeye giriyor. Eşleştirilmiş yöntemler aynı başlangıçları, ihtiyaç dizilerini, eşitlik kuralarını ve ödül kuralarını paylaşıyor.

- **stable** boyunca doğru eş %80, diğerleri %20 ödül veriyor. Eşleme sabit.
- **shift** orta evrede her işaretin hedefini sıradaki işaretin eşine kaydırıyor. Son evrede eski düzen geri geliyor.
- **weak** aynı kaymayı %64 ve %36 ödül olasılıklarıyla uyguluyor.
- **decoy** orta evrede gerçek ihtiyacı görünen işaretten bağımsız seçiyor. Eski işaretin tahmin değeri o evrede kayboluyor.
- **hidden** üç evrede de ihtiyacı gizliyor. Doğru çağrı beklentisi %25, ödül beklentisi %35.
- **flat** bütün eşlere %50 ödül olasılığı veriyor. Doğru eş tanımlı değil.

## Beş yöntem

random eşit olasılıklı seçim yapıyor. Öğrenen dört kol her ihtiyaç için 16. karşılaşmada rastgele keşif yapıyor. Diğer karşılaşmalarda (başarı + 1) / (gözlem + 2) oranı en yüksek eşe başvuruyor. Eşitlikte rastgele bir başlangıçtan çevrimsel ilk tercih uygulanıyor.

1. **history** bütün gözlemleri tutuyor.
2. **fast** herhangi bir eş 32 gözleme ulaştığında o eşin sayacını ve başarı toplamını yarıya indiriyor. Kesirli başarı yukarı yuvarlanıyor.
3. **reopen** keşif dışı çağrıda en az 16 gözlem ve en az 2/3 geçmiş başarı varsa o ihtiyacın itiraz sayacını güncelliyor. Başarısızlık bir ekliyor, başarı en fazla iki azaltıyor. Diğer çağrılarda sayaç değişmiyor. Altı puanda yalnızca o ihtiyacın eş kayıtları ve itiraz sayacı siliniyor. Keşif takvimi korunuyor. Silmeyi tetikleyen sonuç yeni kayda eklenmiyor.
4. **hybrid** fast ve reopen kurallarını birlikte kullanıyor. İlk dört kolun sonuçları görüldükten sonra aynı başlangıçlara eklenen keşif amaçlı bir karşılaştırma.

## Orta evrede doğru eş yüzdesi

| Yöntem | Sabit | Kayma | Zayıf kayma | Yanıltıcı işaret | Gizli ihtiyaç |
|---|---:|---:|---:|---:|---:|
| random | 24,96 | 25,05 | 25,05 | 25,01 | 25,01 |
| history | 95,32 | 10,47 | 12,41 | 25,02 | 24,90 |
| fast | 95,32 | 80,65 | 69,15 | 24,98 | 24,95 |
| reopen | 95,28 | 92,19 | 17,29 | 24,97 | 24,90 |
| hybrid | 95,29 | 84,79 | 68,25 | 24,97 | 24,95 |

Güçlü kaymada history eski eşi %86,42 oranında çağırdı. Ödülü %26,27 ile rastgele seçimin %35,09 sonucunun altında kaldı. reopen eski eşe başvuruyu %4,07’ye indirdi ve %75,33 ödül aldı. En uzun kesintisiz hata dizisinin dünya başına ortalaması 207,74 adımdan 28,42’ye düştü.

**Bedel ve hata.** Sabit dünyaların 56/512’sinde orta evrede reopen gereksiz yere en az bir kayıt sildi. Zayıf ilişkide doğru eşin beklenen ödülü %64, güven koşulu ise yaklaşık %66,67. İtiraz mekanizması yeterince sık çalışmadı. Sınırlı geçmiş bu koşulda daha yararlıydı. hybrid iki kaymada da iyileşme sağlasa da düz gürültüde 277/512 dünyada sıfırlama yaptı. Gözlenebilir işaret gerçek ihtiyaçtan kopunca hiçbir yöntem doğru adresi rastlantı düzeyinin üzerinde güvenilir biçimde belirleyemedi.

## Tekrar ve çıktı

```sh
gcc -std=c11 -O3 -Wall -Wextra -Werror red60.c -o red60
./red60 > red60.csv
```

Başlık ve 90 satır üretilir. phase 0, 1, 2 sırasıyla ilk, orta ve geri dönüş evreleridir. hit_pct doğru adres, previous_pct önceki eşlemenin öngördüğü adres, first128_hit_pct evrenin ilk 128 adımında doğru adres oranıdır. Tanımsız oranlar −1. mean_longest_miss_run ihtiyaç ayrımı yapmadan ölçülen en uzun ardışık yanlış seçim dizisinin dünya ortalamasıdır. mean_clears silme sayısı ortalaması, roots_cleared en az bir silme görülen dünya sayısıdır. explore_pct zorunlu rastgele çağrı oranıdır. state_bytes yalnız öğrenici kayıtlarının boyutudur. Zaman, veri üreticisi, kura akışı ve fiziksel iletişim maliyeti bu ölçüte dahil edilmedi. Yerel GCC denemesinde standart ve tanımsız davranış denetimli derlemeler aynı CSV'yi üretti.

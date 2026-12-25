# TEST004 mimari kararı

## Gözlenen sorun

TEST003'te 1013-B, ihtiyaç ile ilk işaretin birleşimini 6 arada hâlâ taşıyordu (yeni okuyucu %100), ama 4 arada öğrenilen okuyucu 6'da %67'ye düşüyor, ağın kendi kararı %50,1 kalıyordu. Kayıp bilgi değil, bekleme sırasında yer değiştiren gösterimdi.

## Değerlendirilen fikirler

| Fikir | Neyi çözerdi | Karar |
|---|---|---|
| Küçük düzeltici geri besleme: her adımda durumdan okunan birkaç birim, durumu öğrenilmiş yönlerde geri iter | Kaymayı doğrudan hedefler; eski ağırlıklar sabit kalır; kapatılınca eski ağ aynen döner | **Asıl aday (D)** |
| Aynı yol, yerel iz kuralı | Zamanda geriye yayılım gerekli mi sorusunu ucuza yanıtlar | **İkinci aday (Y)** |
| Öğrenilmiş kapılı ayrı yavaş durum | Bilgiyi ikinci bir yerde tutar | Seçilmedi. Yeni kalıcı durum ister ve "ilk işareti cevaba kadar kopyalama" yasağına yaklaşır |
| Kendi ardışık durumlarını tutarlı kılma | Ödülsüz düzeltme | Seçilmedi. Hangi anların eşleşeceğini dışarıdan bildirmek gerekir; bu yönlendirilmiş kontrol olurdu |
| Transformer veya büyük ağ | Bütün geçmişe erişim | Seçilmedi. Sorunu ağ büyüklüğüyle karıştırır |

Sıfırdan yeni mimari kurulmadı; ana iddia mevcut ağın kopyalarının düzelmesidir.

## D ve Y denklemleri

GRU adımından sonra: `a_t = tanh(h'_t K + c)`, `h_t = h'_t + a_t Yd`.

- Öğrenen: K (48x2), c (2), Yd (2x48); toplam 194 sayı. K küçük rastgele, c ve Yd sıfır başlar. Yd sıfırken ağ ebeveynle birebir aynıdır.
- Kalıcı durum: yalnız ağırlıklar. Geçici durum: 48 sayılık h, her dizide sıfırdan.
- Karar anında: o ana kadarki işaretlerin h içindeki izi. Uzunluk, kalan süre, adım numarası, işaret kimliğine özel kural yoktur.
- Eğitim sinyali: yapılan eylemin gerçekleşen stok sonucu (+1 korundu, -1 azaldı) için `log(1 + exp(-sonuç x karar farkı))`.
- D: bu kaybın zamanda geriye yayılımla gerçek türevi.
- Y: her birim, kendi etkinliğinin GRU kapısıyla (1-z) sönen izini tutar; sonda tek karar hatasıyla çarpılır. Ağın tekrarlı bağlantılarından geri hesap yoktur. Sınama, kuralın yalnız ileri taşınan izlerle aynı sonucu verdiğini gösterir.
- Ek işlem: adım başına iki küçük matris çarpımı. Tasarım provasında bir birimin eğitimi B 0,26, C 1,06, D 0,73, Y 0,50 işlemci saniyesi sürdü.

## Seçim nasıl yapıldı?

Gerçek altı ağ kullanılmadı. TEST001 ve TEST002 kodu, projenin tasarım kökenleri (11, 23, 37, 53, 71, 83) ve yeni 101-116 kökenleriyle 44 ağ üretti. Bunlardan uzun gecikmede zayıf 11 ağ ve iyi 3 ağda, geliştirme önekleriyle denendi. 1536 deneyim sonundaki ortalamalar (zayıf ağlar, %):

| Aday | 6 ara | 8 ara | Eski görev, 14 ağın en düşüğü /64 |
|---|---|---|---|
| B, hız 0,03 / **0,1** / 0,3 | 96,3 / 97,4 / 97,0 | 70,8 / 72,2 / 72,6 | 57 / 51 / 55 |
| C, hız 0,002 / **0,004** / 0,008 | 100 / 100 / 100 | 99,6 / 100 / 100 | 64 / 64 / 64 |
| D, 1 birim, 0,01 / 0,02 / 0,04 | 100 / 100 / 100 | 99,7 / 99,9 / 99,9 | 64 / 64 / 64 |
| D, 2 birim, 0,01 / **0,02** / 0,04 | 100 / 100 / 100 | 99,8 / 100 / 100 | 64 / 64 / 64 |
| D, 4 birim, 0,01 / 0,02 / 0,04 | 100 / 100 / 100 | 99,9 / 100 / 100 | 64 / 64 / 64 |
| Y, 2 birim, **0,005** / 0,01 / 0,02 | 99,8 / 99,3 / 97,2 | 94,2 / 94,8 / 89,1 | 61 / 51 / 41 |
| Y, 4 birim, 0,005 / 0,01 / 0,02 | 99,9 / 100 / 99,9 | 94,4 / 97,8 / 97,5 | 59 / 60 / 61 |

İki birim seçildi: tek birim iyi ağların 2 aralı kararlarında hafif bozulma gösterdi (hız 0,02'de %97,9), dört birim ek kazanç vermedi ve yüksek hızda başta kararsızdı. Y, D ile aynı yapıyı paylaşsın diye iki birimde tutuldu.

## Koşudan önce bilinen beklenti

Tasarım ağlarında **C de tavana çıktı** ve D ile aynı deneyim sayısında başardı. Bu yüzden "D, B ve C'den en az 5 puan iyi" ölçütünün karşılanmaması beklenen bir sonuçtur. Ölçüt yumuşatılmadı. D'nin olası farkı doğrulukta değil, az sayıda öğrenen bağlantıda ve geri alınabilirliktedir. Yalnız çıkışı öğrenen B, 6 arada çok düzeldi ama 7-8 arada düzelmedi ve eski görevi bozabildi.

Kod kilitlenmeden önce, bütün akış tasarım kökenlerinden üç kökenle bir kez tam ölçekte denendi. Bundan sonra yalnız rapor metni ve eğri altyazısı düzeltildi; mekanizma, hız ve ölçütler değişmedi.

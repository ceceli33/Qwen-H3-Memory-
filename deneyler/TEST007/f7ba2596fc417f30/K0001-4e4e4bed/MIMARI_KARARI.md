# QHM TEST007 mimari kararı

Seçim: TEST006'nın öğrenme kuralı korundu, üzerine üç ayrı mekanizma eklendi. Hibrit veya sıfırdan bir aday kurulmadı, çünkü asıl soru aynı ağın ne zaman büyüyeceği ve neyi bırakacağıdır; yeni bir ağ bu soruyu eğitim geçmişiyle karıştırırdı.

Bütün denemeler tasarım kökenlerinde yapıldı (11, 53, 101-116 arası). 431, 719 ve 1013 üzerinde hiçbir TEST007 kolu koşulmadı.

## 1. Büyüme: yüksek hata mı, yetersiz ağ mı?

TEST006'nın G kuralı yalnız hatayı biriktirir. Ödül gürültüsü de hatayı yükselttiği için değişmeyen çevrede gereksiz birim açabiliyordu.

**Kural.** Son 8-16 devrenin (128-256 tur) sonuçlarında

`U = (gᵀ(XᵀX)⁺g / s² - k) / √(2k)`

- X: bir turda sekiz gözlenen bağlamın (ihtiyaç, ilk ve son zemin işareti) her birinden kaç karar verildiği, ortalanmış.
- y: turun tek gecikmiş sonucu (+1/-1); `g = Xᵀ(y - ȳ)`; s²: y'nin varyansı; k: serbestlik.

Gürültü bütün bağlamlarda aynıysa U sıfır dolayındadır. Öğrenilmemiş bir ilişki bazı bağlamları kötü, bazılarını iyi bırakır ve U büyür. Birim için ortalama hata² ≥ 0,9 ve U ≥ 2 birlikte istenir.

Tasarım ağlarında 256-512. turdaki ortanca değerler:

| Çevre | hata² | U |
|---|---|---|
| N (yeni ilişki) | 1,03 | 3,1 |
| O (değişmeyen) | daha düşük | 0,4 |
| O, gürültülü ödül | 1,02 | -0,4 |

Ham hata N ile gürültülü O'yu ayırmıyor; U ayırıyor.

**Gölge aday.** Koşul sağlanınca iki birimlik bir kopya karar vermeden öğrenir. Sonraki gerçek turlarda, o turlar eğitime girmeden, aynı eylemin gözlenmiş sonucunu ne kadar daha iyi öngördüğü sayılır. Seçilmeyen kapının ödülü kullanılmaz. Kanıt ≥ 0,7 olursa birimler sıfır çıkışla açılır ve gölgenin öğrendiği çıkış sekiz devrede eklenir.

**12 tasarım ağında, 1024 turda en az bir birim açan ağ:**

| Kural | O | gürültülü O | N 6 ara % |
|---|---|---|---|
| G | 2/12 | 12/12 | 69,4 |
| Y (gölgeli) | 1/12 | 4/12 | 68,1 |
| YS (gölgesiz) | 1/12 | 4/12 | 68,8 |
| sabit küçük | - | - | 64,2 |
| baştan büyük | - | - | 74,6 |

Ayrımı U yapıyor; gölgenin ek yararı görülmedi. Gölge yine de ana adayda tutuldu, çünkü sorulan mekanizma budur ve YS eşi yararını resmî koşuda ayrıca ölçer.

## 2. Budama ve geri alma

Tasarımda, açılmış birimler kendi hâline bırakılınca neredeyse hiçbiri zararsız değildi: hepsi az çok kullanılıyordu. Bu yüzden budama iki parçalıdır.

1. **Küçültme baskısı.** Ek birimin çıkış satırı her güncellemede 0,004 küçülür: `Yd_i ← Yd_i · max(0, 1 - 0,004/‖Yd_i‖)` (devre başına 16 kat). Kararların %6'sından çoğunu değiştiren birim muaftır.
2. **Tek tek susturma denetimi.** Değişen karar, 96 eski kayıtta dönen karar, düşük stok ve her bağlam ayrı ayrı eşik altındaysa birim gerçekten çıkarılır. Maske yalnız ölçüm içindir; silme dizileri, Adam momentlerini ve yavaş ortalamayı birlikte küçültür.

Silinen birimin tam kopyası (485 sayı) arşivdedir ve karar vermeden izlenmeye devam eder. Sonraki sonuçlar onu desteklerse aynı kimlik, ağırlık, moment ve ortalamayla döner.

**Tasarım sonucu hedefin altındaydı.** 8 ağda birim x tur %7 azaldı, ikinci N evresinde 6 ara 73,2'den 71,4'e indi. Rastgele silme de 71,4 verdi. Baskıyı ikiye katlamak %23 kazandırdı ama 7 puan kaybettirdi. Eşikler hedefi tutturmak için gevşetilmedi.

## 3. Eski payı bölüşmek

Ana kol TEST006'nın 96 eski kaydıdır; hepsi O ve daha eski becerilerdendir. Bu yüzden N'den çıkınca N'yi koruyan kalıcı kayıt yoktur ve yalnız 64 turluk banka kalır.

PAY kolu aynı 96 yerin 32'sini olumlu sonuç almış yeni turlara verir. Hedef, turun kendi gürültülü sonucu değil, ağın o andaki karar farkıdır; bir defa yazılır. Yeni yer, en çok 512'lik pencereyle rastgele seçilir. Toplam yer ve sunum artmaz.

Tasarımda O dönüşünden sonra N 6 ara: ana kol 80,0'den 68,4'e; PAY 77,3'ten 71,3'e. İlk öğrenmede bedeli vardır.

## 4. Elenenler

- Gölgenin ham hata kazancını tetik yapmak: kazanç yeni ilişkiden çok aşırı güvenli tahminleri küçültmekten geliyordu; ölçekten arındırılınca N ile O'yu ayırmadı.
- Yalnız ortalama hataya bakan eşik: gürültülü O'da N ile aynı değeri veriyor.
- 10 birimlik tavan: N'de 4096 turda 79,7'ye karşı 78,7 (6 birim). Fark küçük olduğu için ayrı keşif kolu açılmadı.
- Yazılı sonucu hedeflemek: O'da 84'ten 68'e indi ve bir ağda TEST001 31/64'e düştü. Kontrol olarak kaldı.
- Etkinliğe göre silme: nadir ama gerekli birimi ayırt etmiyor.

## 5. Yenilik kaydı

| Parça | Ne olarak sınıflanmalı? | En yakın alternatif | Ayıran deney |
|---|---|---|---|
| GRU, sıfır çıkışla genişleme, eski çıktıya bağlı tekrar | mevcut yöntem | 1412.3555; Net2Net; 1708.01547; 2004.07211 | - |
| Küçültme baskısı | mevcut yöntem (grup küçültme) | group lasso | YB - Y |
| İzlenen arşivden aynı kimlikle geri alma, karar payına göre muafiyet | yeni bileşim | budayıp yeniden büyütme yöntemleri | geri alınan birim günlüğü; YB - YR |
| Eski payı kendi karar farkıyla bölüşme | yeni bileşim | 2004.07211 (geçmiş çıktıları hedefler) | PAY - HEPSI, SONUC |
| Tek gecikmiş sonuçtan bağlam düzensizliğiyle büyüme (U) | projeye özgü olabilecek kural; istatistiği klasik varyans çözümlemesidir | TEST006 G (birikmiş hata); 1708.01547 (kayıp eşiğiyle genişleme) | aynı O'da yalnız ödül gürültüsünü yükseltmek: Y - G |

Geniş bir literatür taraması yapılmadı. Üç başlangıç okumasının özet sayfalarına bakıldı; 1708.01547'nin kayıp eşiği ayrıntısı özette yoktur, genel bilgiye dayanır. İlk olma iddiası yoktur.

## 6. Kod düzeni

`QHM_TEST007_CPU.py` TEST006, TEST005 ve ortak kodu değiştirmeden yükler. Eski kollar (KUCUK, G, BASTAN, HEPSI) yeni sınıfta TEST006 ile bayt bayt aynı ağı verir; bu bir otomatik sınamadır.

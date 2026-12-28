# QHM • Daha az kaynakla bağlantı öğrenmek

28 Aralık 2026 · Ayrı CPU araştırma kolu · 10 oturum · Ana sürümler korunuyor

**Karar.** Büyük bir aday grubu içinden ilişki seçerken 32 gözlemi bitler halinde birlikte işleyen kodu koruyun. Öğrenilmiş bağları uyutan ve geri açan denetleyiciyi ana öğrenciye taşımayın. Güçlü bağ yeniden bulunuyor ama ilk kararlar gecikiyor. Üç eylemin sonucunu paylaştıran yöntem de uzun vadede basit sayacı geçemedi.

## Ne bulduk?

Bir işaretin suya yönelmeyi yalnız başına mı, başka bir işaretle birlikte mi açıkladığını düşünün. 64 işaret varsa 64 tekli ve 2.016 ikili olasılık vardır. Her gözlemde 2.080 ayrı sayacı güncelleyebiliriz. Diğer yol, her işaretin son 32 gözlemdeki artı ve eksilerini tek bir sayıya yerleştirmektir. Gözlenen sonuç için de bir sayı tutulur. 32 gözlem sonunda bu sayıların bitlerini karşılaştırıp en yüksek puanlı bağlantıyı seçeriz. Karar aynı kalır. Çiftlerin puanlarını saklamak gerekmez.

Öğrenciye bir sonraki doğru yanıtı vermiyoruz. Tüm adayların tek ve çift işaretler olacağını biz seçtik. Öğrenci bu aileden hangi ilişkinin işe yaradığını sonuçlarından çıkarıyor. Öneri, bütün sinir ağını veya uzun metin bağlamını çözen yeni mimari iddiası taşımıyor.

## 01 • Üç depodan gelen soru

| Kaynak | Gözlem | Bu kolda karşılığı |
|---|---|---|
| [AVUL 5A T40](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/5A/SONUC.md) | Terim kullanımı %13,34 azalırken ölçülen CPU süresi %27,2 yükseldi. İlk 128 dönüşte 4,98 puan kayıp vardı. | Seçim, güncelleme ve uyku bakımını birlikte ölçtük. Eski koddaki tanı kopyaları dahil bütün farkı tek nedene yüklemedik. |
| [Dibekgöz 4L](https://github.com/ceceli33/Dibekgoz/tree/main/okul/006B/Ders4L_REV1_1) | Sınırlı devre yuvaları ve tekrar eden yön dönüşümleri maliyet oluşturabiliyor. | Bir ilişki için tek kimlik, işaret ve güncel güven tuttuk. |
| [QHM TEST015](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST015/REV1/SONUC.md) ve TEST016 CPU | Tersleme kolay, kısmi değişim zor. İlk alarmın yeni bilgiyi saklamaya yetmediği görüldü. | Üç eylemin ortak sonucundan öğrenmeyi, eskiye dönüşü ve geçici iz temizlendikten sonraki başarıyı ayırdık. |

Bilim tarihinden gelen fikirler arasında Turing'in kontrol edilebilir bağlantıları, Shannon'ın röleli yön belleği ve küçük doygun sayaçlar var. Bitlerle iç çarpımın öncülleri de mevcut. [XNOR-Net, 2016](https://arxiv.org/abs/1603.05279) ve [Qian ile Xiang, 2019, bölüm 3](https://jzus.zju.edu.cn/opentxt.php?doi=10.1631%2FFITEE.1800469) incelendi. Buradaki mühendislik katkısı, bitleri ardışık gözlemler boyunca toplayıp tekli ve ikili ilişkiyi ortak onay sinyaliyle taramak, yalnız kazananı tutmak ve eşitliği sınamaktır. Dünyada ilk olduğuna ilişkin bir sonuç çıkarmıyoruz. TARIH.md kaynak ve uyarlama ayrımını içerir.

## 02–03 • Aynı hesap, daha küçük çalışma alanı

Giriş ve geri bildirim ±1. Artı değer 1 bitiyle gösterilir. Tekli puan, uzunluktan girdinin sonuçla ayrışan bit sayısının iki katını çıkarır. Çift puanında üç sütunun XOR sonucundaki 1 sayısının iki katından uzunluk çıkarılır. Bütün örnekler eşit ağırlıktadır. Yalnızca blok sonundaki bilgi korunur. Her yeni sonuçta anında güncellenen bir modelle eşdeğerlik beklenmez.

- 1–32 satır, sabit ve rastgele örnekler ile 4–64 girişte 2.856.960 özellik puanı ayrı bir denetçiyle karşılaştırıldı. Fark sıfırdı.
- Tek geçişli sınamada 620.032 blokta seçilen ilk adres, puan ve işaret eşleşti. Bellekte tam sonuç tablosu oluşturulmadı. Eşit puanda sıra korundu.
- Aşağıdaki ilk koşuda satırların üretimi, paketleme, puanlama ve en güçlü bağlantının seçimi dahildir. Her boyutta sekiz dönüşümlü tekrarın ortancaları kullanıldı. Aynı programa ait yerel defter tekrarında aynı tohumlar kullanıldı.

| İşaret | Aday | Sayaç → paket, bayt | Sayaç → paket, µs/blok | Hız oranı | Tekrar |
|---:|---:|---:|---:|---:|---:|
| 4 | 10 | 10 → 20 | 0,564 → 0,388 | 1,45× | — |
| 8 | 36 | 36 → 36 | 1,258 → 0,668 | 1,88× | — |
| 16 | 136 | 136 → 68 | 3,841 → 1,384 | 2,78× | 2,82× |
| 32 | 528 | 528 → 132 | 11,279 → 3,031 | 3,72× | 3,61× |
| 64 | 2.080 | 2.080 → 260 | 40,152 → 8,469 | 4,74× | 4,55× |

64 girişte ortak 65 baytlık satır ve 8 baytlık sonuç eklenince karşılaştırma 2.153 → 333 bayttır. Toplam süreç RAM'i, derleyicinin yığını veya güç tüketimi ölçülmedi. Aday sayısı hâlâ giriş sayısının karesiyle büyür. Küçük ağlarda sayaç daha az bellek kullanabilir. Giriş toplamı için belleğin azaldığı ilk sınanan boyut 16'dır. Hedef açısından kritik olan, satırlar geri okunamadığında bile işlenen blok için yalnız doğrusal miktarda ara bilgi saklanmasıdır.

## 04–06 ve 09 • Öğrendiği bağlantıyı uyutup geri getirebildi mi?

İki ayrı 96 dünya kümesi. Her akış 4.096 adım. T40 ek denetimindeki olasılık yapısından türetilmiş küçük bir ortam. Yalnızca seçilen eylemin sonucu öğrenilir. Algılayıcı, donmuş gövde, özel T28 kayıtları, stok ve önceki görev odaları bu çalışmaya katılmadı. T40 ile doğrudan hız veya başarı karşılaştırması yapılamaz.

| Paketli adayın ölçüsü | Küme 1 | Küme 2 |
|---|---:|---:|
| Güçlü ilişki başlangıçta etkin | 96/96 | 96/96 |
| Zayıf ilişki aynı anda etkin | 64/96 | 68/96 |
| Uzun ara, tek ilişki tam çevrim | 96/96 | 96/96 |
| Uzun ara, iki ilişki, diğeri de korundu | 96/96 | 96/96 |
| Kısa ara, tek ilişki tam çevrim | 95/96 | 94/96 |
| Kısa ara, iki ilişki, diğeri de korundu | 94/96 | 95/96 |
| Dönmeyen tek ilişkide yanlış uyanma | 0/96 | 0/96 |
| Dönmeyen ikili ilişkide yanlış uyanma | 0/96 | 1/96 |
| İlk 128 adım, tekli, sürekli açık eşe göre | −8,84 puan | −9,39 puan |
| İlk 128 adım, ikili, sürekli açık eşe göre | −4,98 puan | −4,92 puan |

Bağın kimliği ve sabit ±1 yönü korunur. Tahmine katkısının büyüklüğü güncel kanıta göre değişir. Bütün eski katsayıların birebir geri yüklendiği bir mekanizma değildir. Uykudaki bağlantı karardan çıkar. Kanıtı 32 gözlemde bir diğer adaylarla birlikte hesaplanır. Uzun tek ilişkide ilk erişim ortalaması 133,1 ve 132,4 adım. Geri çağırmanın ilk 128 karara yetişememesi başlıca kayıp. İlk dönem için 1 puanlık azami kayıp kabul koşulu geçilmedi.

İlk koşuda adım başına CPU ortancası, uyutmayan paketli eşte 16,30 ns, uyutan paketli adayda 14,23 ns, eşdeğer tek tek güncellenen sürümde 19,28 ns. Model gövdesi sırasıyla 56, 56 ve 48 bayt. Yoğun rakip 10 bayt ve 42,45 ns. Bunlar 11 dönüşümlü tekrar, aynı dış olaylar, seçim ve öğrenme dahil, dünya üretimi hariçtir. Uyutmayan eşe göre süre %12,7, tekrar koşusunda %13,8 azaldı. Bu hız tek başına karar kaybını karşılamıyor.

## 07 • Kırmızı takımın yakaladığı hata

İki işaretin çarpımı ile tek işaret bazen aynı şeyi söyler. İkinci işaret hep +1 olduğunda hangi açıklamanın doğru olduğu bu veriden çıkarılamaz. Ağ iki bağı da öğrendi. İkinci işaret −1 olunca sekiz girdide katkılar birbirini sıfırladı. Bu sekiz kararsız girdidir.

Önerilen düzeltme, dört işaret birleşimindeki sonuçları ayrı sayıp tek işaretle açıklanamayan farkı aradı. Yanlı örneklemde iki kümede de yanlış çift 96/96'dan 0/96'ya indi. Aynı yanlılıkta gerçek çiftin keşfi 5/96 ve 1/96'ya düştü. Dengeli güçlü çift iki kümede de 96/96 bulundu. **Düzeltme ana yöntem yapılmadı.** KIRMIZI.md ayrıntıları ve eşit bütçeli keşif önerisini içerir.

## 08–09 • Üç eylemin tek sonucu

Adresler hazırdır. Bu kol 32 adrese dağılmış üç kararın çoğunluk sonucunu görür. Yerel aday her kararın payını hesaplarken diğer ikisinin beklenen katkısını çıkarır. Eski haritayı tutup ayrı bir yolun sonraki sonuçlarını puanlar. İki kümenin tamamı üzerinden sonuçlar şöyledir.

| Kısmi değişim, J14 | Basit sayaç | Düzeltmesiz | Yerel düzeltme |
|---|---:|---:|---:|
| Model gövdesi | 32 B | 76 B | 76 B |
| 320 tur canlı, 1. küme | %64,36 | %67,29 | %68,36 |
| 320 tur canlı, 2. küme | %66,86 | %68,20 | %68,52 |
| 1.856 tur kayıt, 1. küme | %83,82 | %75,55 | %74,67 |
| 1.856 tur kayıt, 2. küme | %84,15 | %76,92 | %75,10 |
| Eski N'ye dönüş 192 tur, 1. küme | %82,78 | %86,39 | %92,97 |
| Eski N'ye dönüş 192 tur, 2. küme | %81,67 | %85,19 | %92,81 |

Sayaç tek güncel yolunu okur. Diğer iki kol kayıt yoksa eski yolu okur. Bir devam kopyası eski kurala döner, diğeri değişmiş kuralla sürer. Yerel yöntemde J14 kalıcı yazımı 320 turda 2 ve 1, 1.856 turda 76 ve 73. Bilgisiz akışta geçici alarm 91 ve 95, uzun yazım 4 ve 0. Payda her biri için 96. Yeni kaydın başarısı zayıf kaldı. Basit sayaç bu görevde ucuz ve güçlü bir rakip.

## 10 • Bundan sonra

**Öneri.** QHM'de yalnızca çok sayıda ikili adayın sıraya konduğu yerde bu hesap yöntemini deneyin. Karar mekanizması şimdilik aynı kalsın. Uyku ve geri dönüş için aynı keşif hakkıyla iki açıklamanın ayrıştığı seçeneği örneklemek sonraki bağımsız sınama olmalı. Bu yeni öneri henüz yürütülmedi.

**Denetim kapsamı.** Kaynak koddan oluşturulan çekirdek nesnesi standart başlıklar ve kitaplıklar kapalıyken derlendi. Dış işlev başvurusu yok. Test, saat, kayıt ve akış araçları işletim sisteminden yararlanır. Aynı hat tek hücreli defterin komutlarından yerelde ikinci kez çalıştı. İki tekrarın davranış satırları süreler dışında eşleşti. Aynı tohumlar bağımsız ek öğrenci sayılmadı. Donanım AMD EPYC 9V74, GCC 14.2, standart -O3. Defter uzak Colab oturumunda çalıştırılmadı.

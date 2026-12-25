# QHM TEST005 deney planı (REV1)

Bu plan ve kod, gerçek ağlarda yeni görevin hiçbir öğrenme sonucu görülmeden kilitlendi. Kural, hızlar ve ek yol ayrı tasarım kökenlerinde seçildi; ayrıntı MIMARI_KARARI.md içindedir.

## Sorular

1. Karar anına kadar ihtiyaç ve erken gözlem korunuyor mu?
2. Tek bir gecikmiş ve belirsiz sonuç, geçmişteki farklı kararlara öğrenme payı olarak dağıtılabiliyor mu?
3. Bu öğrenme stokları, yaşam süresini ve önceki becerileri nasıl etkiliyor?

## Başlangıç

TEST004 `47f6b905463d900c/K0001-8637a4e9` koşusunun on iki D ağı: üç köken x iki dünya x iki önceki sıra (S1, S2). Üç bağımsız köken sayılır. Her ağ önce TEST004 panelinde ölçülür; ağ bazında TEST004.json ile, toplamda 6 ara 147456/147456, 7 ara 24576/24576, 8 ara 24574/24576 ve eski görev 768/768 ile birebir tutmazsa koşu tanı bırakıp durur. İyileştirici sıfırdan başlar; TEST004'ün iyileştirici durumu taşınmaz.

## Görev

Geçit: ihtiyaç, **zemin**, ilk X/Y, 4-8 nötr işaret, son X/Y. Zemin, var olan dört nötr işaretten ilk ikisinden biridir; aynı işaretler sonra nötr olarak da gelir. Sözlük ve giriş boyutu değişmez.

- Zemin 0'da TEST004 kuralı geçerlidir, zemin 1'de kapılar yer değiştirir. Her gözlemde A ve B dünyalarının doğru kapısı terstir. İhtiyaç, zemin, ilk ve son işaretin dördü de gerekir; tek başına hiçbiri doğru kapıyı söylemez.
- Tek zemin işareti yeter: eski görevlerde ihtiyaçtan sonra hep X/Y gelir. Aynı dizinin iki farklı görev olmadığı ve bir denetçinin yalnız gözlemden doğru kapıyı bulduğu koşu başında sınanır.

Tur: aynı ihtiyaca yönelik üç geçit, üç karar, sonra tek sonuç. Doğru kapıda teslim olasılığı 0,8, ötekinde 0,2. En az iki teslim varsa ilgili stoka 2 eklenir; her tur 1 tüketilir. İki stok 5'ten başlar, üst sınır 10, sıfırda ölüm. Toplu teslim olasılığı 0, 1, 2, 3 doğru kapı için 0,104, 0,296, 0,704, 0,896'dır; hiçbir sonuç tekil kapıyı kesinleştirmez.

Öğrenciye görünen tek sonuç, tüketilen kaynağın stokundaki değişimdir (+1, 0, -1). Kullanılan sinyal: korunduysa +1, azaldıysa -1. Üst sınırda sıfır değişim başarıdır; başarısızlık her zaman -1 verir. Tur bitmeden stok, ölüm veya teslim açılmaz; tur içinde ağırlık değişmez. Ölümde stoklar 5'e döner, bekleyen iz kalmaz, ağırlıklar kalır.

## Öğrenme kuralı

Tahmin: `sonuç = ortalama + Σ_j e_j · m_j · 0,3/6` (e_j: yapılan eylem ±1, m_j: ağın karar farkı). Hata, tek sonuç ile bu toplam arasındaki farktır ve üç karara, her birinin kendi türeviyle geri verilir. Karardan sonuca geçen her adımda izin ağırlığı 0,98 ile çarpılır. Sonraki geçitlerin işaretleri de zaman sayılır. Bu dağıtım elle tasarlanmıştır; ağ sorumlu kararı kendiliğinden keşfetmez.

Politika: karar farkının işareti; %10 olasılıkla rastgele kapı. Kural eylemin değerini tahmin ettiği için önem ağırlığı gerekmez; doymuş olasılıkların türevi sorunu bu yüzden oluşmaz. Keşif, bütün kollarda aynı önceden üretilmiş sayılardan gelir.

16 koşut yaşam, 64 devre: 1024 tur, 3072 karar. Her devreden sonra 16 güncelleme: ilki yeni 16 turla, kalan 15'i kendi geçmiş turlarından 16'şar turla. Her güncellemede ayrıca 16 gerçek eski kayıt (8 TEST004, 4 TEST001, 4 TEST002) kendi kesin sonucuyla tekrar edilir. Adam: 194 sayı ve ek yol için 0,01, bütün ağ için 0,001; kırpma 1. Değerlendirilen ağ, ağırlıkların 0,99'luk yavaş ortalamasıdır. Türevler float32, ağırlık ve değerlendirme float64'tür.

## Kollar

| Kol | Öğrenen | Sonuç |
|---|---|---|
| A | yok | donmuş TEST004 D |
| I | 194 sayı | her seçimin kendi gürültülü teslimi, tur sonunda (bilgi kontrolü). G bununla özdeştir, ayrıca koşulmaz |
| **D** | 194 sayı | tek toplu stok sonucu |
| L | 194 sayı | D gibi, yalnız son kararın izi |
| F | 194 sayı | D gibi, sonuçlar aynı anda, aynı ihtiyaçtaki ve yakın stoktaki koşut yaşamlar arasında karıştırılır (çevrimiçi) |
| C | bütün ağ, 9780 sayı | tek toplu sonuç |
| H | eski yol donuk, 4 yeni birim, 388 sayı | tek toplu sonuç |

Bu kollar 12 başlangıcın hepsinde, iki yeni deneyim sırasıyla (Y1, Y2) koşar: 24 birim. H her durumda koşar; sonuca göre açılmaz.

Tanı kolları yalnız S1 ve Y1'de, altı ağda: DT (eski tekrar kapalı), D0 (geçmiş turların tekrarı yok), DZ (izler sonuçtan önce silinir), W2 ve W5 (sonuçtan önce 2 ve 5 boş adım), B5 (beş karar, en az üç teslim, 608 tur), DE ve LE (ters zemin yalnız ilk iki kararda görülür; bütün izler ve yalnız son iz).

## Veri bölmesi

TEST004'ün önek bölmesi: 128 eğitim, 32 geliştirme, 96 değerlendirme. Eğitim yalnız eğitim önekleri ve 4-6 aradır. Değerlendirme: 4 ara 96 önek, 6 ara önek başına 4 devam, 7 ve 8 ara TEST003 ve TEST004'te ölçülmemiş 128'er ara dizi; hepsi x 16 işaret birleşimi. Kısa (2-3 ara) diziler yalnız eski beceri ölçümünde kullanılır. Yaşam paneli 4 ve 6 aralı değerlendirme geçitlerindendir.

## Ölçüm

Ana ölçüm, yalnız ağırlık dosyaları ve ham işaretlerle açılan ayrı süreçten gelir. Öğrenme eğrisi 0, 32, 128, 256, 512, 1024 turda yalnız kayıt içindir. Yaşam: 128 bölüm, en çok 128 tur, eşlenmiş ihtiyaç, geçit ve rastgelelik; ölüm bölümü bitirir. Ayrıca beş kararlı yaşam, işaret çevirme çiftleri, sondalar, sabit akışta tek tek iz katkısı, tek seçimi çevirmenin etkisi, geri alma ve geri yükleme, eski görev, TEST004'ün 2-8 ara ve yaşam paneli.

## Karar kuralları

Ortalamalar 24 birim üzerindendir; köken tabloları ayrıca verilir. OLUMLU, OLUMSUZ, BELİRSİZ, GEÇERSİZ ayrı ayrı yazılır.

1. **Toplu sonuçtan öğrenme (D):** 6 arada ortalama doğruluk en az %75, A'dan en az 15 ve F'den en az 10 puan fazla. Eşikler tutar ama en az iki kökende, iki sıranın ikisinde de hem A hem F farkı artı değilse BELİRSİZ.
2. **Erken kararlara katkı:** yaşam panelinin ilk iki kararında D, L'den en az 5 puan iyi. Eşik tutar ama iki kökende tutarlı değilse BELİRSİZ. Karar kuralı konumdan bağımsız olduğundan L'nin başarısı mümkündür; asıl ayrım tanı koludur: ters zeminde DE, LE'den en az 10 puan iyi ve en az iki kökende artı.
3. **Yaşam (D, A):** ortalama fark en az 10 tur; bölüm düzeyinde %95 alt sınır artı değilse BELİRSİZ.
4. **Aktarım (D):** 7 ve 8 arada ayrı ayrı ortalama en az %70 ve A'dan en az 10 puan fazla.
5. **Koruma (D):** 24 birimin her birinde eski görev en az 60/64 ve TEST004'ün 4, 6, 7, 8 aralarında düşüş en çok 3 puan.
6. **Mimari:** C veya H, D'den ortalama en az 5 puan iyi ve üç kökende iki sırada da artıysa üstün. D ölçüt 1'i karşılıyorsa yeni mimari gerekmedi; karşılamıyor ve üstün bir kol karşılıyorsa gerekli.

Temiz açılış, geri alma, başlangıç eşitliği veya bütçe denetimi bozuksa GEÇERSİZ; eksik birim varsa BELİRSİZ. Hükümler birleştirilmez, sonuç görüldükten sonra değiştirilmez.

## Bütçe ve durma

Erken durma ve kontrol noktası seçimi yoktur. Kesilen koşu kaydedilmiş birimleri korur; yarım birim aynı tohumlarla baştan yapılır, bu yüzden yarım tur, iz veya iyileştirici durumu taşınmaz. GPU, Qwen ve dış servis kullanılmaz. Hiçbir ağ terfi ettirilmez.

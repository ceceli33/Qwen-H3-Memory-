# QHM TEST007 deney planı (REV2)

Arşivden dönen birim önceliklidir. İki yeni birim sığmazsa gölge iptal edilir. Altı birim sınırı geçilemez. REV1’den yalnız doğrulanan kur, uzun ve değişen akış sonuçları taşınabilir. Budamalar yeniden çalışır.

Bu plan, kod ve eşikler gerçek ağlarda (431, 719, 1013) TEST007'nin hiçbir öğrenme sonucu görülmeden kilitlendi. Bütün ayarlar ayrı tasarım kökenlerinde seçildi; elenenler MIMARI_KARARI.md içindedir. Gerçek kökenlerde yalnız iki şey önceden çalıştırıldı: kayıtlı TEST005/TEST006 sayılarının yeniden ölçülmesi ve TEST006 Z1'in sonucu zaten bilinen ilk 1024 turunun yeniden kurulması (altı öğrencide de bütün kararlar aynı çıktı).

## Sorular

1. Büyüyen ağ, uzun eğitimde baştan büyük ağa yetişiyor mu; eski becerilere maliyeti ne?
2. Yeni büyüme kuralı gerçek kapasite ihtiyacını gürültüden ayırıyor mu?
3. Eklenen birimler zarar vermeden kaldırılabiliyor mu; hangisinin kaldırıldığı önemli mi?
4. Çevre değişip geri dönünce eski ve yeni beceriler kalıyor mu?

Her alt soru ayrı hüküm alır. Hüküm sonuç görüldükten sonra değişmez.

## Başlangıçlar: hangi akış hangi kopyadan?

| Deney | Küme | Başlangıç | Akış |
|---|---|---|---|
| I. Uzun eğitim | A | TEST006 Z1 1024. tur adayları (S1/Y1, birinci sıra) | N, 1024. turdan 4096. tura |
| II, III | A (tarama) | TEST005 S1/Y1 C kopyaları | sıra 4 |
| II, III | B (doğrulama) | TEST005 S2/Y2 C kopyaları | sıra 5, bağımsız olaylar |

Her küme üç köken x iki dünya = altı öğrenci. A ve B aynı üç eğitim kökeninden gelir; bağımsız köken sayısı üçtür. Deney I'in doğrulama kümesi yoktur; TEST006 aday sayısı buna yetmez ve süre bütçesi aşılırdı.

**Devam biçimi.** Bütün ağ kolunun tam durumu TEST006 arşivindedir. Küçük, G ve baştan büyük kolların ilk 1024 turu aynı veri, rastgelelik ve kodla yeniden yaşanır. Üç kolda da bütün kararlar ve karar farkları kayıtla aynıysa ve ağırlık farkı en çok 1e-12 ise kesintisiz devam edilir; bayt eşitliği ayrıca yazılır. Altı öğrencinin birinde bile tutmazsa bütün kollar, bütün öğrencilerde, kayıtlı ağırlıktan başlar: iyileştirici, yeni tur bankası, ortalama sonuç ve stok sıfırdan. Bu durumda sonuç "ağırlıktan devam" diye yazılır.

## Çevre

O ve N TEST006 ile aynıdır: üç kararın tek gürültülü sonucu, stok üst sınırı ve ölüm fiziği değişmez. Gürültülü O'da yalnız teslim olasılığı 0,8/0,2 yerine 0,65/0,35'tir. Akışlar: O 1024; gürültülü O 1024; O 256 > N 1024 > O 1024 > N 1024. Zorlaşan O > N akışı, dönüşlü akışın ilk iki bölümüdür ve N1 sonunda ayrıca ölçülür. Evre adı, değişim zamanı, dünya, gürültü düzeyi veya doğru kapı öğrenciye verilmez.

Kapalı ölçüm TEST006 panelleridir: N ve O 4, 6, 7, 8 ara; TEST001; TEST004; N ve O yaşamı (128 bölüm, en çok 128 tur). Büyüme, budama ve geri alma yalnız yaşanan turları ve eski payı görür.

## Ortak öğrenme kuralı

TEST006 kuralı değişmez: 16 koşut yaşam, devre başına 16 güncelleme, her güncellemede 16 yeni tur (banka 64) ve 8 eski kayıt (96), Adam (yol 0,01; bütün ağ 0,0015), değerlendirmede 0,99'luk yavaş ortalama. Eski hedef, öğrencinin başlangıç kopyasındaki karar farkıdır; bir defa yazılır.

## II. Büyüme ve budama

Düzeltici yol `a = tanh(hK + c)`, `h ← h + a·Yd`. 2 birim 194, 6 birim 582 öğrenen sayı; bütün ağ 9780. Sınır 2-6 birim.

- **KUCUK**, **BASTAN**, **G** (TEST006: birikmiş hata > 1,5), **HEPSI** (bütün ağ).
- **Y**, yeni kural. Son 8-16 devrede ortalama hata² ≥ 0,9 ve bağlam düzensizliği U ≥ 2 ise iki birimlik gölge başlar. `U = (gᵀ(XᵀX)⁺g / s² - k) / √(2k)`; X turda her gözlenen bağlamdan kaç karar verildiği (ortalanmış), `g = Xᵀ(y - ȳ)`, y turun tek sonucu. Gölge aynı bankadan öğrenir ve karar vermez. Sonraki gerçek turların sonucunu, onlar eğitime girmeden, ne kadar daha iyi öngördüğü toplanır: `T = Σ d·h / √Σ (d·h)²` (d gölgenin katkısı, h kalan hata). En az 6 devrede T ≥ 0,7 olursa birimler açılır; 16 devrede olmazsa gölge bırakılır. Açılışta çıkış sıfırdır, gölge çıkışı 8 devrede eklenir. Açılmalar arası en az 256 tur.
- **YS**: aynı tetik, gölgesiz. Gölgenin yararını ayırır.
- **YB**: Y + budama. Kararların %6'sından azını değiştiren ek birimin çıkışı her güncellemede 0,004 küçültülür. 256 turdan yaşlı birimler 64 turda bir tek tek susturulup son 256 turda ölçülür. Silme koşulu: değişen karar ≤ %2, 96 eski kayıtta dönen karar ≤ %1,5, düşük stokta ve her bağlamda ayrı ayrı ≤ %6. Bir defada tek birim; iki değişiklik arası en az 128 tur. Silme gerçek yeniden boyutlandırmadır; tam kopya arşive girer ve geri takınca ağın aynı olduğu o anda sınanır. En çok 4 arşiv kaydı. Arşivdeki birim karar vermeden izlenir; kanıtı ≥ 1,5 olursa aynı kimlikle döner. Kimlik yeniden kullanılmaz.
- **YR** (yalnız A): YB'nin ilk silmesinden hemen önceki tam kopyadan ayrılır; YB'nin silme turlarında rastgele bir ek birim çıkarır. Aynı anda bütün kardeş silmeler dışarıdan ölçülür; seçime girmez.
- Baştan büyük + budama (yalnız A, değişmeyen O).

Gölge, denetim ve yedek hesabı bütçede ayrı yazılır.

## III. Kalıcı öğrenme

Hepsi bütün ağı günceller; toplam bellek 160 tur yeri, toplam sunum 24.

- **HEPSI** (ana): 96 eski kaydın hepsi O ve daha eski becerilerdendir; N'ye ayrılmış kalıcı yer yoktur.
- **PAY**: aynı 96 yerin 32'si (TEST005 turlarından) olumlu sonuç alan yeni turlara verilir. Hedef o andaki kendi karar farkıdır ve bir defa yazılır. Toplam yer ve sunum değişmez.
- **SONUC** (A): aynı kayıtlar, hedef yazılı gürültülü sonuç. **KAPALI** (A): eski tekrar yok; 160 yeni tur, 24 sunum.
- Her geçişte ilk ölçüm güncellemesizdir; sonra 32, 64, 128, 256, 512, 1024. tur. İkinci N geçişinde (A) banka açık, banka boş ve yalnız ağırlık dosyasından kurulan yeni öğrenci ayrı izlenir (son ikisi 256 tur). Ağırlık dosyasının kararları ayrıca yeni bir süreçte denetlenir.
- Yanlış alışkanlık: başta O'da doğru ve yanlış olan kararların ne kadarının sürdüğü ayrı sayılır.

## Karar kuralları

- **Yetişme.** 4096. turda N 6 arada G - BASTAN ≥ -2 puan ve yaşamda ≥ -5 tur değilse olumsuz. Sağlanır ve %95 aralıkların alt uçları da bu sınırların üstündeyse olumlu; aralık genişse belirsiz.
- **Seçici büyüme.** Değişmeyen O'da (ve ayrıca gürültülü O'da) birim açan öğrenci sayısı G'den az değilse olumsuz. Azsa ve N1 sonunda Y - G ≥ -2 puan iki kümede de sağlanırsa olumlu, birinde sağlanırsa belirsiz. İki kural da hiç açmazsa belirsiz.
- **Budama.** Etkin birim x tur ≤ Y'nin %85'i; N1, N2'de N ve O2'de O kaybı ≤ 2 puan; N2 ve O2'de yaşam kaybı ≤ 5 tur. İki kümede de sağlanırsa olumlu, birinde belirsiz, hiçbirinde olumsuz. Hiç silme olmazsa "güvenle silinecek birim bulunmadı" yazılır.
- **Seçim üstünlüğü.** N2'de YB - YR ≥ 2 puan ve kökenlerin en az ikisinde artı değilse "üstünlük gösterilmedi".
- **Koruma.** O: N1 sonunda, başlangıca göre; N: O2 sonunda, N1 sonuna göre. Güncellemesiz kayıp ≤ 3 puan ve ≤ 5 tur, TEST001 her öğrencide ≥ 60/64. Kümeler budamadaki gibi birleşir. HEPSI ve PAY ayrı.
- **Hedef.** N2'de O 6 arada HEPSI - SONUC ≥ 3 puan ve kökenlerin en az ikisinde artı.
- **Bölüşen pay.** O2'de N 6 arada PAY - HEPSI ≥ 3 puan ve PAY'da O koruması; iki küme kuralı.

Aralıklar altı öğrenci arasındaki değişkenlikten t dağılımıyla hesaplanır; aynı öğrencinin kararları bağımsız tekrar sayılmaz. Temiz süreçteki kararlar, ilk devre eşitliği, silme-geri takma eşitliği veya TEST006 başlangıç sayıları tutmazsa hükümler geçersizdir.

## Koşmadan bilinen beklenti

Tasarım ağlarında budama hedefi tutmadı (birim x tur yaklaşık %7 azaldı) ve gölgenin ek yararı görülmedi. Eşikler buna göre yumuşatılmadı; olumsuz sonuç geçerli bir sonuçtur.

## Bütçe

Yalnız CPU. TEST006 Colab'da 2303 saniye sürmüştü. Hedef 30-45 dakika. Bütçe için küçültülen yardımcı kollar: KUCUK ve YS yalnız O1 ve N1'de yaşar; YR, SONUC, KAPALI, banka durumu ve BASTANB yalnız A kümesindedir. Qwen çağrılmaz.

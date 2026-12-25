# QHM TEST006 deney planı (REV1)

Bu plan, kod ve eşikler gerçek ağlarda yeni çevrenin hiçbir öğrenme sonucu görülmeden kilitlendi. Kurallar, hızlar ve ayarlar 12 ayrı tasarım kökeninin 24 ağında seçildi; ayrıntı ve elenenler MIMARI_KARARI.md içindedir.

## Dört soru, dört ayrı hüküm

1. Ajan hangi deneyimlerini saklayacağını kendi sonraki sonuçlarından öğrenebilir mi?
2. Yeni bağlantı yararlı mı ve ağ zamanını kendi sinyalinden belirleyebilir mi?
3. Yeni çevreyi öğrenirken önceki yaşam becerileri korunuyor mu?
4. Donmuş Qwen'in olay sinyali, eşit koşullarda anı seçimini iyileştirip öğrenmeyi hızlandırıyor mu?

Hükümler tek bir sonuçta toplanmaz ve sonuç görüldükten sonra değiştirilmez.

## Başlangıç

TEST005 `e9a9cfa45739e923/K0001-3293dc20`. Ana aile C (bütün ağın öğrendiği kopya, 9780 sayı). Koşu başında 24 C ve 24 D ağı kendi TEST005 panellerinde yeniden ölçülür; yeni görev, eski görevler ve yaşam turları TEST005.json ile birebir tutmazsa koşu durur. Test skoruna göre öğrenci seçilmez. D ailesi yalnız ayrı bir karşılaştırmada kullanılır: eğitim geçmişi farklıdır.

| Küme | Başlangıç | Yeni deneyim sırası | Amaç |
|---|---|---|---|
| Z1, Z2 | S1/Y1 | 1 ve 2 | tarama |
| Z3 | S2/Y2 | 3 | doğrulama |

Her kümede üç köken x iki dünya = altı öğrenci. En iyi rakip yalnız taramada seçilir ve doğrulamada aynı rakiple karşılaştırılır.

## Çevre

O, TEST005 çevresidir ve değişmez: ihtiyaç, zemin, ilk X/Y, 4-8 nötr işaret, son X/Y. N'de zemin iki kez gözlenir: ihtiyaç, zemin, zemin, ilk X/Y, 4-8 nötr, son X/Y. İki zemin gözlemi aynıysa kapılar TEST004 düzenindedir; zemin değişmişse kapılar yer değiştirir. Sözlük aynıdır; görev, evre veya dünya kimliği verilmez. Bir dizi iki farklı hedef alamaz. İhtiyaç, iki zemin, ilk ve son işaret tek tek %50 verir; eski kural ne ilk ne ikinci zeminle yeter.

Stok, üç kararın tek gürültülü sonucu, üst sınır ve ölüm fiziği TEST005'tekiyle aynıdır (stok 5, üst 10, teslim 0,8/0,2, çoğunluk +2, tüketim 1). Üst sınırdaki sıfır değişim başarıdır.

Eğitim: yalnız 128 eğitim öneki, 4 ve 6 ara. Ölçüm: 96 kapalı önek; 4 ara hepsi, 6 ara önek başına 2 devam, 7 ve 8 ara önceki testlerde ölçülmemiş 96'şar ara dizi; hepsi x 32 işaret birleşimi. Aynı öneğin bütün zeminleri, ihtiyaçları ve karşıt eşleri aynı bölümdedir. Yaşam: 128 bölüm, en çok 128 tur, eşlenmiş rastgelelik. Değerlendirmede keşif, öğrenme ve ödül kapalıdır.

## Ortak öğrenme kuralı

16 koşut yaşam x 64 devre = 1024 tur, 3072 karar. Tur içinde ağırlık değişmez. Devre bitince her tamamlanmış tur sırayla bir güncelleme alır: mevcut tur bir kez, bankadan tekdüze 15 eski tur, ayrıca eski paydan 8 tur. Sonra o turun yazma kararı verilir. Toplam 1024 güncelleme, 16.384 yeni tur sunumu, 8192 eski sunum. Banka boşken mevcut tur tekrarlanır. Toplam yerine ortalama türev kullanılır.

Sonuçtan pay, TEST005 kuralıdır: `sonuç = ortalama + Σ e_j·m_j·0,3/6`, iz 0,98^adım. Adam hızı bütün ağda 0,0015, küçük yolda 0,01; değerlendirilen ağ 0,99'luk yavaş ortalamadır.

**Eski pay:** öğrencinin kendi TEST005 yaşamından 64 tur; TEST004'ten 16, TEST001 ve TEST002'den 8'er üçlü paket. Hepsi doğrulanmış eğitim kayıtlarıdır; yeni toplanan deneyim yoktur. Hedef, öğrencinin TEST006 başındaki kendi karar farkıdır: `(m - m0)²`, ağırlık 8.

## I. Neyi saklamalı?

Kapasite 64 tur; bütün bankalardan tekdüze okunur, yalnız yazma/çıkarma kararı değişir.

- R0: bankasız, tek sunum. R1 (Z1): yalnız mevcut tur, 16 sunum (ortalama türev R0 ile aynıdır; yeni bilgi taşımaz).
- FIFO: son 64 tur. R: eşit olasılıklı rezervuar. TAM: 1024 turun hepsi (Z1).
- P (sabit kural): `sunum/15 + 0,5·|güncel hata|` en büyük olan kayıt çıkar.
- M (öğrenen seçici): kayıt değeri `v = w·φ - ρ·sunum/15`; çıkacak kayıt `exp(-3·v)` ile örneklenir (keşif). φ: yazılırkenki |hata|, sonuç, sonuç x beklenti, düşük stok, ihtiyaç, yaş, sunum sayısı, güncel |hata|, benzer bağlam yoğunluğu, ortalama |karar farkı|.
  - Fayda: r devresinde sunulan i kaydının son kat türevi g_i ile, r+1 devresinin 16 gerçek turunun eylem-sonuç kanıtı `Σ (y - ȳ) e h` arasındaki iç çarpım. Turlar eğitime girmeden ölçülür. Fayda devre içinde merkezlenir, değişken ölçekle bölünür ve ±4'te kesilir.
  - w: bu faydayı öngören ridge regresyonu (0,05), unutma yok, başlangıç 0.
  - ρ: başlangıç 0, `ρ ← kes(ρ + taze hata - banka hatası, 0, 8)`. Ezber arttıkça çok sunulmuş kayıt daha kolay çıkar.
- M0: aynı hesap, w ve ρ hep 0; her kaydın çıkma olasılığı eşittir.

Ek kontroller: kapasite 16 ve 256 (FIFO ve M, her kökenden bir ağ, Z1); FIFO kolunun yaşadığı aynı karar ve sonuçlarda yalnız tutmanın değiştiği çevrimdışı eş (P, M, M0; Z1). Saklanmayan turun kopyası tutulmaz. Kapalı panel, tekil teslim ve doğru kapı seçiciye girmez.

## II. Ne zaman bağlanmalı?

Sorun: TEST005 C kopyasında yalnız K, c, Yd (194 sayı) güncellenince yeni zemin ilişkisi zayıf öğreniliyor. Bütün kollar aynı kopya, FIFO bankası ve hızla başlar.

- Sabit küçük: 194 sayı. Baştan açık: 4 ek birim (toplam 582 sayı).
- G: her devrede `b ← max(0, b + ortalama taze hata² - 0,9)`; b > 1,5 olunca iki birim gerçekten ayrılır (giriş küçük rastgele, çıkış 0) ve b sıfırlanır. En çok iki kez. 1 değeri, sonucu hiç bilmemeye karşılıktır. Eşik elle konmuştur.
- Rastgele zaman: G ile aynı sayıda birim, G'den bağımsız çekilen turlarda. G'nin kaydı yalnız sayı eşlemek için kullanılır.
- Bütün ağ: I. modülün FIFO kolu.
- Değişmeyen çevre: G, O'da 1024 tur daha yaşar; gereksiz açılma sayılır (Z1).

Birimler kesilir, geri takılır ve ilk yola dönülür. Tetiklenmezse zorla açılmaz.

## III. Uyum ve unutma

Akışlar O → N → O ve O → N → N; ikinci evre 256 tur. Dönüşte önce hiç güncelleme yapılmadan ölçülür, sonra 0, 32, 64, 128, 256 turda. Toplam bellek her kolda 160 tur yeri, toplam sunum 24:

- Sabit pay: 64 yeni + 96 eski (I. modülün FIFO kolu). Eski tekrar kapalı: 160 yeni.
- Öğrenen tek banka (KARMA): 160 yer başta 96 eski kayıtla açılır; M'nin seçicisi neyin çıkacağına karar verir. Eski/yeni bilgisi verilmez. KARMA0: seçici öğrenmesi kapalı eş (Z1).
- SONUC: sabit pay, aynı kayıtlar, hedef yazılı sonuç (Z1).
- Banka durumu: açık; silinmiş (ağırlık ve iyileştirici sürer); yalnız ağırlık dosyasından açılmış. Son ikisi yalnız Z1'de.

Sıfır noktası her öğrencinin kendi TEST005 durumudur. Her aşamada TEST001 64 karar, TEST004 2-8 ara, TEST005 paneli ve yaşamı, N paneli ve yaşamı ölçülür.

## IV. Qwen yalnız yazma seçicisinde

TEST001'in arşivlenmiş `t8` tablosu (48 satır x 8). Satır: net stok değişimi (arttı, azaldı, sabit) x kalıp x kaynak (su, tahıl); 24 satır kullanılır. Kalıp dünyadan, kapıdan ve sonuçtan bağımsız çekilir. Kod, tur sonuçlandıktan sonra yalnız seçicinin φ'sine 8 sayı olarak eklenir; öğrencinin girdisine, kaybına, eylemine veya bağlantı tetiğine girmez. Satırlar kaynak kimliğini ve sonucu taşır; tablo bu bilginin sabit bir dönüşümüdür.

M: kod sıfır. Q: gerçek satır. QK: sabit satır karışımı. QZ: her tur, olaydan bağımsız bir satır. K: aynı olay satırına sabit rastgele kod, satır normları eş. S: kaynak, değişim yönü, stok düzeyi gibi 8 basit özellik. Boyut, seçici ve bütçe aynıdır. QK ve QZ yalnız Z1'dedir. Arşiv eksikse Q ailesi ölçülmez ve hüküm BELİRSİZ yazılır.

## Karar kuralları

Tarama ve doğrulama ayrı ayrı sınanır: ikisi de geçerse OLUMLU, ikisi de geçmezse OLUMSUZ, biri geçerse BELİRSİZ. Temiz açılış, başlangıç eşliği, geri alma veya Qwen kapalı eşdeğerliği bozuksa GEÇERSİZ.

1. **Anı:** M, taramada 6 arada en iyi olan R/FIFO/P/M0'a göre 6 arada en az 5 puan veya yaşamda en az 8 tur kazanır; en az iki kökende artı; öteki ölçünün %95 aralığı bütünüyle eksi değildir.
2. **Bağlantı:** G, sabit küçükten en az 5 puan iyi ve iki kökende artı. Ayrı hükümler: gereksinim (baştan açık - küçük ≥ 5), zamanlama (G - rastgele zaman ≥ 5 ve G en çok 2 puan geride), verimlilik (G baştan açıktan en çok 2 puan geride ve daha az birim x tur; gereksinim olumlu değilse BELİRSİZ).
3. **Uyum:** N'de donmuşa göre en az 15 puan ve 10 tur; O'da 4 ve 6 arada ortalama en çok 3 puan, yaşamda 5 tur kayıp; başta 64/64 olan TEST001 görevi her öğrencide en az 60/64. Öğrenci bazında ihlaller tek tek yazılır. Ayrı hükümler: 7 ve 8 ara (ikisi de ≥ 10 puan), O'da 256 turdan sonra N kaybı ≤ 3 puan.
4. **Qwen:** ilk 512 turun normalize 6 ara eğri alanında Q, hem K'yi hem S'yi en az 3 puan geçer ve iki kökende artıdır; ayrıca QK ve QZ'den iki kökende artı ayrılır. Ayrılmazsa BELİRSİZ.

Eğri 0, 32, 64, 128, 256, 512, 1024 turda ölçülür. %95 aralıkları önek veya yaşam bölümü yeniden örneklemesidir; üç köken ayrı tabloda verilir.

## Bütçe ve durma

Erken durma ve kontrol noktası seçimi yoktur. Kesilen koşu bitmiş aşamaları korur; yarım aşama aynı tohumlarla baştan yapılır. Uyum aşaması, anı aşamasının bütün öğrenci durumunu (ağırlık, iyileştirici, banka, eski pay, seçici, stok, izler, RNG) kayıttan devralır. GPU, model indirme ve dış servis yoktur. Hiçbir ağ terfi ettirilmez.

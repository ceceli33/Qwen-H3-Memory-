# QHM TEST008 deney planı ve karar sözleşmesi (REV1)

Kod, akışlar, ayarlar ve eşikler gerçek ağlarda (431, 719, 1013) hiçbir aday kolun sonucu görülmeden kilitlendi. Adaylar 12 ayrı tasarım kökeninin 24 ağında seçildi (MIMARI_GEREKCELER.md). Gerçek kökenlerde önceden yalnız şunlar çalıştırıldı: kayıtlı HEPSI kolunun yeniden kurulması ve teşhisi, 431-A'da neden ve dönüş dalları, TEST007'nin 431-B budama kolu. Aday kollar gerçek ağlarda yalnız küçük ölçekte, sonucu gösterilmeden, çalışıyor mu diye denendi. Bunların hiçbiri aday veya eşik seçiminde kullanılmadı.

## Soru

Öğrenci N'yi öğrendikten sonra eski dünyası O'ya dönünce N becerisini neden kaybediyor? Aynı 96 kayıt ve aynı güncelleme sayısıyla N, kendi deneyiminden kalıcılaşabilir mi? Kanıt, N'ye dönüşün ilk anında, yeniden eğitim olmadan alınır. Yeniden öğrenme hızı ayrı sonuçtur.

## Aşama 1: öğrenmesiz teşhis (6 öğrenci x TEST007'nin A ve B kümeleri)

HEPSI'nin N1 ve O2 tam durumları deterministik yeniden kurulur. Bütün kararlar, N1 ağırlıkları (fark en çok 1e-12) ve O1, N1, O2 panellerinin ham sayıları arşivle aynı olmazsa koşu durur. Float32 iç hesap ile float64 temiz okuyucu arasında yalnız kararların işareti karşılaştırılır; işaret değişirse koşu geçersizdir.

Sonra: doğru-yanlış geçişleri, güven, katman değiştirme (iki yönde, kendine takma kontrolüyle), N1-O2 ara ağları, hızlı ağırlık, durum sıfırlama, 0-1024. turda ilk bozulma ve O ile N'nin gözlemden ayrılıp ayrılmadığı.

## Aşama 2: aynı N1 tam durumundan dallar (A kümesi)

Adım atılmayan kopya, HEPSI, yalnız taze, yalnız eski, sıfır gradyan (moment sürer), moment sıfır, banka boş, yarım hız: 1024 tur canlı. HEPSI, yalnız taze ve yalnız eski ayrıca HEPSI'nin yaşadığı kararlarla çevrimdışı. İlk 64 güncellemede gradyan boyları, açı ve kırpma ölçülür. Kayıp ölçeği: her sunum 1/16; taze pay 16, eski pay 8 sunum; toplam türev boyu 1'e kırpılır.

İkincil (dönüş): O2 durumundan N'ye, banka ve iyileştirici bağımsız açık/kapalı, 0-256 tur. Banka boşken kapasite 64, sunum 16+8, eski pay, stok ve rastgelelik değişmez.

## Aşama 3: adaylar

Rakip açıklamalar: (1) eski payda N'yi temsil eden kayıt yok; (2) taze O gürültüsü ve moment, sabit hızla ağırlığı sürüklüyor; (3) O ve N aynı gözlemde çelişiyor; (4) kapasite yetmiyor. En basit çözüm: aynı yerlerde rastgele akış örneklemesi.

- **RES (kontrol).** 96 yerin TEST005 turlarına ait 64'ü, yaşanan bütün turlardan rastgele örneklenir. Hedef yazıldığı andaki kendi karar farkıdır. Eski görevlerin 32 kaydı (TEST001, 002, 004) değişmez.
- **OLG (aday 1).** Yalnız olumlu sonuç almış turlar örneklenir. Hedef 512 tur boyunca öğrencinin güncel karar farkını izler, sonra donar.
- **OLGP (aday 2).** OLG + adım büyüklüğü x kırp((h - 0,6) / 0,4; 0,1; 1). h, taze turların eğitim öncesi hatasının 0,9'luk ortalamasıdır.
- **Ayırma kolları (aday değildir):** SAB (OLG + sabit yarım hız), TERS (OLGP, kaydırılmış hedefler), P (yalnız hataya bağlı hız).

Dünya, evre, geçiş zamanı, sayaç, tohum, doğru kapı veya panel sonucu hiçbir kurala girmez.

**Akışlar.** Hepsi yeni olay sırasıdır. T (tarama): S1/Y1 kopyaları, 256-1024-1024-1024. D1 (doğrulama): S2/Y2 kopyaları, aynı uzunluklar. D2 (doğrulama): S1/Y1 kopyaları, rastgele geçiş zamanları. Köken sayısı üçtür; yeni akış yeni köken değildir. Ölçüm 6 arada yeni saklı dizilerle ve yeni yaşam tohumlarıyla yapılır; 4, 7, 8 ara ve eski görevler TEST007 panelidir.

**Seçim.** Taramada iki aday da bütün kapılardan geçerse, O2'deki N farkı 1 puandan azsa OLG, değilse OLGP seçilir. Biri geçerse o seçilir. Hiçbiri geçmezse O2'de N'si yüksek olan yine gözlenir ama hüküm OLUMSUZ kalır (ağır zarar varsa DURDUR). D1 ve D2'de yalnız HEPSI, RES ve seçilen aday koşar.

## Kapılar (altı öğrencinin ortalaması, yüzde puan, yalnız ağırlıkla)

1. N6(O2) - N6(N1) ≥ -3.
2. Bu değişim HEPSI'ninkinden en az 3 puan iyi.
3. O2 sonunda N6, HEPSI'den en az 3 puan yüksek.
4. N1 sonunda N6, HEPSI'den en çok 2 puan geri.
5. N1 ve O2 sonunda O6, D0'dan en çok 3 puan geri.
6. N1 ve O2 sonunda O6, HEPSI'den en çok 3 puan geri.
7. N1 ve O2 sonunda iki dünyada yaşam, HEPSI'den en çok 5 tur geri.
8. TEST001 her öğrencide, N1, O2 ve N2 sonunda en az 60/64.

TEST004 ve düşük stok ayrıca bildirilir.

## Hüküm sırası

- **GEÇERSİZ:** eksik aşama veya tutmayan bütünlük denetimi.
- **DURDUR:** seçilen aday herhangi bir akışta 5, 7 veya 8. kapıyı geçemezse (eski becerinin, yaşamın veya TEST001'in gerçek kaybı: ağır zarar). 6. kapı yalnız göreli bir geri kalmadır.
- **OLUMSUZ:** taramada geçemezse.
- **ADAY:** taramada geçer, D1'de geçemezse.
- **BELİRSİZ:** D1'de geçer ama yön kararsızsa. Yön kararlı sayılır: D1'de üç kökenin üçünde de O2 farkı ve kayıp farkı artı; D2'de iki fark da artı.
- **DESTEKLENDİ:** hepsi.

Köken çıkarma, en kötü öğrenci ve aralıklar bildirilir, hükmü değiştirmez. Üç kökenle hassas güven iddiası kurulmaz.

## Dört araştırma yönü

1. Dinamik hafıza: uygulandı (RES, OLG).
2. Uyku: ertelendi. Tasarım ağlarında 256 turda bir 128 ek iç güncelleme O2'de N'ye katkı vermedi (75,8'e karşı 75,9); aynı eki dağıtmak da vermedi (75,0).
3. Bağlam ayrımı: ayrı yol kurulmadı. O ve N üçüncü işarette gözlemden ayrılıyor ve iki beceri tek ağırlık kümesinde birlikte durabiliyor.
4. Gecikmeli budama: bu koşuda silme yok. TEST007 kayıtları ve kapasite hatası sınamayla incelendi.

## Süre

Hedef 30-45 dakika. Başta kısa pilot süreyi kestirir. Kestirim 50 dakikayı aşarsa önce ayırma kolları, sonra dönüş dalı ertelenir; karar koşuya mühürlenir ve raporda yazılır. Doğrulama küçültülmez.

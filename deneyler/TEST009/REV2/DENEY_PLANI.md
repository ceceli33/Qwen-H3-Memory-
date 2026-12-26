# QHM TEST009 deney planı ve karar sözleşmesi (REV1)

Kod, akışlar, ayarlar, eşikler ve sınanacak aday, resmî kökenlerde (431, 719, 1013) ve yeni kökenlerde (2203, 2411, 2633) hiçbir aday sonucu görülmeden kilitlendi. Aday 12 tasarım kökeninin 24 ağında seçildi; sonradan 6 ayrı kökenin 12 ağında ve üç prova kökeninde sınandı. Resmî kökenlerde önceden yalnız TEST008'in kayıtlı durumları okundu ve Faz 0 teşhisi denendi; bunlar aday veya eşik seçiminde kullanılmadı. Doğrulama akışlarının olay sıraları (51, 52, 53) hiçbir provada çalıştırılmadı.

## Soru

Öğrenci ne zaman, nerede ve ne kadar değişeceğine kendi deneyiminin hangi bilgisiyle karar verebilir? Üç şey birlikte istenir: yeni ilişkiyi ilk karşılaşmada güçlü öğrenmek, bilinen ortamda gereksiz yere bozulmamak, gerçekten yeni kural gelince yeniden öğrenebilmek.

## Kilitli aday: KAPI

Son 128 turun (8 devre, en az 4) her kararı i için a_i = seçilen yön x (tek sonuç - sonuç ortalaması) x gecikme izi. Üç karar tek sonucu paylaşır; aynı turun kararları birbirine kanıt sayılmaz. Kararlar, ağın son iç durumunun benzerliğiyle tartılır: K_ij = exp(-10 (1 - cos)). z_i = -sign(m_i) sum_j K_ij a_j / sqrt(sum_j K_ij^2 a_j^2). Kanıt = ortalama(max(z_i, 0)^2). Yani: benzer durumda yaşananlar şimdiki kararın tersini mi destekliyor?

- Kanıt 0,85'e ulaşınca öğrenme açılır; HEPSI'nin aynısı uygulanır. Son yeterli kanıttan 768 tur sonra kapanır.
- Kapanınca hızlı ağırlık bırakılır, kalıcı ağırlık okunur, iyileştirici sıfırlanır. Kapalıyken ileri, geri, moment ve ortalama hesabı yapılmaz.
- Karar bütün devre bittikten sonra verilir ve bir sonraki devrede geçerlidir. Tohum, dünya, evre, geçiş takvimi, mutlak zaman, doğru kapı veya panel sonucu kullanılmaz.

Durum: başlangıçta kapalı. Aynı 96 kayıt (64 yakın tur, 96 yerlik eski pay TEST006-008 ile aynıdır).

## Kilitlemeden önce bilinenler

36 tasarım ağında KAPI - HEPSI ortalaması: N1 -0,7, O2 sonu +6,1 puan; KAPI'nın kendi kaybı -0,9. Tek öğrencinin sonucu 10 puandan fazla oynar. Altı öğrencilik uçtan uca provada (102, 107, 113) aynı aday bütün kapılardan geçemedi: D1'de kayıp -5,6 ve yaşam farkı -6,0 tur, D2'de N1 farkı -4,3. Yani resmî koşunun olumsuz çıkması gerçek bir olasılıktır. Kapılar ve ayarlar bu provadan sonra değiştirilmedi.

Açılıştan sonra kapıyı iyileştirmek için denenen iki ek kural seçilmedi. Deneme aşaması (kalıcı ağırlık, geçici öğrenen kararlarda daha iyi çıkana kadar donuk) gürültüde açılmaları reddetti ama N1'i 2,5-10 puan geriletti. Soğuyarak kapanma ilk 12 ağda iyi, sonraki 24 ağda KAPI'dan kötüydü.

## Aşamalar

1. **Doğrulama (kilitli).** D1: S2/Y2 kopyaları, 256-1024-1024-1024 tur. D2: S1/Y1 kopyaları, rastgele geçiş zamanları. Sıra O1, N1, O2, N2; TEST008'deki tanımın aynısı. Kollar: HEPSI, OLG (TEST008 adayı), P (hataya bağlı hız, tasarımdaki en güçlü basit rakip), KAPI; D0 hiç öğrenmez. N1 sonundaki aynı tam durumdan ayrıca kural değişimi dallanır: gözlem aynı kalır, zemin işareti kapıyı etkilemez olur, bağlamların yarısında doğru kapı ters döner.
2. **Yeni kökenler.** Üç köken x iki dünya TEST001'den TEST005'e kadar baştan üretilir (Qwen seçimi yok) ve D1 düzeninde ayrı raporlanır.
3. **Faz 0.** TEST008'in kayıtlı N1 tam durumundan: tam dondurma, yalnız ortalama (analitik sonuçla karşılaştırılır), yalnız moment, ikisi; ayrıca gerçek eğitim, moment sıfır. 0, 1, 4, 16, 64, 256, 1024 güncellemede hızlı ve kalıcı ağırlık ayrı. Çekirdek tensör aileleri tek tek ve birlikte, iki yönde; özdeş takma, aynı sayıda rastgele koordinat, aynı boyda rastgele değişim, hareketin yarısı. Yalnız bir ailenin hareket ettiği 128 tur, hem HEPSI'nin aynı geçmişinde hem kapalı döngüde.
4. **Eş dünyalar.** HEPSI'nin aynı N1 durumundan 128-384 tur rastgele uzunlukta bilinen O, sonra 768 tur: aynı O; ödül olasılığı 0,65/0,35; olayların çoğu tek zemin ve kısa araya kaymış aynı kural; değişmiş kural. Uzun geçişsiz kontrol ayrıca. Kollar: HEPSI, P, HATA, KAPI, RAST, YARIM. Dış tanı: iki açıklamayı bilen ideal gözlemcinin 20'ye 1 emin olduğu tur.
5. **Dört yönün eşleri (D1 akışı, O2 sonuna kadar).** I: SEC (Adam adımı, onaylanmış kararların karar farkına duyarlılıkla frenlenir), SECONCE (fren gradyana), ESNORM (aynı adım boyu, tek hız), SECRAST (aynı frenler rastgele bağlantıda), CEKDON (çekirdek hep donuk). II: IKI (geçici iz f, kalıcı k; okuma k+f; aynı yönde yinelenen değişim kalıcıya devredilir), IKIDUZ (koşulsuz devir), IKIKAPALI (devir yok). III: KARIS (durum-sonuç bağı karıştırılmış kanıt), RAST (aynı öğrencide aynı sayıda güncelleme, rastgele devrede), HATA (kapı ham hatayla), YARIM. Melez: KAPI + SEC.
6. **Yeni çekirdek (IV).** Bir kez yazılan mandallar (MIMARI_DENKLEMLER.md). Mandal ve rastgele başlayan GRU, aynı kökenin D0 kararlarından aynı dizilerle, 3000'er güncellemeyle hazırlanır; doğru kapı verilmez. Sonra O1, N1, O2 ve kural değişimi. Doluluk çıkarma, bozma, sıfırlama, durum silme, geri takma.

Prototipler ve yeni çekirdek açıklayıcıdır; hükmü değiştiremez ve aday değiştirmez. Tasarımda elenenler: melez (N'yi yavaş öğrendi), ham hata kapısı (gürültüde hep açık), karışık kanıt, mandal + kapı (değişen kurala uyumu ve TEST001'i zayıf).

## Kapılar (altı öğrencinin ortalaması, yüzde puan, yalnız kalıcı ağırlıkla, ayrı süreçte)

1. N6(O2) - N6(N1) ≥ -3.
2. Bu değişim HEPSI'ninkinden en az 3 puan iyi.
3. O2 sonunda N6, HEPSI'den en az 3 puan yüksek.
4. N1 sonunda N6, HEPSI'den en çok 2 puan geri.
5. N1 ve O2 sonunda O6, D0'dan en çok 3 puan geri.
6. N1 ve O2 sonunda O6, HEPSI'den en çok 3 puan geri.
7. N1 ve O2 sonunda iki dünyada yaşam, HEPSI'den en çok 5 tur geri.
8. TEST001 her öğrencide, N1, O2 ve N2 sonunda en az 60/64.
9. Kural değişince ilk 256 turun ortalaması (16, 32, 64, 128, 256. tur) ve son doğruluk HEPSI'den en çok 3 puan geri. HEPSI'nin kendisi 5 puandan az öğreniyorsa sınama ayırt edici değildir; bu kapı BELİRSİZ sayılır ve geçilmiş olmaz.

TEST004 ve düşük stok ayrıca bildirilir.

## Hükümler (ayrı)

**Genel başarı**
- **GEÇERSİZ:** eksik aşama veya tutmayan bütünlük denetimi.
- **DURDUR:** aday D1 veya D2'de 5, 7 veya 8. kapıyı geçemezse (ciddi zarar).
- **DESTEKLENDİ:** D1 ve D2'nin ikisinde bütün kapılar geçer ve yön kararlıdır: D1'de üç kökenin üçünde O2 farkı ve kayıp farkı artı; D2'de iki fark da artı.
- **BELİRSİZ:** yalnız biri geçerse; ikisi geçip yön kararsızsa; ya da tek eksik uyum sınamasının ayırt edici olmamasıysa.
- **OLUMSUZ:** hiçbiri geçmezse.

**Mekanizma desteği.** Dört ölçüt: karışık kanıt N1'de en az 3 puan geri; rastgele zamanda aynı sayıda güncelleme N1'de en az 3 puan geri; açık kalma payı kural değişiminde gürültüdekinden en az 0,25 fazla; gürültüde ham hata kapısınınkinden en az 0,25 az. Dördü tutarsa DESTEKLENDİ, iki veya üçü tutarsa BELİRSİZ, değilse DESTEKLENMEDİ.

**Basit rakibe üstünlük.** O2 sonunda N6 iki akışta da P'den en az 1 puan yüksekse DESTEKLENDİ. Değilse üstünlük gösterilmemiştir.

**Hesap ekonomisi.** Güncelleme HEPSI'nin en çok %70'i ve eğitim işlemci süresi daha az.

**Yeni kökenler.** Aynı dokuz kapı; yalnız iki fark da artıysa BELİRSİZ. Genel hükmü değiştirmez, ayrı yazılır.

Köken çıkarma, en kötü öğrenci ve aralıklar bildirilir, hükmü değiştirmez. Üç kökenle kesin genelleme yapılmaz.

## Süre

Kısa bir pilot bütün süreyi kestirir. 50 dakika aşılacaksa ikincil aşamalar sırayla (yeni çekirdek, prototipler, Faz 0, eş dünyalar) altı yerine üç öğrenciyle koşulur. Doğrulama ve yeni köken örnekleri küçültülmez, hiçbir yön düşmez. Kesilen koşu aynı hücreyle kaldığı aşamadan sürer.

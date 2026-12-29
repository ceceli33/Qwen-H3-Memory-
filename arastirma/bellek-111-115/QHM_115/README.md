# QHM 115 · Hangi anı, ne zaman?

29 Aralık 2026 · CPU araştırma paketi. Bu çalışmada üç ayrı uzman yazılım ajanı önce depoları inceledi, sonra Bağlarca aktarımı, salt ağırlık ve kırmızı takım deneylerini yürüttü. Ana çalışma QHM 114'ün 3B komşuluklara dayalı ikili görevinden devam ediyor. Tam Qwen çıkarımı, kamera, mikrofon veya robot çalıştırılmadı.

**Karar.** QHM 113 karşılaştırma ölçütü olarak kalıyor. Öğrenilmiş arşiv 114'ün hızlı yanıtından daha fazla adresi baştan sona doğru korudu. 113'e kıyasla toplam tam başarı yükseldi. Bununla birlikte kopya baskısında ve kaydırmada geçiş koşulları karşılanmadı. Hiçbir özel öğrenci ağırlığı dağıtılmadı. Bu çıktı önceki deneylerin yerine geçmez.

## Paket haritası

- [Dört depodan getirilen bulgular ve ikinci plan](TARAMA.md)
- [Ana plan](ana/PLAN.md) · [Eğitim ve doğrulama](ana/EGITIM.json) · [Kilit](ana/KILIT.json) · [Sonuç](ana/SONUC.json)
- [Özgün Bağlarca kodu ve karşılaştırma](baglarca/paket/README.md) · [Dolu yuvada el değiştirme](baglarca/devrim/README.md) · [Duyuyla adreslenen QHM arşivi](ana/DUYU.json)
- [Sinir ağı ağırlıklarına gerçekten ne geçti?](gecmis/paket/README.md) · [Kopya ve geri alma saldırıları](red/paket/README.md)
- [Ek sinirsel zamanlama deneyi](ana/IZ_PLAN.md) · [Ölçümler](ana/IZ.json)

## Beş çalışma başlığı

1. **Geçici iz.** QHM 114'ün dört devresi hızlı kararı vermeye devam eder. Yavaş arşivin yazımı hızlı kararı değiştirmez. İkili görevde başarı biti ve eylem çarpımı, gürültülü bir hedef işareti verir. Eylem çevrenin akışını değiştirmez. Bu yüzden aynı sonuç bütün kollara uygulanabilir.
2. **Kalıcı seçim.** 16→12→1 ağın 217 katsayısı 609.290 gözlenmiş sonuçtan eğitilir. Öğrenci, hızlı önerinin kabul edilebilirliğini geçmiş uyuşmalar, yerel kanıt, kısa ve uzun izler üzerinden tahmin eder. Görünür sonuç tahminine dayanır. İlk kabul öncesi boş okumalar yanlış. Öneri kabul edilince son değer tutulur, işaret değişirse önceki işaret ve değişiklik sırası korunur. Ana varsayım gelecekte de yararlı anıyı tek ziyaret başarısıyla yaklaşık seçebilmek. Eşik ayrı doğrulama verisinde 12 aday arasından 0,80 çıktı. Değişim bedelini araştırmacı iki birim seçti. Eşik gerçek doğruluk yüzdesi değildir.
3. **Uyku.** Her 12 çerçevede dünya başına ayrı çıkış katmanı, yalnız görülen sonuçlarla güncellenir. Uyuşmazlık kolu S veya O ile çatışanları önceleyerek en çok 32 gözlemi tekrar kullanır. Yeniden işlenen hiçbir örnek yeni kanıt sayılmaz. Çatışma ve rastgele kollarının her birinde grup başına 61.440 örnek yeniden işlendi. Her grupta 120/120 koşuda katman değişti. Uyuşmazlığı önceleme, rastgeleye göre A'da −6 [−10, −2], B'de −5 [−16, +4] tam başarı getirdi. Bir yarar gösterilemedi.
4. **Önem ve güven.** Önceki modelin önem maliyeti yeni ağa doğrudan girmez. Hızlı öneri sabitken maliyeti ters çevirince girişler aynı kaldı. Hızlı devreleri de yeniden hesaplayınca 245.760 okumanın 714 hızlı cevabı ve 523 arşiv cevabı değişti. Dolaylı etki sürüyor. Aynı anda bütün adreslere gelen yanıta dayalı toplu özellik eşzamanlı olmayan görevde dezavantaj yaratabilir. Bu tek başına neden kanıtı değildir.
5. **Geri alınabilir değişim.** Ana kolda eski değer saklanır. Onu kendiliğinden geri çağıran bir mekanizma yoktur. Adres bazlı geri alma, yuvanın sahipliği, sürüm değişimi ve eski kanıtın reddi ayrı sınamalarda uygulanmıştır. Ortak sinir ağı ağırlıklarını geri almak ayrıca araştırıldı.

## Karşılaştırılabilir ana sonuç

A ve B birbirinden ayrı 24'er dünya. Aynı dünya beş ortamda yeniden kullanılır. Ortam başına 1.536, grup başına 7.680 adres-ortam çifti. Adres başına 192 ziyaret. Tam başarı, 64 ve 128'de doğru olma, ardından gelen 16'şar ziyaret boyunca hiç hata yapmama ve 192'de ilk işarete doğru dönüşün aynı adreste kesişimidir. Bir yanlış okumanın geri dönülmez kayıp olduğu varsayılmadı.

| Yöntem | Tam başarı A / B | Kayıp A / B | Geçiş A / B |
|---|---|---|---|
| S | 7.085 / 7.070 | 85 / 125 | 5 / 5 |
| QHM 113 | 7.301 / 7.233 | 131 / 200 | 5 / 5 |
| QHM 114 hızlı | 6.104 / 6.296 | 1.615 / 1.414 | 1 / 1 |
| Hızlı ve S uyuşunca yaz | 7.184 / 7.202 | 39 / 54 | 5 / 5 |
| QHM 115 ana arşiv | 7.422 / 7.460 | 253 / 203 | 4 / 4 |
| Rastgele prova | 7.428 / 7.465 | 249 / 197 | 4 / 4 |
| Provasız | 7.430 / 7.469 | 245 / 194 | 4 / 4 |
| Yeni çıkış katmanı donuk | 7.432 / 7.477 | 242 / 186 | 4 / 4 |

Kayıp, iki baskı döneminde başlangıçta doğru iken en az bir kez yanılan adres-dönem toplamıdır. Aynı adres iki kere sayılabilir. Her yöntemin başlangıçta doğru sayısı farklıdır. Önceden belirlenmiş kapılar her ortamda iki başlangıçta ayrı ayrı en az %90, iki baskıda ayrı ayrı en çok %5 kayıp, 128 ve 192'de birlikte en az %70. Tam başarı sayısı bu kapılardan ayrıdır. Örneğin tam kopyada ilk baskıda 110/1.532 ve 89/1.532 adres yanıldı. Tüm ortamlar birlikte 113'e göre fark A +121 [+47, +197], B +227 [+152, +301]. Kopyanın kendi farkı −43 [−83, −6] ve −4 [−39, +28]. Aralıklar aynı ortamlar korunarak 24 dünyanın 10.000 eşli yeniden örneklemesinden alınan %95 aralıklardır. Çoklu kıyas düzeltmesi yapılmadı.

**Sızıntı ve saldırılar.** Puanlayıcı alanlarını değiştirmek girdi ve kararları değiştirmedi. Gelecek sonuçlar ters çevrilince 96. ziyaret dahil öncesi aynı kaldı. Gözlenebilir geçmişleri eş olan iki dünyada 8.192 zıt hedef aynı kararları aldı. Kaydırmada 1/5 ve 2/5, geri bildirim yokken, geri bildirim ipucunu kopyalarken ve 97'den itibaren terslenince 0/5 ve 0/5 geçiş görüldü.

## Bağlarca aktarımı

Özgün DKA1 v2 özetleri 24 görsel ve 32 ses bileşeni taşır. Her bileşen 4 bit. 28 bayt kod ve 4 bayt üstveriyle 126 yuva, 64 bayt başlıkla 4.096 bayt tutar. QK15 karar kaydı 64 adres × 8 bayt ve 32 bayt başlıkla 544 bayttır. Bir dünyaya ait sabit duyu dizini ve işaretler toplam 4.640 bayt. Bu toplam eğitim, model, hızlı iz, çalışma belleği ve ara kuyrukları kapsamaz. QK15 eski değeri, sürümü ve son değişim çerçevesini tutar. DKA1'in 24 bit zamanını sadece bu sabit sözlüğün 0–63 aralığında kullanır.

**İki sınama.** Ana arşiv, standart A ve B'deki karar değişimlerini tekrar uyguladı. 1.200 disk geri yüklemesiyle 2.949.120 arşiv okuması eşleşti. Her dünyada sözlük aynı, duyusal anahtarlar bir kez çözülüyor. Ana karar mekanizmasında duyuların bir başarı artışı sağladığı sonucu çıkarılamaz. Duyusal ek kolda 6'şar yeni dünya ve 5 ortam için kabul edilen işaret fiziksel yere duyu anahtarı üzerinden yazıldı. 12 çerçevede bir durum diskten açıldı ve kesintisiz kopyayla sınandı. DKA1 dosyası tekrar okundu, çevrilmiş duyusal sorgu çizelgesi ve hızlı ağ işlemde kaldı. Bu yalnız arşiv devamlılığıdır. Anahtarlar sentetik ham RGB ve PCM'den çıkarıldı, bir kez çözülen anahtarlar tekrar kullanıldı. Aynı gürültü örneğinin tekrarları bağımsız kanıt değildir. İki duyunun aynı anda eşleşmesi insan tarafından konmuş bir kontroldür.

| Saldırı | Yalnız sesle tam başarı | İki duyu onayıyla tam başarı |
|---|---|---|
| Temiz | 1.873 / 1.862 | 1.873 / 1.862 |
| Kayma ve gürültü | 1.786 / 1.778 | 1.786 / 1.778 |
| Ses başka adreste | 42 / 47 | 1.875 / 1.864 |
| İkisi aynı yanlış adreste | 85 / 49 | 85 / 49 |
| Ses eksik | 1.875 / 1.870 | 1.875 / 1.870 |
| Yabancı örnek | 1.849 / 1.849 | 1.876 / 1.867 |

Payda her grupta 1.920. Adres karıştırmada her karede 16/64 ipucu değiştirildi. Doğru adrese sorularak ölçüldü. Tek ses saldırısında çift onay 3.072/12.288 yönlendirmeyi geri çevirdi. Yazmayı reddetme, eski değer doğruysa yarar, değişmişse zarar verebilir. Ortak hatada iki onay aynı yanlış adresi kabul etti.

**Sonraki ek kol.** Tek ziyareti puanlamak yerine gelecekteki gözlenmiş sonuçlar üzerinden yazım payını öğrenen 154 katsayılı ikinci bir devre kuruldu. Tam zaman dizisine göre gradyan yalnız eğitimde kullanıldı. 5 rastgele yönün sayısal türev farkı en fazla 6,81 × 10⁻¹². Standart C / D'de 7.028 / 7.076 tam başarı, 3/5 ve 3/5 geçiş. Sabit %20 yazım 6.764 / 6.839, ana aday 7.442 / 7.477. Kaydırmada yeni devre 0/5 ve 0/5. Gelecek etkisini hesaba katmak tek başına yeterli olmadı. Bu kolun her adres için sürekli izi, 4.640 baytlık ana arşivde yer almıyor.

## Tekrar

Linux CPU, Python 3.12.16, NumPy 2.3.5, GCC ve G++ 14.2.0 ile çalıştırıldı. Çevrimdışı çalışır. GPU gerekmez. Ortam farkı sayısal eşliği etkileyebilir. Python optimizasyonunu kapalı bırakın. Kök klasörden hızlı içerik denetimi için ilk komutu, bütün ölçümleri yeniden üretmek için diğerlerini çalıştırın.

~~~sh
python3 -B dogrula.py
python3 -B ana/sina.py
python3 -B ana/duyu.py
python3 -B ana/iz.py
(cd gecmis/paket && python3 -B aktar.py --denetle && python3 -B tani.py --denetle)
(cd red/paket && python3 -B red115.py --check && python3 -B ek115.py --check)
(cd baglarca/paket && python3 -B denetle.py > tekrar.json && cmp olcum.json tekrar.json)
(cd baglarca/devrim && OPENBLAS_NUM_THREADS=1 python3 -B yuva.py > tekrar.json && cmp sonuc.json tekrar.json)
~~~

Eski çalışma QHM 114'ün temel/ klasöründeki kaynakları kendi kilidiyle yeniden kullanılır. Geliştirme ve sınama ölçümleri mühürlenmiş JSON ile karşılaştırılır. Özgün Bağlarca lisansı ve yayımlanmış sentetik örnek pakette korunmuştur.

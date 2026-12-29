# QHM 117 • İhtiyaç doğduğunda kapasite artışı

29 Aralık 2026. CPU üzerinde kontrollü sentetik deneyler. Ana iddia, genişleyen ağın yük altında aynı öğrenme yöntemini kullanan 64 birimli sabit ağı geçebilmesidir. Büyümenin ne zaman yararlı olduğunu öğrenme, basit yöntemlerden üstünlük ve yanlış kanıtı reddetme ayrı sınanır. Kolların ortak bir üretim ajanında birleştirildiği iddia edilmez.

## Sıra ve geçiş

1. QHM 116 oturum 6 tam sayısal tekrarı ve kapasite sınırı. Önceki kod ve ölçümler temel dizininde.
2. Ana genişleme pilotu, 117080–091.
3. 3B yerel bağlantılar ve sıklığa göre koruma pilotu.
4. Bağlarca ses ve görüntüden geçici yan ağ, uyku ve son okuma pilotu.
5. Kırmızı takım pilotu, yanıltıcı büyüme baskısı.
6. Ana karşılaştırma, A 117100–147 ve B 117150–197, her biri 48 dünya, iki eski görev ortamı.
7. Yerel saklı gruplar.
8. Geçici ağ ve uyku saklı grupları.
9. Kırmızı takım saklı grupları.
10. Zorlamalar, C 117210–241 ve D 117250–281, kaydırılmış eski geçişler.

Her oturum ayrı süreç. Çıktı ve önceki zincir doğrulanınca sıradaki süreç başlatılır. Olumsuz bilimsel sonuç geçişi durdurmaz, yürütme veya doğrulama hatası durdurur. Kilitten sonra ayar değişmez. A ve B ayrı tohum kümeleri, aynı grubun ortamları eşli. 3/7, 4/8, 5/9 kollarının ayrıntıları yerel, duyu ve red alt planlarında. Saklı grup, geliştirmede kullanılmayan tohum demektir. Bu bir dış laboratuvar körlemesi değildir.

## Ana görev

QHM 116’nın 353 katsayılı gözlem ağı aynı eğitimle yeniden kurulur. Her dünyada 24 adres için 56 adım sonunda elde edilen 20 → 64 → 1 ağının katsayılarıyla devam edilir. Bağımsız ve ortak hata ayrımı bu eski evre içindir. Yeni çalışmada ilk 12 adres QHM 116 ile aynı tür ve aynı dünyada birebir karşılaştırılır. 4 ek blokla 60 rastgele ikili ilişkiye ulaşılır. Her yeni adresin gözlenen işareti iki sunumda da aynıdır. Bu doğrudan denetimli bellek sorusudur. Hiç görülmemiş içeriğe genelleme ölçülmez.

Sabit giriş özellikleri tanh. Önceki adreslerin etiketleri tekrar verilmez. Girdiler saklanır. Önceki tüm anahtarların kodunun dik tamamlayıcısında, o anki blok için 0,0002 cezalı ortak en küçük kareler çözümüyle çıkış ağırlıkları güncellenir. Koruma programlıdır ve yanlış cevapları da saklayabilir. Tüm eski çıkışlarda sayısal sapma 1e-7 altı olmalı. Son okuma için yalnız ana ağ katsayıları baytlardan yüklenir, sorgu adresleri yeniden verilir. Eski doğruluk ve ilave bozulan doğru işaretler ayrıdır.

Eğitimde 117000–039 tohumlarından 1.920 deneme, 117040 başlangıç. 7 → 10 → 1 seçici, mevcut ve deneme hatalarını, serbest yön oranını, izdüşümü, düzeltme ve çıkış büyüklüğünü görür. Sadece eğitimde 8 ek birimin ikinci, %6 gürültülü raporda hatayı azaltıp azaltmadığı öğrenme hedefidir. Sınamada 0,5 üstündeyse 8 yeni tanh birimi ve sıfırdan başlayan çıkışları gerçekten ayrılır. Kopyalar aynı tohumla aynı özellikleri açar. Tavan 96, karar her eklemeden sonra yenilenir. Genişleme miktarı, tavan, çözüm, eşik ve özellikler insan tasarımıdır. Dondurulan seçiciye karşılık çıkış öğrenmeye devam eder.

Kontroller aynı çözücüyle sabit 64, baştan 96, deneme yanlışı varsa büyüyen basit kural ve üç geriye dönük eşleme kullanır. Denk, adayın nihai genişliğiyle başlar. Karışık, aynı büyümeyi rastgele dağıtır. Eş zaman, nihai genişliği ve blok sonu genişliklerinin toplamını eşler, mümkünse başka bir takvim seçer. Farklı takvim sayısı ayrıca verilir. Bu üçü adayın son kararını sonradan öğrenir, çevrimiçi rakip değildir. Blok başına genişlik işlem süresi değildir. Çözücü çağrıları ve seçici değerlendirmeleri ayrıca sayılır. İlave uyku kolu, mevcut bütün işaretler zaten tutuyorsa ve iki rapor aynıysa yeniden yazmaz. 117060–061 geliştirme denemesinde görülen gereksiz uyumu sorgulamak için kilitten önce eklendi. Bu tedbir öğrenilmiş sayılmaz.

## Kararlar

- Oturum 6, dört panelin her birinde eski son doğruluk en az %95 ve ilave bozulma 0. Tüm yeni ve son blok ayrı ayrı en az %85.
- Büyümenin yararı için fiilen ekleme, ortalama genişlik 96 altı ve sabit 64’e göre tüm yeni ve son blok farkının ayrı ayrı pozitif alt sınırı aranır. Dünya eşlemeli 5.000 yeniden örnekleme ile %95 yüzdelik aralık, çoklu karşılaştırma düzeltmesiz. Her panel ayrı geçmeli.
- Seçici üstünlüğü için basit, denk, karışık ve eş zaman kontrollerinin her biri karşısında tüm yenide pozitif alt sınır ve daha yüksek olmayan ortalama genişlik gerekir. Sabit 96 ayrıca raporlanır. İlk blok iyileşmesinin ne kadarı sabit 64 ile sağlanıyorsa büyüme kazancı sayılmaz.
- Oturum 10, değişken bloklar 12/8/16/8/16, iki raporda aynı %25 hata, ilk rapor %25 hatalıyken ayrı %10 hatalı tanık, 8 × 12 ile tavan ve ilk ağın zaten doğru bildiği işaretler. Uyuşmazlıkta mevcut çıkış hedeflenir. Seçici ilk raporla karar verir. Ayrı tanık sadece yazımı etkiler. Durgunda sıfır ekleme, diğer koşullarda toplam ve son blok ayrı ayrı %85 aranır. Durgun koşulda aynı işareti ±1 büyüklüğüne zorlamak da yanlış baskı üretebilir. Şartlar iki grupta ayrı geçmelidir.
- 64 birimli ağ 10.752 bayt, ek 8 birim 1.344 bayt, 96 birim 16.128 bayt. Anahtarlar adres başına 160, seçici 728 bayt. Önceki 353 katsayı 2.824 bayt. Ara matrisler ve çalışma belleği hariç. Soru alanı iç büyüme kararı sayısıdır. Ayrı kırmızı takım kolunda ortam sorguları sayılır.

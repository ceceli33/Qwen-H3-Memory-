# QHM TEST001 deney planı

Bu belge kilitli tohumlar (431, 719, 1013) açılmadan önce sabitlendi. Metni kodun içindedir ve deney kimliğine girer.

## Soru

1. Sıfırdan başlayan küçük bir ağ, zaman içindeki iki olay arasındaki bağı kendi ağırlıklarında öğrenip yeni dizilerde kullanabiliyor mu? Geçici anılar ve Qwen kaldırılınca davranış kalıyor mu?
2. Qwen'in yalnız yaşanmış sonuç olayına verdiği sekiz sayılık tepki, aynı bütçede hangi anıların pekiştirileceğini daha iyi öğrenmeye yardım ediyor mu?

## Çevre: işaretli koridor

Dibekgoz bir oyunda yaşayarak öğreniyor. Burada da ağ bir oyunda yaşar: beş hücreli koridor, her hücrede altı nötr işaretten biri, sonda iki kapı. Kapıdan sonra kaynak artar, azalır ya da sabit kalır. A dünyasında ilk ve son işaret aynıysa kapı 0, farklıysa kapı 1 kazandırır. B dünyasında tersidir. Kural yalnız çevrededir.

Craftax seçilmedi. Orada başarı görme, hareket, refleks ve belleğin karışımıdır; ilk mekanizma testinde hangisinin işe yaradığı ayrılamaz. Koridor aynı kapalı döngüyü tek nedene indirir.

Panel: 64 ara üçlü, 256 dizi. Her tohumda 40 eğitim, 8 gelişim, 16 kilitli sınama üçlüsü. Bir üçlünün dört varyantı hep aynı kümededir. Yalnız son işarete bakmak tam olarak %50 verir.

Yaşam: 160 eğitim dizisi iki kez yaşanır, toplam 320 deneyim. İlk karşılaşmada ağ kendi kararını verir, ikincide öteki kapı denenir. Yaşam 40 olaylık 8 bloktur. Komşu bloklarda ortak ara üçlü yoktur.

## Yeni ağ

16 boyutlu kendi gömmesi, 48 birimli GRU, sonraki işaret tahmini ve iki eylem puanı. Yalnız NumPy, float64, elle yazılmış ve sayısal türevle denetlenmiş geri yayılım. A ve B aynı ilk ağırlıklarla başlar. Durum her dizide sıfırlanır.

Kayıp, yapılan eylemin sonucunu tahmin hatasıdır: L = |r| · log(1 + exp(−r · y · (s1 − s0))), eylem 1 için y = +1, eylem 0 için y = −1. Sonuç vermeyen olayda r = 0 olduğundan kayıp ve öğrenme de sıfırdır. Sonraki işaret kaybı 0,05 ağırlıkla eklenir.

Çevrimiçi yaşam: Adam, hız 0,0005, parti 8, olay başına bir geçiş. Pekiştirme: yeni Adam, hız 0,002, parti 16, 300 güncelleme. Gradyan normu 1 ile kırpılır.

## Geçici banka ve yazma kapısı

Kapasite 320 deneyimden 56, blok başına 7. Blok bitmeden seçim yapılmaz. Eski blokların seçimi değişmez.

Fayda: b bloğu bitince ağ kopyalanır. 64 denemede 10'ar olay, kopyada 10 küçük adım (Adam, hız 0,005) oynatılır ve b+1 bloğundaki tahmin kaybı ölçülür. Olayın faydası, bulunmadığı ve bulunduğu denemelerin ortalama kayıp farkıdır; blok içinde standartlaştırılır. Özgün ağ ve optimizer değişmez.

Gecikme: b bloğunun faydası ancak b+1 yaşandıktan sonra bilinir ve yalnız b+1 ile sonrasının seçimini etkiler. İlk blok bütün kollarda rastgeledir.

Kapı: v(x) = tanh(xW + b) · w. W ve b sabit rastgele (32 birim), w öğrenilir: w = (10·I + ΣΦᵀΦ)⁻¹ ΣΦᵀu. Seçim puanı (v − ort v) / 0,15 + Gumbel gürültüsü; en yüksek 7 olay yazılır. Gürültü bütün kollarda aynıdır.

Kapıya giren kodların hepsine aynı etiketsiz kural uygulanır: 48 olay üzerinden boyut başına ortalama çıkar, standart sapmaya böl.

Anı okuma yolu: pekiştirme öncesi ölçümde ağ, kendi son durumunun benzerliğiyle (kosinüs, sıcaklık 0,1, ağırlık 2) bankadaki sonuçları okuyabilir. Bu okuma eğitime ve kalıcı ölçüme girmez.

## Qwen

Qwen/Qwen2.5-1.5B-Instruct, sabit revizyon, FP16, T4, dondurulmuş. Yalnız 48 kısa olay metnini, her birini tek başına ve boş cache ile işler. Son token konumunda blok 3 çıkışı (1.536) ve blok 0-3 anahtar-değerleri (2.048) alınır; ayrı ayrı ve birlikte L2 normalize edilir; tohumu sabit ortonormal izdüşümle 8 sayıya iner. Bu sekiz sayı yalnız yazma kapısına gider.

Tablo bir kez başta kodlanır, anahtarı yalnız olay metnidir. Banka seçimi, olay yaşandıktan ve blok bittikten sonra tabloya bakar. Yaşam ve karar işlevleri tabloyu parametre olarak bile almaz.

## Kollar

YENİ_AĞ rastgele kayıt (kapı girdisi sıfır). Q_TEPKİ gerçek tepki. Q_KARIŞIK aynı tepkiler, blok içinde önceden sabit ve hiçbir olayı kendine eşlemeyen permütasyonla. BASİT_SONUÇ yalnız getiri ve sıfır dolgu. KİMLİK etiketsiz sabit rastgele kod.

TAM KAYIT ek bir referanstır: 320 deneyimin hepsi, aynı 300 güncelleme. Kapasitesi eşit olmadığı için Qwen karşılaştırmasına girmez. Birinci soruyu anı kıtlığından ayırır.

## Ölçümler ve hükümler

persistent_pair: A ve B ağlarının ikisinin de doğru bildiği aynı sınama dizisi sayısı (64 üzerinden). Kalıcı ağırlıklar yalıtılmış yeni Python sürecinde, yalnız ağ dosyası ve ham işaretlerle açılır; puanlama dışarıdadır.

Hüküm 1, kol başına: her tohumda persistent_pair en az 48, iki dünyada da durum sıfırlanınca doğruluk en fazla %50, ilk işaret çevrildiğinde iki kararı da doğru çiftler en az %75, temiz açılış birebir.

Hüküm 2: üç tohumun her birinde Q_TEPKİ her kontrolden en az 4 fazla. Birincil fark Q_TEPKİ eksi Q_KARIŞIK.

Karşı açıklamalar: durum sıfırlama, gövdeyi başa döndürüp çıkışı koruma, aynı bütçeyle yalnız çıkışı eğitme, aynı anılarla hiç eğitilmemiş gövdeye en iyi doğrusal çıkışı çözme (ridge 0,01), ağırlıkları başa alıp geri takma, ilk işaret ve ilk-son ilişkisi için doğrusal okuyucu.

## Görevdeki örnek değerlerden ayrılan yerler ve nedeni

Ayarlar kilitli tohumlar açılmadan, ayrı tasarım tohumlarında (11, 23, 37, 53, 71, 83, 97, 103, 107, 109, 113, 127) seçildi. Tepki yerine uydurma sekiz sayı kullanıldı. Bu sayılar TEST001 sonucu değildir.

- 80 kayıt ve dörtte bir sonuçsuz olay: rastgele kayıt da altı tohumun altısında 64/64 yaptı. Hiçbir kol 4 fark atamazdı. 56 kayıt ve yarı yarıya sonuçsuz olayda rastgele kayıt ortalama 53, uydurma ama bilgi taşıyan tepki 63 verdi.
- Tek olay, tek adım fayda ölçümü: sonuçsuz olayları en faydalı gösterdi, çünkü tek örneğe atılan adım öteki örnekleri bozar. Altküme denemesinde sonuçsuz olayların ortalama faydası her blokta en düşük çıktı (dört yaşam ortalaması).
- TAM KAYIT on iki tasarım tohumunun hepsinde 64/64 yaptı.
- Eşit bütçeyle yalnız çıkışı eğitmek %52 verdi, ama bu zayıf bir kontroldür. Rastgele gövde ilk-son ilişkisini zaten kısmen taşır: en iyi doğrusal çıkışla TAM KAYIT'ta %84 (ortalama 54/64), YENİ_AĞ kaydıyla %65 verdi. Öğrenen gövde aynı kayıtlarla %100 ve %86 verdi. Bu yüzden güçlü kontrol eklendi ve "yeni iç temsil" ifadesi, öğrenen gövdenin her tohumda iki donuk kontrolü de geçmesine bağlandı.

## Önceden bilinen sınır

Olay metni getirinin yönünden başka işe yarar bilgi taşımaz. BASİT_SONUÇ bu bilgiyi doğrudan alır. Tasarım tohumlarında bilgi taşıyan uydurma tepki, on iki tohumun yalnız ikisinde BASİT_SONUÇ'u 4 geçti; YENİ_AĞ ve Q_KARIŞIK'ı birlikte sekizinde geçti. Bu yüzden Hüküm 2'nin tam olarak geçmesi beklenmez. Asıl bilgi Q_TEPKİ ile Q_KARIŞIK farkındadır: gerçek Qwen tepkisi olayın türünü kapıya taşıyabiliyor mu?

YENİ_AĞ on iki tasarım tohumunun altısında bütün ölçütleri geçti (uydurma tepkiyle Q_TEPKİ on ikisinde). Üç kilitli tohumda birden geçmemesi şaşırtıcı olmaz; bu durumda TAM KAYIT satırına bakılır ve iki sonuç ayrı yazılır.

Ölçüme göre tohum, öğrenme hızı veya eşik değiştirilmez.

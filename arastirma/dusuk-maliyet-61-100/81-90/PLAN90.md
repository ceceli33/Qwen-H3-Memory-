# 81–90 ana sınama protokolü

900001–900012 geliştirme pilotları ve ayrı uzman tanıları görüldükten sonra hazırlandı. İki yeni başlangıç kümesi 81910001–81910048 ve 82910001–82910048. Her dünyada iki ağ boyu (16, 64), yedi ortam ve 13 yöntem aynı dış bilgiyle eşleştirilir. Bağımsızlık birimi dünya. Aynı başlangıcın boyları, düğümleri, ortamları ve zamanları bağımsız örnek sayılmaz. Calibration verisi ayrı akıştan, değerlendirme başlamadan üretilir. Kapı seçimi yalnız yerel deneme sonuçlarını kullanır. Bütün ana yöntemler her birime tur başına bir sorgu verir. Ayrı tanılar farklı ölçekte olup ana ölçülerle birleştirilmez.

Ana ölçüm 128 turluk önden gözlemi takip eden 768 + 512 turun tamamı. İlk 256 turdaki ortak adres ve gönderici eğitimi ile ön öğrenme ayrıca raporlanır. Her ana deneme yeni bir kurulumda başlar. Birim başına doğru bit oranı ve aramaya ayrılan tur yüzdesi tutulur. İlk ve son 128 tur ayrıca okunur.

## Öncelikli sorular

1. Öğrenilen kapı ve tek yedek (archive), kısa parazitte ve zayıf ilişkide aynı yedekli sabit 8/16 kuralından daha iyi mi? Gerçek eş değişiminde ve dönüşünde aynı sabit kuralı geçiyor mu? Üçünü ayrı sınayacağız.
2. A→B→A sırasında yerel uyanış, toplu uyanışa göre hem daha doğru hem daha az arama gerektiriyor mu? Yedeksiz yerel seçimle aynı sayıda aramayı farklı düğümlere atayan kontrol geçiliyor mu?
3. Dönüşün ilk 128 turunda gerçek yedek, adresi koruyup algılayıcısı değiştirilen yanıltıcı yedeği ve yedeksiz sürümü geçiyor mu? Sadece etkilenen dörtte birlik gruba bakılacak.
4. Yalnız göndericinin algılayıcısı bozulduğunda önce o bağlantıyı sınamak hem doğruluk hem arama süresinde avantajlı mı? Aynı seçim eş değişiminde de avantajlı mı?
5. Kararlı ağda yerel yedekli arama oranı %2 altında mı? 64 grupta işlemci süresi toplu uyanıştan düşük mü? Son ölçüm donanıma bağlıdır.

Bir soru için olumlu etki ölçütü, eşli ortalamanın yaklaşık %95 aralığının alt ucunun sıfırı aşması. Oran ve hız eşiklerinde doğrudan nokta tahmini kullanılır. İki boy ve iki küme ayrı açıklanır. Diğer karşılaştırmalar keşif amaçlıdır. Aralıklar standart hata × 1,96 ile hesaplanır. Çoklu sınama düzeltmesi yoktur. Bu dosya ve yerel özetleri dışarıya zaman damgası verilmiş ön kayıt değildir. Bilimsel olumsuzluk zinciri kesmez. Çalıştırma veya bütünlük hatası keser.

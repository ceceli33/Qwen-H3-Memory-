# QHM · 81–90 CPU araştırma paketi

SONUC.md hızlı okuma içindir. PLAN90.md iki ana kümenin, extra/PLAN.md yeni ortak kural kontrolünün protokolüdür. Ayrı uzman tanıları ARAMA90.md, KORUMA90.md ve RED90.md içinde anlatılır. Paket sentetik veri üretir, özel ağırlık, ağ bağlantısı veya kurulu öğrenme kütüphanesi gerektirmez.

## Çalıştırma

Linux, GCC (UBSan dahil), binutils, sh, awk ve GNU coreutils yeterli. Yeni bir çıktı adıyla deneyin. Defter bu iki koşu komutunu tek hücrede çalıştırır. E yanıtı kendi Drive alanınızda yeni, benzersiz bir klasör açar. H veya boş yanıt oturum dizininde tutar. CPU yeterlidir.

```sh
sh verify.sh
sh execute.sh tekrar
sh extra/run.sh tekrar
cmp final01/raw1.csv tekrar/raw1.csv
cmp final01/raw2.csv tekrar/raw2.csv
cmp final01/shared.csv tekrar/shared.csv
```

Bir işlem hata verirse zincir durur. Beklenen bilimsel sonuç çıkmazsa FAIL yazılır ve izleyen aşama devam eder. final01 doğrudan çalıştırmanın, final02 defterin kod hücresini yerel Python ile H seçeneğinde yürütmenin kaydıdır. İkisi aynı tohumları kullanır. Tekrarlar örnek sayısını ikiye katlamaz. SHA-256 dosyaları içerik bütünlüğü kontrolüdür. Zamanlar yeniden üretimde değişebilir.

| Oturum | Dosya | İş |
|---|---|---|
| 81 | local.h, core.c, imports.txt | Karar ve geri bildirim işlevlerinin başlık ve harici simge olmadan derlenmesi |
| 82 | study.c, checks.csv, ubsan.txt | Sabitlenen sorgu, yanıt ve güncellemelerde sıra kontrolü, iki ek başlangıçta derlemeler arası eşlik |
| 83 | red90.c, red.csv | İki uç aynı hatayı verirse neden bulunabilir mi? |
| 84 | retain90.c, retain.csv | Yedek bağlantı, yanıltıcı dönüş ve üçüncü kural |
| 85 | route90.c, route.csv | Altı adımlı yerel yollarla uzak eş arama |
| 86–87 | study.c, gates ve raw tabloları | 48 + 48 dünya, 16 ve 64 grup |
| 88 | cpu.awk, cpu ve time tabloları, cal dosyaları | Tur ve ayrı ön eğitim süresi |
| 89 | summary.awk, paired.awk, summary ve diff tabloları | Eşit arama bütçesi, evre özetleri ve eşli farklar |
| 90 | verdict.awk, verdict tabloları, flow.log | Önceden seçilen ölçütlerin sonucu |
| 90 ek | extra/shared.c, extra/table.awk, shared.csv, common.csv | Yeni 64 dünyada kişisel ve ortak eşik |

## Birleşik ana deney

Bir dünya rastgele sıralanmış halkadır. Her grup iki yakın ve halkanın karşısına yakın iki uzak komşuya doğrudan bağlıdır. Dört çıkış yönü +1, −1, +N/2−1 ve −N/2+1. Her yön tek bir ters eşlemeye sahip olduğu için aynı göndericide aynı yönün iki yazarı yoktur. Tek turluk ağda bu dört ön bağlantı dışında adres keşfi yoktur. Her düğüm aynı anda tek bir soru sorar ve en çok dört farklı gruba cevap verir. Deney sürücüsünün bütün grupları ilerletmesi aday bulmak için bütün ağı taramayı gerektirmez. Global kontrolü kasıtlı olarak genel alarm kullanır. Çok adımlı adres bulma ayrı 85. deneydir.

Her göndericide tur başında bağımsız dört ikili algılayıcı var. Bir grup için gizli doğru komşunun gizli algılayıcısı %94 olasılıkla doğru cevaptır. Diğerleri bağımsızdır. Soru bir komşu ve seçim komutu içerir. Gönderici bir bit yollar. Tüm yanıtlar kilitlenince gerçek sonuçlar açılır. Seçilmiş cevabın doğruluğu göndericiye döner. Yanıtı seçen işlev hedefi, evreyi ve bozulmuş grup işaretini almaz. Ölçümde her karar puanlanır, arama sırasındaki hatalar da dahildir. Her turda bir soru ve cevap olmakla birlikte komut, sıra, algılayıcı numarası, kazanan numara, geri bildirim ve tetikleme trafiği eşit bit maliyeti anlamına gelmez. Bu, birbirine bağlı yerel tabloların deneyidir. Her gelen kenar için ayrı öğrenen puanlar tutulur. Bir bağlantıdaki öğrenmenin diğer bağlantının ağırlığını değiştirdiği bir model yoktur.

İlk 192 turda grup dönüşümlü olarak dört komşuyu, her komşuda dört algılayıcıyı on ikişer kez yoklar. Gönderici bu kenar için doğruya +1, yanlışa −1 puan yazar. Sonraki 64 turda komşu başına 16 yeni yanıtla alıcı en iyi göndericiyi seçer. Eşitlikte küçük yerel adres kazanır. Komşu ve algılayıcı kimliği beraber saklanır. Bu 256 turluk ortak öğrenme sonrasında eski kayıt sıfırlanır. Ardından 128 izleme, 768 olası değişim ve 512 son evre turu gelir. Ana doğruluk son 1.280 turdur. Ağırlık güncelleme yerine tamsayı puanları ve adresler kullanılır.

Her dünyada rastgele seçilen dörtte bir grup hedef kesimdir. Stable durumunda bu seçim etkisizdir. Weak baştan sona bu kesimde %70 doğru ilişki kurar. Pulse ilk değişim evresinin yalnız ilk 40 turunda rastgele sonuç verir. Return yeni komşuya geçer, sonra ilkine döner. Third son evrede üçüncü komşuya geçer. Sensor komşu sabitken algılayıcıyı değiştirir ve geri getirir. Lost değişimden itibaren yararlı bilgi bırakmaz. Diğer dörtte üç her zaman güçlü ve sabit kalır.

## Ne zaman öğrenileceğini öğrenme

Her gruba ayrı bir sentetik ön deney akışı verilir. 96 kısa denemede güçlü, zayıf, yararsız, değişen ve geçici bozulan ilişki örnekleri vardır. Simülatör her bölümde eski eylemin 256 ve aramanın 256 sonucunu ayrı rastgele örneklerden üretir, yeni eylemi de 64 kez dener. Puan, 768 turda beklenen ek doğru sayısıdır. Aramada kazanılan doğrulara yeni eylemdeki 64 başarının sekiz katı eklenir, eski eylemin doğru sayısının üç katı düşülür. İlk arama bizzat puanlanır. Kural seçici yalnız geçmiş isabetleri ve bu ölçülen farkı alır. Öğrencinin gerçek ortamda uygulanmamış bir kararın doğru sonucunu bilmesi gerekmez. Bu deneme verisini üretmenin ek maliyeti vardır.

Aday geçmiş uzunlukları 8, 16, 32, 64. Her uzunluk için olası bütün altına düşme eşikleri ve hiç alarm vermeme seçeneği karşılaştırılır. 512 örnekli ön izde önce 64 sonuç beklenir, sonra her 16 sonuçta bir bakılır. En az bir kez alarm üreten denemelerin değer toplamını en yükseğe çıkaran uzunluk ve eşik seçilir. Her ön izde en düşük isabet sayısını tutmak bunun için yeterlidir. Eşitlikte ilk en yüksek değer korunur. İlk isabet penceresini ve net yararı eşleştiren tek bakış kontrolü ayrı 64 gözleme dayanır. Sonuçların bağını bozan kontrolde ödül 37 deneme kaydırılır. Ön eğitim materyali herkeste aynı dağılımdan gelir. Bu protokol, ortamın gerçek geri bildirim vermesini, aday kural ailesini ve kontrol sıklığını tasarım varsayımı olarak tutar. Seçilen alarm kuralı ölçüm sırasında sabittir. Eski QHM 80'deki 16 etkili öneri yerine burada dinlenme durumunda her cevap bir gözlemdir.

## Kollar

- hold ilk bağlantıyı korur. continuous kesintisiz 256 turluk arama yapar. learn kendi alarmını kullanır, ikinci adresi geri çağırmaz. yoked learn kolundaki aynı arama anlarını çevrimsel olarak bir sonraki grup numarasından alır. Evre ve dünya başına toplam arama turları birebir denetlenir.
- archive alarmda yedek varsa 32 tur boyunca sırayla etkin ve eski yolu kullanır. Eski daha çok doğru verdiyse yer değiştirir. Aksi halde arama başlar. Yedek yoksa doğrudan arar. Farklı adres bulursa önceki bağlantıyı yedekler. decoy yedekteki algılayıcıyı bir kaydırır. fixed16 aynı yedek mantığıyla son 16 sonucun 8'den azında doğruysa uyanır. Başlangıçta hepsi 64 dinlenme sonucu toplar ve sonra her 16'da kontrol eder.
- peer aynı anda eşin kendi aramasını da tetikler. global bir alarmda tüm bekleyenleri uyandırır. Bu iki yöntemde başlamış işlemler bitene kadar kesilmez. shuffle kaydırılmış yararları, onecheck tek bakışlı eğitim kuralını kullanır.
- local alarmda önce mevcut göndericinin dört algılayıcısını 48 tur dener. Ardından 64 tur seçilen yeni algılayıcıyla normal çalışır. Yeniden alarm verirse önceki algılayıcı geri getirilir ve yedekli yönteme geçilir. Aksi halde değişen algılayıcının eskisi yedeklenir. local16 bu düzenin kısa sabit eşiklisidir. Arama sayacı ilk 48 turu kapsar. Sonraki 64 karar normal kullanım sayılır. Doğruluk ikisini de kapsar.

## Veri ve denetim

raw tabloları her dünya, ağ boyu, ortam, yöntem, evre ve hedef kesim için bir satır tutar. phase 0–2, marked 1 hedef kesimdir. groups grup sayısı, total toplam grup-tur, win doğrular, search tam aramada harcanan tur, recall ikili kıyas turları, focus tek eş sınama turları, wake dışarıdan veya kendi kararıyla başlatılan işlemler, restore yedek kazançlarıdır. early ve late ilk ve son 128 turdaki doğru sayılarıdır. exact gizli adres ve algılayıcının, peer doğru adresin seçildiği karar sayısıdır, işe yarayan bilgi yokken anlamları yoktur. firstwork ilk 128 turdaki arama sayısı, tokens tam aramaların son dört doğrulama turundaki karar sayısı, checksum karar izidir. Olası çakışmalara karşı tekrarın ham tabloları da karşılaştırılır.

diff tablolarında acc genel doğruluk, work arama yüzdesi, first hedef kesimin ikinci evre doğruluğu, back son evre doğruluğu, early bu son evrenin ilk 128 turundaki hedef kesim doğruluğu, otherwork diğer grupların arama yüzdesi. İki yöntemin adı arasındaki eksi fark yönünü gösterir. Üç arama türü toplanır. Arama oranı, iletişim sayısını veya gerçek işlemci yükünü ölçmez. Yüzdeler için farklar yüzde puandır. Zaman, A→B→A ortamında her kümenin ilk dünyasında 9 tekrarın ortancasıyla raporlanır. Tekrarda 3 oynatma, önce ayrı bir ısınma yapılır. clock() ile ölçülen çevrimde tüm düğümler ve karar izi dahil, dünya üretimi, başlangıç eğitimi ve ayrıntılı puan kaydı hariçtir. cal dosyası ayrı ölçülen ön eğitim süresidir. Sabit durum hesabı Node, dört Ports ve dört adres içerir. Deney sürücüsü, geçici alan ve deneme geçmişi hariçtir.

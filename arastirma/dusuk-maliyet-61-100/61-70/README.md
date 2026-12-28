# QHM · Aşama 61–70

[Sonuç](SONUC.md) · [Plan](PLAN70.md) · [Bağımsız kanal deneyi](IHTIYAC70.md) · [Kırmızı takım](RED70.md) · [Unutma deneyi](UNUTMA70.md)

## Çalıştırma

Linux üzerinde GCC, binutils, UBSan, sh, awk, sha256sum ve standart araçlar yeterli. GPU, model dosyası veya öğrenme kütüphanesi gerekmez. Arşivi açıp kökünde çalıştırın.

```sh
sh verify.sh
sh execute.sh
sh extra/run.sh
```

İlk komut teslim edilen kayıtları doğrular. İkinci komut 61–70 aşamalarını sırayla tetikler. Üçüncü komut sonradan eklenmiş zayıf kanıt denetimini yürütür. Betikler yeni dizin oluşturur. Teknik hatada durur. Bilimsel FAIL kayıtları korunur. Tek hücreli QHM_70_CPU.ipynb ana hattı ve ardından ek deneyi otomatik başlatır. H oturumda arşiv üretir. E ayrıca kullanıcının kendi Drive alanında yeni bir klasör açar ve dosyaları doğrular. Defterin H yolu yerel olarak sınandı. Google sunucusunda ve E yolunda canlı koşu yapılmadı.

| Aşama | İş | Çıktı |
|---|---|---|
| 61 | Bağımsız C çekirdeği ve derleme | source.log, imports.txt, size.txt |
| 62 | Çağrılmayan verilerin etkisi, yerel ikizler, adres defteri ve iki derleme | checks.csv, ubsan.txt |
| 63 | Sekiz yerel kanalda ihtiyaç | need.csv |
| 64 | İlk 256 dünya | raw1.csv |
| 65 | Ayrı 256 dünya | raw2.csv |
| 66 | Yerel geçmişi aynı iki ortam | red.csv |
| 67 | Unutma hızı | forget.csv |
| 68 | CPU maliyeti | time ve cpu tabloları |
| 69 | Eşleştirilmiş farklar ve özet | diff ve summary tabloları |
| 70 | Önceden kaydedilmiş koşullar ve sağlama | verdict tabloları, results.sha256 |

local.h yerel sınıfları, adresleri ve izleri, trace.h altı ağırlıkla çalışan yöntemi, study.c dünya üretimini ve ana karşılaştırmayı içerir. check.c farklı hesaplamayla sonuçların eşliğini denetler. core.c sistem başlıkları olmadan derlenir. Ana ağda bir öğrenen isteyen ve 15 sabit yardımcı var. Üç ajan tanıları ayrı küçük sınamalardır. Önceki 01–60 dizini çevrimdışı çalıştırma için gerekli değildir.

## Veriyi okuma

final01 doğrudan koşu, final02 aynı tohumlarla yerel defter tekrarıdır. İlk sürümün ana kayıtları, ek çalışmayı da içeren teslim defterinde yeniden doğrulandı. Süreler farklı olabilir. İki ana küme bağımsızdır. Yöntemler ve senaryolar aynı başlangıçları paylaşır. Tekrarlar bağımsız örnek sayılmaz. Plan ve kaynak özetleri yerel sürüm denetimidir. Dış ön kayıt yok.

raw tablosunda seed, scene, arm bir satırı belirler. need 256 ölçüm turundan yardımın mümkün olduğu tur sayısı. gate bunlardan kaçında çağrı yapıldığı, waste diğerlerinde çağrı yapılan tur sayısı. first doğru ilk eş, hit iki çağrıdan en az birinde doğru eş, used doğru yardımcıya ait düzeltmenin seçildiği tur sayısı. wins ve base toplam 65.536 kanal tahmininde yardımlı ve yerel doğru sayıları. calls ölçüm istekleri, all_calls 768 turdaki istekler. early ve late ilk ve son 64 turda ilk isabet, early_n ve late_n bu aralıklardaki fırsatlar. known 256 turda bilinen adres sayılarının toplamı. distinct çağrılan farklı adreslerin sayısı. positive gerçekleşmiş kazancı pozitif turlar. shadow aynı anlık bütçeyle denetçinin kurası. checksum karar izinin sağlama değeridir. Eylemden bağımsız geri bildirim varsayımı vardır.

summary dünya yüzdelerinin eşit ağırlıklı ortalamasıdır. recall, first, hit ve used için payda need. waste için payda 256 eksi need. Eş bulunmayan görevlerde tanımsız oran −1. diff aynı dünyada farkların ortalaması ve yaklaşık %95 aralığı, 1,96 standart hata. Çoklu sınama düzeltmesi yok. 62'de 18.432 turda yerel ikizler, 184.320 yeniden hesaplama adımı ve 314.242 istek sınandı. Kontroller biçimsel ispat değildir.

extra/results altındaki raw ve summary tabloları 63710001 ile başlayan 128 dünyadan, validation ve check tabloları 64710001 ile başlayan 256 ayrı dünyadan gelir. Ek deneyde blocks yerel 64 örneklik pencere sayısı, limit çağrılan eşten istenen 64 örneklik pencere sayısıdır. Sınırlı koşulda yalnız ilk pencere alınır. Hazır üretilmiş tüm diziler denetçide tutulur. Açıklanan haberleşme miktarı algoritmanın kullandığı mantıksal veridir.

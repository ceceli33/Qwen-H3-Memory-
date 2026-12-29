# QHM 116–119 · Bağlarca ile büyüme ve yerel düzeltme

[Çalışma kitabı · Bölüm 2](../../BOLUM_2.md) · [111–115](../bellek-111-115/README.md) · [Ana sayfa](../../README.md)

**Ağ yanlış bir yanıtı düzeltmek için bütün geçmişe dönmek zorunda mı?** QHM 119’da 40 yapay dünyada, daha önce hazırlanmış küçük bir özeti kullanarak tek düzeltme adımında 913 yanlış yanıtı düzelttik. Aynı sırada değişime açık 42 doğru yanıt bozuldu. Koruma altındaki 5.398 doğru yanıt aynı kaldı. Koruma altındaki iki yanlış da kaldı.

Her klasör ayrı bir deney ve on ardışık CPU turu içerir. Aynı ipuçları yeniden soruldu. Deneylerin görevleri ve paydaları farklıdır. Yüzdeler ardışık başarı artışları olarak okunmamalıdır.

| Deney | Temel karşılaştırma | Kayıt |
|---|---|---|
| [116 · Belleği koruma](QHM_116/README.md) | Sekiz koşulun tümünde koruma ölçütü geçti. Ek görevde %85 eşiği hiçbirinde geçilmedi. | [Ana tablo](QHM_116/denetim/ANA.csv) |
| [117 · Kapasite](QHM_117/README.md) | Sabit 64 birim 9.459, öğrenilmiş büyüme 11.456, basit kural 11.520 doğru verdi. | [Koşullar](QHM_117/sonuclar/06.json) |
| [117 · Bağlarca 3B](QHM_117_Baglarca_3B/README.md) | Ayrı bir 27 bölgeli ağda 6.467 / 6.480 yeni doğru. Eski 5.184 doğru korundu. | [48 dünya](QHM_117_Baglarca_3B/denetim/ANA.csv) |
| [118 · Büyüme ve geri çekme](QHM_118/README.md) | Aynı 5.107 / 5.400 doğru için ek bağlantı sayısı 2.574’ten 2.067’ye indi. | [Karşılaştırmalar](QHM_118/denetim/DUNYALAR.csv) |
| [119 · Yerel düzeltme](QHM_119/README.md) | 4.320 yanıtın ilk ölçümde 3.209’u, tam geçmişle 4.077’si, yerel düzeltmeyle 4.080’i doğru. | [Özet](QHM_119/denetim/OZET.csv) · [Dünya bazında](QHM_119/denetim/ANA.csv) |

## Sonuçları çevrimdışı denetleme

Depo kökünde çalıştırın. İlk denetim yalnız Python standart kitaplığını kullanır.

~~~sh
cd arastirma/bellek-116-119
python3 -B dogrula.py
~~~

Bu komut beş dosya listesini, kaynak kilitlerini, iki çalıştırmanın 50’şer turunu ve başlıca sayımları denetler. 48 turun JSON çıktısı açıktır. Öğrenilmiş katsayı içeren 118/02 ve 119/05 için ilk denetimde iki koşunun kayıtlı SHA-256 özetleri karşılaştırılır. Ölçümleri görmek için [118’in eğitim planına](QHM_118/PLAN.md) ve [119’un uyku tablosuna](QHM_119/denetim/UYKU.csv) bakın.

### Örnekleri yerelde üretme

Aynı klasörde devam edin. Deney ortamı Linux CPU, Python 3.12.16 ve NumPy 2.3.5. NumPy kuruluysa dış bağlantı, GPU veya hesap gerekmez.

~~~sh
python3 -B uret.py
python3 -B dogrula.py
python3 -B QHM_117_Baglarca_3B/kopru.py
~~~

[Üretici](uret.py) sentetik veriden 18 ikili dosya ve katsayı içeren üç JSON oluşturur. Bunlardan biri 118/02’nin 119’daki kopyasıdır. Özgün özetler uyuşmadan dosya yazılmaz. Var olan farklı içerik korunur. Sonraki denetim 50 turun tamamını dosyadan okur. Son komut 3B ağın 126 kararını yeniden okur. Bu sayı isabet sayısı değildir.

Özel kayıtlar, medya, hazır ağırlıklar ve kişisel depolama adresleri yayımlanmaz. Her klasörün SHA256SUMS listesi açık dosyalar için hazırlanmıştır. Kaynak kilitleri ve iki yürütmenin özgün zincirleri korunmuştur. İşlemci ve sayısal kitaplık farkları birebir eşleşmeyi etkileyebilir. Eşleşme, bilimsel başarı veya bağımsız laboratuvar onayı anlamına gelmez.

### Baştan çalışma

Üretimden sonra, örneğin son deney için yeni bir dizin seçin. Aşağıdaki komutlar 10 turu art arda çalıştırır ve 10 sonuç ile altı örneği karşılaştırır. Süreler ve zaman damgaları karşılaştırılmaz.

~~~sh
cd QHM_119
python3 -B yonet.py --kos yeni
python3 -B yonet.py --karsilastir sonuclar yeni
~~~

Diğer deneylerin tam tekrar komutları yukarıdaki tabloda bağlı olan çalışma notlarındadır. [Bağlarca DKA1 v2 lisansı](QHM_119/temel/temel/LICENSE.md) ve [depo lisansı](../../LICENSE.md) korunur.

<a id="gecmis"></a>
## Önceki çalışmalardan hangi fikirler işe yaradı?

[Geçmiş incelemesi](QHM_119/GECMIS.md) eski görevlerdeki sayımları içerir. Aşağıdaki karşılaştırmalar QHM 119’a aittir.

| Fikir | Yeni sınama | Sınır |
|---|---|---|
| QHM 30 · Yalnız ayrım yaratan gözlemde güncelle | [Güvenilir kaynak sabitken](QHM_119/denetim/CLOCK.csv) 3.072 kararda doğru sayısı 2.700’den 2.950’ye çıktı. | Kaynak değişince 2.624’ten 2.443’e düştü. |
| AVUL T170 · Sonradan edinilen doğruyu koru | [Sonradan gelen 1.080 yanıtın](QHM_119/denetim/OZET.csv) doğru olan 1.078’i korundu. | İki yanlış da sabit kaldı. |
| BAG-0011 · Çelişkide yeni gözlem iste | [Üçüncü rapor](QHM_119/denetim/EK_KONTROL.json) 4.320 yerine 1.364 kez kullanıldı. Üçlü çoğunluk değişmedi. | İlk iki işaret eşitse üçüncüsü sonucu değiştiremez. Simülatör raporları önceden üretti. |
| QHM 112 · Değişmeyen bölgeyi atla | [Dört bölge değiştiğinde](QHM_119/sonuclar/09.json) 432 yerine 64 aday çözümü ile aynı model oluştu. | Tüm bölgeler değiştiğinde hız artışı yoktu. |

[QHM 115’in yerel yedeği](../bellek-111-115/QHM_115/red/paket/README.md) ayrı olarak yeniden sayıldı. Önlenen 112 hatalı okumanın tümü değişen adreslerdeydi. Bu yedek 119’a eklenmedi.

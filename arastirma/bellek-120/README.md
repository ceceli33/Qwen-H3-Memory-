# QHM 120 · Öğrenen ağın 240 adımı

**Bir ağ, eski yanıtlarını koruyarak yeni bağlantı kurabilir ve artık işine yaramayan bağlantıları bırakabilir mi?** Bu deneyde yapay görüntü ve seslerden üretilmiş ipuçlarıyla küçük bir ağı sınadık. Dünya değiştikçe aynı ipucu için beklenen yanıt da değişebiliyor. Ağ önce tahmin yapıyor, ardından bazen hatalı bir geri bildirim alıyor.

[Kaybolan deneyi geri kur](#kurtarma) · [6 sayfalık rapor](QHM_120_Rapor.pdf) · [Deney notları](kaynak/DENEY_NOTLARI.md) · [Önceki deneyler](../bellek-116-119/README.md)

## Üç sayıyla sonuç

| Ölçüm | Anlamı |
|---|---|
| **240 adım** | Tek ağ 20 oturum boyunca kaydedilip yeniden açıldı. 135 eski yanıtın hiçbiri bozulmadı. |
| **311 açılış, 254 kapanış** | Aynı bağlantı tekrar açılabilir. Son durumda 135 sabit ve 57 ek bağlantı var. |
| **%91,12 doğruluk** | Ayrı 32 yapay dünyada 165.888 tahminin 151.163’ü doğru. Adresler ve ilk yanıtlar hazır verildiğinde basit oy sayacı da aynı tahminleri yaptı. |

**Küçük bir örnek düşünün.** Ağ bir şekli ve sesi birlikte algılıyor. Bağlarca, görüntü için 12, ses için 16 baytlık bir özet üretiyor. Ağ, bu ipucuyla karşılaştığında iki yanıttan birini seçiyor. Özetin 28 bayt olması, tüm ağın 28 bayt olması anlamına gelmiyor. Son kaydın boyutu 14.516 bayt.

Yarar puanı, kullanıma bağlı zayıflama, bağlantıyı geri çekme, dört adımda bir pekiştirme ve gereksiz hesabı atlama aynı ağda çalıştı. Bu kuralları araştırmacılar belirledi. Ağ, ağırlıkları ve bağlantı seçimini deneyime göre güncelledi. Uzun bir sessizlikte ek bağlar kapandı. Tek başına oy kaydı bile eski işaretleri taşıyabildi. Bu yüzden karmaşıklığın ek doğruluk sağladığını söyleyemiyoruz. Gerçek görüntüde genelleme ve elektrik tüketimi ölçülmedi.

[20 oturum](kaynak/denetim/csv/OTURUM.csv) · [240 adım](kaynak/denetim/csv/ADIM.csv) · [Son karar](kaynak/sonuclar/20.json) · [Yöntemler](kaynak/denetim/csv/YONTEM.csv) · [Yarar ve oy sınamaları](kaynak/denetim/)

<a id="kurtarma"></a>
## Her şey silinirse QHM 120’yi nasıl geri kurarım?

Bu klasör, **özgün QHM 120 deney paketinin 82 dosyasını** yeniden elde etmek için yeterlidir. Program 61 açık kaynak ve sonuç dosyasını alır, tek bir bütünlük listesi hazırlar ve 20 ağ kaydını sentetik girdilerden hesaplar. 240 ayrı adımı ve dosyaların içeriklerini özgün SHA-256 değerleriyle denetler. Hazır ağ dosyaları yayımlanmaz. Bu açık deneyi herkes yeniden üretebilir. Kişisel dosyalarınız, başka projelerin özel ağırlıkları ve sonradan yapacağınız değişiklikler bu kurtarmanın kapsamı dışındadır.

### Bilgisayarda üç adım

1. GitHub’daki yeşil **Code** düğmesinden **Download ZIP** seçin. İnen dosyayı açın. Çıkan klasörün içindeki `arastirma/bellek-120` klasöründe terminal açın. Bir yedeğiniz varsa aynı klasörü oradan da açabilirsiniz.
2. Linux üzerinde Python 3.12 ile aşağıdaki komutları çalıştırın. İlk komut eldeki açık dosyaları denetler. NumPy yüklenirken paket deposuna erişim gerekir. Aynı NumPy sürümü kuruluysa son komut tek başına çevrimdışı çalışır.
3. Sonuçta **KURTARILDI • 82/82 dosya • 20/20 ağ kaydı • 240 adım • 57 ek bağlantı** yazdığını doğrulayın. Herhangi bir adım farklıysa program yeni, tamamlanmış bir paket sunmaz.

~~~sh
python3 -B kurtar.py --kontrol
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -B kurtar.py
~~~

| Oluşan dosya | Ne işe yarar? |
|---|---|
| `kurtarilan/QHM_120_Deneyler.zip` | 82 dosyalık tekrar paketi. İkinci bir kopyayı kendi denetiminizde saklayın. |
| `kurtarilan/QHM_120/sonuclar/20.q120` | 240. adımda kaydedilmiş ağ ve öğrenme belleği. |
| `kurtarilan/QHM_120/README.md` | Deneyin baştan çalıştırılması, ölçümler ve yöntem açıklamaları. |

### Son durumu açıp deneme yapın

Aynı klasörde aşağıdaki denetimi çalıştırın. Program bütün kayıtları kontrol eder. Ardından [örnek kodu](kaynak/DENEY_NOTLARI.md) kullanabilirsiniz.

~~~sh
.venv/bin/python -B kurtarilan/QHM_120/denetim/incele.py
~~~

Bir Python oturumunu `kurtarilan/QHM_120` içinde açtıysanız aşağıdaki örnek son durumu okur. Geri bildirim olmayan tek bir deneme adımını yalnızca bellekteki kopyaya uygular. Diskteki özgün kayıt korunur.

~~~python
from pathlib import Path
from ag import Ag, np

dosya = Path("sonuclar/20.q120")
ag = Ag.ac(dosya.read_bytes())
print(ag.t, ag.tahmin().shape, int(ag.m[:, 5:].sum()))  # 240 (27, 4) 57
deneme = Ag.ac(ag.kaydet())
deneme.adim(np.zeros((27, 4), dtype="i1"))
print(ag.t, deneme.t)  # 240 241
~~~

### Sorun çıkarsa

- **Hedef zaten var.** Mevcut dosyaların üzerine yazılmaz. Örneğin `.venv/bin/python -B kurtar.py --hedef kurtarilan_2` ile yeni dizin seçin.
- **Özet uyuşmuyor.** Değiştirilmemiş GitHub ZIP kopyasını kullanın. Metin dosyalarını yeniden kaydetmek veya satır sonlarını değiştirmek karşılaştırmayı bozabilir.
- **Sayısal sonuç farklı.** Referans ortam Linux x86-64, AVX2 ve FMA3, CPython 3.12.16, NumPy 2.3.5, OpenBLAS 0.3.30 ve tek iş parçacığıdır. Bazı işlemcilerde aynı kararlar farklı sayı yuvarlamalarıyla üretilebilir. Bu durumda denetimi atlamayın. Uyumlu bir Linux ortamında tekrar deneyin.
- **ZIP özeti farklı, içerik doğrulandı.** Sıkıştırma kitaplığı değişebilir. Program önce 82 dosyanın her birini ayrı denetler, sonra ZIP’in de birebir eşleşip eşleşmediğini bildirir. İşlemci süreleri yeni ölçüm yapılmadan özgün kayıttan alınır. Tüm kontrolleri baştan koşmak için geri kurulan klasördeki README’yi izleyin.

### Kurtarma için sabit değerler

| İçerik | SHA-256 |
|---|---|
| Son ağ | `45d883b13fb68d39cd8c88bcf6fa32adc030bf4babb4bd6d94ae5dbf5530687d` |
| Özgün ZIP | `b2c28b00cf8729df7b81c153c3183b7a8f94cbbdceb7209c30379e2fcad33807` |

[Açık kaynak ve sonuç dosyaları](kaynak/ACIK.sha256) · [Kurtarma kodu](kurtar.py) · [Etkinlik kayıtları](kaynak/sonuclar/zincir.json) · [Bağlarca lisansı](kaynak/temel/temel/LICENSE.md) · [Depo lisansı](../../LICENSE.md)

# QHM 120 · Tek ağda büyüme ve küçülme

**Karar — 29 Aralık 2026.** Bağlarca ile çalışan bir ağ, belleğini sıfırlamadan beş mekanizmayı birlikte kullandı. Önceden konan teknik ve işlevsel ölçütler karşılandı. Hazır adresli görevde yalın oy sayacına göre ek doğruluk gösterilemedi. Deneyi bir mekanizma sınaması olarak saklıyoruz. Bu sonuç tek başına daha karmaşık yöntemin kullanımını gerekçelendirmiyor.

[Ön plan](PLAN.md) · [Geçmişten gelen riskler](GECMIS.md) · [Ağ](ag.py) · [Ortam](ortam.py) · [Ölçüm](olcum.py) · [Son karar](sonuclar/20.json) · [Bağlarca lisansı](temel/temel/LICENSE.md)

## Ana akış

Her oturum 12 adım sürer. Her biri aynı ağın bir önceki dosyasını açar. 240 adımın her birinde 108 değişebilir ipucuna önce tahmin verilir, sonra o adımın bildirimi alınır. Her güncelleme sonunda korunan 135 cevap ayrıca sınanır. Denetleyici gerçek işaretleri bilir. Ağın adim işlevi yalnız alınan bildirimleri görür. İlk 135 cevabın doğru işareti ilk kurulumda verilir. Değişken 108 ipucunun doğru yanıtları ağa hazır verilmez. Görüntü ve ses kayıtları sentetiktir. Aynı ipuçları sırayla tekrar sorulur.

- Tek ağda 24.173 / 25.920 doğru, 32.400 koruma kontrolünde 0 bozulma. 135 farklı eski yanıtın her biri 240 defa sınanır. Açılma ve kapanma sayıları tekrarları içerir. 311 açılma, 254 kapanma, 57 etkin ek bağ. 135 sabit bağ ayrıca var.
- Eşli iki karşılaştırma grubunda 32 dünya, 151.163 / 165.888 doğru. Tam ağın, yalın ağırlık çözücünün ve hazır adresli oy sayacının tahminleri birebir aynı. Hesap atlandığında 663.552 yerine 74.080 yerel aday çözümü yeterli oldu. Tam taramanın aynı hesaplama kuralını uyguladığı denetlendi.
- Dört yeni dünyada 960’ar adımlık uzun akışta 377.897 / 414.720 doğru. Her dünyada 135 başlangıç yanıtı yine korundu. Bu dört çalışma 240 adımlık birincil ağın devamı değildir.

[240 adım](denetim/csv/ADIM.csv) · [20 oturum](denetim/csv/OTURUM.csv) · [Yöntemler](denetim/csv/YONTEM.csv) · [Dünyalar](denetim/csv/DUNYA.csv) · [Kesinti](denetim/csv/KESINTI.csv)

## Beş mekanizma

1. Bağ susturulduğunda işareti değişecek ve gözlenmiş bir tahmin varsa açık ve kapalı seçenekten hangisinin bildirime uyduğu puana yansır. Puan −3 ile +3 arasında kalır. Ağırlık işareti dönerse eski puan sıfırlanır.
2. Sekiz adım ayrım yaratmayan ek bağ kapatılmaya aday olur. Yaş, katkısız geçen süreyi temsil eder. Sönme burada kesikli bir seçimdir. Sayısal ağırlık her adımda sabit oranda azaltılmaz.
3. Her bölgede 4 isteğe bağlı bağ için 16 olasılık vardır. Hata, süresi dolan bağ, boyut, yarar ve maske değişimi sırasıyla değerlendirilir. Aday önce geçici hesaplanır. Kabulde yalnız o bölgenin ağırlıkları ve maskesi değişir. Kapanma olan bir bölgede başka bağlar ve ağırlıklar da değişebildiğinden bütün kazanç tek kapamaya atfedilemez.
4. Dört adımda bir puanı en az 2 olan bağ 32 adımlık korumaya geçebilir. Yarar negatife dönerse bu statü kalkar. Tam sessizlikte süresi dolmamış güçlü komşu aynı anda silinemez. Uyku bu dönemsel pekiştirme işlemidir. Tekrar yeni oy vermez. Aynı mekanizmayı her adımda uygulayan kontrol benzer sonuç verdi.
5. Yanıt değişikliği veya sönme ihtiyacı olmayan bölgede 16 çözüm atlanır. Tahmin, oy ve yarar hesabı sürer. Tek işlemcide süreler ayrıca ölçülür. Elektrik sayacı yoktur.

QHM 119’dan gelen 5×4 koruma yönü, kalıntı ve marj her bölge için 22 sayı tutar. Her yeni katsayı kümesi sabit beş katsayı ile bu yönlerden doğrudan hesaplanır. Böylece eski ağırlıklara tekrarlı yuvarlama eklenmez. Bu kısıt ve seçim sırası programlanmıştır. Korunmuş işaret hatalı olsaydı düzeltilemeyecekti. Temel koddan kullanılan dosyalar 117–119’a aittir. Önceki sürümlerin tam deney klasörleri değildir.

## Karşılaştırma anahtarı

| Kod | Değişiklik |
|---|---|
| tam / tara | Seçici çözüm / her bölgede aynı hesabı yapma. Her adımda kip dışında tüm öğrenme durumu eşittir. |
| sabit / son | Başlangıç ağırlıkları sabit / yalnız son görülen işaretle yerel çözüm. |
| basit | Doygun oyla yerel çözüm. Yarar, sönme ve pekiştirme kararı uygulanmaz. |
| secimsiz | Yarar izi hesaplanır ve pekiştirmeyi etkiler, bağ seçiminde doğrudan puan terimi kaldırılır. |
| puansiz | Puan sıfırdır. Bu nedenle pekiştirme de devreye girmez. |
| sonumsuz / buyu | Yaş nedeniyle kapanma kaldırılır / ayrıca hiçbir ek bağın kapanmasına izin verilmez. Geri çekmenin etkisi için bu iki kolu kıyaslayın. |
| uykusuz / aninda | Ömür uzatma yok / uzatma her adım mümkün. |
| oy | Hazır adreste birikimli işaret ve son yanıt. İlk tahmin ağdan verilir. Tam ağda da ayrı 108 baytlık oy dizisi bulunur. |

CSV'de dogru bildirim öncesi, son_dogru aynı hedefe karşı güncelleme sonrası isabettir. ek, günlük ve toplu tablolarda etkin ek bağ sayısının adımlar üzerinden toplamıdır. son_ek bitişteki sayıdır. cozum dört değişkenli aday sayısıdır. pekis, puan, son ve eksi sırasıyla pekişme, işaretli puan katkısı, süreye bağlı kapanma ve kapanırken negatif puan taşıma sayısıdır. Aynı bağ iki kapanma ölçütüne de girebilir. Geri çekme yaşanan bölgelerde eşzamanlı düzelen ve bozulan yanıtlar geri_iyi ve geri_kotu alanlarındadır. CI farkları yüzde puan cinsinden tam eksi ilgili kontroldür. Bu denemeler tek laboratuvar tekrarlarıdır.

## Çalıştırma

Linux CPU, Python 3.12.16 ve NumPy 2.3.5 kullanıldı. NumPy kuruluysa ağ bağlantısı, hesap veya GPU gerekmez. Süre ölçümleri Linux üzerinde işlemciye sabitleme kullanır. Farklı sayısal kitaplıklar, donanım ve iş parçacıkları birebir eşleşmeyi etkileyebilir. Aşağıdaki komutları QHM_120 içinde çalıştırın. İlk iki komut dosyaları denetler. Son iki komut yeni bir dizine baştan koşar ve süre kayıtları dışındaki 40 dosyayı karşılaştırır.

~~~sh
python3 -B yonet.py
python3 -B denetim/incele.py
python3 -B yonet.py --kos yeni
python3 -B yonet.py --karsilastir sonuclar yeni
~~~

[Kaynak kilidi](sonuclar/kilit.json) · [Birinci zincir](sonuclar/zincir.json) · [İkinci zincir](denetim/TEKRAR.json). Hesap kayıtları her aşamada eşleştirilir. Ölçülen süreler eşlik iddiasına dahil değildir.

### Kaldığı yerden devam

~~~python
from pathlib import Path
from ag import Ag
ag = Ag.ac(Path("sonuclar/20.q120").read_bytes())
print(ag.t, ag.tahmin().shape, ag.m[:, 5:].sum())
~~~

Güncel 108 ipucunun sırası bölge × dört ipucudur. Yeni bildirim alındığında ag.adim çağrısına 27×4 biçiminde −1, 0 veya +1 tam sayı matrisi verilir. Sıfır rapor yok demektir. Bir adım ilerlemek süreleri değiştirebilir. ag.kaydet çıktısını yeni bir dosyaya yazın. 14.516 bayt tam devam kaydı, 7.819 bayt ise son anda yalnız ileri okuma ağıdır. Kullanılan bellek alanları örtüştüğü için bu iki sayı toplanmaz. Bağlarca içeriği olay başına 28 bayttır. Geçici çalışma dizileri bu sayılarda yoktur. Bütünlük denetimi yanlış işareti ayırt etmez.

## Sonradan eklenen üç sınama

Ana ölçütleri değiştirmeden ayrı tohumlarda yapıldı. Üçü de JSON çıktısını terminale verir.

~~~sh
python3 -B denetim/budama.py
python3 -B denetim/oy_izi.py
PYTHONPATH=. python3 -B denetim/yalin.py
~~~

[Zorunlu kapatma](denetim/budama.json) · [Oy izini silme](denetim/oy_izi.json) · [Hazır adresli CPU kıyası](denetim/yalin.json). Bağ kapatma testinde 16 dünya ve ikişer veya daha çok ek bağ bulunan bölgelerde eşit sayıda kapatma vardır. Oy silme deneyinde aynı durumdan ayrılmış kopyalardan yalnız birinin oy sayacı sıfırlanır. Ham oy kıyasında adresleme ve ilk tahmin hazırdır. Yalnız güncelleme ve okuma döngüsü ölçülür. Ana zamanlandırma ise dört kayıt ve yeniden açmayı da içerir.

Bu özel arşiv öğrenme durumlarını içerir. Herkese açık paylaşım için durum dosyaları ayrılmalıdır.

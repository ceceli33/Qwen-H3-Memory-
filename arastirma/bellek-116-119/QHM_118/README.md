# QHM 118 · Bağlarca ile büyüme ve geri çekme

> **İlk çalıştırma** · Bu dizinde önce `python3 -B ../uret.py` çalıştırın. [Yerel üretici](../uret.py), üç deney için gereken sentetik ağları, örnekleri ve öğrenilmiş katsayıları özgün deney kodundan hesaplar. Kayıtlar yalnızca bilgisayarınızda oluşur. [Tüm deneyleri denetleyin](../README.md).

29 Aralık 2026 · Üç uzman ajan ve koordinatör · 10 ayrı CPU süreci, ardından temiz kopyada aynı deneylerin tekrarı

**Kısa hüküm.** İlk yanıtların hepsi doğruysa ağ yerinde kalabiliyor. İki yeni gözlemle bağlantılarını yeniden seçebildiğinde, sadece büyümeye izin verilen ağın doğruluğuna daha az ek bağlantıyla ulaşıyor. Öğrenilmiş seçici basit kuralı geçmedi. Kopya raporlar ve yüksek duyusal gürültü hâlâ zor.

## Hızlı erişim

- [Plan](PLAN.md) ve [çalıştırma öncesi dosya özetleri](sonuclar/kilit.json)
- [10 turun kaydı](sonuclar/zincir.json) ve [ikinci yürütme](denetim/TEKRAR.json)
- [Son kararlar ve yeniden açma](sonuclar/10.json) ve [14 çıktı karşılaştırması](denetim/ESLIK.txt)
- [Dünya başına ana sayımlar](denetim/DUNYALAR.csv) ve [örnek ağdaki ek bağlantılar](denetim/BAGLAR.csv)
- [Duyusal yöntem](DUYU.md) · [Büyüme kontrolü](BUYUME.md) · [Uyku kontrolü](UYKU.md)
- [Duyusal sonuçlar](denetim/DUYU.csv) · [Büyüme sonuçları](denetim/BUYUME.csv) · [Uyku sonuçları](denetim/UYKU.csv)
- [Bağlarca lisansı](temel/temel/LICENSE.md)

## Yeniden çalıştırma

Linux, Python 3.12.16 ve NumPy 2.3.5 ile denendi. Tek dış Python bağımlılığı NumPy. Aynı ortamda GPU, ağ bağlantısı, önceden kurulmuş büyük model veya Drive gerekmez. QHM_118 dizininde şu komutları sırasıyla çalıştırın.

~~~sh
python3 -B yonet.py
python3 -B yonet.py --kos yeni
python3 -B yonet.py --karsilastir sonuclar yeni
~~~

İlk komut arşiv sonuçlarını ve zinciri denetler. İkinci komut yeni ve daha önce var olmayan bir klasörde 10 oturumu sırayla başlatır. Bilimsel bir hedef kaçırılınca sonuç saklanır. Teknik denetim bozulursa işlem durur. Üçüncü komut 10 JSON ve 4 örnek dosyayı bayt bayt karşılaştırır. Farklı işlemcilerde veya sayısal kitaplıklarda kayan nokta farkı görülebilir. Saatler ve süreler karşılaştırılmaz. İkinci çalıştırma bağımsız dış laboratuvar tekrarı sayılmaz.

## Öğrenilmiş ağı doğrudan okuma

~~~python
from pathlib import Path
from birlesim import oku_dka
p = Path("sonuclar/ornek")
bank = (p / "olay.avb").read_bytes()
for name in ("gunduz.b3d", "gece.b3d"):
    model = (p / name).read_bytes()
    answers = oku_dka(model, bank)
    print(name, len(answers), answers[:8])
~~~

Az önceki kod yalnız model ve olay dosyasını okur. Zaman damgaları hedef değildir. Tam olarak aynı yeniden değerlendirme işlemi için başlangıç ağırlıkları, olay geçmişi, ilk ve sonraki raporlar ile adayların hesaplanması gerekir. 17.186 baytlık iz.npz denetim kaydı puanlama hedeflerini de içerir. Yeniden seçim bu hedefleri kullanmaz. Yalnız gece ağı ve halka birlikte 11.895 bayttır. Bu iki dosya sürekli eğitimin bütün durumunu içermez. Tur 10 modeli geri açar, aynı kodlarla kararları karşılaştırır, son seçimi kayıtlarla yeniden üretir. İlk görüntü veya ses dosyası geri kazanılamaz.

## On turda ne yapıldı?

| Tur | Kapsam | Birincil bulgu |
|---|---|---|
| [01](sonuclar/01.json) | 117 örneği ve kayıt biçimi | 126 karar kayıtla aynı. 28 bayt özet ve 4 bayt üst bilgi. |
| [02 · yerelde üret](../uret.py) | Eğitim ve kalibrasyon | Duyusal sınır 36/96. Ayrı kollarda 73 ve 4 katsayı. |
| [03](sonuclar/03.json) | Tek duyu ve gürültü | 0,03 sapmada görüntüden 2.012, sesten 2.016 doğru eş. Her yönde 2.016 arama. |
| [04](sonuclar/04.json) | 64–96 birimli ağ | 128 durgun dünyada büyüme yok. İki kusursuz düzeltme geldiğinde 128/128 küçük ağa dönüş. |
| [05](sonuclar/05.json) | Kanıt ve bekletme | Bağımsız dört ek bildirimle 753/768. Gizli kopyada 583/768. |
| [06](sonuclar/06.json) | 27 bölge, 12 dünya | Durgunken sıfır ek bağ. Temiz yeni işaretlerde 1.616/1.620. |
| [07](sonuclar/07.json) | A grubu, 20 dünya | İlk raporda 2.019/2.700. İki ek gözlemden sonra 2.561/2.700. |
| [08](sonuclar/08.json) | B grubu, 20 dünya | İlk raporda 2.025/2.700. İki ek gözlemden sonra 2.546/2.700. |
| [09](sonuclar/09.json) | Yanıltma ve geri alma | Sahte ihtiyacı destekleyen kopyalarla 397 bağ kaldı. İki hatasız yeni bildirimden sonra hepsi geri çekildi. |
| [10](sonuclar/10.json) | Yeniden açma | 126 kayıt tekrar okundu. 6/6 bozulan dosya reddedildi. Basit kurala üstünlük ölçütü geçmedi. |

## Ne öğrenildi?

Ana ağ, QHM 117’nin 27 bölgeli kafesini ve DKA1 v2 duyusal belleğini kullanır. 27 bölgede dörder eski ve beşer yeni kayıt vardır. 135 başlangıç bağlantısına en çok 108 bağ eklenebilir. Her bölge için 16 maske çözülür ve ilk ağırlıkları değiştirmeme seçeneği de adaydır. Eski çıkışlar, izin verilen güncelleme yönlerini kısıtlayan sayısal çözümle korunur. Basit kontrol ilk rapor ve iki ek gözlemin çoğunluğuna göre adayı puanlar. Öğrenilmiş yöntem tek bildirim, tam uzlaşı, ilk rapora karşı iki oy ve ayrışan iki ek oy için beklenen katkıları ayrı öğrenir. Eğitimde gelecekteki bağımsız raporu tahmin eder. Her iki yöntem de ek bağlantı başına 0,06 doğru bedeli kullanır.

Gündüz modeli geçicidir. Gece aşamasında o ana kadar gözlenen raporlar, başlangıç ağı ve olay izleriyle yeniden çözüm yapılır. Önceki bağlantı kümesi eşitlikte tercihi belirler. Böylece aynı bağlantı korunsa bile ağırlığı değişebilir. Gece yeniden seçilen ağ diske kaydedilip ayrı süreçte açılmıştır. Bu yapıda sonraki günler boyunca devam eden bağımsız eğitim gösterilmedi.

40 dünyada 4.044/5.400 geçici doğru, 5.107/5.400 kalıcı doğru oldu. 1.098 yanlışı düzeltirken 35 doğru kaybedildi. Bu 35'i yeni işaretlerden sayıyoruz. Önceden korunan 4.320 doğruya zarar gelmedi. Gece ile aynı gözlemleri doğrudan kullanan yöntem de aynı kararları verdi. Salt bekleme etkisi gösterilmedi.

Yalnız büyüyen ağ 2.574 ek bağ kullandı. Yeniden seçimle 2.067 ek bağ yetti. Fark 507 ek bağ, başlangıç bağlantıları dahil edilince toplamda %6,36, örnek model biçiminde ortalama 63,375 bayt tasarruftur. CPU veya enerji tasarrufu ölçülmedi. İlk 2.053 ek bağdan 518’i bırakıldı ve 532’si sonradan geldi. İlk dönemdeki gözlemlerle tek bağı çıkarıp yeniden çözerken 163 çıkarma iyileştirdi, 204 kötüleştirdi, 151 değiştirmedi. Çoklu değişimin tekil nedeni buradan çıkarılamaz.

09. turda kopyaların sahte ihtiyacı kalıcılaştırdığı koşulda, %10 hata olasılıklı iki yeni gözlemle geçmişi baştan çözen yöntem 318 bağ çekti, 27 ekledi ve 1.537/1.620 doğru verdi. Aynı bildirimlerle ilk ağırlıklara dönmeden yalnız etkin bağları kapatan basit kontrol 117 bağ çekti ve 1.275/1.620 doğru verdi. Bu ikinci kontrol de korunacak eski girdileri kullanır. Geçerli gözlem ile kopya arasındaki farkı her zaman dış bilgi olmadan anlamak mümkün olmadı.

## Kullanım sınırları

Bu bir işaret hatırlama laboratuvarıdır. Ağırlık hesapları yüksek hassasiyette yapılır. Dört bit, duyusal kaydın özelliğidir. 64–96 birimli seçici ve 56 girdili kaynak denetimi iki ayrı yardımcı deneydir. Bunların kazanımlarının tümünü aynı ağda topladığımızı iddia etmiyoruz. 117 içinden yalnız gerekli kaynak ve arşiv bileşenleri taşındı. Eski dosyalara ait belgeler 117'nin durumunu tarif eder. Gelecek adımı küçük tutmak için ağırlıkların tamamını geri çağırmadan kullanılan yerel düzeltmeyi ölçmek önerilir. Sonraki [QHM 119 deneyi](../QHM_119/README.md) bu soruyu sınadı.

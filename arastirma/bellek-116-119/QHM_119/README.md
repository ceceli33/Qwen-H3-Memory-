# QHM 119 • Bağlarca ile yerel düzeltme

> **İlk çalıştırma** · Bu dizinde önce `python3 -B ../uret.py` çalıştırın. [Yerel üretici](../uret.py), üç deney için gereken sentetik ağları, örnekleri ve öğrenilmiş katsayıları özgün deney kodundan hesaplar. Kayıtlar yalnızca bilgisayarınızda oluşur. [Tüm deneyleri denetleyin](../README.md).

29 Aralık 2026 • 3 deney uzmanı, geçmiş araştırma uzmanı ve koordinatör • CPU

**Ana sonuç.** 40 yapay dünyada 4.320 yakın ilişki için ilk doğru sayısı 3.209’du. Yeni bildirimlerle ve yalnız yerel düzeltmeyle 4.080’e ulaşıldı. Tam geçmişi kullanan 118 yöntemi 4.077 verdi. Bu üç yanıtlık fark bir üstünlük kanıtı sayılmaz. Önceden doğru 4.320 eski ve 1.078 daha yeni yanıt yerel düzeltme sırasında bozulmadı. Korunan iki yanlış da değişmedi. 28 baytlık Bağlarca olay özeti bütün kollarda aynı kodlayıcıdan geçiyor.

## Başlangıç

Linux CPU, Python 3.12.16 ve NumPy 2.3.5 ile doğrulandı. NumPy dışında Python kütüphanesi gerekmiyor. Ağ bağlantısı, model indirme, Drive veya GPU gerekmiyor. QHM_119 dizininde çalıştırın.

~~~sh
python3 -B yonet.py
python3 -B yonet.py --kos yeni
python3 -B yonet.py --karsilastir sonuclar yeni
~~~

İlk komut zinciri denetler. İkinci komut var olmayan yeni bir klasör açıp 10 ayrı süreci sırayla çalıştırır. Üçüncü komut 10 JSON ve 6 örnek dosyayı bayt bayt karşılaştırır. Süre ölçümleri ve günlükler değişebilir, bu karşılaştırmaya girmez. Farklı sayısal kitaplık ve işlemcilerde yuvarlama farkı görülebilir. Kaynak kilidi [kilit.json](sonuclar/kilit.json), ilk yürütme [zincir.json](sonuclar/zincir.json), ikinci yürütme [TEKRAR.json](denetim/TEKRAR.json) ve [eşlik kaydı](denetim/ESLIK.txt) ile incelenebilir. Bu bir iç tekrardır. [Önceki deneylerden seçilen fikirlerin sonuçları](../README.md#gecmis) da ayrı olarak verilmiştir.

## Güncel örnek ağı açma

~~~python
from pathlib import Path
from yerel import oku_dka, apply_local, np
p = Path('sonuclar/ornek')
model = (p/'yerel.b3d').read_bytes()
bellek = (p/'olay.avb').read_bytes()
print(oku_dka(model, bellek)[:8])
g, x, t = [np.load(p/(s+'.npy'), allow_pickle=False) for s in ('yon','kod','hedef')]
son, sayim = apply_local((p/'ilk.b3d').read_bytes(), g, x, t)
assert son == model
print(sayim)
~~~

Örnekte ilk.b3d başlangıçtan önceki eski model değildir. QHM 118 algoritmasıyla ilk bildirimleri işlemiş, güncel ağdır. hedef.npy, simülasyondaki gözlemlerin çoğunluk işaretidir. Değerlendiricinin gizli doğrularını içermez. Çalışan modelin 126 yanıt vermesi tek başına isabet sayısı değildir.

## Düzeltme nasıl çalışıyor?

Her dünyada 27 bölgeye dokuzar olay düşer. Olay başına dört bitlik 24 görüntü ve 32 ses özelliği saklanır. Başlıklarla 126 kayıtlık halka 4.096 bayttır. 118'den taşınan temelde sentetik RGB ve PCM üretilir. Uçtan uca ana deneyde aynı ipuçlarının ikili yanıtları tekrar sorulur. Farklı sahnelere genelleme ölçülmez. Yardımcı deneyler doğrudan sentetik vektörleri kodlar.

**Koruma.** İlk dört eski olay ve ilk yeni olay için etkinlik matrisini H = [A B] olarak ayırıyoruz. A beşe beş, B beşe dört. Bölge başına D = −A⁻¹B bir kez hesaplanıyor. Eski örnekler düzelticiye iletilmiyor. Eklenecek dört ağırlıktaki değişim u ise ilk beş ağırlığa D u ekleniyor. Böylece tam aritmetikte A D u + B u = 0. Hata sınırı ve en küçük çıkış marjı, sayısal riske karşı ek denetim sağlıyor. İşlem tek yazım için sınandı. Aynı özeti sınırsız yazımla kullanma güvencesi yok. A tekil olursa bu sürümde çözüm durur. Çok sayıda örnekten korunan yönler nasıl seçilecek sorusu açık.

**Maliyet.** Girdi olarak güncel ağ, yön başına 20 katsayı ve iki güvenlik sayısı (27 × 22 × 4 = 2.376 bayt), son 108 kod (3.024 bayt) ve gözlenen raporlar gerekiyor. Kodlar son halkadan alınabilir. Örnek dosyalarında doğrulama için ayrı kopya da var. Model dosyası ve halka tek başına eğitime devam etmeye yetmez. 28 bayt salt duyusal içeriktir. Hesaplamada yüksek hassasiyet kullanılır.

**Seçim.** İlk iki işaret ayrışırsa üçüncü gözlem istenir. Her bilgi kaynağının yanıtını simülatör önceden üretir. Seçici yalnız gerekli üçüncü raporu kullanır. Üçlü çoğunlukta bu eşlik matematiksel olarak beklenir. Aynı sayıda rastgele ek sorgu isteyen kol, sorgu gelmediğinde ilk bildirimi tutar. Daha güvenilir ikinci bildirimi tutan güçlü alternatif ayrıca [denetim/ek_kontrol.py](denetim/ek_kontrol.py) ile karar düzeyinde hesaplandı. Bu sonradan yapılan kontrolde üçüncü oylar rastgele seçildiğinde 3.935, çelişki odaklı seçildiğinde 4.080 doğru rapor vardı. Ayrı bir ağı yeniden eğitmedik.

**Yerel karar.** Dört değişebilir bağın 16 altkümesi denenebilir. Önce gözlenen hata sayısı, sonra ek bağ sayısı, sonra değişim sayısı küçültülür. Sayısal çözüm ve sıralama tasarımdır. Yeni sonuç, bu kuralın bağımsız olarak öğrenildiği anlamına gelmez. 118 tam geçmiş kolu tüm girdileri ve eski ağırlıkları kullanır ve 5. yanıtı da değiştirebilir. Dolayısıyla eşit kısıtlı bir maliyet yarışı değildir. Tam tarama ise aynı 119 yerel yöntemini her bölgede hesaplayıp sonucu değişmeyen bölgelere yazmayan eşdeğer kontroldür.

## Deneyler ve kayıtlar

| Tur | İçerik | Kayıt |
|---|---|---|
| 01 | 118 son modelinden 126 karar ve DKA1 biçimi | [01](sonuclar/01.json) |
| 02 | Tek dünyada yerel düzeltme ve örnek dosyaları | [02](sonuclar/02.json) |
| 03 | Ayırıcı kanıt geldiğinde fayda izini güncelleme | [CLOCK](denetim/CLOCK.csv) |
| 04 | Seyrek kullanım ve ters ödül | [Zayıflama](denetim/ZAYIFLAMA.csv) |
| 05 | 8 izli pekiştirme ve eş sırada uyanık kontrol | [Uyku](denetim/UYKU.csv) |
| 06–07 | 20 + 20 dünya, ortalamalar ve eşli farklar | [A](sonuclar/06.json) · [B](sonuclar/07.json) · [Özet](denetim/OZET.csv) |
| 08 | Kopyalar, yanıltıcı ihtiyaç, yarar ve geri çekme | [Yarar](denetim/YARAR.csv) · [Koşullar](sonuclar/08.json) |
| 09 | 5 yük düzeyinde gerçek CPU süreleri | [Süreler](denetim/SURE.csv) |
| 10 | Yeniden açma, 6 bozuk kopya ve ana kararlar | [10](sonuclar/10.json) |

[Plan](PLAN.md) · [Geçmişten dört fikir](GECMIS.md) · [Uyku yöntemi](UYKU.md) · [Zayıflama yöntemi](ZAYIFLAMA.md) · [Ölçüm yöntemi](MALIYET.md) · [Dünya bazında 584 satır](denetim/ANA.csv) · [Bağlarca lisansı](temel/temel/LICENSE.md)

08’de “temiz” ilk raporun hatalı olabildiği, iki ek gözlemin ise kusursuz olduğu koşuldur. “Durgun” üç doğru rapora rağmen ilk sayısal çözümden kalan hataları sınar. “Sahte” durumunda başlangıç yanıtları doğruyken ilk rapor yanıltır. “Kopya” durumunda iki ek rapor aynı yanlışı tekrarlar. Korunan ilk yeni kaydın ilk bildirimi her durumda doğru tutulur. Bununla birlikte sayısal çözüm bu kaydı her zaman öğrenememiştir.

## Sınır

Uykudaki güçlendirme, zayıflama ve bağlantı faydası ayrı kontrollerde ölçüldü. Üçü henüz tek bir sürekli öğrenen ağda birleşmedi. Uyku kontrolünde korunan eski doğrular zarar görebiliyor. Daha az doğrusal sistem çözülmesi joule tasarrufunu ölçmez. QHM 120 başlatılmadı.

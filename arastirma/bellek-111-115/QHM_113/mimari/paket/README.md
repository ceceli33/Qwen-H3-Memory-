# QHM 113 · Doğrulamayı ayrı bir ağ mı öğrenmeli?

## Ön plan

Bu bağımsız CPU alt deneyi, ilk sınamadan önce şu hipotezi kaydeder. Dört kaynağın güvenini ayrı hedefle öğrenen küçük bir devre ve onun çıktılarını kullanan hakem, aynı bilgiyi tek gövdede işleyen ağdan daha az yanlış eylem seçebilir. Ortak hata kopyalandığında ve kaynakların güveni değiştiğinde bu üstünlüğün korunması gerekir.

- Birincil karşılaştırma iki sinir ağının **gerçek eylem isabetindeki eşlenmiş farkı**. Başarı için iki ayrı sınama grubunun her birinde, altı ortama ve başlangıçlara eşit ağırlık veren farkın %95 yeniden örnekleme aralığının alt sınırı sıfırı geçmeli. İki ayrı grupta sabit adreslerdeki isabet veya değişimi ve dönüşü birlikte izleme ortalamada gerilerse koşulsuz üstünlük ilan etmeyeceğiz.
- 113700–113747 eğitim, 113748–113763 geliştirme, 113764–113827 ilk sınama, 113828–113891 ikinci sınama. İlk sınamada çalışma aralığından yeni başlangıçlar, ikincide daha hızlı kaynak bozulması ve daha zor geri bildirim. Her başlangıçta aynı altı ortamı, 12 adresi ve 96 turu eşleştir. İlk 16 tur puan dışında kalsın. Tüm yöntemler aynı olayları görsün. Eğitimde yöntem başına ilk, ikinci ve üçüncü geçiş arasından geliştirmedeki gözlenebilir eylem sonucu isabetiyle seçim yapılacak.
- Her olayda eylemi sabitle, üç olay sonra varsa sonuçla öğren. Gerçek durum, doğru kaynak, kopya bayrağı, koşul adı ve değişim takvimi ağa verilmez. Ağın eğitim sinyali sonradan görülen eylem sonucundan çıkarılan işarettir. Bu işaret bazı ortamlarda yanlış olabilir.
- Hakemli aday 240, tek gövdeli ağ 241 eğitilebilir katsayı kullanır. Kontroller eşit oy, güven ağırlıklı oy, aynı iki devreyi tek amaçla eğitme ve sınamada ağırlık güncellemesini kapatma. Sınama başlangıcında tüm modeller aynı seçilmiş eğitim durumlarına döner. Çevrimiçi güncellemeler başka başlangıç veya ortama taşınmaz.
- Sabit adres isabetini, değişim ve dönüş sonu isabetini, her iki sonu birlikte doğru karşılama oranını, yanlışta uzun takılmayı ve sonuç sinyalinin gerçek doğrulukla ayrışmasını ayrıca raporla. Bellek korunumu hakkında yalnızca eylem davranışından çıkarım yap. Bu alt deney kalıcı bir öğrenci dosyası üretmez.

## Uygulama

Her adresin eski işareti +1’e göre kodlanır. Altı adres sabit, altısı değişkendir. Değişenlerde işaret adres başına rastgele seçilmiş 29–38. turlarda ters döner, 69–78. turlarda geri gelir. Her tur adres sırası karıştırılır. Öğrenci eski işareti referans olarak kullanabilir. Hangisinin değişeceğini bilmez.

Dört kaynağın rolleri A’da 24, B’de 11 turda bir döner. Başlangıç güvenilirlikleri 0,97, 0,85, 0,66 ve A’da 0,38, B’de 0,22. En güvenilir rol kendi dönemi içinde de zayıflar. Altı ortamın her birinde yeni bir akış üretilir.

| Ortam | Kaynaklar ve sonraki eylem sonucu |
|---|---|
| independent | Dört ayrı oy |
| two_copies | İkinci kaynak ilkini kopyalar |
| burst | Üç kaynak 18–29, 45–60 ve 81–89. turlarda birlikte gerçeğin tersini verir |
| rare | İkinci kaynak ilkini kopyalar. Sonuç görülme olasılığı A’da %6, B’de %3,5 |
| shared_clean | Dört kaynak aynı alternatif değişim takvimini izler. Eylem sonucu ayrı üretilir |
| shared_misleading | Dört kaynak ve eylem sonucu aynı alternatif işareti izler |

Alternatif takvimde değişen altı adres yeniden seçilir ama adres başına değişim saatleri korunur. İlk beş ortamda deneme işareti A’da %94, B’de %81 doğru. Seyrek ortam dışında olayların yaklaşık dörtte biri sonuç verir. Eylem +1 ya da −1, görünür ödül ise eylem ile deneme işaretinin çarpımıdır. Deneme işareti eylem ve ödülden geri kazanılabildiği için farklı eylemler seçen yöntemler aynı bilgiyi görür. Sonucun gelip gelmeyeceği önceden bildirilmez. Denemeye ayrılacak olaylar dışarıdan rastgele seçilir. Bu bir etkin sorgu seçimi deneyi değildir. Son üç olayın sonucu akış bitene kadar ulaşmaz.

**Girdiler.** Her kaynak için oy, iki zaman ölçeğinde geçmiş ödül uyumu, sonuçla ortak uyuşmazlık, diğer oylarla güncel uyum ve aynı adresteki oy geçmişi kullanılır. Adresin sonuç geçmişinin hızlı ve yavaş ortalamaları, en son işareti ve sonuca uzaklığı da eklenir. Bu 28 özellik aynı sırayla her sinirsel kola verilir. Geçmiş ortalamalarının güncelleme hızları elle belirlendi.

- Tek gövde 28 → 8 → 1.
- Ayrı öğrenmede dört kaynağa uygulanan ortak 6 → 6 → 1 doğrulayıcısı, her oyun sonradan görülen işaretle uyuşmasını öğrenir. 36 → 5 → 1 hakemi 28 girdiye ek olarak dört güven tahmini ve oylarla çarpımlarını alır. Hakemin kaybı doğrulayıcıya geri gitmez.
- Tek amaçlı çift devre aynı mimariyi yalnız nihai seçim hatasıyla birlikte eğitir.
- Donmuş kollarda seçilen ağ ağırlıkları sabittir. Geçmiş özellikler güncellenir. Basit kontroller eşit oy, yakın dönemdeki sonuç uyumuyla ağırlıklı oy ve daima önceki işareti seçmedir. Eşitlikte eski işaret seçilir.

Gizli birimler tanh, çıktı iki kutuplu lojistik olasılıktır. Toplu eğitimde 64 gözlemli gruplar ve hareketli momentlere göre ölçeklenen gradyan, çevrimiçi öğrenmede 0,012 adımlı stokastik gradyan kullanılır. Eğitime ulaşan 72.146 gözlemin her karıştırmada tam 64’lü grupları işlendi. Geliştirmede 24.286 gözlemde üç model için de üçüncü geçiş seçildi. 240 ve 241 sayıları etkin öğrenilebilir katsayılardır. Devrelerin işlem yükü, eğitim hedefleri ve çalışma belleği eşitlenmedi.

## Sonuç

**Önceden tanımlanan üstünlük koşulu geçmedi.** Her grupta 64 başlangıç, altı ortam ve 368.640 puanlı eylem var. Ayrı öğrenme, tek gövdeye göre A’da 114 ve B’de 2.064 daha az doğru eylem üretti. Yüzde puan farkları A’da −0,031 (%95 aralık −0,136 ile +0,070), B’de −0,560 (−0,776 ile −0,343).

| Eylem isabeti | A | B |
|---|---:|---:|
| Tek gövde | %91,220 | %85,580 |
| Ayrı öğrenilen doğrulayıcı ve hakem | %91,189 | %85,020 |
| Aynı iki devre, tek amaçla eğitim | %91,658 | %85,961 |
| Tek gövde, sabit ağırlıklar | %91,060 | %85,092 |
| İki devre, ayrı eğitimden sonra sabit ağırlıklar | %91,400 | %86,553 |
| Eşit oy | %73,443 | %72,466 |
| Güven ağırlıklı oy | %80,741 | %76,347 |
| İlk işareti koru | %74,989 | %75,035 |

| Ayrı öğrenilen hakem eksi tek gövde, yüzde puan | A | B |
|---|---:|---:|
| Bağımsız kaynaklar | +0,184 | −0,433 |
| Aynı oyu veren iki kaynak | 0,000 | +0,021 |
| Üç kaynak birlikte geçici olarak yanılıyor | +1,455 | +1,392 |
| Seyrek sonuç | −0,506 | −2,625 |
| Dört kopya, dışarıdan ayrı sonuç | −1,299 | −1,711 |
| Dört kopya, aynı yanlışı ödüllendiren sonuç | −0,020 | −0,003 |

**B grubunda ne pahasına uyum sağladı?** Ayrı eğitim, değişen adreslerde ters kuralın geçerli olduğu sırada 63.915 doğruyu 69.075’e yükseltti. Sabit adreslerde 166.004 doğru 160.996’ya düştü. En az dört ardışık hatalı ziyareti olan sabit adresler 766/2.304’ten 995/2.304’e çıktı. Aynı değişen adresin hem ters kuralın son turunda hem de deney sonunda doğru yanıtlanması 1.756/2.304’ten 1.767/2.304’e çıktı. A grubunda bu son ölçü 1.936/2.304 ve 1.983/2.304 oldu. Bunlar davranış ölçüleridir. Depolanmış anıların bozulduğu veya düzeldiği sonucunu tek başına göstermez.

**Ödül ve gerçek ayrıştı.** Dört kaynak ile ödül aynı alternatif işareti verdiğinde ayrı öğrenen devre A’da 15.241/15.241, B’de 15.193/15.193 görünür ödül aldı. Buna karşılık gerçek isabet 45.970/61.440 ve 46.424/61.440 oldu. Ödül paydası yalnızca zamanında dönen sonuçları, gerçek isabet tüm puanlı eylemleri kapsar.

**İkincil bulgular.** Tek amaçla birlikte eğitilen iki devrenin tek gövdeye göre farkı A’da +0,438 ve B’de +0,381 puan oldu. Ayrı öğrenen modeli çevrimiçi güncellemenin kendi donmuş karşılığına farkı −0,211 ve −1,533 puandı. Bunların ek aralıkları ilk sayımdan sonra hesaplandı. Bu kolların sonuçlarıyla birincil hipotez değiştirilmedi.

## Denetim ve tekrar

Belirsizlik için 64 başlangıç, her birinin altı ortamı bir arada tutularak 10.000 kez yerine koyarak örneklendi. Yeniden örnekleme tek eğitim koşusuyla sınırlıdır. Ağa başlangıç ağırlığı verilme biçimi ve farklı eğitim verileri arasındaki belirsizliği kapsamaz. Ortam ve ikincil karşılaştırmalar keşifseldir. B’de birden çok zorluk birlikte değişti. Sonucu tek bir nedene bağlamak mümkün değil.

113892–113897 arasındaki altı ek akışta değerlendirme etiketleri ters çevrildiğinde kararların tamamı aynı kaldı. Tek bir bekleyen sonuç ters çevrildiğinde iletim zamanına kadarki kararların değişmediği de kontrol edildi. Bu kontroller bütün bilgi sızıntısı biçimlerini dışlamaz.

Linux ve GNU C++ 14.2.0. Aşağıdaki komutları kaynak dizininde çalıştırın.

```sh
g++ -std=c++17 -O3 -Wall -Wextra -pedantic hakem.cpp -o hakem
./hakem > tekrar.json
python3 -B -c 'import json; assert json.load(open("tekrar.json")) == json.load(open("ozet.json"))'
```

[Özet](ozet.json) içindeki paired_points ve exploratory_paired_points üçlüleri sırasıyla yüzde puan farkını ve alt ile üst sınırı verir. Derleyici ve sayısal kitaplık değişirse rastgele karıştırma ve kayan nokta işlemlerinde fark olabilir. İlk koşu öncesi bu belgenin ön plan bölümü yazıldı. O bölümle sınırlı ilk dosyanın SHA-256 özeti 7be0a108982718235b83fca6f72855d5a9c52a50f87e1f0e30ad55b606718f52.

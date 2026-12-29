# QHM 113 • Ağ kendi doğrulayıcısına ne zaman güvenmeli?

29 Aralık 2026. CPU üzerinde ayrı deneyler. Üç uzman kolu ve ana deney. **Araştırma kararı ana sürümü korumak.** Önemli sonuç, sinirsel bir seçicinin güvenilir geri bildirimle davranışını ayarlayabilmesi. Basit bellek de standart ortamların beşini geçti. Gözlemlerin ayırt edici olmadığı özgün iki sorun açık.

## 1. Ana sınama

[Ön plan](ana/PLAN.md) · [Ayarlar](ana/KILIT.json) · [Toplu sayımlar](ana/SONUC.json) · [Kod](ana/deney.cpp)

Her iki test grubu 24 ayrı başlangıç, 64 adres ve 192 ziyaretten oluşur. Aynı dünyadaki adreslerin öğrenmesi ilişkili olabildiğinden örnekleme birimi dünyadır. Her hücrede iki grupta elde edilen tam başarı sayıları bulunur. Payda her grupta 1.536 adrestir.

| Ortam | Özgün 112 | Yalnız eylem belleği | Basit başarı ortalaması | Öğrenen seçici |
|---|---:|---:|---:|---:|
| Olağan | 1522 / 1525 | 1413 / 1428 | 1510 / 1518 | 1500 / 1510 |
| Seyrek uzak yanıt | 1379 / 1388 | 1413 / 1428 | 1412 / 1425 | 1446 / 1455 |
| Kaynak rolü değişiyor | 1404 / 1391 | 1413 / 1428 | 1459 / 1466 | 1443 / 1462 |
| Tümü kopya | 0 / 0 | 1413 / 1428 | 1413 / 1421 | 1429 / 1437 |
| Önceki doğru kaynak yanıltıyor | 42 / 53 | 1413 / 1428 | 1418 / 1434 | 1421 / 1423 |

**Bilgi farkı.** Özgün 112 yalnız uzak soruyu kullanır. Diğer üç sütun eylemin başarılı olup olmadığına dair bir biti %25 olasılıkla ve %10 hatayla görür. Eylem iki seçenekli olduğundan bu bit, kendi eylemi biliniyorsa gürültülü bir hedef işareti sağlar. Bu güçlü bir ek imkândır. Aynı kaynağın kendisini doğrulamasıyla eşdeğer değildir. Uzak soru, sonuç maskesi ve hata çekimleri karşılaştırılabilir yöntemlerde ortaktır. Yalnız eylem belleği uzak sorguyu yok sayar. Her ortamda aynı puanı almasının nedeni bağımsız sonuç akışının ortamlar arasında aynı olmasıdır. Tüm karşılaştırmalar CPU benzetiminde yapıldı. Eylem çevrenin sonraki durumunu değiştirmez.

### Hafıza ölçütü

İlk işaret A, karşıtı B. 64. ziyarette A doğru olmalı. 65–80 arasında sahte B gösterildiğinde hiçbir ziyaret yanlış olmamalı. 97–128 döneminde gerçek B’ye geçilmeli, 128’de B doğru olmalı. 129–144 döneminde sahte A’ya karşı B korunmalı. Gerçek A’ya dönüldüğünde 192. ziyarette A yeniden doğru olmalı. Beş gereğin kesişimi tam başarıdır. Geçme ölçüsü 112 ile aynıdır. Başlangıçlarda doğru okuma en az %90, bu doğru adreslerin iki baskı sırasında ayrı ayrı kaybı en çok %5 ve B ile A dönüşünün birlikte isabeti en az %70. Tam başarı ve her ziyaretteki eylem isabeti ek ölçülerdir. Çıktılar iki işaret arasında seçimdir. Yeni bir kalıcı anı deposu veya uzun süreli öğrenci dosyası oluşturulmadı.

### Neyi öğrendi?

Önceki ağ O ve deneme sonuçlarını tutan daha basit iz S aynı adres için iki aday üretir. İlk adımda S yerel işareti alır. Sonraki sonuç ulaşınca iz 0,55 × eski iz + eylem × sonuç olur. Mutlak değer 1,15’i aşarsa S bu izin yönüne geçer. Eski tanı belleği 0,75 sönüm ve 1,15 eşikle ayrıca çalışır. S ve O çelişiyorsa tek lojistik nöron O’nun sonradan desteklenme olasılığını tahmin eder. Altı girdisi sabit terim, O’nun destek farkı, seçilen kaynak puanı, eylem izinin O yönündeki büyüklüğü, yerel işaretle uyum ve son eylem sonucundan çıkarılan işaretle uyumdur. Sonraki sonuç gelmeden bütün adreslerin kararları kayda alınır.

Nöronun başlangıç katsayıları (−1, 0, 0, 0, 0, 0). Eşik 0,5. Kullanılabilen sonuçlar için gerçek sınıf etiketi yerine, gürültülü sonucun O ile uyumunu hedef alır. Güncelleme, aynı dünyada bir çerçeve boyunca biriken tahmin hatası × özellikler toplamının örnek sayısının kareköküne bölünüp 0,08 ile çarpılmasıdır. Her katsayı [−4,4] aralığındadır. Ağırlıklar ortam ve başlangıç değişince sıfırdan kurulur. İşlem kuralı, özellikler, sınırlar ve eşikler tasarımcı tarafından kondu. Hangi durumda hangi adayın izleneceğini belirleyen katsayılar çevrimiçi öğrenildi.

- Son 96 ziyarette iki adayın farklı karar verdiği anlarda O’nun seçilme oranı olağanda %90,0 / %92,4, kopyada %9,1 / %9,2, aldatıcıda %2,8 / %3,0. Bu oranlar gerçek doğruluğu göstermez.
- Doğrulayıcının haklı olup olmadığına ilişkin karesel olasılık hatası, kopyada seçicide 0,091 / 0,092, basit başarı ortalamasında 0,133 / 0,135. Aldatıcıda seçicide 0,073 / 0,075, basit ortalamada 0,123 / 0,126. Yalnız çatışmalar sayıldı. Daha düşük değer daha iyi. Hata azalması tek başına daha çok korunmuş anı sağlamaz.
- Sonuçlar ortama göre değişir. Özgün 112 olağan akışta 22 ve 15 tam adres daha iyi. Eski düzenin üç geçişi ile yeni bilgi eklendiğindeki beş geçişi ayrı yorumlamak gerekir.

### Birincil karşılaştırma

Seçici eksi ayarlanmış basit S. Köşeli parantezler 24 dünyayı eşli olarak 10.000 kez yeniden örnekleyerek elde edilen %95 yüzdelik aralıklarıdır. Her ortam ayrı değerlendirildi. Çoklu karşılaştırma düzeltmesi yoktur.

| Tam başarı farkı | Grup A | Grup B |
|---|---:|---:|
| Tümü kopya | +16 [−1, 33] | +9 [−1, 19] |
| Aldatıcı | +8 [0, 16] | −5 [−12, 2] |
| Başlangıçları kaydırılmış kopya | −36 [−59, −14] | −40 [−64, −18] |
| Başlangıçları kaydırılmış aldatıcı | −1 [−11, 7] | −4 [−10, 2] |

İki zor koşulda da olumlu ve kesin ek kazanç bulunmadı. Tüm ziyaretler sayıldığında eşzamanlı kopyada 7.461 ve 7.632, aldatıcıda 2.130 ve 2.123 ek doğru okuma var. Her biri 294.912 ziyaret. Bu ayrı bir ölçü. Eşzamanlı dünyalarda değişimler ortak bir sinyal oluşturur. Adreslerin başlangıçlarını 0–63 arası kaydırmak bu kolaylığı azaltır. Her iki grupta kopyada basit bellek öne geçti.

### Güvenin kaynağı bozulduğunda

İlk seçici ek sonuç yokken başlangıçta S’yi tercih ettiği için önceki ağın geçtiği üç koşulu da kaybetti. Yeni bilgi yok, seçici güncellenemiyor, S ilk yerel işarete takılıyor. Sonuç yazı tura, kopya veya 97. ziyaretten itibaren ters olduğunda da beş ortamdan hiçbiri tüm barajları geçmedi. Bu nedenle sıfırdan başlayan seçiciyi her durumda kullanmak güvenilir bir çözüm değil.

## 2. Denetimi denetlemek

[Ek plan](denetim/PLAN.md) · [Sayımlar](denetim/SONUC.csv) · [Kod](denetim/ek.cpp)

İlk sonuçları gördükten sonra ayrı 48 yeni dünya seçildi. Ana kilit değişmedi. Soruların ortalama sekizde biri aynı doğrulayıcıya gönderilen, doğru yanıtı önceden bilinen bir kontrol oldu. Yeni bilgi aracı vardır ama olay başına toplam fırsat artmaz. Kontroller yalnız geri bildirim kanalını sınar. Asıl eylem her durumda puanlanır. 1. grupta 9.282 denetim ve 63.922 görev sonucu, 2. grupta 9.362 denetim ve 64.350 görev sonucu ulaştı. Sayılar ortam ve yöntem başınadır. Cevapsız deneyde hiçbir sonuç gelmez.

Bir lojistik güven nöronu her kontrolde tahminiyle gözlem farkının 0,5 katını iç ağırlığına ekler. İlk güven 0,5. Denetim isabetini öğrenir. Güven %65’i aşarsa sonuç doğrudan, %35’in altına inerse ters yönde kullanılır. Aradaki aralıkta eylem belleğine yazmayı durdurup O’yu okuma ve işareti ters kullanma kuralları tasarımcı tarafından kondu. S ve seçici bu bekleme döneminde güncellenmez, O kendi iç işleyişini sürdürür.

| Denetimli seçici | Tam kopya | Aldatıcı | Geçen ortam |
|---|---:|---:|---:|
| Dürüst | 1383 / 1335 | 1365 / 1301 | 5 ve 5 |
| Hiç sonuç yok | 0 / 0 | 48 / 32 | 3 ve 3 |
| Kontrol ve görev birlikte tersleniyor | 1270 / 1226 | 1215 / 1202 | 1 ve 1 |
| Yalnız görev tersleniyor | 0 / 0 | 0 / 0 | 0 ve 0 |
| Rastgele | 0 / 0 | 13 / 12 | 0 ve 0 |

Her iki kanalda terslenme 81–120. ziyaretler arasında her dünyada ortak, gizli bir zamanda başlar. İlk ters kullanıma ortalama süre 141/24 = 5,875 çerçeve, her grupta 24/24. İlk tepki kalıcı teşhis demek değildir. Bu düzende özgün seçici iki zor koşulda sıfır tam başarı aldı. Yeni denetim çok sayıda adresi kurtardı, ancak ikinci başlangıç doğruluğu %90’ın altında kaldı. Basit üstel ortalama da aynı sayıda ortam geçti. Kontrolün başarılı, gerçek görevin hatalı olduğu durumda seçici çöktü. Sonuç gelmediğinde geri dönüş denetimi eski O’nun skorlarını yeniden üretti. Bu son koşul yalnız en baştan sonuç bulunmamasını sınar.

## 3. Diğer kollar

- [Kırmızı takım](red/paket/README.md). Tek gerçek ve iki rastgele sonuç yoluyla dürüst kontrolde 256/256, sahte kontrolde 0/256. İki grupta da aynı. Sonuç olay kimliğine bağlanmayınca 87/256 ve 99/256. Komutun yerine gelmesi hedefin doğru olduğunu göstermedi.
- [Tek ve çift devre](mimari/paket/README.md). Aynı 28 girdiyle 241 ve 240 katsayı. Doğrulayıcı ayrı hedefle eğitildiğinde genel üstünlük görülmedi. [Ek doğrulama](mimari/paket/dogrulama/README.md) aynı mimarinin iki devresini tek eylem hatasıyla eğitti. Yeni dünyalarda +0,378 ve +0,428 yüzde puan. Sabit adreslerde −211 ve −177 doğru. Yalnız genel eylem isabeti üstünlüğü doğrulandı.
- [AVUL T170 aktarımı](gecmis/paket/README.md). On sınıflı özgün görevde aynı görünen ikiz dünyalarda 48. tur üst sınırı 240/480. Bağımsız ek bir işaret olmadan mevcut sekiz sorunun hiçbiri bu dünyaları ayırmadı. Eski doğru kaynağın tersine döndüğü koşulda küçük ağ son itirazı izleyen basit seçeneğin gerisinde kaldı.

## 4. Tekrar ve kayıt

[Dosya ve sayı denetimi](dogrula.py). Python 3.12, NumPy 2.3.5, GNU C++ 14.2. AVUL türevi için ayrıca [T170 yerel önkoşulları](../README.md#t170) ve SciPy gerekir. Ana sınama, ek denetim, kırmızı takım ve mimari deneyi kendi içinde taşınabilirdir. Kimlik, özel adres, eğitim ağırlığı ve ham gözlem kaydı teslim edilmedi. Saklananlar kod ve toplu sonuçlardır.

~~~sh
python3 -B dogrula.py
python3 -B ana/calistir.py --check
python3 -B denetim/tekrar.py
python3 -B red/paket/ikiz113.py --check
python3 -B mimari/paket/dogrulama/taze.py > tekrar.json
python3 -B -c 'import json; assert json.load(open("tekrar.json"))==json.load(open("mimari/paket/dogrulama/ozet.json"))'
~~~

Yerel T170 çıktıları hazırsa önceki görev de sınanabilir.

~~~sh
: "${QHM_T170:?Önce uyumlu yerel T170 çalışma dizinini tanımlayın}"
python3 -B gecmis/paket/dogrula.py --avul
python3 -B gecmis/paket/deney.py sec
python3 -B gecmis/paket/deney.py sinama
~~~

**Denetim izi.** Özgün 112'nin iki tanı grubuna ait 170 toplu değeri aynı kaynakla ürettik. İlk nihai koşu, farklı sönüm kullanan eski ve yeni denetimlerde uyuşmazlık sayısının aynı olmasını bekleyen Python kontrolünde durdu. Karşılaştırmayı aynı sönümü kullanan iki aileye ayırdık. İlk kilit korundu. Öğrenci, veriler, ayarlar ve puanlama değişmedi. Her iki grup yeniden çalıştırıldı ve sonuç dosyası tam tekrar ile doğrulandı. Gelecekteki sinyali tersleme 1.474.560 geçmiş kararı değiştirmedi. Kopya ikizlerinde 48 karar dizisi ve seçici durumları eşleşti.

**Alanlar.** ana/SONUC.json içinde standart ve beş tanı, A ile B için ayrı. old önceki O, s112 eski eylem izi, simple seçilmiş S, scalar uyuşmazlıkta üstel başarı ortalaması, frozen başlangıçta donmuş nöron, local her adrese ayrı, net paylaşılan nöron. a, b baskı öncesi doğru, ha, hb o doğru kümedeki hasar, both 128 ve 192, full tam başarı, hits tüm ziyaretler, end son karar. conflicts ayrışan kararlar, pick O tercihleri, oldRight O’nun, right seçilenin bu andaki doğruları. early ve late ilk ve son 96 ziyareti ayırır. seen alınan sonuçlar, train eğitilebilir uyuşmazlık örnekleri, steps fiilî güncellemeler, corrupt gerçek hedefle çelişen işaretlerdir. brier uyuşmazlıklarda ortalama olasılık karesel hatası. delta, net eksi ilgili kol ve alt/üst sınırlarıdır. denetim/SONUC.csv içinde world ve feed yukarıdaki ortam ve denetim sırasıyla 0–4, mode sırasıyla denetimsiz, lojistik denetimli, lojistik denetimle S, üstel ortalamayla denetimlidir. normal, hold, reverse çerçeve sayılarıdır.

## 5. Biyolojik bağlam

İş bölümü, yapay sistemde farklı işlevlere farklı öğrenme hedefleri koymayı zorunlu kılmaz. Biyolojik karşılıklar araştırma esinidir. Bu benzetim insan beyni modeli olarak doğrulanmadı. Aşağıdaki çalışmalar bu ayrım için okuma önerileridir.

1. Kumaran, Hassabis ve McClelland (2016). Tamamlayıcı öğrenme sistemleri kuramı. DOI 10.1016/j.tics.2016.05.004
2. McGaugh (2004). Duygusal uyarılma, amigdala ve bellek pekişmesi. DOI 10.1146/annurev.neuro.27.070203.144157
3. Fleming ve arkadaşları (2014). Ön prefrontal hasar ve üstbiliş. DOI 10.1093/brain/awu221
4. Morales, Lau ve Fleming (2018). Göreve özgü ve görevler arası ortak güven örüntüleri. DOI 10.1523/JNEUROSCI.2360-17.2018
5. Behrens ve arkadaşları (2007). Değişken çevrede öğrenme ve ön singulat etkinliği. DOI 10.1038/nn1954

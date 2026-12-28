# QHM 31–40 | Uzak gruplar ihtiyaç doğunca birbirini bulabilir mi?

28 Aralık 2026 · Bağımsız CPU araştırma kolu · İki doğrulama kümesi

**Güçlü ve tekrarlanan bir ilişki varsa evet.** Doğru bağlantının iki ucu da ağdan saklandı. İlk çiftin yerini tamamen farklı bir çift aldı, sonra ilk çift yeniden yararlı oldu. WEAVE, 384 dünyanın 381’inde üç evrenin de son karar güncellemesinde iki ucu ve ilişkinin işaretini doğru buldu. Bu sayı, bütün seçimlerin doğru olduğu anlamına gelmez. Yeni çiftin geçerli olduğu evrenin son 1.024 seçiminde ödül %62,52 oldu. Aynı seçimlerde bağı geçici olarak susturduğumuzda ödül %50,00’a indi.

**Kararım** WEAVE’i küçük bellekle bağlantı keşfi için aday olarak korumak. Erken kararlar, zayıf sinyaller ve sık değişim maliyeti nedeniyle ana ağa aktarmayı henüz önermiyorum. Deney, Qwen veya AVUL T40 üzerinde çalışmadı. Yeni tür bir sinir ağı ya da dünyada ilk olma iddiası taşımıyor.

## 1 · Ağ neyi kendisi yaptı?

16 grubun her birinde dört ikili işaret var. İki eylemden birini seçerken iki girdi görülebiliyor. Seçimden sonra yalnız seçilen girdinin ödülü geliyor. Denetçi ödülü iki gizli işaretin aynı veya farklı olmasına ve ilişkinin yönüne göre üretiyor. Ağ hangi iki işaretin işe yaradığını, kuralın değiştiğini veya hangi aşamada olduğunu öğrenme çağrısından göremiyor.

- Başlangıçta etkin bağ yok. Her 32 seçimde dört grubu birlikte inceleyen öğrenci 16 işaretin 120 ikilisini yokluyor. Tasarımcının belirlediği 20 dörtlü, gruplar arası her çifti bir turda bir kez buluşturuyor. Bütün 64 işareti aynı anda tarayan ALLPAIRS, arama bloğunda 2.016 ikili inceliyor.
- En iyi aday en az 23/32 uyum sağlarsa yeni örneklerle sınanıyor. İzleyen 96 gözlemin en az 67’sinde doğru yönü öngörürse bağ kuruyor. Önceden yararlı olan iki adres de tekrar aday olabiliyor. Adayın seçilmesine yol açan örnekler onu doğrulamakta kullanılmıyor.
- WEAVE üç adayı aynı dönemde ayrı ayrı izleyebiliyor. Aday sınanırken arama durmuyor. Etkin bağ kurulduğunda tarama duruyor. Yeni sonuçlar bağı desteklemezse güven azalıyor, bağ bırakılıyor ve arama yeniden başlıyor.
- **Kendiliğinden olan bölüm** hangi iki ucun hangi yönde birleşeceği, ne zaman vazgeçileceği ve eski bağın ne zaman yeniden kullanılacağı. İşaretlere ortak erişim, dörtlülerin sırası, ilişki türü, eşikler ve bir etkin bağ sınırı kodda hazır. Fiziksel kablo oluşturma, yeni nöron üretme, eşzamanlı çoklu bağ ve dil öğrenme ölçülmedi.

### İki uzak ucun da değiştiği ana deney

Her kümede 192 ayrı başlangıç var. Her yaşam 12.288 seçim ve bunların içinde 1.229 ortak rastgele keşif içeriyor. A, B ve yeniden A sınırları değişken. Yöntemler aynı teklifler ve kuralar üzerinde kendi seçimleriyle ilerliyor. Aşağıdaki sayılar üç evre sonunda da tam eşleşen dünyaları gösterir.

| Yöntem | Küme 1 | Küme 2 | Toplam |
|---|---:|---:|---:|
| WIRE, bir ucu yerel olmak zorunda | 0 | 0 | 0/384 |
| COVER, doğrulama sırasında arama duruyor | 155 | 165 | 320/384 |
| WEAVE, aramayla doğrulama birlikte | 190 | 191 | **381/384** |
| ALLPAIRS, bütün ikilileri tarıyor | 192 | 192 | 384/384 |

WEAVE için ayrı ayrı ilk A sonunda 382/384, B sonunda 383/384, son A sonunda 384/384. İlk doğru bağa erişim B’de ortalama 921, eski A döndüğünde 291 seçim sürdü. Hiç ulaşamayanlara evrenin tam süresi yazıldı. Tam tarama B’de yaklaşık 454 seçimde ulaştı.

| B evresinde ödül | WEAVE | Tam tarama |
|---|---:|---:|
| İlk 512 seçim | %50,73 | %53,18 |
| Evrenin tamamı | %59,75 | %61,19 |
| Son 1.024 seçim | %62,52 | %62,58 |

Tabloda iki kümenin ortalamaları var. Bağı susturma etkisi iki kümede +12,43 ve +12,59 yüzde puan. Aynı başlangıca göre eşleştirilmiş yaklaşık %95 aralıklar sırasıyla [12,21, 12,65] ve [12,43, 12,76]. Müdahale yalnız o adımın kararını değiştiriyor. Sonraki öğrenmeyi baştan oynatmıyor. Son bölümde tam taramaya fark −0,11 ve −0,02 puana inerken tüm evrede fark −1,56 ve −1,32 puan. Erken kaybı gizlememek gerekiyor.

**Gürültü ve eski beceri.** Saf gürültüde en az bir kez bağ kuran dünya sayısı WEAVE’de 7/384, WIRE’da 3/384. WIRE’ın doğrulamasız karşılığında 384/384. Bir ucun yerel olduğu ayrı görevde WIRE eski beceriye ortalama 274 adımda döndü. İki eski adresi silen RESET için bu süre 826 adımdı. Yerel beceriye dönüşte WIRE 384/384 doğruydu. Bu karşılaştırma arşivin değerini bir uç yerelken ölçüyor.

### Zayıf işaret neden kayboluyor?

Önceden belirlenmiş zayıf görevde uçlardan biri yereldi. WEAVE B sonunda 7/384, üç evre birlikte 0/384 aldı. Ana deneyden sonra, iki ucu da uzak tutup 192 yeni başlangıçta yalnız ödülle ilişkinin gücünü değiştirdik. Aşağıdaki ek ölçüm keşif amaçlıdır. Aynı 192 dünya üç satırda tekrar kullanıldı.

| Gizli işaret ile ödülün uyumu | WEAVE B sonu | WEAVE üç evre | Tam tarama üç evre |
|---|---:|---:|---:|
| %64 | 5/192 | 0/192 | 0/192 |
| %71 | 152/192 | 111/192 | 172/192 |
| %78 | 192/192 | 191/192 | 192/192 |

Bağın gerçek yönü bilinse bile eşiklerin ikisini bir seferde aşmak zor. Sabit kural ve bağımsız ödül altında tek doğru aday için binom olasılıkları P(X₃₂ ≥ 23) × P(X₉₆ ≥ 67). Yukarıdaki üç güç için sırasıyla %3,25, %35,45 ve %83,36. Bu hesap rakip adayları, tekrarlı denemeleri ve bağın sonradan düşmesini dışarıda bırakıyor. Dünya başarı oranı olarak yorumlanamaz. Tam taramanın da %64’te başarısız olması, sorunun yalnızca uzak grupların geç karşılaşmasından kaynaklanmadığını gösteriyor.

## 2 · Kalıcı yanlış inancı düzeltme

Kırmızı takım, bir ucu yerel olan öğrenciye ilk 4.096 adımda eski bağı öğretti. Sonraki 4.096 adımda iki işaret birbirini birebir kopyaladı. Son 8.192 adımda gerçek hedef nadiren ayrıştı. Üçüncü bir işaret eskiyi sürekli kopyalayınca ilk düzeltme CHECK yanlış rakibi izleyerek kararsız kaldı.

COMPARE ilk farklı tahmin veren adayı önceliklendiriyor, doğru kimliği sonraki ödüllerle sınıyor. Üçlü kopyada eski yöntem ve CHECK 0/128, COMPARE 128/128 doğru kimlik verdi. Eski kuralın sürmesi gereken durumda 128/128 eskiyi korudu. Tam kopyada kesin bir kimlik ileri sürmedi. Eski iç adres kalabiliyor. Kimliğin düzelmesi ödülde yalnız yaklaşık 0,35 puan kazandırdı. Bu çözüm bir ucu yerel olan kolda sınandı. WEAVE’e aktarımı açık soru.

## 3 · Unutma hızını ve güven eşiğini seçme

Bağımsız iki eylem deneyinde öğrenci uzun ve kısa tahmini yeni sonuçlarla kıyaslıyor. İki güven eşiğini yalnız farklı karar üretecekleri örneklerden değerlendiriyor. Dört ortamın eşit ağırlıklı net puanı iki kümede 58,26 ve 58,34 oldu. En iyi ek sabit seçenekte 58,14 ve 58,18. Değişen kuralda başlangıçtaki sabit yönteme göre ham ödül +8,83 ve +8,89 puan. Sekiz koşul iki kümede de geçti.

Net puanda kararlı karar başına 1/16 varsayımsal bedel kullandık. Bu, elektrik veya işlemci ölçümü değildir. Ham ödülde hızlı ve düşük eşikli sabit yöntem %63,45 ile uyarlanan yöntemin %62,26 sonucunu geçti. Durum 4 bayttan 9 bayta çıktı. Bu seçici WEAVE’in eşiklerini henüz değiştirmiyor.

## 4 · İşlem maliyeti

CLOCK kararlarını sekizli gruplar için yeniden kullanıp seçilen sonuçları bitler halinde biriktiren QUICK, iki kümede toplam 6.291.456 karar ve ara durum karşılaştırmasında sıfır fark verdi. Kaydedilebilir durum 56 bayt. GCC 14.2.0 ve `-O3` ile ortalama adım süresi ilk kümede 15,03’ten 6,04 ns’ye, ikincide 15,18’den 6,48 ns’ye düştü. Süre oranları %40,2 ve %42,7. İşlemciye özgü `-march=native` seçeneğinde oranlar %54,0 ve %55,7 oldu. Bu derlemede yarıya indirme hedefi kaçtı. QUICK ayrı bir CLOCK uygulaması, WEAVE için ölçülen sürelerden bağımsız.

| Yöntem | Değişken durum | Karma ns/adım, küme 1 ve 2 | İki uç değişirken ns/adım, küme 1 ve 2 |
|---|---:|---:|---:|
| WIRE | 52 B | 6,15 ve 6,15 | 6,77 ve 7,38 |
| FULL, bir uç yerel | 276 B | 18,02 ve 19,00 | 25,69 ve 27,03 |
| WEAVE | 96 B | 14,01 ve 14,03 | 8,76 ve 9,88 |
| ALLPAIRS | 276 B | 28,60 ve 27,07 | 8,54 ve 8,27 |

Her hücre 11 tekrarın ortancası. İki uzak ucu arayabilen WEAVE’in değişken durumu yaklaşık %65 daha küçük. Yedi koşulun karışımında işlem süresi yaklaşık yarıya iniyor. Yalnız iki ucun da değiştiği deneyde %2,6 ve %19,4 daha uzun sürüyor. Tam tarama daha pahalı bir arama yapıp doğru bağı daha erken bulabiliyor. **Her iki iş yükünde de hızlanma hedefi karşılanmadı.** WIRE bu son görevde doğru ilişkiyi temsil edemiyor.

Bayt sayıları bağımsız öğrenci yapılarının boyutu. WEAVE’in üç doğrulama yuvası dahil. Paylaşılan 80 baytlık tarama tablosu, test sürücüsünün tüm yöntemlere ayırdığı ortak geniş alan, yığın, işletim sistemi, kod ve girdi aktarımı hariç. Süre ölçümü hazır tekliflerle seçim, güncelleme ve sağlama hesabını içeriyor. Enerji tüketimi ölçülmedi.

### Denetim kaydı

İlk zamanlama sürümünde WEAVE etiketi FULL yolunu çalıştırıyordu. O süreler iptal edildi. Her zamanlama öncesinde her kolun 14 girdide doğrudan çağrıyla aynı karar sağlama değerini vermesini zorunlu kıldık. İlk kod `worlds.pre`, düzeltilmiş kod `worlds.c`. Kural, eşik ve dünya üretimi aynı kaldı. Değişiklikten önce ve sonra ana davranış dosyaları, ikili karşılaştırmalar ve kırmızı takım çıktıları bayt düzeyinde eşleşti.

Düzeltilmiş zincir doğrudan ve Colab hücresinden yerel H seçimiyle iki kez koştu. Tekrar, aynı başlangıçların yeniden üretimidir. Örnek sayısını ikiye katlamaz. Defter tekrarında WEAVE / ALLPAIRS karma süre oranları %47,3 ve %53,2, yalnız hareketli görevde %101,6 ve %119,1. QUICK / CLOCK oranları %41,5 ve %42,5. Hızla ilgili ana kararlar değişmedi. Google Colab sunucusunda ve E seçeneğiyle canlı Drive bağlama sınanmadı.

Tüm 2.016 ikilinin iki yönü gürültüsüz, aynı kaynak dizisiyle denetlendi. 800 adımda 4/4.032 eksik kaldı. Bu sonuç görüldükten sonra eklenen 1.600 adımda hepsi doğruydu. 1.376.256 adımlık eşlik ve sızma denetiminde uyuşmazlık çıkmadı. Harici simge gerektirmeyen C çekirdeği ayrı derlendi. Derleme, dosya ve rapor araçları sistem yazılımı kullanıyor.

### Sonraki karar

Öncelik, orta güçteki kanıtı ilk 32 örnekte kaybetmeden tekrar karşılaşınca biriktirmek. Aday, mevcut doğrulama penceresini aşan bağımsız gözlemlerle sınanmalı. Kopyalar ayrışana kadar kimlik kararı ertelenmeli. Yeni ölçümde %64 ve %71 koşullarında hem ilk 512 ödülü hem üç evre tutarlılığı artmalı. Gürültüde yanlış açılma, eski ilişkiye dönüş ve hareketli görev süresi de birlikte raporlanmalı. Bu öneri henüz çalıştırılmadı.

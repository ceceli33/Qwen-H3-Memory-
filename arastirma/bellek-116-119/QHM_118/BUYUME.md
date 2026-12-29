# QHM 118 · 64–96 birimli bağımsız büyüme ve geri çekme sınaması

Bu yardımcı deney 27 bölgeli ağdan ayrıdır. Ortak Bağlarca biçiminin 24 görüntü ve 32 ses değerini temsil eden 56 sentetik sayı, olay başına 28 baytlık dört bitlik koddan geçirilir. Görüntü ve ses dosyası üretilmez. Hesaplar açılmış duyusal özetlerle yapılır.

## Hangi bilgi nereden gelir?

QHM 117’nin arşivdeki onuncu oturumunda, başlangıçta bütün cevaplar doğruyken öğrenilmiş seçici 31 + 32 dünyada büyüdü. Yazmayı durduran kuralda sayı 0 + 0 oldu. `reference()` bu toplamları saklı kaydın bütünlüğünü doğruladıktan sonra okur. Eski deney tekrar eğitilmez. Yeni görevde giriş boyutu, yük ve seçim yöntemi değişti. Sonuçlar 117 ile doğrudan etki karşılaştırması sağlamaz.

Her dünyada 64 eski ve 32 yeni ipucu vardır. Başlangıçtaki 64 birimli ağın eski ipuçlarına verdiği işaretler korunacak yanıtlardır. Dört alternatif, aynı izdüşüm matrisinin ilk 72, 80, 88 ve 96 sütununu açar. Her alternatif 32 yeni ipucunun ilk raporlarına bir kez uydurulur. Eski çıkışların değişmediği doğrusal alt uzayda düzenlemeli en küçük kareler çözümü kullanılır. Eski işaretin değişmesi veya en büyük sapmanın 10⁻⁷ düzeyine ulaşması koşuyu durdurur.

## Bir karar verici, iki aşama

73 katsayılı ağ her adayın 64 birime göre beklenen doğruluk kazancını kestirir. Eğitimde 218000–218383 tohumlu 384 dünya, iki karar anı ve beş adayla 3.840 satır oluşur. Ağırlıklar sınamadan önce dondurulur. Eğitimde gerçek işaretler öğretici olarak kullanılır. Sınamada yalnız adayların yanıtları ile ilk ve varsa sonraki iki raporun uyuşmazlık oranları ve aşama bilgisi görülebilir.

İlk kararda 64–96 arası aday seçilir. İkinci kararda iki ek raporla aynı aday korunur veya daha önce denenmiş daha küçük sürüme dönülür. Bu işlem tek tek nöronları budamaz. Küçük adaya dönmek onun çıkış ağırlıklarını da geri getirir. İkinci aşamada ağırlıklara yeni bilgi yazılmaz. Tüm adayların denenmesi hesap ve geçici bellek gerektirir. Kalıcı küçük ağ otomatik olarak düşük işlem maliyeti anlamına gelmez.

- **ag** her iki aşamada aynı öğrenilmiş puanlayıcıyı kullanır.
- **kural** ilk rapora, sonra üç raporun çoğunluğuna en çok uyanı seçer.
- **ag_uykusuz** ilk öğrenilmiş seçimi korur.
- **sabit** 64, **tam** 96 birimi kullanır.

İki seçici de eklenen sekiz birim başına çeyrek doğru bedeli öder. Eşitlikte küçük adayı seçme ve ikinci aşamada yalnızca küçülebilme sınırları araştırmacı kararıdır.

## Altı eşli koşul

| Koşul | Gözlem |
|---|---|
| durgun | Yeni ipuçlarında başlangıçtaki yanıtlar zaten doğru. |
| yeni | Rastgele yeni işaretler var. Üç rapor da doğru. |
| duzeltme | İlk rapor yeni koşuluyla aynı. Sonraki iki rapor ilk ağı doğruluyor. |
| kopya | Üç rapor da yeni koşuluyla aynı. Gerçek yanıt ilk ağın yanıtı. |
| karisik | İlk raporda %25, iki ayrı ek raporda %10’ar bağımsız hata olasılığı var. |
| seyrek | İlk ağın işaretleri %12 olasılıkla değişiyor. Üç rapor da doğru. |

Kopya koşulu eğitimde yoktur. Yeni ve kopya koşullarında tüm gözlemler özdeş olduğu için iki kararın eşitliği her dünyada denetlenir. Ek bilgi olmadan ayrım beklenemez. Düzeltme ile yeni koşulunda ilk kararın aynı olduğu da kontrol edilir.

Doğruluk aynı 32 ipucunun gizli işaretlerine göre ölçülür. Geçici ve kalıcı sayılar seçilen ek sekizli grupları ve en az bir grup seçen dünyaları ayrı verir. Yararlı, eşit ve zararlı geri çekmeler dünya başına net doğru sayısındaki değişimi ölçer. Gereksiz kalıcı büyümede başlangıçtan fazla doğru yoktur. Kaçırılan fırsat, daha başarılı bir aday varken 64 birimde kalınmasıdır. Eşli farklar ağ eksi karşılaştırma yöntemi biçiminde yüzde puanla verilir. 5.000 yeniden örneklemede birim dünyadır. Farklı koşullardaki aynı dünya bağımsız örnek gibi toplanmaz.

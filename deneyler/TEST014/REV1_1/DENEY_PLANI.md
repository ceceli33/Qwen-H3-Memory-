# TEST014 REV1.1 · Yöntem ve karar eşikleri

Bu belge, koşu öncesinde belirlenen planın ve karar kurallarının sonuç yayını için hazırlanmış özetidir. [Toplu sonuçlar](SONUC.md) ve [sayısal veriler](sonuc.json) ayrı dosyalarda.

## Tasarım

TEST013’ün altı son durumundan başlandı. Üç bağımsız kökenin her biri iki dünyada ve iki zamanlamada gözlendi. Aynı deney kolunun eşli farkları önce sıralar ve zamanlamalar, sonra dünyalar, son olarak üç köken üzerinden eşit ağırlıkla ortalandı. Bir karşılaştırmada en güçlü basit rakip, o ölçütün bütün kökenler üzerindeki ortalamasıyla seçildi.

Öğrenci 256 ortak hücreyi paylaşan birden çok okuma yolu tutabiliyor. Sonuçlar hangi yolun geçerli olabileceğini etkiliyor. Yön kapısı kararı tersine çevirebiliyor. Öğrenci kendi kapılı yanıtını yakın deneyimlerde yeterince iyi yakaladığında değişikliği kalıcı katsayılara aktarmayı deneyebiliyor. Kapısız okumada seçilen yolun katsayıları, merkezleri ve alanları ile donmuş okurdan gelen işaretler kullanılıyor.

**Kurallar.** N beş ikili işaretin tekliğine, U bunlardan biri çıkarılınca kalanların tekliğine dayanır. T, N’nin tam tersidir. G ve H iki farklı işaret alt kümesi kullanır. Her çiftte gözlemlerin yarısı çelişir. Bağlam ipucu bir işaretin zaman içindeki tekrarı veya değişimidir. Tek gözlemden kural etiketi verilmez.

**J ölçümü.** Aynı öğrenci durumundan iki dönüş başlatılır. Çelişki kümesi iki kuralın farklı eylem istediği örneklerden oluşur. J, bu kümede iki daldaki yanıtı da doğru olan örnek sayısının küme büyüklüğüne oranının yüzdesidir. İki dalda aynı eylemi veren belirlenimci bir öğrenci için J sıfır olur. Her iki yanıtın da yanlış olduğu sonucu bundan çıkmaz.

## Karar kuralları

Bir davranış sınaması, bütün birincil eşikler ve koruma koşulları sağlanırsa, ayrıca üstünlük istenen her birincil ölçütte en az iki kökenin farkı olumluysa desteklenir. Bir birincil eşik bütün kökenlerin ortalamasında ve herhangi bir köken çıkarıldığında da sağlanamıyorsa karar olumsuzdur. Aradaki durumlar belirsizdir.

| Sınama | Önceden belirlenen ölçüt |
|---|---|
| A1 ve A2 | İlk ipuçlu seçim ve 64 tur yalnız seçimle ipucusuz dönüş. Her ikisinde J, TEST013 ve en iyi basit rakipten en az 5 puan yüksek olmalı. Ortak yanıtlar ve iki kuralın ayrı doğrulukları en fazla 2 puan düşebilir. N/U ile G/H ayrı değerlendirilir. |
| B | Kapısız doğruluk kapısız TEST013’ü en az 5 puan geçmeli. Adayın ve TEST013 yönteminin kapılı kalıcı okumalarına göre kayıp en çok 2 puan olmalı. |
| C1 ve C2 | Gürültü başladıktan sonra gelen gerçek terslemede 320. turdaki T ve geçici yanıltma sonrası uzun O sonunda izsiz N doğrulukları için iki rakibe karşı en az 2 puan. Sabit ve temiz akışlardaki yan etkiler ayrıca raporlanır. |
| Y | Nadir dönüşten 16 tur sonra TEST013 ve en iyi basit rakibe karşı en az 2 puan. En fazla 2 puan eski görev kaybı, 0,02 ödül kaybı ve 0,5 fazla ölüm. |
| D1 ve D2 | Üç döner sıralı tekrarda medyan sürelerin oranı ve her tekrarın oranı TEST013’e göre en fazla 0,5, yalın ağa göre en fazla 4 olmalı. Her tekrar eşiği aşıyorsa sonuç olumsuzdur. D1 için tam taramaya kıyasla dört başarı kaybı ayrı ayrı en fazla 1 puan olabilir. J kıyasları tam tarama yapılan alt kümeyi kapsar. |
| Devam | En az 24 gerçek kesmede ve altı son durumda ayrı süreçte en az 256 tur. Ayrık sonuçlar birebir eşleşmeli, sayısal fark 10⁻⁹ değerini aşmamalı. |

REV1.1’de alarmın önceden açık olması yeni tespit sayılmaz. Harici kontrol kolu yalnız önceki devrenin alarmına göre güncellenebilir. Seçim sınamasında korunması gereken parametreler de denetlenir.

## Açık veriyi okuma

`sonuc.json` içindeki karşılaştırma satırları sırayla ölçüm adını, adayı, karşılaştırmayı, farkı, alt sınırı, birincil ölçüt işaretini, olumlu köken sayısını ve tek köken çıkarmalarının en yüksek ortalama farkını verir. Ölüm sayısının negatifi kullanıldığı için yüksek değer her satırda daha iyidir. Yüzdeler arasındaki farklar puandır. Ödül ve ölüm kendi birimlerindedir. Değerler beş ondalığa yuvarlandı. `dogrula.py` kararları bu toplamlar üzerinden sınar. Ham örnekleri, rakip seçimini ve ayrı süreçte devamı geri üretmez.

## Bağımsız yapay örnek

`ornek_secim.py` beş bitin 32 durumunu sayar. N ve U baştan doğru bilinir. Her dönüş farklı, bağımsız bir oy dizisi görür. Seçici çoğunluğa uyar, oy yoksa iki dal da N’yi seçer. Tek sayıda oy için bir dalda doğru seçim olasılığı p ise iki dalın da doğru olma olasılığı p²’dir. Kod tüm oy sayılarının olasılıklarını kesirlerle toplayarak bunu denetler. İpucusuz durumda tek dal ortalaması %75 olsa da J sıfırdır. Güvenilirliği %75 olan tek ipucu için J %56,25 olur. İşaretlerin bağımsızlığı yalnız bu yapay örneğin varsayımıdır.

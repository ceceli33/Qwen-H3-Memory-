# TEST011 REV1 · Deney planı ve karar ölçütleri

Öğrenci üç kararından sonra tek bir toplu stok sonucu alır. O eski görevi, N yeni görevi gösterir. N1 ilk yeni görev bölümüdür. O2, öğrencinin eski göreve geri döndüğü ikinci O bölümüdür. O2 sonundaki N puanı, araya başka bir görev girdikten sonra yeni becerinin ne kadar korunduğunu ölçer.

## Karşılaştırma düzeni

Bir önceki deneyin sayısal denetimi ve iki motor tekrarı üç aşama oluşturur. Kalan 72 aşama dört mekanizma × üç bağımsız köken × iki dünya × üç zamanlamadır. Aynı başlangıçtaki kollar dış olayları ve keşif rastgeleliğini paylaşır. Öğrencinin eylemi değişirse çevreden aldığı sonuç da değişebilir.

Ölçüm önekleri eğitimde kullanılmaz. Özellikleri ölçekleyen dönüşüm, O ve N ortamlarının etiketsiz örneklerini önceden görmüştür. İlk öğrenme sonuçlarını yorumlarken bu ön maruziyet dikkate alınmalıdır.

| Mekanizma | Tasarım | Ana başarı ölçütü |
|---|---|---|
| M1 · Belleğe aktarım | Düz akışla N1’in son 80 turunda yönün tersine çevrildiği akışa eşit ağırlık verilir. Geçici iz kapatılır. | O2 sonunda N doğruluğu hem seçimsiz hem doğrudan aktarımdan en az 2 puan yüksek olmalı. |
| M2 · Değişim algılama | Aynı durumdan dört dal açılır. Sabit kural, gürültü, değişim ve gürültüyle eşzamanlı değişim ayrı izlenir. | Gürültüde açık kalma, sabit eşiğe göre en az 15 puan azalmalı. Temiz değişimde yakalama en çok 5 puan azalabilir, gecikme en çok 32 tur artabilir. |
| M3 · Bağ kabulü | Geçmişten önerilen demetler sonraki deneyimlerde sınanır. İlk öğrenme ile kural değişimine eşit ağırlık verilir. | O2 sonunda N doğruluğunda eş sayılı rastgele ve sabit kontrollere karşı ayrı ayrı en az 2 puan kazanç. Gürültüde kabul edilen bağ sayısı önceki büyüme yönteminin en fazla yarısı olmalı. |
| M4 · Geri alınabilir budama | Önceden onay beklemeden genişlemiş ağda 768 turluk eski görev ve 256 turluk nadir görev dönüşü izlenir. | Etkin bağ × tur oranı budamasız kolun en fazla 0,80’i olmalı. Uzun ara sonunda nadir görevin kaybı en fazla 2 puan olabilir. |

M2’de yakalama, değişimden sonraki 320 turda gelen ilk alarmdır. Gecikme hesabında her kolun yalnız yakalanmış olayları kullanılır. Yakalama oranı tüm koşuları kapsar. M2’nin gürültü koşulu 0,60/0,40, M3’ünki 0,55/0,45’tir. M3’te ilk ve değişen kuralın yanında yalnız gürültü içeren bir kontrol vardır. M4’te 192 sabit bağ da sayılır. Gölge ağın etkinliği ayrıca raporlanır.

## Hesap ve sınırlar

- Aynı koşuldaki iki kolun farkı veya oranı alınır. Sonra takvimler, her kökendeki dünyalar ve üç köken eşit ağırlıkla ortalanır. Eksik gecikme ölçümleri dışarıda kalır. İki kol için yakalananlardaki ortalama gecikme ayrı hesaplanır ve köken içinde fark alınır.
- Eski görev ile ilk öğrenmede kayıp ayrı ayrı en çok 2 puan, koşu başına ölüm artışı en çok 0,5, ödül düşüşü en çok 0,02 olabilir. Koruma karşılaştırmaları M1’de seçimsiz aktarım, M2’de sabit eşik, M3’te büyümesiz kol, M4’te budamasız kolla yapılır. M2’de ilk öğrenme ortaktır. M4 ilk öğrenme için N1 sonunu, M1 ve M3 erken okumalar ortalamasını kullanır.
- Bütün önceden belirlenen koşulların sağlanması gerekir. Yönlü iyileşme beklenen M1, M2 ve M3 birincil ölçütlerinde en az iki kökende olumlu yön aranır. Birincil hedeflerden biri üç kökenle ve sırayla her köken çıkarıldığında kaçarsa karar olumsuzdur. Diğer eksik başarılar belirsiz kalır. Geçersiz teknik kontrol değerlendirmeyi durdurur.
- M4’te iki ana ölçüt basit küçük ağırlık kontrolü için de sınanır. Aynı bütçede aynı hedefleri tutturmak daha karmaşık yönteme üstünlük kazandırmaz.

## Açık ölçüm düzeni

[sonuc.json](sonuc.json) üç anonim köken için toplulaştırılmış değerler içerir. Doğruluklar ve açık kalma yüzdedir. Doğruluk farkları yüzde puandır. Yakalama sayıları köken başına altı akış, M3’te ayırt edici koşu sayısı köken başına on iki öğrenme akışı üzerinden verilir. Bağ × tur değerleri eşli oranların ortalamasıdır. Koruma farklarının yönü aday eksi kontroldür.

`python dogrula.py` aynı klasördeki sayıları okur. Alternatif bir açık ölçüm dosyası için `python dogrula.py sonuc.json` kullanılabilir. Denetim, yayımlanan toplulaştırılmış ölçümler ile kararların tutarlılığını sınar.

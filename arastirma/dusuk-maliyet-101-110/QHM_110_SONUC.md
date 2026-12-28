# QHM 101–110 · AVUL T40 pilot sonucu

28 Aralık 2026 · CPU · 8 öğrenci kökü · iki yeni dünya kümesi · yedi görev · üç kol

**Karar — Küçük yardımcı yararlı görünüyor. Beşli oylamanın ek faydası gösterilemedi. T28 korunuyor.** Karma görevde her iki kümede de sekiz kökün tamamında daha fazla su bulundu. Oylamayı kaldırmak bu avantajı ortadan kaldırmadı. Yanlı gürültüde yardımcı gereğinden sık çalıştı.

## Ne bağladık?

AVUL T40'ın son kabul edilen T28 öğrencilerinin geçici kopyalarına QHM 100'deki beş girişli ikili nöronu ekledik. Bir kaynak için görülen işaret ve üç bağlam biti ile bunların altı ikili çarpımını aday yaptık. Kaynak kimliği, görev, evre ve doğru ilişki yardımcıya verilmedi. Seçimden önce her iki kaynak puanlanıyor. Karardan sonra yalnız seçilen kaynağın sonucu öğreniliyor.

Her 16 seçimde bir son 5 bloğa bakılır. Bir adayın bir blokta aynı yönde en az 11 doğru karşılığı varsa o blok destek verir. QHM nöronu beş bloktan en az üçü destekliyorsa adayın geçmesine izin verir. Toplam işaretli kanıtın büyüklüğü en az 24 ve geçmiş 80 seçimde karesel hata avantajı en az 0,8 olmalı. En güçlü aday seçilirse yeni puan %75 yardımcı ve %25 T28 karışımıdır. Bu değerler araştırmacı tarafından sabitlendi. Oylamasız kol yalnızca üç blok desteği koşulunu kaldırır. İki kol da gereken kanıt yokken T28 puanına döner. Geçmiş hata farkı aynı pencerede hesaplandığı için seçim yanlılığına açıktır. Başarı sonraki gerçek kararlardan ölçülür.

## Sonuçlar

Her hücrede A ve B kümeleri aynı sıradadır. Su oranı yüzde, fark yüzde puandır.

| Görev | T28 | T28 + QHM | Oylamasız | QHM − T28 |
|---|---|---|---|---|
| Karma | 57,32 / 58,48 | 61,07 / 62,18 | 61,11 / 62,15 | +3,75 / +3,70 |
| Sabit | 61,72 / 62,34 | 61,83 / 62,43 | 61,84 / 62,43 | +0,11 / +0,09 |
| Önceki ilişkiler | 62,18 / 61,89 | 62,37 / 61,78 | 62,43 / 61,78 | +0,18 / −0,11 |
| Eşit gürültü | 50,31 / 49,61 | 50,26 / 49,69 | 50,16 / 49,72 | −0,05 / +0,09 |
| Yanlı gürültü | 80,36 / 80,22 | 80,40 / 80,19 | 80,19 / 80,22 | +0,04 / −0,04 |
| Güçlü ek ilişki | 62,55 / 62,47 | 62,93 / 62,65 | 62,91 / 62,65 | +0,38 / +0,18 |
| Zayıf ek ilişki | 54,08 / 53,87 | 57,37 / 57,64 | 57,70 / 57,74 | +3,28 / +3,77 |

## Önceden belirlenen beş ölçüt

- **Karma görev geçti.** Her kümede 8/8 olumlu kök. Brier hatası 0,0358 ve 0,0356 azaldı. Eylemlerin %15,21 ve %14,86'sı T28’den farklıydı.
- **Eski görevler geçti.** Sabit ve önceki ilişki görevlerindeki en büyük ortalama kayıp 0,11 puan. AVUL'un bütün eski odaları sınanmadı.
- **İşlem bütçesi geçti.** Yardımcının C durumu 128 bayt. Karma görevde eşli işlemci süre oranının ortancası 1,016 oldu. Yaklaşık %1,6 ek süre ölçüldü. Bu yalnız karar ve öğrenme döngüsünün tek koşu ölçümü. 128 bayt Python, AVUL ve süreç belleğini kapsamıyor.
- **Gürültüde sessizlik geçmedi.** İki kaynak da birbirinden bağımsız %80 olasılıkla su verirken yardımcı adımların %16,80 ve %14,65’inde puan değiştirdi. Üst sınır %10. Eylem farkı %6,46 ve %5,64. Puan değişimi ile eylem değişimi ayrı tutuldu. Seçilen işaretlerin ve ödülün aynı yönde yığılması doğrudan ilişki gibi görünebilir. Bu olasılığı ayrıştırmak için gelecekte taban ödül oranı çıkarılmış kanıt denenebilir.
- **Oylamanın ek katkısı geçmedi.** Karma görevde oylamasız kola fark −0,043 ve +0,037 puan. Üstün kök sayısı 1/8 ve 4/8. Hedef her kümede +0,5 puan ve en az 6/8 idi.

## Denetim ve sınırlar

101–104 aşamalarında T40 kaynak kilitleri, 1.024 nöron kombinasyonu ve sekiz tarihsel karma dünya sınandı. Yardımcı kapalıyken 16.384 kararın ilk beş alanı ve son öğrenci durumları özgün yürütmeyle aynıydı. Kayıtlı su ve Brier değerleri de eşleşti. İlk 104 denemesinde geçici puanlama işlevinin öğrenci durumuna girdiği görüldü. Kayıt öncesinde bu işlevi kaldırdık ve 101’den tekrar başladık. C kodu ve eşikler değişmedi. Sekiz kökte kaynakları aynalama, seçilmeyen sonuçları ters çevirme ve yarıda yeniden yükleme denetimleri geçti. Her 16 adımda bir keşif korundu. Seçilmeyen sonuçların yürütmeden önce ters çevrildiği ek denetimde de sekiz kökte kararlar ve durum aynı kaldı.

105–109 aşamaları toplam 491.520 karar içerir. Bunlar bağımsız örnekler değildir. İki kümede aynı sekiz kök farklı dünyalarla sınandı. 110. aşama beş ölçütten üçünü geçti. Bu çalışma T40'ın doğrudan kabul edilmiş öğrenci sınamasını kullanır. T39 aday eğitimi, bütün güçlü rakipler ve resmî AVUL terfi süreci yeniden çalıştırılmadı. QHM 100'ün grup ağı, uyku mekanizması ve yedek beceri sistemi bu pilotta taşınmadı. Sonraki AVUL karşılaştırmasında oylamasız kol mutlaka yer almalı. Öğrenci kayıtları değiştirilmedi.

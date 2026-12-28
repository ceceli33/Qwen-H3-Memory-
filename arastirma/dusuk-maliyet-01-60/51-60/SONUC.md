# QHM 51–60 · Hangi eşe önce başvurmalı?

28 Aralık 2026 · İki ayrı 256 dünya kümesi · CPU · 98.304 ana sonuç satırı

**Sonuç** Yerel bir ihtiyaç ipucu tekrar eden bir uzmanlıkla ilişkiliyse, isteyen grup ve aracı hangi eşi önce çağıracaklarını birlikte öğrenebildi. İki istek bütçesinde ilk isabet %76,72, aynı bütçeli rastgele aramada %6,23. Hedef her defasında bağımsız seçilince öğrenen yöntem %6,30’a indi. İlk kez ortaya çıkan ve hiçbir ipucuyla ilişkili olmayan bir gereksinimi öngörme bulgusu yok.

## Hangi soruyu ayırdık?

41–50’de her düğüm iki komşuyla başlıyor, yeni adresler ediniyordu. Bir evrede 120 olası çiftin ortalama 118,76’sına bakmıştı. Burada daha dar bir soru sorduk. Bir isteyen düğüm dört aracıyı tanıyor. Her aracı dört eşe erişebiliyor. Bu 16 eşlik yapı hazır. Tanışma sonrası hangi yolu deneyeceğini öğrenmek yararlı mı? 41–50 ve 51–60 farklı görevler. Yüzdeler birbiriyle doğrudan kıyaslanamaz.

Her turda dört gizli ihtiyaçtan biri oluşur. İsteyene yalnızca %85 olasılıkla doğru iki bitlik ipucu verilir. Hangi ihtiyacın hangi aracı ve eşle ilişkili olduğu her dünyada rastgele belirlenir. İsteyen ve aracılar sıfır puanla başlar. İsteyen ipucuna göre dört aracıyı, aracı kendi dört eşini puanlar. %6,25 olasılıkla yerel seçimde keşif yapılır. Her turdaki istekler tek bir yanıt bile gelmeden seçilir. Aynı eşi iki kez çağırmak yasaktır.

Seçilen eşin 64 bit geçmişi, yerel işaretler ve sonuçlarla karşılaştırılır. Puan, uyumlu örnek sayısından uyumsuzları çıkarınca kalan sayıdır. En az 18 ise yolun iki ucuna 6 puan, 10–17 ise 1 puan eklenir. Daha düşükse 1 puan silinir. Kredi 0–12 arasında kalır. Son karar için en yüksek net uyumun en az 16 olması gerekir. Bir sonraki bağımsız örnekte bağlı eşin tahmini değerlendirilir. Eş seçilemezse bağımsız bir kura kullanılır. Doğru kimlik, gelecekteki sonuç ve çağrılmayan eşler öğrenmeye girmez. 172.032 istek kontrolünde çağrılmayan veriler ve denetçi alanları değiştirilince davranış aynı kaldı.

İlk 256 tur öğrenme, sonraki 128 tur ölçüm. Ölçüm sırasında da öğrenme sürüyor. Her biri aynı başlangıçları kullanan kollar eşleştirildi. İki kümenin ortalaması aşağıda. Oranlar dünya başına ölçüm turlarının yüzdesi.

| Tekrarlanan ihtiyaç, iki istek | İlk isabet | İki istekte erişim | Yeni örnekte ödül |
|---|---:|---:|---:|
| Rastgele | %6,23 | %12,52 | %53,64 |
| Yalnız isteyen öğreniyor | %18,61 | %37,45 | %60,67 |
| Yalnız aracı öğreniyor | %21,55 | %38,18 | %60,71 |
| İhtiyaç ayrımı olmadan öğrenme | %22,47 | %26,70 | %57,52 |
| İkisi birlikte | **%76,72** | **%83,99** | **%73,51** |
| Ölçüm başında tabloyu sıfırlama | %50,92 | %57,56 | %66,14 |
| Rastgele geri bildirimle öğrenme | %6,27 | %12,63 | %53,68 |

İki bağımsız kümede ilk isabet farkı rastgeleye göre +70,44 ve +70,53 yüzde puan. Dünya düzeyinde eşleştirilmiş fark için yaklaşık %95 aralıklar sırasıyla 69,90–70,99 ve 69,92–71,13 puan. Çoklu sınama düzeltmesi yapılmadı. Sıfırlanan kolun ilk 16 turunda isabet %16,06. Ortak öğrenmede %76,25. Bu ayrım geçmiş kayıtların katkısını gösteriyor.

## Hangi koşullarda bozuldu?

- **Zayıf kanıt** Gizli ilişkiyle uyum %78’den %64’e düştüğünde ilk isabet %76,14 oldu. Doğru eşi gerçekten kabul etme ise %54,20’ye düştü. Aramayı doğru yöneltmek ve ilişkiyi doğrulamak farklı sorunlar.
- **Yeni eş** Doğru aracı sabit kalıp içerideki doğru yuva her tur rastgele değiştiğinde aracı isabeti %77,12, eş isabeti %19,24. Bu, bilinmeyen adres üretimi değildir.
- **İpucu anlamsız** Aynı dört hedef tekrarlansa da ipucu rastgele verildiğinde ilk isabet %21,28. Tüm 16 hedef her tur eşit olasılıklı ve bağımsız olunca %6,30. Saf gürültüde denemelerin %5,94’ünde gereksiz eş kabul edildi.
- **Eski eşleme yanlış** Değişim sonrası ilk 16 turda eski tablo %2,44 isabetle rastgele seçimin altına düştü. Son 32 turda %59,39’a çıktı. Ayrı kümeler %61,06 ve %57,71. Her iki kümede %60 hedefi kaçtı. Negatif kanıtta 5 puan silen reopen son 32 turda %63,68’e çıktı. Bunun bedeli zayıf kanıtta ilk isabetin %76,14’ten %53,61’e düşmesi. İpucu özellikle yanlış verildiğinde ana yöntem ilk 16 turda %1,23’e düştü.
- **Kırmızı takım** Ayrı dört adaylı deneyde güçlü değişimde yeniden arama %92,19 doğruyu buldu, zayıf değişimde %17,29’a düştü. RED60.md denetimi ve çözümün bedelini anlatır.

## Mesaj ve uyku bütçesi

| Yöntem | İstek/tur | Hedefe erişim | Yeni örnekte ödül |
|---|---:|---:|---:|
| Öğrenen | 1 | %72,31 | %70,35 |
| Öğrenen | 2 | %83,99 | %73,51 |
| Öğrenen | 4 | %84,59 | %73,71 |
| Rastgele | 4 | %24,95 | %57,01 |

Her istek iki seçim aşaması ve bir 64 bit geçmiş yanıtı gerektirir. İki istekten dörde çıkmak yalnız 0,60 puan ek erişim getirdi. İki istekte ölçüm boyunca ortalama 15,99 farklı eş yine yoklandı. Kazanç önce doğru yere gitmekte. Tek istekte ortalama 11,65 farklı eş kullanıldı.

Öğrenme tabloları toplam 80 bayt. İsteyen 16 bayt, dört aracı ayrı ayrı 16 bayt. Önceden mevcut eşler, adres defteri, geçmişler, yığın ve iletişim hariç. İki istekli öğrenme ilk yerel çalışmada 81,63 ve 114,04 ns/tur, rastgele iki istek 62,21 ve 63,21 ns/tur. Öğrenilen tek istek 44,99 ve 34,58 ns, dört istek 190,18 ve 185,67 ns. Bunlar hazır girdiler üzerinde işlemci süreleri. Enerji ve fiziksel ağ ölçülmedi.

Ayrı uyku deneyinde 256 düğümde %6,25 uyanma bütçesiyle yerel işaret ihtiyacın %22,56’sını, rastgele uyandırma %6,29’unu yakaladı. İşaret tersine dönünce %0,85. Gözcü dahil varsayımsal maliyet sürekli etkin kalmanın %12,21’i, rastgele için %7,91. Uyanma eşiği sabit, uyku kuralı ana arama mekanizmasıyla birleştirilmedi.

## Karar

İki isteği ve her iki kademenin öğrenmesini koru. Değişimden hemen sonra eski bilginin verdiği zararı ayrı izle. Bir sonraki sınamada güncel ihtiyacı temsil eden işaret hazır verilmeden, yerel tahmin hatasından çıkarılmalı. 41–50’nin kendi edindiği adreslerle birleşince ayrık deneydeki kazancın ne kadarı kalıyor, henüz bilinmiyor. Gerçek Qwen, dil veya AVUL T40 doğrulaması yapılmadı.

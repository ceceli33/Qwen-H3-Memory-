# TEST014 REV1.1 · Çelişen iki kuralı saklamak ve seçmek

**Tanıdık N/U çiftinde öğrenci, çelişen örneklerin %52,16’sında iki dönüşü de doğru yanıtladı. Yeni G/H çiftinde bu oran %4,21’e indi.** Kesintisiz yaşamda eski görev döndüğünde öğrenci, iki seçenekli basit rakibini 16. turda 5,15 puan geçti. 64. turda aynı rakibin 0,21 puan gerisindeydi. Kazanım erken toparlanmada görüldü.

[Deney planı ve eşikler](DENEY_PLANI.md) · [Toplu ölçümler](sonuc.json) · [Çevrimdışı denetim](dogrula.py) · [Yapay CPU deneyi](ornek_secim.py) · [Tek hücreli defter](QHM_TEST014_CPU.ipynb)

## Öğrenci hangi bilgiyi ne zaman kullanabiliyor?

Aynı başlangıç kaydını iki dala ayırdık. Bir dalda birinci kural, diğerinde ikinci kural geri döndü. **J**, iki kuralın farklı yanıt istediği aynı örneklerin kaçında iki yanıtın da doğru olduğunu ölçüyor. Tek tek doğru yanıtların ortalaması ayrı bir ölçüdür.

| Sınama | TEST014 | TEST013 yöntemi | En güçlü basit rakip | Karar |
|---|---:|---:|---|---|
| A1 · N/U, ipucuyla ilk seçim, J | %52,16 | %0,00 | %14,17 · tek büyük ağ | Desteklendi |
| A2 · N/U, ipucusuz 64 tur, J | %56,81 | %2,50 | %49,06 · iki seçenek | Belirsiz |
| A1 yeni · G/H, ipucuyla ilk seçim, J | %4,21 | %0,00 | %16,13 · tek büyük ağ | Olumsuz |
| A2 yeni · G/H, ipucusuz 64 tur, J | %25,44 | %2,00 | %10,87 · iki seçenek | Belirsiz |
| C1 · Gürültü içinde tersleme, 320 tur | %75,32 | %58,34 | %51,43 · ödül alarmı | Desteklendi |
| C2 · Geçici yanıltma sonrası eski kural | %86,32 | %72,27 | %87,70 · iki seçenek | Olumsuz |
| Y · Kesintisiz yaşamda nadir dönüş, 16 tur | %77,79 | %63,20 | %72,64 · iki seçenek | Desteklendi |

TEST013 sütunu, önceki yöntemin **bu deneyin aynı akışındaki** performansını gösteriyor. Özellikle C1’in hedefi değişti. Farklar yuvarlanmamış eşli ölçümlerden hesaplandı.

**İpucusuz seçim.** N/U’da yalnız yol olasılıkları güncellendiğinde J, ilk kararda %0, 16 turda %40,86 ve 64 turda %56,81 oldu. İki seçenekli rakibe karşı 7,74 puanlık üstünlük var. Ancak ortak cevap gereken örneklerde TEST013’e göre 2,25 puan kayıp, izin verilen 2 puanı aştı. G/H’de ortak cevaplardaki kayıp 15,46 puana çıktı. İlk kural yerine başka bir kuralı yaşayan kontrolün G/H puanı da %25,39. Bu nedenle %25,44 değeri tek başına ilk kuralın korunduğunu göstermiyor.

## Kalıcı yön kapısı kaldırılınca ne kaldı?

Öğrenci N’nin tam tersi T’yi yaşadı, ardından uzun süre eski O görevine döndü. T’ye dönerken yeni geri bildirim almadan doğruluğu ölçtük.

| Okuma biçimi | T doğruluğu |
|---|---:|
| TEST014, geçici izler temiz, kalıcı kapı kullanılabilir | %83,59 |
| TEST014, geçici izler temiz, yön kapısı da çıkarılmış | %76,11 |
| TEST013 yöntemi, kapısız | %15,09 |
| TEST014, aktarım kapalı eğitilmiş, kapısız | %14,86 |
| TEST014, basit tekrar ile eğitilmiş, kapısız | %16,83 |

**B kararı belirsiz.** Kapısız aday, kapısız TEST013 yöntemini 61,02 puan geçti. Adayın kendi kapılı okumasına göre kayıp 7,48 puan. Hedef en çok 2 puandı. Bir köken çıkarıldığında bu sınır sağlanabildiği için sonuç kökene duyarlı. Kalıcı terslemede 12 aktarım girişiminin 9’u, kesintisiz yaşamda ise 25 girişimin 3’ü kabul edildi. Bu akışlarda aktarım fırsatlarının niteliği farklı.

## Gürültü ve toparlanma

C1 değişimden sonraki doğruluğu ölçüyor. Kuralın sabit kaldığı gürültülü kontrolde öğrenci %79,79, iki seçenekli rakip %83,74 aldı. Değişime hızlı uyumla, gereksiz alarmı önleme ayrı beceriler.

| Kesintisiz yaşam | TEST014 | TEST013 devamı | İki seçenek |
|---|---:|---:|---:|
| Nadir dönüş, 16 tur | %77,79 | %63,20 | %72,64 |
| Eski O görevi, son ölçüm | %93,09 | %93,31 | %92,65 |
| Ortalama ödül | 0,474 | 0,423 | 0,461 |
| Yaşam başına ortalama ölüm | 0,17 | 0,25 | 0,17 |

Nadir dönüşün 64. turunda TEST014 %80,38, iki seçenekli rakip %80,59 doğruluğa ulaştı.

## Resmî kararlara katılmayan ek kontroller

- **Seçim.** Nadir dönüşün başındaki aynı öğrenciden üç kopya ayrıldı. 16 tur sonunda her şey donukken %59,38, yalnız yol seçimi güncellenirken %76,63, tüm öğrenme açıkken %77,79 ölçüldü. İlk toparlanmanın büyük bölümü mevcut yollarla sağlanabildi.
- **Alarm.** Aynı olaylar ve rastlantılar iki daldan geçirildi. Kural değiştiğinde 12 eşleşmenin tamamında, sabit kaldığında 11’inde ilk 320 turda en az bir yeni alarm açıldı. Alarm tek başına güvenilir değişim kanıtı vermedi.
- **Prova çakışması.** 96 ölçüm grubunun 19’u provada da vardı. Öğrenci geçmişini sabit tutup bu grupları çıkarınca tanıdık çiftte ilk J %52,23 oldu. Bu ek puanlama bağımsız bir tekrar sayılmıyor.

## İşlem süresi ve devam

- **D1 desteklendi.** Tek işçideki uzun yaşam sınamasında medyan öğrenci CPU süresi TEST013 devamının 0,252 katına indi. Tam taramaya göre dört ölçümün hiçbirinde kayıp 1 puanı geçmedi.
- **D2 olumsuz.** Süre yalın ağın 6,26 katıydı. Hedef en çok 4 kattı.
- **Teknik devam desteklendi.** 62/62 aşama tamamlandı. Kapalı kayıtlar üzerinde 54.245 ölçüm satırı denetlendi, 2.916 çift ölçüm yeniden hesaplandı. 30 kesmede ve 6 son kayıtta en az 256 tur boyunca devam doğrulandı. En büyük sayısal fark sıfırdı.

Üç bağımsız köken var. Dünyalar, zamanlamalar ve ölçüm satırları bağımsız örnek sayısını çoğaltmıyor. Sonuçlar bu görev ailesiyle sınırlı. Bu deneyde dil modeli çalıştırılmadı veya eğitilmedi.

## Açık denetim

Python 3.9+ ve standart kütüphaneyle bu klasörde çalıştırın.

```sh
python dogrula.py
python ornek_secim.py
```

İlk komut yayımlanan toplu rakamlardan 11 kararı yeniden hesaplar. İkinci komut aynı iki kuralı saklayan yapay bir seçicide ipuçlarının J’yi nasıl değiştirdiğini gösterir. Defter her ikisini de içerir. Ham kayıtlar ve eğitilmiş durumlar kamuya açık paket dışında tutulduğundan burada özgün koşunun tümü yeniden üretilemez.

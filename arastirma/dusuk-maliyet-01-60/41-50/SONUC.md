# QHM 41–50 · Uzak gruplar merkezi tarama olmadan birbirini bulabilir mi?

28 Aralık 2026 · Bağımsız C11 CPU deneyleri · 384 başlangıç · 8 ortam · 9 yöntem

**Evet, bu küçük deneyde uzak gruplar birbirini bulabildi.** Başlangıçta her grup yalnızca iki halka komşusunun adresini biliyordu. Yeni adresler grupların birbirlerine gönderdikleri yanıtlardan geldi. Tek güçlü bağlantının yeri değiştiğinde LOCAL, değişim evresinin sonunda 384 dünyanın tamamında doğru iki işareti ve aralarındaki ilişkinin yönünü buldu. Yeni adres öğrenemeyen kontrol 0/384 aldı.

**Önemli sınır** İlk temas rastgele. Deneyim, temas edilen eşlerden hangisinin korunacağını belirliyor. Ağ, hangi uzak gruba ihtiyacı olduğunu önceden kestirerek doğrudan oraya gidemiyor. Merkezi aday taraması kalktı. Ortak ödül, zamanlama, adresli iletişim ve eylem oylarının toplanması sürüyor. Bu bir CPU simülasyonu. Gerçek Qwen, AVUL T40 veya dil üzerinde doğrulama yapılmadı.

## Öncelikli bulgu · Arama yükü nereye gitti?

Ana deneyden sonra 192 yeni başlangıçta iletişim çağrılarını saydık. Uçlar 16 gruplu halkanın karşı taraflarında. İlk güçlü kuralın son tam 64’lük bloğuna kadar gözlem yaptık. 16 grupta olası 120 farklı grup çifti var.

| İlk temas yöntemi | Blok başına farklı çift | Evre boyunca farklı çift | Hedefe ulaşan dünya | İlk temas için ortalama adım |
|---|---:|---:|---:|---:|
| İki sabit komşu | 12,10 | 16,00 | 0/192 | 4.056 |
| LOCAL ile adres alışverişi | 16,51 | 118,76 | 190/192 | 1.606 |
| Bütün adresleri bilen rastgele seçim | 16,16 | 119,94 | 192/192 | 404 |
| DENSE ile boşta olan her düğüm tüm eşleri tarıyor | 66,13 | 120,00 | 192/192 | 64 |

İlk teması kaçıranlara gözlem süresinin tamamı verildi. LOCAL bir blokta en çok 31 farklı çifte baktı. Hedefle ilk karşılaşmanın olduğu blok sonuna kadar, karşılaşabilen dünyalarda ortalama 90,86 farklı çift zaten denenmişti. 62/192 dünyada evre boyunca 120 çiftin tümü görüldü. **Merkez olmadan eş bulabiliyoruz. Toplam aramayı küçük bir alt kümeye indirme sorunu açık.** Yeni hedefi bulma süresinin ilk karşılaşmaya göre kısalmasında gelişmiş adres defterinin payı olabilir. Nedensel payını ölçmek için adres defterini sıfırlayan bir kontrol gerekir.

## Mekanizma

Her grupta dört ikili işaret, iki ilk komşu ve dört değişebilir adres yuvası var. Geçmişini 64 seçime kadar saklıyor. Grupta etkin veya doğrulanan bağ yoksa bir blokta iki yerel istek üretebiliyor. Yanıtta tek eşin dört işaret geçmişi ve bir tanışma adresi geliyor. Yeni adres halkadaki sayısal uzaklığa göre seçilmiyor. Alıcı her eş için 16 olası işaret ikilisinin seçilmiş ödülle uyumunu ölçüyor.

En iyi ikilinin doğru ve yanlış tahmin sayısı farkı mutlak değerce en az 20 ise doğrulama başlıyor. Adayı seçen verilerle doğrulama yapılmıyor. Yeni 128 gözlemde en az 54 net uyum sağlanırsa hızlı kabul mümkün. Daha zayıf adayın 256 yeni gözlemde en az 66, son 128’de en az 20 net uyumu olmalı. İlk 64’te pozitif kanıt veremeyen veya ikinci blok bitince toplamı 14’ün altında kalan aday bırakılıyor. Kabul edilen bağların güveni her blokta yeni sonuçlarla güncelleniyor. Güveni tükenen bağ siliniyor. Kalıcı eski beceri arşivi yok. Geri dönen kural yeniden keşfedilebilir.

Bir düğümün bir etkin çıkışı olabilir. Farklı düğümler aynı anda oy kullanır. Aynı ilişki iki uçta da kurulursa kimlik ölçümünde bir kez sayılır, kararda iki oy verebilir. Ortak sonuçtan yararlanan gerçek bir yerel güncelleme var. Hangi tür ilişkilere bakılacağı, eşikler ve mesaj biçimi tasarım kararı.

## Ana sonuçlar

A, B, yeniden A. Her yaşamda 12.288 seçim, 1.229 ortak keşif. Değişim zamanını, doğru uçları ve seçilmeyen ödülü öğrenci görmüyor. Bittiğinde istenen kümede eksik, fazla veya işareti ters tek bir bağ bile varsa dünya başarısız. İlk iki sütun farklı 192’şer başlangıçta B sonunu gösteriyor. Son sütunda aynı dünyanın her üç evre sonunu da doğru bitirmesi gerekiyor.

| LOCAL görevi | Küme 1 | Küme 2 | B toplamı | Üç evrede de |
|---|---:|---:|---:|---:|
| Tek güçlü uzak bağ, %78 uyum | 192 | 192 | **384/384** | 378/384 |
| Tek zayıf uzak bağ, %64 uyum | 160 | 162 | **322/384** | 217/384 |
| Aynı anda iki uzak bağ | 140 | 144 | **284/384** | 123/384 |
| İki bağdan birini bırakma | 189 | 187 | **376/384** | 200/384 |
| İki bağ, serbest grup konumu | 142 | 129 | 271/384 | 118/384 |
| İki bağ, ortak uç | 133 | 127 | 260/384 | 69/384 |

İki bağda ödül olasılığı %50 artı her doğru yön için 14 puan, her yanlış yön için eksi 14 puan. Tek ve çift bağ görevlerinin fırsatları farklı. İki bağın da yer değiştirdiği görevde ilk tam eşleşmeye ortalama 2.647 seçim gerekti. Başarısız denemelere evre süresinin tamamı yazıldı. Zayıf ve çift bağda B’nin ilk 512 seçiminde ödül yaklaşık %50,2 düzeyinde kaldı.

**Oylar gerçekten işe yaradı mı?** B’nin son 1.024 seçiminde güçlü bağla ödül %62,54, zayıf bağla %54,98, iki bağla %58,25 oldu. Aynı kararda tüm oyları susturunca sırasıyla 12,59, 5,11 ve 8,26 yüzde puan kaybedildi. Karşı ödül yalnız denetçide kullanıldı. Uzun dönemli silme deneyi yapılmadı.

### Zayıf kanıt ve geçici yanıltma

Aynı iletişimle yalnız kısa doğrulama yapınca B sonunda zayıf bağı 65/384 dünya buldu. Dört blok birikimle 322/384’e ulaşıldı. Eşleştirilmiş farklar +65,63 ve +68,23 yüzde puan. Başlangıçlar üzerinden yaklaşık %95 aralıklar sırasıyla 58,44–72,81 ve 61,17–75,29 puan. Çoklu karşılaştırma düzeltmesi yok. Önceki WEAVE aynı girdilerde 12/384, bütün adresleri tarayan ve aynı yeni doğrulamayı kullanan DENSE 383/384 aldı. Sonuçta uzun doğrulama önemli. Bütün kazancı adres alışverişine bağlamak yanlış olur.

Saf gürültüde 6/384 dünyada yaşam boyunca en az bir kez bağ açıldı. Her evrenin başında 256 seçimlik gerçekten öngörücü bir işaret verilip ardından rastgele ödüle dönülünce 169/384 dünyada bağ açıldı. Evre sonlarında tümü kapalıydı. Geçici bağlantılar ilk anda yararlı olabilir. Kalıcı bağ sayılmalarını erken önlemek ayrı bir hedef.

### Budama ve yeniden edinme

İki bağdan biri gereksizleştiğinde B sonunda o bağ hiçbir dünyada etkin kalmadı. Gerekli ilk bağ 376/384 dünyada vardı. İkisi yeniden gerektiğinde son evrede 330/384 dünya ikisini de buldu. Bu sonuç eski adresin saklandığını kanıtlamıyor. Özellikle ortak uçta üç evreyi de başarma oranı düşük.

## Maliyet kararı

EVENT, yalnız etkin düğümlerin oylarını okuyan LOCAL uygulaması. Karar ve öğrenme davranışları eşleşti. İlk doğrudan çalıştırmada GCC 14.2.0 ile hazır girdilerde 9 turun ortancaları aşağıda. Birim ns/seçim. Eğik çizgi iki kümeyi ayırıyor.

| Yöntem | Karma | İki bağ | Durum |
|---|---:|---:|---:|
| LOCAL | 63,31 / 56,47 | 62,21 / 62,41 | 912 B |
| EVENT | 56,07 / 55,40 | 64,30 / 60,25 | 912 B |
| DENSE | 89,11 / 88,58 | 90,44 / 89,24 | 912 B |
| Önceki WEAVE | 24,08 / 23,22 | 25,70 / 25,45 | 96 B |

Aynı doğrulamalı DENSE’e göre EVENT karma akışta yaklaşık %37, iki bağda %29–32 daha az süre kullandı. DENSE iki bağın ikisini de 375/384 dünyada buldu. LOCAL 284/384. Bu bir doğruluk bedeli. EVENT, LOCAL’a karşı her durumda kazanamadı. WEAVE’e göre 2,33–2,50 kat süre ve 9,5 kat durum gerekiyor. WEAVE tek etkin bağla sınırlı. **Ucuz genel çözüm hedefi karşılanmadı.**

Her düğüm 56 bayt. Net yapı ortak alanlarla 912 bayt. Geçici 96 baytlık adres görüntüsü, çağrı yığını, ortam ve veri iletim altyapısı ek maliyetler. Çift bağ B evresinde ağ başına ortalama 1.071 arama isteği ve 490 doğrulama/izleme okuması var. Bir arama yanıtının içeriği 33 bayt, izleme 8 bayt. Oylar ve yönlendirme hariç yaklaşık 39,3 kB/evre. Bunlar mantıksal yük. Fiziksel iletişim ve enerji ölçülmedi.

## Kırmızı takım ve ölçek

- İşlem sırasını ters çevirme ve sabit bir adres permütasyonu altında 786.432 seçim ve 12.288 blok denetlendi. Bir turda daha erken güncellenmiş adresleri görme riski, tur başındaki adres kayıtlarıyla giderildi. Kopuk iki halka arasında yabancı adres veya bağ görülmedi.
- Bağımsız ilk temas deneyinde 256 düğümde yalnızca eş önerisini alan yöntem 97/256, gelen isteği de hatırlayan 234/256, bütün adresleri bilen 256/256. Bu ayrı deney öğrenme başarısını ölçmüyor. Ana ağ 16 düğümde sınandı.
- Kırmızı takım iki eşin birebir aynı işaretleri ürettiği dünyalarda gerçek kimliğin seçilemeyeceğini gösterdi. Ayrı denetim yönteminde son anda 512/512 kez kimlik kararı askıya alındı. Erken dönemde 3/512 temelsiz iddia kaldı. Seyrek ayrışmada hem eskiyi koruma hem yeniye geçme 512/512. Bu koruma ana LOCAL içinde yok.
- Ayrı tek aday deneyinde son blok denetimi, 256 adımlık geçici etkiden 64 adım sonra kabul oranını %99,13’ten %8,36’ya düşürdü. Sürekli zayıf sinyal başarısı %49,66’dan %42,47’ye geriledi. Bu da ana ağa ait bir sonuç değil.

## Karar

LOCAL araştırma adayı olarak korunmalı. En güçlü sonraki sınama, adresleri rastgele dolaşmak yerine hangi komşudan yeni bilgi istemenin işe yarayacağını yalnız yerel geçmişten öğrenmek. Aynı mesaj bütçesinde hedefe kadar geçen adım, denenmiş farklı çift sayısı ve üç evre boyunca doğru kalan çoklu bağlar birlikte ölçülmeli. Başarı yalnız B sonundaki yüksek oranla değerlendirilmemeli.

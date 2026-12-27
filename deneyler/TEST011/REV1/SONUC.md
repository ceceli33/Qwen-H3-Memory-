# TEST011 REV1 · Hangi bağlantılar korunmalı?

**75 aşamanın tamamı bitti.** Geri alınabilir budama, nadir görevin doğruluğundan 0,30 puan vererek etkin bağ × tur sayısını %25,16 azalttı. Basitçe küçük ağırlıkları susturmak da aynı hedefi karşıladı. Önerilen yöntemin deneme için çalıştırdığı ikinci ağ sayıldığında işlem göstergesi budamasız tabanın %35,05 üstüne çıktı.

| Soru | Resmî karar | Belirleyici ölçüm |
|---|---|---|
| M1 · Seçerek aktarım daha iyi mi? | Olumsuz | İzsiz doğrulukta seçimsiz aktarıma karşı +0,095, doğrudan yazıma karşı −0,004 puan. Hedef her ikisinde +2 puandı. |
| M2 · Gereksiz öğrenme azalırken değişim zamanında yakalanıyor mu? | Belirsiz | Gürültüde açık kalma 29,86 puan azaldı. Yakalanan değişimlerde gecikme 52,44 tur arttı. Sınır 32 turdu. |
| M3 · Deneme bağlarını sınamak işe yarıyor mu? | Olumsuz | Rastgeleye göre +1,02, sabit kapasiteye göre +0,92 puan. Hedef her ikisinde +2 puandı. |
| M4 · Budama dar bir etkinlik bütçesinde beceriyi koruyor mu? | Desteklendi | Etkin bağ × tur oranı 0,748 ve nadir görev farkı −0,30 puan. İki ana sınırı basit kontrol de geçti. |

## 1. Aktarımın etkisi akışla değişti

Aşağıdaki yüzdeler, eski göreve uzun dönüşün sonunda yeni görevde ölçüldü. Geçici iz kapalıydı.

| Aktarım | Düz akış | Geçici tersleme |
|---|---:|---:|
| Önerilen | %75,47 | %74,46 |
| Seçimsiz | %76,56 | %73,18 |
| Doğrudan | %76,65 | %73,29 |

Geçici tersleme sırasında önerilen yöntemle eğitilen ağ, seçimsiz aktarıma göre 1,28 puan önde bitirdi. Düz akışta 1,09 puan geride kaldı. İki akışa eşit ağırlık verilince fark küçüldü. Her iki akışta da yalnız kalıcı durumla başlatılan ayrı süreç izsiz puanı yeniden üretti. Aktarımlar geri alınınca doğruluk %54,24’e indi. Bu karşılaştırma öğrenilmiş katkıyı gösteriyor. Hangi aktarım kuralının daha iyi olduğunu yukarıdaki eşli karşılaştırma sınadı.

## 2. Gürültü ve gerçek değişim birlikte geldiğinde

| Algılayıcı | Temiz değişimi yakaladı | Gürültüyle eşzamanlı değişimi yakaladı |
|---|---:|---:|
| Yönlü hata · YON48 | 17/18 | 2/18 |
| Sabit eşik · SABIT48 | 11/18 | 13/18 |
| Hata sıklığı · HATA48 | 10/18 | 10/18 |

Yönlü hata algılayıcısı, kural sabitken gürültüye daha az tepki verdi. Gerçek değişim aynı anda başladığında 18 koşunun 16’sında ilk 320 tur içinde alarm vermedi. Bu eşzamanlı dal ayrı bir tanı ölçümüydü. Resmî gecikme karşılaştırması temiz değişimde, her kolun yakaladığı olaylar üzerinden hesaplandı. Kolların yakaladığı olay sayıları farklıydı.

## 3. Yeni bağlantıların kabulü

| Kol | İlk öğrenme sonrasında | Kural değişimi sonrasında |
|---|---:|---:|
| Büyüme kapalı | %76,71 | %78,09 |
| Deneme sonrası kabul | %77,54 | %81,44 |
| Eş sayıda rastgele | %77,16 | %79,77 |
| Eş sayıda sabit | %77,38 | %79,76 |
| Hemen büyüme | %80,62 | %84,14 |

Her iki sütun da eski göreve dönüş sonunda yeni görev doğruluğunu gösteriyor. Kabul mekanizması, 36 öğrenme akışının 14’ünde en az bir bağ demetini tuttu. Kalan 22 akışta eş sayılı iki kontrol de yeni bağ ekleyemedi. Salt gürültüde adayın kabul ettiği bağ sayısı sıfırdı. Hemen büyüyen kol daha çok kapasite kullandığından farkı tek başına seçim yöntemine bağlayamayız.

## 4. Budamanın gerçek bedeli

| Kol | Uzun ara sonunda | Dönüşten 16 tur sonra | 256 tur sonra | Etkin oran | Gölge ağ dahil oran |
|---|---:|---:|---:|---:|---:|
| Budamasız | %79,81 | %79,95 | %81,93 | 1,000 | 1,000 |
| Önerilen | %79,51 | %79,60 | %81,74 | 0,748 | 1,351 |
| En küçük ağırlıkları susturma | %79,51 | %79,62 | %81,57 | 0,748 | 0,748 |

Oranlar aynı koşuldaki budamasız kolun bağ × tur sayısına göredir. Gölge ağ, önerilen değişimin etkisini sınayan ikinci ağdır. Bu maliyet göstergeleri doğrudan işlemci süresini ölçmez. Basit yöntem aynı susturma takvimini kullandı. Bu yüzden sonuç, hangi bağların susturulduğuna ilişkin bir karşılaştırmadır.

## Kapsam ve doğrulama

Üç bağımsız köken kullanıldı. Her kökenin dünyaları ve takvimleri eşli tekrarlardır. Bulgular bu sentetik görevle sınırlı. Qwen çağrılmadı. Hiçbir aday ana öğrenciye aktarılmadı.

[Deney planı](DENEY_PLANI.md) · [Köken düzeyinde sayılar](sonuc.json) · [Doğrulayıcı](dogrula.py)

Bu klasörde `python dogrula.py` komutu, yalnız Python standart kütüphanesiyle dört kararı açık sayılardan yeniden hesaplar. Sonuçların yeniden hesaplanması özgün öğrencilerin tekrar eğitilmesini kapsamaz.

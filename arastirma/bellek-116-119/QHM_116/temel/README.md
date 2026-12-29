# QHM 115 · Ağırlıklarla ne kaldı?

**Öğrenilen kapı ortak hatada aynı anda rastgele yazan koldan daha iyi sonuç aldı. Basit gecikmiş kanıt kuralını geçemedi.** Ayrı tanıda ilk bozulmaların çoğu başka adreslerin aynı anda ortak ağırlıkları değiştirmesine bağlıydı. Yanlış kanıtın doğrudan yazılması da ciddi hasar bıraktı.

Bu paket bağımsız, iki seçenekli bir CPU benzetimidir. Eski çalışmaların mekanizmalarından yararlanır. Ana QHM 115 sonucu, gerçek duyulara genelleme ya da eski öğrencinin yeniden eğitimi olarak yorumlanamaz. [Ön plan](PLAN.md), [kod](aktar.py) ve [toplu sayımlar](SONUC.json) ana sınamaya aittir. [Hasar tanısı planı](TANI_PLANI.md), [kodu](tani.py) ve [sonuçları](TANI.json) ilk bulgulardan sonra eklendi.

## Sonuçlar

A ve B ayrı 20'şer dünyadır. Her grupta 240 sabit ve 240 değişen adres var. Her hücre yüzde olarak A / B verir. Son doğruluk, ağ ağırlıkları dışında kayıt kalmadığında 24 girişe verilen yanıttır. Gecikmeli doğruluğu, 12 başka girdide 24 ek güncellemeden sonra ölçtük. Hasar, başlangıçta doğru bilinen sabit bir adresin iki adım arayla yapılan okumalardan en az birinde yanlış çıkmasıdır. Düzeltilse bile hasara girer.

| Koşul | Yöntem | Son doğruluk | Gecikmeli | Sabit adres hasarı |
|---|---|---:|---:|---:|
| Bağımsız | Öğrenilen kapı | 71,67 / 69,17 | 70,00 / 69,79 | 59,58 / 64,17 |
| Bağımsız | Eş zamanlı rastgele | 72,71 / 71,88 | 67,71 / 69,38 | 25,00 / 32,92 |
| Bağımsız | Basit | 70,83 / 73,13 | 69,17 / 75,00 | 57,08 / 58,75 |
| İki kanal ortak hatalı | Öğrenilen kapı | 66,04 / 66,04 | 63,96 / 64,79 | 87,92 / 87,08 |
| İki kanal ortak hatalı | Eş zamanlı rastgele | 58,54 / 58,33 | 56,25 / 58,33 | 70,42 / 68,75 |
| İki kanal ortak hatalı | Basit | 67,29 / 68,75 | 66,67 / 66,67 | 63,75 / 65,83 |
| İki kanal ortak hatalı | Öğrenilen ve geri alma | 64,17 / 71,25 | 62,92 / 70,63 | 85,00 / 87,92 |
| İki kanal ortak hatalı | Basit ve geri alma | 70,21 / 72,50 | 67,50 / 70,42 | 65,42 / 68,75 |
| Tanık da yanıltıcı | Öğrenilen kapı | 57,08 / 59,38 | 58,96 / 61,46 | 92,50 / 93,75 |
| Tanık da yanıltıcı | Basit | 58,96 / 60,21 | 58,33 / 60,21 | 89,17 / 90,83 |
| Tam kopya ikizleri | Bütün yöntemler | 50,00 / 50,00 | 50,00 / 50,00 | Yönteme göre değişir |

Ortak hatada son doğruluk farkı eş zamanlı rastgeleye karşı +7,50 [+0,70, +14,30] ve +7,71 [+1,70, +13,72] puan oldu. Basit kurala karşı −1,25 [−6,66, +4,16] ve −2,71 [−7,74, +2,32] puan çıktı. Aralıklar aynı 20 dünyadaki farklar için yaklaşık %95 t aralığıdır. Çoklu kıyas düzeltmesi yok. Ön plandaki genel geçiş ölçütü karşılanmadı.

**Hangi anda yazdı?** Ortak hatada 84 önerinin ortalama 83,65 ve 83,15'i erken yazıldı. Yazımı geç fırsata zorlayan aynı kapı %67,50 ve %68,13 son doğruluğa ulaştı. Zaman kararının yararı gösterilemedi. Dönüşlü adreslerde ilk değişim, eski göreve dönüş ve ikinci değişimin üçünü de doğru karşılama yüzdesi kapıda 22,92 / 20,42, basit kuralda 27,92 / 29,58 idi. Kapı ve geri alma birlikte ortalama 19,10 / 18,70 işlemi geri çekti. İlk grupta son doğruluk düştü. Geç hasar ve sonradan düzelme ayrı sayıldı. Örneğin ortak hatada ağın 24 yeni yazımdan sonra önceden doğruyken yanlış hale gelen eski girdileri bütün eski girdilerin %9,79 / %7,29'udur.

## İlk hasarın kaynağı

Ana sonuçlar kilitlendikten sonra 19 yeni dünyada 228 sabit adresi izledik. İlk hatanın yaşandığı andaki eski ağırlıkları sabit tuttuk. Yalnız bozulan adresin kendi güncellemesi uygulanınca hata kayboluyorsa eşzamanlı diğer yazıların o anda gerekli olduğunu saydık. Bu tek adımlık inceleme daha eski hataların etkisini ayırmaz.

| Öğrenilen kapı | İlk hata | Başka yazı gerekli | O anda kendisine hiç yazılmadı | Kendi yazısı tek başına yeterli |
|---|---:|---:|---:|---:|
| Bağımsız | 146 | 124 | 104 | 22 |
| Ortak | 202 | 127 | 95 | 75 |
| Tanık yanıltıcı | 211 | 127 | 101 | 84 |

Bir sonraki kontrolde, 24 girdinin gizli katman etkinliklerini satır yapan H için güncelleme yönlerini (H Hᵀ)⁻¹ H ile değiştirdik. Bunu doğrusal denklem çözerek hesapladık. Bir girişe yazının diğer 23 puana etkisinin mutlak değeri 10⁻⁹ altında kaldı. Özgün zaman ve adresleri koruyup adım büyüklüğünü mevcut puandan hesaplayınca bağımsız durumda ilk hata 146'dan 38'e düştü, son doğruluk %69,52'den %94,08'e çıktı. Ortak hatada ilk hata 202'den 160'a düştü. Doğruluk %61,18'den %73,68'e çıktı. Yeniden seçim yapılınca ortak hatada doğruluk %89,04'e ulaştı, fakat 194 sabit adres en az bir kez bozuldu. Aynı yöntemde basit seçimde 92 adres bozuldu.

Bu mekanizma kontrolü 24 girişin hepsine erişim ve tam satır dereceli bir matris gerektirir. Bu avantaj görülmemiş anahtarları korumaz. Bağımsız koşulda yeniden seçen ağın %98,90 doğruluğu ek güncellemelerden sonra %90,57'ye indi. Basit kural aynı düzende %99,12 ve %94,08 verdi. Çalışma belleği ve ek hesap bedeli ana sınamayla eşitlenmedi. Bu tanıdan genel üstünlük sonucu çıkmaz.

## Öğrenme, işlem sırası ve sınırlar

1. Hedef adreslerin başlangıç yanıtları bir kez temiz biçimde gösterilir. Yirmi boyutlu girişten sabit rastgele 64 tanh birimine gidilir. Normalleştirilmiş etkinliklerden tek dağıtık çıkışın başlangıç katsayıları en küçük karelerle bulunur. Yaşamda yalnız çıkış katsayıları değişir. Geçici sonuçlar ve kapı çıkarıldıktan sonra kodlayıcı ile çıkış toplam 1.344 çift duyarlıklı sayı, yani 10.752 bayt tutar. Bu sayı çalışma belleğini, eğitim verisini ve kapıyı kapsamaz.
2. Her iki seçeneğin işareti ±1'dir. Önceden belirlenmiş ortak eylem ile gözlenen sonucu çarparak o kaynağın bildirdiği seçeneği buluruz. Aynı gözlemler bütün yöntemlere açıktır. Ajan eylemlerinin sonraki dünyayı değiştirmesi sınanmadı. İlk 8 adım aynı kural, ardından 16'şar adım değişim, geri dönüş, yeniden değişim var. Hızlı kaynakların her biri %13, gecikmiş tanık %10 olasılıkla yanılır. Ortak hata eklendiğinde her sekiz adımlık adres bloğu %25 olasılıkla iki hızlı kaynağı da ters çevirir. Aldatıcı durumda bu blokta tanık da %85 olasılıkla aynı yanlışı bildirir, aksi halde olağan gürültü sürer. Tam kopyada ikizlerin aynı görünen girdilerine karşı gizli değişim maskeleri birbirinin tersidir. %50 sınırı iki ikizin ortak değerlendirmesi içindir.
3. Eğitimde 32 geçmiş dünya ve iki ortamda iki kayıt politikası 86.016 aday üretir. Her aday için sonraki gözlenmiş işarete kıyasla eski ve önerilen çıkışın karesel hata farkının dörtte biri öğrenme hedefidir. Öğretim, seçilmemiş adreslerin de ileride sonuç ürettiği varsayımına dayanır. Görünmeyen doğru, devrenin eğitimine veya seçimine girmez. Kapı 14 görünür özelliği 16 tanh biriminden tek sayıya taşır, 257 parametrelidir. Özelliklerde ölçümlerin uyumu, geçmiş tanıklar, ağ puanı ve uyku zamanı bulunur. Eğitimden sonra kapı sabit kalır.
4. Her dört adımın ikinci ve dördüncü adımında yazma fırsatı doğar. Son iki adımdaki dört hızlı işaret ve iki adım önceye ait son ulaşan tanık aday oluşturur. Tanık henüz gelmediyse eşitliği birinci kaynağın son işareti çözer. Aday yönünde puan farkının %68'i yazılır. İlk fırsatta 0,04 üstündeki en iyi altı adrese kadar seçilir, ikinci fırsatta kalan haklar farklı adreslere verilir. Uyku başına tam altı öneri zorunludur. Gelen bütün kanıtlar yetersizken dahi bekleme hakkı olmaması önemli bir sınırlamadır.
5. Basit yöntem son ulaşmış tanığa göre aynı hata farkını hesaplar. Bu eski sonuç adayda da kullanıldığı için bağımsız doğrulama değildir. Eş zamanlı rastgele kontrol ağın erken işlem sayısını alır. Ayrı rastgele yöntem erken sayıyı altı eşit olasılıklı yazı turadan çeker. Geri almada sonraki iki görünür sonuç toplam hatayı artırıyorsa o adresin tekil ağırlık katkısı çıkarılır. Bu değerlendirme bütün komşuların zararını gözetmez. Yazma fırsatları eşitlendi, işlemci maliyetleri eşitlenmedi.
6. Son okumada yeni yordam yalnız ağırlık baytlarını ve sorgu girdilerini alır. Sonraki ek görev için ayrı 12 girdinin açık yanıtları kullanılır. Canlı ağırlık puanıyla yeni yordamın ilk puanı birebir eşleşir. Gelecek hızlı sonuçları 24. indisten, gecikmişleri 22. indisten itibaren ters çeviren denetimde önceki 12 okuma ve altı erken işlem sayısı dört kolda aynı kaldı.

## Geçmiş kaynakları

- [Dibekgoz 4A](https://github.com/ceceli33/Dibekgoz/blob/4fc8f063186b8bf0f178f379570fa4cb0c4af45e/okul/006B/Ders4A/Dibekgoz_006B_Ders4A_T4.py#L1191-L1211) fiziksel silme, içerik bozma ve geri alma denetimlerini kullandı. [4A sonucunda](https://github.com/ceceli33/Dibekgoz/blob/4fc8f063186b8bf0f178f379570fa4cb0c4af45e/okul/006B/Ders4A/Ders4A.md) iz silinince ek ödül belirsizdi. [4B seçimi](https://github.com/ceceli33/Dibekgoz/blob/4fc8f063186b8bf0f178f379570fa4cb0c4af45e/okul/006B/Ders4B/Dibekgoz_006B_Ders4B_T4.py#L945-L972) ile [sonuçları](https://github.com/ceceli33/Dibekgoz/blob/4fc8f063186b8bf0f178f379570fa4cb0c4af45e/okul/006B/Ders4B/Ders4B.md) aynı havuzdan rastgele seçimin korunmasını gerektiren bir uyarı sundu. Önem ve hata birlikte gecikmeli ödülde 0,51 gerideydi.
- [AVUL T165](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/c04458953e65991dd704e478cd6232d01f33fbb8/deneyler/seriler/T161-T170/kod/uyku17.py#L54-L95) önerinin gecikmiş gözlemdeki zarar farkından öncelik öğreniyordu. [Eş ayar denetiminde](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/c04458953e65991dd704e478cd6232d01f33fbb8/deneyler/seriler/T161-T170/SONUC.md#L29-L32) karma görevde yalnız sıra öğrenmek 32.735, hız da öğrenmek 32.692 doğru verdi. Bu yüzden burada aktarım hızı sabit.
- [QHM TEST015 REV1](https://github.com/ceceli33/Qwen-H3-Memory-/blob/d5aaed993df992c5a7b88c553cd80cda907e4e27/deneyler/TEST015/REV1/memory15.py#L117-L152) eski ve aday katsayıları aynı doğrulama örneklerinde sınadı. [Sonuç](https://github.com/ceceli33/Qwen-H3-Memory-/blob/d5aaed993df992c5a7b88c553cd80cda907e4e27/deneyler/TEST015/REV1/SONUC.md) ters kuralda geçici iz ve yön seçimi kapalıyken %94,65 bildirdi. Buradaki görev, kod ve ölçüm evreni farklıdır.

## Tekrar

Bu klasörde Python 3.12.16 ve NumPy 2.3.5 ile CPU üzerinde çalıştırıldı. Ek model, ağ bağlantısı veya eski veri gerekmez. Her komut sıfırdan hesaplayarak toplu sonuç dosyasının birebir eşleşmesini denetler. Sayısal kitaplıklar değişirse yuvarlama ve sıralama farkları olabilir.

```bash
python -B aktar.py --denetle
python -B tani.py --denetle
```

Aynı komutlar seçenek olmadan çalıştırılırsa JSON standart çıktıya gider. Kod ve ön planların dosya özetleri satır sonları dahil denetlenir. Paket ham kayıt, öğrenilmiş ağırlık ve kişiye özel konum içermez.

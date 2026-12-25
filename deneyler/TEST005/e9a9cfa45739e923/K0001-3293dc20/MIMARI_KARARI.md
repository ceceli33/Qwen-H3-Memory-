# TEST005 mimari ve öğrenme kuralı kararı

## Sorun

TEST004'te her kararın kesin sonucu hemen biliniyordu ve doğru kapıyı ele veriyordu. Burada üç kararın tek, gürültülü ve gecikmiş sonucu var. Bir seçimin yanlıştan doğruya dönmesi toplu teslim olasılığını yalnız 19-41 puan değiştirir. TEST004 kaybını her karara yapıştırmak, toplu sonucu her seçim için kesin etiket sayardı; bu yüzden kullanılmadı.

## Değerlendirilen öğrenme kuralları

| Kural | Karar |
|---|---|
| **Katkı toplamı ve hata:** ağ, turun sonucunu üç kararın katkı toplamı olarak tahmin eder; aradaki fark bütün kararlara kendi iziyle döner | **Seçildi (D).** Öteki kararların beklenen payı düşüldüğü için gürültü azalır; geçmiş turlar önem ağırlığı olmadan tekrar edilebilir |
| Eylemin log olasılığı x (sonuç - ortalama) | Seçilmedi. TEST004 ağının karar farkları doymuş; türev neredeyse sıfır. İlk denemede 194 sayı 6 arada %51,6, yumuşatılmış olasılıkla %58,9 verdi |
| Önem ağırlıklı üstünlük tahmini | Seçilmedi. Aynı bütçede daha gürültülü (%61,6-63,9) |

İlk denemeler daha küçük bir sürümle yapıldı; sayılar yalnız kuralları birbirine göre okur.

## Son düzenle tasarım ölçümü

Gerçek ağlar kullanılmadı. TEST001, TEST002 ve TEST004 kodu, tasarım kökenlerinden (11, 53, 101, 104, 105, 106, 109, 110, 114, 116) TEST004 D benzeri on ağ üretti. Geliştirme önekleri, yalnız 4 ve 6 ara, iki sıra. 1024 tur sonunda ortalamalar:

| Kol | 4 ara % | 6 ara % | Eski görev en düşük /64 |
|---|---|---|---|
| D, 194 sayı | 84,0 | 80,9 | 60 |
| H, ek 4 birim | 87,2 | 82,9 | 63 |
| C, bütün ağ | 87,6 | 82,1 | 64 |
| L, yalnız son iz | 77,0 | 79,9 | 64 |
| I, tekil sonuç, 194 sayı | 95,1 | 96,2 | 62 |
| I, tekil sonuç, ek 4 birimle | 98,7 | 98,7 | 58 |

Hız, ölçek, sönüm, tekrar ve ortalama katsayıları bu ağlarda seçildi. Deneyim bankası olmadan yalnız çevrimiçi izle öğrenme %51,8'de kaldı; bankayla (tur başına 7 tekrar) %76,2'ye, 15 tekrarla yaklaşık %80'e çıktı. Bu yüzden geçici banka bütün kollara eşit verildi ve bankasız D0 kolu ayrı ölçülüyor. Tek ağların sonucu denemeden denemeye 50-100 arasında oynadı; bu nedenle hükümler 24 birimin ortalamasıyla verilir.

## Neden ek aday H?

Temiz tekil sonuçla bile 194 sayı %96'da kaldı ve bazı ağlarda takıldı; dört ek birim %98,7'ye çıkardı. Bu, küçük bir taşıma sınırına işaret eder. H bu sınırı sınar:

- TEST004'ün iki birimi ve bütün eski ağırlıklar donuk kalır. Yanına çıkışı sıfırdan başlayan dört birim eklenir (K 48x4, c 4, Yd 4x48; 388 yeni kalıcı sayı).
- İlk kararlar ebeveynle aynıdır. Ek yol kapatılınca TEST004 D birebir döner.
- Ek kalıcı bellek veya farklı eğitim geçmişi yoktur. D'nin başarısı gibi sunulmaz.

Değerlendirilip seçilmeyenler: öğrenen uygunluk kapısı (sorumlu kararı seçecek ek sinyal bu görevde yok), kısa ve uzun ömürlü iki iz (gecikme bilinen ve kısa; tek sönüm yetti), yeni bir sıra modeli (sorun gözlem belleğinde değil, sonucun paylaştırılmasında).

## Koşudan önce bilinen beklenti

- Toplu sonuçta H ve C, 6 arada D'den yalnız 1-2 puan iyiydi. "En az 5 puan" ölçütünün karşılanmaması beklenir; ölçüt yumuşatılmadı.
- D ile L arasındaki fark ayar ağlarında 6 arada yaklaşık 1 puandı. Aşağıdaki provada 11 puan çıktı. Bu ölçüt iki yöne de gidebilir. Asıl ayrım erken bağlam tanısındadır: tasarımda ters zemin yalnız ilk iki kararda görülünce bütün izler %67, yalnız son iz %9 verdi.
- Eski kayıt tekrarı kapatılınca eski görev 24/64'e kadar düştü.

Ayarda hiç kullanılmayan üç tasarım kökeniyle (102, 107, 113) bütün akış tam ölçekte denendi: 6 arada A %52,6, D %86,1, L %75,5, F %55,1, C %83,1, H %82,8, I %96,5. Bu denemeden sonra yalnız eğri ölçümü kısaltıldı ve grafik etiketi düzeltildi; görev, kural, hız ve ölçüt değişmedi. Bu sayılar gerçek ağların sonucu değildir.

## Bellek ve yük (D)

| Tür | Miktar | Kalıcı mı? |
|---|---|---|
| Öğrenilen ağırlık | 194 sayı | evet |
| Geçit içi durum | 48 sayı, her geçitte sıfırlanır | hayır |
| Karar izi | tur başına 3 ağırlık; türev, bankadaki gözlemden yeniden hesaplanır | hayır |
| Geçmiş tur bankası | en çok 1024 tur | hayır |
| İyileştirici ve yavaş ortalama | 388 + 194 sayı | hayır |

# Geçici oy kapalıyken de yanlış bağ uyanabilir

`gate.h` geçici oyun karara katılmasını sınırlar. `fast.h` her 32 seçimde kalıcı izleri ham işaret çarpımıyla günceller. İki mekanizma farklı kanıt kullanabildiğinden geçici oyu susturmak, eski bir bağın başka bir ilişki yüzünden yeniden üst sıralara girmesini önlemiyor.

## Bağımsız karşı örnek

`red30.c` ana deney üreticisini çağırmaz. Her biri 96 köklü iki kümede başlangıç tohumları 280037 ve 490081. Ayrık bit çiftlerinden oluşan R ve Q işaretleri, altı olası çift ve her iki yön dengelenecek şekilde döner. Her kökte 4096 seçim ve tam 410 rastgele keşif vardır. Eşlenmiş kollarda girdiler, keşif anları, kura ve sonuç üretimindeki rastgele sayılar aynıdır. Öğrenci seçmeden önce iki girdiyi ve kura bilgilerini, seçtikten sonra yalnız seçilmiş girdi ile ±1 sonucu alır.

Başlangıçta başarı olasılığı yüzde olarak 50 + 19Q + 22R. İlk geçiş 1216–1344 arasında, ikincisi 2752–2880 arasında gerçekleşir. Arada yalnız Q etkilidir. Son evre için altı koşul vardır.

- `return` ve `reverse` koşullarında R aynı veya ters yönle geri gelir.
- `absent` koşulunda yalnız Q etkili kalır.
- `offset` koşulunda başarı olasılığı 72 + 19Q olur. Girdi tekliflerinin her birinde R işareti 7/8 olasılıkla pozitiftir. R'nin sonuca doğrudan katkısı sıfırdır.
- `proxy` koşulunda başarı olasılığı 50 + 19Q. R ve Q tekliflerde 7/8 olasılıkla aynıdır. Ham R izine Q'nun etkisi karışır.
- `real_proxy` aynı ilişkili girdileri korur ve gerçek +22R etkisini geri getirir.

Yanlılık tekliflerde başlar. Öğrencinin tercihleri seçilmiş örneklerin dağılımını ayrıca değiştirir. Bu tasarım, iki yanlılığın katkısını tek tek ölçmez.

## İki düzeltmenin ayrılması

`credit_center` son sekiz seçilmiş sonuçta geçici adayın aldığı krediyi düzeltir. `both_center` aynı düzeltmeyi 32 seçimlik kalıcı izlere de uygular. Her iki sürümde, o anki baskın bağın işareti eşit olan gözlemler gruplanır. Bir grupta aday X, sonuç Y ve kayıt sayısı n için katkı şu şekilde hesaplanır.

\[
\sum XY - \frac{\sum X\,\sum Y}{n}
\]

İkiden az kayıt varsa katkı sıfırdır. Her grup en yakın tam sayıya yuvarlanır. Baskın bağın kendisi ve baskın bağ bulunmayan bloklar tek grupta merkezlenir. Öğrenci Q'nun kimliğini almaz. Hangi bağın baskın olduğunu kendi sıralaması belirler. Düzeltme mevcut bit sütunlarını kullanır. Bu derlemede üç kolun da durum boyutu 56 bayt. Ek bit sayımı ve tam sayı bölmesi gerekir. Bu sınamada hız veya enerji üstünlüğü ölçülmedi.

## Sonuçlar

Her hücrede birinci ve ikinci kümenin sayıları yer alır. Her kümede payda 96'dır. Tüm koşullarda R ilk evre sonunda sıralamaya girdi ve son evre başında eski yönüyle uykudaydı. Q son evre boyunca doğru yönle ilk iki sırada kaldı.

| Ölçüt | gate | credit_center | both_center |
|---|---:|---:|---:|
| Dönüşte aynı yönle en az bir kez sıralandı | 96 / 96 | 96 / 96 | 96 / 96 |
| Terslenmede ters yönle en az bir kez sıralandı | 96 / 96 | 96 / 96 | 96 / 96 |
| Dönüş yokken en az bir kez sıralandı | 1 / 0 | 0 / 0 | 0 / 0 |
| Sabit ek ödülde yanlış sıralandı | 96 / 96 | 96 / 96 | 0 / 0 |
| Vekil ilişkide yanlış sıralandı | 96 / 96 | 96 / 96 | 0 / 0 |
| Gerçek ilişkili dönüşte en az bir kez sıralandı | 96 / 96 | 96 / 96 | 92 / 94 |
| Gerçek ilişkili dönüşte sonda sıralamada kaldı | 96 / 96 | 96 / 96 | 86 / 89 |

Sabit ek ödülde geçici R oyunun değiştirdiği karar sayısı 420 ve 399'dan yalnız kredi düzeltmesiyle 4 ve 4'e indi. Kalıcı hata iki kümede de 96/96 kaldı. Her iki düzeltme birlikte kullanıldığında aynı sayılar 17 ve 13 oldu. Kalıcı bağ uyumaya devam ettiği için geçici oya daha uzun süre fırsat kalabilir. Yanlış kalıcı dönüş ile geçici karar değişikliği ayrı ölçülmelidir.

Bu iki yanıltıcı koşulda geçici karar değişikliklerinin beklenen anlık ödül etkisi sıfırdı. Q aynıyken R tercihi puanı değiştirmiyor. **Hata yanlış ilişki atfetmek.** Bu sonuç, söz konusu oyların burada ödül kaybettirdiğini göstermiyor. Diğer yandan gerçek ilişkili dönüşte iki düzeltme birlikte seçilmiş başarı yüzdesini 68,01 ve 68,18'den 67,17 ve 67,33'e indirdi. Az sayıdaki ayrıştırıcı örnek merkezleme sonrası sabit eşiği her zaman aşamıyor. Yöntemi doğrudan ana kola almak yerine farklı ilişki oranlarında eşiği sabit tutarak yeniden sınamak gerekir.

## Çalıştırma ve denetim

```sh
gcc -std=c11 -Wall -Wextra -Werror -O3 red30.c -o red30
./red30
```

Her küme, koşul ve kolun ilk 12 kökünde seçenekler ve kuralar aynalandı, seçilmeyen sonuç ters çevrildi ve beş farklı noktada durum kopyasından devam edildi. Her adımda seçimler ve durum alanları karşılaştırıldı. Ana kapının sekizlik kredisi satır satır bağımsız hesaplandı. Yalnız kredinin değiştiği kolda kalıcı durum aynı seçilmiş akışın `fast_update` sonucuyla karşılaştırıldı. Denetimler geçti. Tanımsız davranış denetimli ikinci derleme aynı CSV'yi verdi.

`ready_ranked_any` son evre kararları sırasında en az bir kez kalıcı ilk iki sıraya giren hazır kökleri sayar. `ranked_final` son güncelleme sonrasını ölçer. `allowed_r` keşif dışı geçici R izni sayısı, `changes_r` aynı durum ve kurada bu oy susturulunca değişen karar sayısıdır. `expected_gain_r` bu değişikliklerin üreticinin olasılıklarına göre toplam beklenen ek başarı sayısıdır. Gelecek seçimleri yeniden oynatmaz. `early` ilk 128 kararı, `selected_pct` tüm son evrenin gözlenmiş başarı yüzdesini kapsar. CSV'deki PASS yalnız denetimlerin geçtiğini bildirir.

### Yürütücünün ek notu

Buradaki ilk üç kol geliştirme deneyidir. Dördüncü kol local_center ve ayrı iki doğrulama kümesi sonradan eklendi. Ortak öğrenme fonksiyonları center.h dosyasına ayrıldı. `./red30 new` 8211001 ve 9211001 tohumlarını kullanır. Geçici krediyi merkezler. local_center, 32 adımlık kalıcı düzeltmeyi yalnız daha önce bağlantı kurulmuş ve o an ilk sırada olmayan adaylara uygular. Sıfırdan öğrenilen bağlantıları bu yolla koruyamaz. Her deneyde toplam 48 veri satırı yer alır. Ana hüküm için doğrulama sonuçlarını kullanın.

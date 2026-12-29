# QHM 113 · Tek amaçla eğitilen iki devrenin yeni dünyalarda sınanması

**Eylem isabeti için ön koşul geçti.** Sabit adres isabeti iki grupta da gerilediği için koruma ve uyumun birlikte geliştiği koşul geçmedi.

Bu test [ana deneyin](../README.md) keşifsel bir bulgusunu yeni başlangıçlarla değerlendirir. Kaynak güveni devresini ve hakemi **nihai eylem hatasıyla birlikte eğiten** 240 katsayılı yapı, 241 katsayılı tek gövdeyle karşılaştırıldı. Ana hipotezdeki ayrı öğrenme kolunun sonucu değişmedi.

| Ölçüm | A2 tek gövde | A2 çift devre | B2 tek gövde | B2 çift devre |
|---|---:|---:|---:|---:|
| Tüm doğrular / 184.320 | 168.101 | 168.797 | 158.502 | 159.290 |
| Genel isabet | %91,201 | %91,578 | %85,993 | %86,420 |
| Sabit doğrular / 92.160 | 86.719 | 86.508 | 83.602 | 83.425 |
| Değişim ve dönüş birlikte / 1.152 | 959 | 988 | 881 | 878 |
| En az dört ardışık hatası olan sabit adres / 1.152 | 178 | 173 | 363 | 339 |

A2’de +696 doğru, +0,378 yüzde puan (%95 eşlenmiş aralık +0,262 ile +0,489). B2’de +788 doğru, +0,428 puan (+0,239 ile +0,604). [Ön planda](PLAN.md) iki aralığın da alt sınırının sıfırın üzerinde kalması istenmişti. A2 ve B2 ayrı değerlendirildi.

Sabit adreslerde fark A2’de −0,229 puan (−0,328 ile −0,130), B2’de −0,192 puan (−0,403 ile +0,028). B2’deki küçük gerilemenin yönü belirsiz. İki yönlü başarı B2’de −0,260 puan (−2,865 ile +2,170). B2’de üç kaynağın geçici ortak hatasında kazanım +2,591 puan, seyrek eylem sonucunda fark −1,937 puan. Bunlar ikincil gözlemlerdir.

## Uygulama ve sınırlar

1143100–1143131 ile 1143200–1143231 dünya tohumlarıdır. Her başlangıç altı ortamı birlikte içerir. 10.000 eşlenmiş yeniden örneklemede dünya birim alındı. [Özette](ozet.json) joint_minus_single_points altında fark, alt sınır ve üst sınır birlikte verilir.

Öğrenci dosyası saklanmadı. [Tekrar aracı](taze.py) ön planı, [ana C++ kodunu](../hakem.cpp) ve [eski sayımları](../ozet.json) özetleriyle denetler. Ana kodun model ve eğitim işlevlerini aynen kullanarak eğitimi ve seçimleri yeniden üretir. A ve B'nin tüm toplu çıktıları eski sonuçlarla tam eşleşince aynı süreçteki seçilmiş başlangıç ağırlıklarını A2 ve B2 için kullanır. Sınamada çevrimiçi öğrenme açık kalır. Her ortam bağımsız başlar.

Bu sonuçlar tek eğitim ilklemeli aynı simülatörün yeni dünyalarıyla sınırlıdır. Aynı toplu ölçümleri yeniden elde etmek eski özel bir ağırlık dosyasının bayt karşılaştırması anlamına gelmez.

## Tekrar

Ana deney dosyalarıyla birlikte, bu alt dizinde Python 3 ve GNU C++ 14.2.0 kullanın. Derleme için ana proje klasörünün yazılabilir olması gerekir. Geçici çalıştırılabilir dosya işlem bitince kaldırılır.

```sh
python3 -B taze.py > tekrar.json
python3 -B -c 'import json; assert json.load(open("tekrar.json")) == json.load(open("ozet.json"))'
```

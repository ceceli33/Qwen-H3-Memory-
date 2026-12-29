# QHM 111–115 · Bellek ve güven deneyleri

[Çalışma kitabının ikinci bölümü](../../BOLUM_2.md) · [Ana dizin](../../README.md)

Bu klasör, beş CPU deneyinin kodunu, önceden belirlenmiş planlarını, ayarlarını ve toplu ölçümlerini içerir. Her çalışmanın kendi karşılaştırma grupları vardır. Eski sonuçları yeni gruplardaki puanlarla birleştirmeyin.

| Deney | Çalışma | Ana sonuç | Yerel kaynak gereksinimi |
|---|---|---|---|
| [111](QHM_111/README.md) | 3B komşuluk, eski ve yeni anı | [Sonuç](QHM_111/SONUC.json) | T170 ana ve ek tekrarında gerekir. Uyku ve kırmızı takım bağımsızdır. |
| [112](QHM_112/README.md) | Değişim ve geri dönüş | [Sonuç](QHM_112/kaynak/SONUC.json) | Ana deney bağımsızdır. Alan aktarımı 111 ve T170 kullanır. |
| [113](QHM_113/README.md) | Kendi doğrulayıcısına güven | [Sonuç](QHM_113/ana/SONUC.json) | Ana deney bağımsızdır. Geçmiş görev T170 kullanır. |
| [114](QHM_114/README.md) | Ortak sonuçla öğrenen dört devre | [Sonuç](QHM_114/ana/SONUC.json) | Ana deney bağımsızdır. Geçmiş görev T170 kullanır. |
| [115](QHM_115/README.md) | Kalıcı yazım ve duyu adresleri | [Sonuç](QHM_115/ana/SONUC.json) | Bütün kollar burada sağlanan kaynaklarla çalışır. |

## Beş kaydı denetle

Depo kökünde aşağıdaki komut beş çalışmanın dosya bütünlüğünü, ayarlarını ve kayıtlı ölçümlerini standart Python kitaplığıyla kontrol eder. Dış ağ veya eğitim gerekmez. Bu denetimin geçmesi bilimsel başarı eşiklerinin geçildiği anlamına gelmez.

~~~sh
python3 -B arastirma/bellek-111-115/dogrula.py
~~~

## QHM 115’i yeniden çalıştır

Linux üzerinde Python 3.12.16, NumPy 2.3.5, C99 ve C++17 derleyicileriyle denendi. Aşağıdaki komutlar ana deney, duyu adresleme ve öğrenilmiş yazım payı için kayıtlı sonuçlarla karşılaştırma yapar. İşlemci ve kitaplık sürümleri bazı kayan nokta sonuçlarını değiştirebilir.

~~~sh
cd arastirma/bellek-111-115/QHM_115
python3 -B ana/sina.py
python3 -B ana/duyu.py
python3 -B ana/iz.py
~~~

Ek komutlar [QHM 115 tekrar bölümünde](QHM_115/README.md#tekrar) bulunur. [Bağlarca](QHM_115/baglarca/paket/README.md) doğrulamasındaki tek hazır ikili örnek, daha önce yayımlanmış 4.096 baytlık sentetik duyu özetidir. [Özgün lisansı](QHM_115/baglarca/paket/LICENSE.md) korunmuştur.

## T170

111'in ana tekrarı ile 112–114'ün önceki göreve aktarım ekleri, daha önce oluşturulmuş yerel AVUL T170 ortamını bekler. QHM_T170 değişkeni t170.py, duyu17.py, alt modüller ve aynı çalışmadan üretilmiş sonuc/ dizinini içeren klasörü göstermelidir. T170 yüklenirken t168.json, t169.json ve t169b.json çıktıları da okunur. [AVUL açık deney kaydı](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/tree/c04458953e65991dd704e478cd6232d01f33fbb8/deneyler/seriler/T161-T170) yöntemi belgeler. Bu kaydın tek başına özgün yerel çalıştırma durumunu sağladığı varsayılmaz. 113 ve 114 aktarımında kaynak özetleri de denetlenir.

QHM 111 içindeki [100 ve 110 karşılaştırmaları](QHM_111/taban/README.md) önceki deneylerin ortamını kullanır. 110 için AVUL 5A'nın ilgili yerel öğrenci durumları da gerekir. Bu başlangıç durumları, öğrenilmiş özel ağırlıklar, ham olay akışları ve kişisel depolama bağlantıları dağıtılmaz. Deney planları ve ölçümler korunmuştur. Açık belgelerdeki göreli yollar için paketlerin SHA256SUMS listeleri yeniden oluşturulmuştur.

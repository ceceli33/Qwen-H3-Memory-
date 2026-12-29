# Çalışma kitabı · Bölüm 2

## Yeni bilgi öğrenirken eski anıyı nasıl koruyabiliriz?

**QHM 111–115 · 29 Aralık 2026 · Araştırma sürüyor**

[Birinci bölüm](BOLUM_1.md) · [Deney dizini](arastirma/bellek-111-115/README.md) · [Son deney](arastirma/bellek-111-115/QHM_115/README.md)

Bir gözlem değiştiğinde iki olasılık var. Dünya gerçekten değişmiş olabilir. Ya da kaynaklar aynı yanlışı tekrarlıyor olabilir. Yeni cevabı hemen kaydetmek ilk durumda işe yarıyor, ikinci durumda doğru anıyı bozabiliyor.

İlk beş deneyde önce bağlantı düzenini, sonra kanıtın güvenilirliğini, en sonunda da cevabın kalıcı belleğe yazılacağı anı sınadık. Bütün sonuçlar yapay ortamlarda çalışan küçük CPU modellerine aittir. Gerçek kamera, insan beyni verisi veya tam Qwen modeli kullanılmadı.

### Deneylerin gelişimi

| Deney | Soru | Sonuç |
|---|---|---|
| [111 · 3B ağ](arastirma/bellek-111-115/QHM_111/README.md) | Yakın ve uzak bağlantılar anıyı koruyor mu? | İki grupta da altı ortamdan beşi geçti. Diğer bağlantı düzenleri de beşini geçti. 3B yapının genel üstünlüğü gösterilemedi. |
| [112 · Değişim](arastirma/bellek-111-115/QHM_112/README.md) | Ağ yeni bir işareti öğrenip eskisine dönebiliyor mu? | Beş ortamın üçünde başarılı oldu. Tam kopya ve önceki doğru kaynağın yanıltması açık kaldı. |
| [113 · Güven](arastirma/bellek-111-115/QHM_113/README.md) | Ağ ne zaman kendi doğrulayıcısına güvenmeli? | Eylemle ilgili ek bir sonuç biti verildiğinde öğrenen seçici ve basit eylem belleği beş ortamı da geçti. Aynı bilgi kaynağının kendini doğrulaması yeterli olmadı. |
| [114 · Dört devre](arastirma/bellek-111-115/QHM_114/README.md) | Önem, doğruluk, güven ve plastisite tek sonuçtan öğrenebilir mi? | Dört devrenin ağırlıkları değişti. Ziyaret başına isabet yaklaşık %95’e çıktı. İki grupta da yalnız bir ortam koruma eşiğini geçti. |
| [115 · Kalıcı kayıt](arastirma/bellek-111-115/QHM_115/README.md) | Hızlı cevabın ne zaman saklanacağını öğrenmek işe yarıyor mu? | İki grupta da beş ortamdan dördü geçti. Kopya baskısında ilk anıyı korumak hâlâ zor. |

## Aynı koşullarda yeniden karşılaştırma

Aşağıdaki üç satır da QHM 115’in yeni dünyalarında ölçüldü. Her grupta 24 dünya × 5 ortam × 64 adres var. Bir adresin tam başarıya girmesi için ilk işareti öğrenmesi, yanıltıcı 16 ziyarette koruması, gerçek değişime uyum sağlaması, ikinci 16 ziyarette yeni işareti koruması ve sonunda ilk işarete dönmesi gerekir.

![İki bağımsız grupta tam başarı. QHM 113 için 7.301 ve 7.233, QHM 114 için 6.104 ve 6.296, QHM 115 için 7.422 ve 7.460. Her grupta 7.680 adres ve ortam çifti var.](arastirma/bellek-111-115/koruma.svg)

| Yöntem | A tam başarı | B tam başarı | A / B geçen ortam sayısı |
|---|---:|---:|---:|
| QHM 113 · Öğrenilen seçici | 7.301 | 7.233 | 5 / 5 |
| QHM 114 · Hızlı cevap | 6.104 | 6.296 | 1 / 1 |
| QHM 115 · Öğrenilen kayıt | 7.422 | 7.460 | 4 / 4 |

**Neden 113’ü koruduk?** Toplam başarı ile her koşulun ayrı ayrı geçilmesi farklı ölçülerdir. QHM 115 ilk baskıda kopya ortamındaki 1.532 doğru kaydın A grubunda 110’unu, B grubunda 89’unu en az bir kez yanlış okudu. Her iki kayıp da %5 sınırını aştı. Başlangıçları birbirinden kaydırdığımızda beş ortamdan A’da biri, B’de ikisi geçti. Çelişkileri uykuda öncelemek eşit sayıda rastgele tekrarı geçmedi.

[Ön plan](arastirma/bellek-111-115/QHM_115/ana/PLAN.md) · [Ana ölçümler](arastirma/bellek-111-115/QHM_115/ana/SONUC.json) · [Ek zamanlama sınaması](arastirma/bellek-111-115/QHM_115/ana/IZ.json)

## Bağlarca ile duyusal bellek

[Bağlarca’nın özgün DKA1 v2 kodunu](arastirma/bellek-111-115/QHM_115/baglarca/paket/README.md) kullanarak görüntü ve sesi dört bitlik bileşenlerle sakladık. Duyu dizini 4.096 bayt, 64 adresin karar kayıtları 544 bayt tuttu. **4.640 bayt yalnızca bu iki dosyanın toplamıdır.** Model ağırlıkları, geçici durum ve kuyruklar ayrıca yer kaplar. Ham ses veya görüntü bu özetten geri üretilemez.

[Adresleme sınamasında](arastirma/bellek-111-115/QHM_115/ana/DUYU.json) yanlış ses ile doğru görüntünün karıştığı durumda iki duyuyu karşılaştırmak yanlış yere yazmayı engelledi. İkisi de aynı yanlış yere yönlendiğinde 1.920 adres-ortam çiftinden yalnız 85 ve 49’u tam başarıya ulaştı. İki duyunun uyuşmasını istemek burada araştırmacının belirlediği bir kuraldır.

## Bir anı, ona yazılmadan da bozuldu

[Bağımsız ağırlık sınamasında](arastirma/bellek-111-115/QHM_115/gecmis/paket/README.md) geçici kayıtları kaldırdık. 19 yeni dünyada 228 sabit adresten 146’sı en az bir kez bozuldu. İlk hataların 104’ünde ilgili adrese o anda doğrudan yazılmamıştı. Aynı yazım seçimlerini koruyup ortak ağırlıkların güncelleme yönlerini ayırınca ilk hata görülen adres sayısı 38’e düştü. Bu işlem 24 girdinin tümünü bilmeyi ve ek matris hesabını gerektiriyor. Yanlış kanıt iki kanala birden yayıldığında yararı sınırlı kaldı.

[Kırmızı takım](arastirma/bellek-111-115/QHM_115/red/paket/README.md) kısmi değişimde yerel yedeğin hata süresini kısaltabildiğini gördü. [Yuva değişimi sınamasında](arastirma/bellek-111-115/QHM_115/baglarca/devrim/README.md) bir adresin eski sahibinden kalmış 378 işlemin tamamı durduruldu. Bu denetimler ana sinir ağının kendiliğinden geri alma öğrendiğini göstermez.

**Açık sorular** ortak ağırlıklara yazarken diğer anılara verilen zararı azaltmak ve birbirini kopyalayan kaynaklardan bağımsız kanıt bulmaktır. [Tekrar komutları ve önkoşullar](arastirma/bellek-111-115/README.md) her deneyin hangi verilerle yeniden çalıştırılabileceğini açıklar.

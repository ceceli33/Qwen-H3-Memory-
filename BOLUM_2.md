# Çalışma kitabı · Bölüm 2

## Yeni bilgi öğrenirken eski anıyı nasıl koruyabiliriz?

**QHM 111–120 · 29 Aralık 2026 · Araştırma sürüyor**

[Birinci bölüm](BOLUM_1.md) · [111–115](arastirma/bellek-111-115/README.md) · [116–119](arastirma/bellek-116-119/README.md) · [Son deney · QHM 120](arastirma/bellek-120/README.md)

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

## 116–119 · Bir yanlışı düzeltirken neleri korumalıyız?

[Deneyler ve tekrar komutları](arastirma/bellek-116-119/README.md) · [Önceki çalışmalardan gelen fikirler](arastirma/bellek-116-119/README.md#gecmis)

[QHM 116](arastirma/bellek-116-119/QHM_116/README.md) ortak ağırlıklara yeni bilgi eklerken eski yanıtları korudu. Ancak ek görevde sekiz koşulun hiçbirinde %85 doğruluk eşiğini geçemedi. [QHM 117](arastirma/bellek-116-119/QHM_117/README.md) kapasiteyi 64 birimden 96’ya kadar artırabildi. Yeni sorularda 11.456 / 11.520 doğru verdi. Basit büyüme kuralı tüm soruları doğru yanıtladı. Başlangıçta her şey doğruyken öğrenilmiş seçici 64 dünyanın 63’ünde gereksiz büyüdü.

### Bağlarca ortak kaydı

[Ayrı bir 3B deneyde](arastirma/bellek-116-119/QHM_117_Baglarca_3B/README.md) görüntü ve ses özetini 27 bölgeye bağladık. **12 bayt görüntü ve 16 bayt ses, toplam 28 bayt** tutar. Zaman ve duyu bilgisiyle her olay 32 bayttır. 126 olay ve 64 bayt başlık birlikte 4.096 bayt tutar. Ağın kendisi ayrıca saklanır.

[QHM 118](arastirma/bellek-116-119/QHM_118/README.md) geçici bağlantıları iki ek gözlemden sonra yeniden seçti. Yalnız büyüyen ağın 5.107 / 5.400 doğrusuna 507 daha az ek bağlantıyla ulaştı. Bunun için geçmiş örnekleri yeniden işledi.

### QHM 119 · Geçmişi yeniden okumadan tek düzeltme

Ağ, önceden koruyacağı girdilere bir kez bakarak hangi yönde değişebileceğini hesapladı. Sonraki düzeltmede güncel ağı, 2.376 baytlık yön özetini, son 108 Bağlarca kodunu ve yeni bildirimleri kullandı. Önceki deneyden farklı olarak her bölgede yeni olaylardan biri de korumaya alındı. Bu yüzden aşağıdaki sayımların paydası 4.320’dir.

| Aynı 40 dünyadaki yöntem | Doğru yanıt | Doğruluk |
|---|---:|---:|
| İlk gözlemden sonra | 3.209 | %74,28 |
| Yalnız bağlantı kapatma | 3.399 | %78,68 |
| Tek bağlantı değişikliği | 3.944 | %91,30 |
| 118 yöntemiyle tam geçmiş | 4.077 | %94,38 |
| 119 ile yerel düzeltme | 4.080 | %94,44 |

[40 dünyanın toplu sonuçları](arastirma/bellek-116-119/QHM_119/denetim/OZET.csv) · [A grubu](arastirma/bellek-116-119/QHM_119/sonuclar/06.json) · [B grubu](arastirma/bellek-116-119/QHM_119/sonuclar/07.json)

Yerel düzeltme 913 yanlışı düzeltti, 42 doğruyu bozdu. 503 ek bağlantıyı kapattı, 561 bağlantı açtı. Korunan 5.398 doğru yanıtın tümü aynı kaldı. İki yanlış yanıt da kilitli kaldı. Tam geçmiş yöntemi farklı koruma koşulları kullandığı için üç yanıtlık fark üstünlük göstermiyor.

[İşlem ölçümünde](arastirma/bellek-116-119/QHM_119/MALIYET.md) aynı yerel yöntemi her bölgede çalıştırmak yerine yalnız uyuşmazlık olan bölgelerde çalıştırınca çözüm sayısı 17.280’den 11.024’e indi. Tüm bölgeler değiştiğinde hız artışı görülmedi. Elektrik tüketimi ölçülmedi. [Uyku deneyinde](arastirma/bellek-116-119/QHM_119/denetim/UYKU.csv) aynı kanıtı aynı sırayla uyanıkken işlemek de 856 / 1.024 doğru verdi.

**Açık soru.** Bağımsız gözlemler korunan bir yanıtla çeliştiğinde yalnız o yanıtın koruması geçici olarak kaldırılabilir mi? Bu denetimin çok sayıda düzeltmeden sonra eski anıları koruyup koruyamayacağı henüz bilinmiyor.

## 120 · Beş işlevi tek ağda çalıştırmak

[İlk bakış](arastirma/bellek-120/README.md) · [Rapor](arastirma/bellek-120/QHM_120_Rapor.pdf) · [Deneyi geri kur](KURTAR.md)

119'da bağlantı yararı, zayıflama ve uyku ayrı deneylerde sınanmıştı. Bu kez 27 bölgeli tek ağ, her oturumda 12 adım çalıştı. Bir sonraki oturum aynı ağırlıkları, bağlantıları, yarar puanlarını ve oyları yükledi. Her adımda önce karar verdi, sonra gelen işareti işledi. 135 eski cevabı koruyan kısıt her adımda denetlendi.

| Ağ ne yapıyor? | Gözlem |
|---|---|
| Bir bağı geçici kapatıp yararını ölçüyor. | Puan, hangi bağın seçildiğini değiştirdi. Ana karşılaştırmada tahminler aynı kaldı. |
| Kullanılmayan bağı zayıflatıyor. | Tüm raporlar 40 adım kesildiğinde sekiz dünyada 431 ek bağın hepsi kapandı. |
| Yerel olarak bağlantı geri çekiyor. | 32 dünyada yalnız büyüyen ağın ortalama 77 ek bağına karşı birleşik ağ 57 ek bağla aynı doğruluğa ulaştı. |
| Her dört adımda yararlı bağı daha uzun süre koruyor. | 24 sessiz adımdan sonra 864 yanıtın 843’ü doğruydu. Pekiştirme kapalıyken 437, her adım pekiştirmede 843, sönme kapalıyken 864 doğru vardı. |
| Değişmeyen bölgelerin hesabını atlıyor. | Aynı ağ durumlarına 663.552 yerine 74.080 aday çözümüyle ulaştı. Elektrik tüketimi ölçülmedi. |

**Yorum.** Ayrı 32 yapay dünyada 151.163 / 165.888 doğru yanıt alındı. Hazır adresli oy sayacı da birebir aynı tahminleri üretti. Ek bir kontrolde uzun sessizlikten sonra oy dizisini silmek, dörtte biri hatalı ilk bildirimlerde doğru sayısını 864’ten 648’e düşürdü. Ağ ilişkiyi yalnız bağlantılarda tutmuyor.

[Ana karşılaştırmalar](arastirma/bellek-120/kaynak/denetim/csv/YONTEM.csv) · [Kesinti sonuçları](arastirma/bellek-120/kaynak/denetim/csv/KESINTI.csv) · [Oy dizisini silme deneyi](arastirma/bellek-120/kaynak/denetim/oy_izi.json)

**Sıradaki soru.** Her ipucuna ayrı bir oy kaydı ayırmadan yararlı bağlantıları korumak ve yeni kanıta hızla uyum sağlamak mümkün mü?

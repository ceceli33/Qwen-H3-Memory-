# Qwen-H3-Memory-

**Bu proje neyi araştırıyor?** Yeni bir şey öğrendiğinde eski bilgisini bozmayan, gerektiğinde bağlantı kurup gereksiz bağlantıları bırakabilen küçük bir sinir ağı geliştiriyoruz. Son deney, aynı ağın 20 oturum boyunca kaldığı yerden çalışabildiğini gösterdi.

| Nereden başlamak istersiniz? | Açılacak sayfa |
|---|---|
| İlk kez bakıyorum | [QHM 120’yi örnekle tanı](arastirma/bellek-120/README.md) · [6 sayfalık rapor](arastirma/bellek-120/QHM_120_Rapor.pdf) |
| Dosyalarımı kaybettim | [Telefondan Colab ile geri yükle](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/QHM_120_Kurtar.ipynb) · [Adım adım kurtarma](KURTAR.md) |
| Kodu inceleyeceğim | [Ağ](arastirma/bellek-120/kaynak/ag.py) · [Deney ortamı](arastirma/bellek-120/kaynak/ortam.py) · [Adım adım sayımlar](arastirma/bellek-120/kaynak/denetim/csv/ADIM.csv) |
| Önceki çalışmaları okuyacağım | [Bölüm 1 · 01–110](BOLUM_1.md) · [Bölüm 2 · 111–120](BOLUM_2.md) |

## Son deney · QHM 120

Ağ, görüntü ve sesi **28 baytlık Bağlarca özetiyle** alıyor. 240 adımda 311 kez bağlantı açtı, 254 kez kapattı. Önceden öğrendiği 135 yanıt her adımda doğru kaldı. Son kayıtta 57 ek bağlantı vardı.

Ayrı 32 yapay dünyada doğruluk %91,12 oldu. İlk tahminleri ve hangi ipucunun nereye ait olduğunu hazır verdiğimiz basit bir oy sayacı da aynı yanıtları üretti. Ağın daha yüksek doğruluk sağladığını gösteremedik. Uzun süre bilgi gelmediğinde yararlı bağlantıların da kapanması hâlâ açık bir sorun.

**Geri dönüş noktası** · [Sabit kaynak sürümü](https://github.com/ceceli33/Qwen-H3-Memory-/tree/15ff2f580bde74e02dd69791741ae8f3a9ecf8b3/arastirma/bellek-120) · 20 ağ kaydı ve 82 dosya. Deney verileri yapaydır. Kurtarma kişisel depolama erişimi istemez.

## Çalışma kitabı · Bölüm 2

### Önceki deneyler · 116–119

**QHM 116–119 · 29 Aralık 2026** · [Bölümü oku](BOLUM_2.md) · [Kod ve tekrar komutları](arastirma/bellek-116-119/README.md) · [QHM 119](arastirma/bellek-116-119/QHM_119/README.md)

**Bir yanlışı düzeltmek için bütün geçmişi yeniden okumak gerekiyor mu?** QHM 119’da ağ, önceden hazırlanan bir özetle yalnız uyuşmazlık gördüğü bölgeleri güncelledi. 40 yapay dünyada ek gözlemlerden sonra 4.320 yanıtta doğruluk %74,28’den %94,44’e çıktı. Korunan 5.398 doğru yanıtın hiçbiri bozulmadı. Aynı koruma iki yanlışı da kilitledi.

[116 · Koruma](arastirma/bellek-116-119/QHM_116/) · [117 · Büyüme](arastirma/bellek-116-119/QHM_117/) · [117 · Bağlarca 3B](arastirma/bellek-116-119/QHM_117_Baglarca_3B/) · [118 · Geri çekme](arastirma/bellek-116-119/QHM_118/) · [119 · Yerel düzeltme](arastirma/bellek-116-119/QHM_119/)

Bağlarca’nın görüntü ve ses özeti **28 bayt** tutuyor. Kayıt bilgileri ve ağ ayrı yer kaplıyor. [Karşılaştırma tablosu](arastirma/bellek-116-119/QHM_119/denetim/OZET.csv) ve [çevrimdışı denetim](arastirma/bellek-116-119/dogrula.py) herkese açık.

### Önceki deneyler · 111–115

**111–115 · 29 Aralık 2026** · [Bölümü oku](BOLUM_2.md) · [Deneyler ve tekrar komutları](arastirma/bellek-111-115/README.md) · [QHM 115](arastirma/bellek-111-115/QHM_115/README.md)

**Ağ hangi anıyı ne zaman saklamalı?** QHM 115, hızlı yanıtları ayrı bir bellek için seçmeyi öğrendi. İki ayrı grupta 7.680 kaydın 7.422 ve 7.460’ını bütün kritik aşamalarda doğru korudu. Aynı yanlışın birçok kanaldan geldiği ortamda hasar %5 sınırını aştı. QHM 113 karşılaştırma ölçütü olarak kaldı.

[3B bağlantılar](arastirma/bellek-111-115/QHM_111/) · [Anı koruma](arastirma/bellek-111-115/QHM_112/) · [Öğrenilen güven](arastirma/bellek-111-115/QHM_113/) · [Dört devre](arastirma/bellek-111-115/QHM_114/) · [Bağlarca kayıtları](arastirma/bellek-111-115/QHM_115/baglarca/paket/README.md)

## Çalışma kitabı · Bölüm 1 tamamlandı

**01–110 · 28 Aralık 2026** · [Bölüm özeti ve doğrulama](BOLUM_1.md) · [Sabit arşiv](https://github.com/ceceli33/Qwen-H3-Memory-/tree/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma) · [Birleştirme kaydı #1](https://github.com/ceceli33/Qwen-H3-Memory-/pull/1)

**Bir sinir grubu ne zaman yardım istemeli, ne zaman eski bilgiyi çağırmalı, ne zaman beklemeli?** İlk bölümde küçük grupların bu kararları geçmiş sonuçlarından nasıl öğrenebileceğini araştırdık. Son adımda beş girişli bir nöronu AVUL’un su arayan öğrencisine bağladık.

| Ne kazandık? | Hangi koşulda? |
|---|---|
| [Birbirinden öğrenen gruplar](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-61-100/71-80/SONUC.md) | İki grup soru ve yanıt seçmeyi birlikte öğrendi. Sabit ilişkide doğruluk %75,01’den %79,08’e çıktı. |
| [Gereksiz hesabı durdurma](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-61-100/91-100/SONUC.md) | 256 grupta girişlerin %6,25’i yenilenirken tahmin çağrıları %93,66 azaldı. İşlemci hızlanması 1,30× oldu. |
| [Eski beceriyi hatırlama](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-61-100/91-100/BECERI100.md) | Üç beceriye dönüşte ilk 64 turun doğruluğu yedeksiz %82,84, iki yedekle %99,21 oldu. |
| [AVUL’a aktarım](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-101-110/QHM_110_SONUC.md) | Karma görevde su bulma oranı iki ayrı dünya kümesinde 3,75 ve 3,70 yüzde puan arttı. Oylamasız yardımcı da benzer sonuç verdi. |

**Bölümün kararı.** Yardımcı yarar gösterdi. Beşli oylamanın ek katkısı kanıtlanamadı ve yanlı gürültüde yardımcı fazla devreye girdi. AVUL’un kabul edilmiş öğrencisi T28 korundu. Bu bölümün 110 aşaması sabit [`53fcd47f9bee`](https://github.com/ceceli33/Qwen-H3-Memory-/commit/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b) kaydından izlenebilir.

## Düşük maliyetli öğrenme · 01–110

[01–60](arastirma/dusuk-maliyet-01-60/README.md) · [61–100](arastirma/dusuk-maliyet-61-100/README.md) · [101–110 deney paketi](arastirma/dusuk-maliyet-101-110/README.md) · [Sonuç raporu](arastirma/dusuk-maliyet-101-110/QHM_110_SONUC.md) · [QHM 110’u Colab’da aç](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/ffffde5c062fa97be8afd554da6cf5409821b5c1/arastirma/dusuk-maliyet-101-110/QHM_101_110_CPU.ipynb)

### 101–110 · QHM, AVUL’un su bulmasına yardım etti mi?

**Karma görevde sekiz öğrencinin sekizi de her iki dünya kümesinde daha sık su buldu.** [AVUL T40](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/effcac465f4471be2ae4c99c35ffe1689d971c8d/deneyler/5A/SONUC.md) sınamasında son kabul edilen T28 öğrencilerinin geçici kopyalarını kullandık. QHM 100’ün beş girişli nöronu, geçmiş seçimlerin sonuçlarına bakarak hangi ipucunun kullanılacağını belirlemeye yardım etti. Öğrenci her adımda yalnızca seçtiği kaynağın sonucunu gördü.

![Karma görevde T28, QHM ve oylamasız yardımcı için A kümesinde sırasıyla %57,32, %61,07 ve %61,11, B kümesinde %58,48, %62,18 ve %62,15 su bulundu.](arastirma/dusuk-maliyet-101-110/grafikler/karma.svg)

**Beşli oylamanın ek katkısını gösteremedik.** Aynı geçmiş verisini oylama olmadan kullanan yardımcıyla karşılaştırınca QHM’nin farkı A’da −0,043, B’de +0,037 yüzde puandı. Bu yüzden T28’i koruduk.

#### Kazanç hangi görevlerde sürdü?

En büyük artışlar karma görevde ve zayıf ek ilişkide görüldü. Daha önce öğrenilmiş ilişkilerde en büyük ortalama kayıp 0,11 yüzde puandı. İki kümede aynı sekiz öğrenci farklı dünyaları denedi. Yedi görev ve üç yöntemdeki 491.520 karar, birbirinden bağımsız 491.520 deney anlamına gelmiyor.

![T28’e göre kazanç karma görevde 3,75 ve 3,70, zayıf ek ilişkide 3,28 ve 3,77 yüzde puan. Diğer beş görevde farkların mutlak değeri 0,4 puanın altında.](arastirma/dusuk-maliyet-101-110/grafikler/gorevler.svg)

#### Yardımcı ne zaman sessiz kalmalıydı?

İki kaynak da %80 olasılıkla su verdiğinde birini seçmenin beklenen avantajı yoktu. Yardımcı bu koşulda adımların %16,80 ve %14,65’inde en az bir kaynak puanını değiştirdi. Önceden belirlenen sınır %10’du. Seçilen eylem ise adımların %6,46 ve %5,64’ünde T28’den farklıydı.

![Puan değişimi eşit gürültüde %4,49 ve %5,27 ile sınırın altında, yanlı gürültüde %16,80 ve %14,65 ile sınırın üzerinde.](arastirma/dusuk-maliyet-101-110/grafikler/gurultu.svg)

[Beş ölçütten üçü geçti](arastirma/dusuk-maliyet-101-110/results/110.json). Karma görev, eski beceriler ve maliyet hedefleri karşılandı. Yardımcının C durum alanı 128 bayt tuttu. Karma görevde eşleştirilmiş CPU süre oranının ortancası yaklaşık 1,016 oldu. Bu, karar ve öğrenme döngüsünde yaklaşık %1,6 ek süre demek. QHM 100’ün tüm uyku ve yedek bellek sistemi bu pilotta kullanılmadı.

[Ölçüm planı](arastirma/dusuk-maliyet-101-110/PLAN110.md) · [Öğrenci bazında sonuçlar](arastirma/dusuk-maliyet-101-110/results/roots.csv) · [Özet tablo](arastirma/dusuk-maliyet-101-110/results/summary.csv) · [Grafik kodu](arastirma/dusuk-maliyet-101-110/grafikler/uret.py)

Herkese açık defter Drive erişimi istemez. Özel arşiv olmadan 102. aşamadaki nöron kontrolü çalışır. [Tam tekrar kılavuzu](arastirma/dusuk-maliyet-101-110/README.md) gerekli AVUL durumlarını ve ağırlık gerektirmeyen sonuç denetimini açıklar.

## Önceki çalışmalar · 01–100

[İlk 60 aşama](arastirma/dusuk-maliyet-01-60/README.md) · [61–100 araştırma arşivi](arastirma/dusuk-maliyet-61-100/README.md) · [Sonuç raporu](arastirma/dusuk-maliyet-61-100/91-100/SONUC.md) · [QHM 100’ü Colab’da aç](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/2610ff29b017cedb3f511d6fb25fbe9799e8244c/arastirma/dusuk-maliyet-61-100/91-100/QHM_100_CPU.ipynb)

**Bir grup, eski becerisini korurken gereksiz hesapları atlayabilir mi?** 256 gruplu CPU deneyinde ağ, kaynağı değişmeyen grupların son tahminini sakladı. İlgili giriş veya geri bildirim değiştiğinde grup yeniden çalıştı. Bu sayede seyrek girişlerde tam hesapla aynı kararları ve öğrenme durumunu daha kısa sürede elde ettik.

| Araştırma adımı | Temel bulgu |
|---|---|
| [61–70 · İhtiyacı keşfetme](arastirma/dusuk-maliyet-61-100/61-70/SONUC.md) | Güçlü yerel ipuçlarıyla ilk istekte doğru adrese ulaşma oranı %90,29 oldu. Dört çıkışın toplam doğruluğu %68,71’den %72,87’ye yükseldi. |
| [71–80 · Karşılıklı öğrenme](arastirma/dusuk-maliyet-61-100/71-80/SONUC.md) | İki grup ne soracağını ve ne göndereceğini birlikte öğrendi. Sabit ilişkide doğruluk %75,01’den %79,08’e çıktı. |
| [81–90 · Bağlantı seçimi](arastirma/dusuk-maliyet-61-100/81-90/SONUC.md) | 64 grupta arama sayısı sabitken kararı ilgili gruba bırakmak doğruluğu %83,96’dan %88,31’e taşıdı. Bir yedek bağlantıyla %90,08’e ulaşıldı. |
| [91–100 · Uyku ve birleşik mimari](arastirma/dusuk-maliyet-61-100/91-100/SONUC.md) | Aynı ağda yerel öğrenmeyi, eski bağlantıları geri çağırmayı ve gereksiz hesapları atlamayı birlikte sınadık. |

### 1 · Ağ ne kadar süre bekleyebildi?

Girişlerin her tur ortalama %6,25’i yenilendiğinde tahmin çağrıları **%93,66 azaldı**. Grup ve tur çiftlerinin %83,57’sinde grup hesaplama, öğrenme, yanıt verme veya aracılık yapmadı. Bu deneyde “uyku” bu dört işin de durması anlamına geliyor.

![Tam hesapta 15.728.640, olaylı hesapta 997.660 tahmin çağrısı yapıldı. Her iki yöntemde ayrıca 67.330 yoklama vardı.](arastirma/dusuk-maliyet-61-100/grafikler/uyku.svg)

### 2 · İşlemci ne zaman hızlandı?

Giriş değişimlerini bulmak ve çıkışları okumak da zaman alıyor. Altı yeni dünyada seyrek girişle **1,30× hızlanma** ölçtük. Aynı koşunun yerel defter tekrarında oran 1,44× oldu. Her tur tüm girişler yenilendiğinde tam hesap daha hızlıydı.

![Yüzde 6,25, 25 ve 100 giriş yenilenmesinde ilk koşunun hız oranları sırasıyla 1,30, 1,13 ve 0,92. Tekrarda 1,44, 1,12 ve 0,91.](arastirma/dusuk-maliyet-61-100/grafikler/hiz.svg)

### 3 · Eski beceri geri geldiğinde ne oldu?

Ağ önce A, B ve C becerilerini öğrendi. Aynı sıra tekrarlandığında, değişen grupların her dönüşteki ilk 64 turunu ölçtük. Ortalama doğruluk iki yedekle **%99,21**, yedeksiz **%82,84** oldu. Dördüncü beceri eklendiğinde aynı bellek kapasitesi yetersiz kaldı.

![A, B ve C tekrarlandığında iki yedekli gruplar yaklaşık yüzde 99 doğruluğa döndü. Yedeksiz gruplar yaklaşık yüzde 83’te kaldı.](arastirma/dusuk-maliyet-61-100/grafikler/bellek.svg)

[Grafiklerin verileri ve tekrar adımları](arastirma/dusuk-maliyet-61-100/README.md) · [Grafik üretim kodu](arastirma/dusuk-maliyet-61-100/grafikler/uret.py) · [Kırmızı takım incelemesi](arastirma/dusuk-maliyet-61-100/91-100/RED100.md)

Bu yan kol sentetik CPU görevlerini kapsıyor. Görevler ve ölçüler paketlere göre değişiyor. Sonuçlar Qwen, T40 veya enerji tüketimi için bir performans ölçümü sunmuyor.

<details>
<summary>01–60 · İlk altı paketin özeti ve defter bağlantısı</summary>

[Altı CPU araştırma paketi](arastirma/dusuk-maliyet-01-60/README.md) · [Aşama dizini](arastirma/dusuk-maliyet-01-60/GECMIS.md) · [51–60 sonuçları](arastirma/dusuk-maliyet-01-60/51-60/SONUC.md) · [Colab 60](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/arastirma/dusuk-maliyet-01-60/51-60/QHM_60_CPU.ipynb)

Ayrı araştırma kolunda eski hafızayı ne zaman susturacağımızı, uzak grupların birbirini nasıl bulduğunu ve hangi eşe önce başvurulacağını sınadık. 51–60'ta tekrarlanan ihtiyaç ve %85 güvenilir ipucuyla ilk isabet %76,72, rastgele seçimde %6,23 oldu. Her tur bağımsız seçilen hedefte öğrenen yöntem %6,30'a indi. Kural değişiminden sonra toparlanma hedefi iki kümeden birinde kaçtı.

Bu deneyler sentetik CPU sınamalarıdır. Her paket plan, kod, ham veri, tekrar, kırmızı takım notları ve defter içerir. Ağırlık gerektirmez. Ana TEST serisinden ayrı tutulur.

</details>

## Araştırmanın amacı

Küçük bir sinir ağının deneyimlerinden ne öğrendiğini ve geçici kayıtlar kaldırıldığında hangi kararları koruduğunu araştırıyoruz. Qwen’in rolü, kullanıldığı deneylerde olay sonrasında anı seçimine yardımcı bir sinyal sağlamakla sınırlı. TEST007–015’te Qwen çağrılmadı. Kapı seçimini yeni ağ yapıyor.

[Colab’da TEST001’i aç](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST001/72faff340e7c14cd/K0001-d210f85a/QHM_TEST001_T4.ipynb) · [Çalıştırma kılavuzu](deneyler/TEST001/72faff340e7c14cd/K0001-d210f85a/README_TEST001.md) · [Deney planı](deneyler/TEST001/72faff340e7c14cd/K0001-d210f85a/DENEY_PLANI.md)

Tekrar için T4 seçin. Drive ve GitHub sorularına H yanıtını vererek kişisel arşiv veya yayın anahtarı olmadan çalışabilirsiniz.

## Deney günlüğü

**Son tamamlanan deney [TEST015 REV1](deneyler/TEST015/REV1/SONUC.md).** Aynı öğrenci dört farklı kurala ayrı ayrı döndüğünde, 64 tur boyunca yalnız yol seçimini güncelleyerek ortalama %93,29 doğruluğa ulaştı. İki yuvalı eş %74,44, TEST014 devamı %61,98 aldı. Tanıdık N/U çiftinin çelişkili örneklerinde iki dalı birlikte doğru yanıtlama oranı %87,03 oldu. Yeni J/K çiftinde iki yuvalı sürüm az farkla önde kaldı. Gürültüde tam tersleme 12/12 kez, kısmi değişim 1/12 kez algılandı.

[TEST015 yapay CPU örneği](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST015/REV1/QHM_TEST015_CPU.ipynb) · [Öğrenme modülü](deneyler/TEST015/REV1/memory15.py) · [Toplu ölçümler](deneyler/TEST015/REV1/sonuc.json) · [13 kararın denetimi](deneyler/TEST015/REV1/dogrula.py) · [Deney planı](deneyler/TEST015/REV1/DENEY_PLANI.md)

**Önceki deney [TEST014 REV1.1](deneyler/TEST014/REV1_1/SONUC.md).** Aynı öğrenci, tanıdık iki kuralın çeliştiği örneklerin %52,16’sında her iki dönüşte de doğru yanıt verdi. Yeni kural çiftinde bu oran %4,21 oldu. Nadir görev döndüğünde 16 turda iki seçenekli rakibe göre +5,15 puanlık fark, 64 turda −0,21 puana indi. Bu üç kökenli deneyde açık kalan soru, yeni kuralları eski bilgiye zarar vermeden geri çağırabilmek.

[TEST014’ü Colab’da denetle](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST014/REV1_1/QHM_TEST014_CPU.ipynb) · [Ölçütler](deneyler/TEST014/REV1_1/DENEY_PLANI.md) · [Toplu veriler](deneyler/TEST014/REV1_1/sonuc.json) · [Yapay CPU deneyi](deneyler/TEST014/REV1_1/ornek_secim.py)

**Önceki deney TEST013 REV2.** Nadir görev geri geldikten 16 tur sonra birleşik ağ %67,63, yalın ağ %54,87 doğruluğa ulaştı. Birleşik ağın işlemci süresi 11,90 katına çıktı. Kalıcı yön kapısının rolü, önceki kuralın nasıl geri çağrılacağı sorusunu gündeme getirdi.

[TEST013’ü Colab’da incele](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST013/REV2/QHM_TEST013_CPU.ipynb) · [Sonuçlar ve kapı analizi](deneyler/TEST013/REV2/SONUC.md) · [Küçük CPU deneyi](deneyler/TEST013/REV2/ornek_kapi.py)

| Deney | Belgeler | Temel bulgu |
|---|---|---|
| [TEST001](deneyler/TEST001/72faff340e7c14cd/K0001-d210f85a) | [Sonuç](deneyler/TEST001/72faff340e7c14cd/K0001-d210f85a/SONUC.md) | Tam kayıtla örüntü öğrenildi. Qwen sinyalinin ek yararı gösterilemedi. |
| [TEST002](deneyler/TEST002/58edbad9bb9584b1/K0001-e50fe246) | [Sonuç](deneyler/TEST002/58edbad9bb9584b1/K0001-e50fe246/SONUC.md) · [Colab](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST002/58edbad9bb9584b1/K0001-e50fe246/QHM_TEST002_T4.ipynb) | Eski beceri korundu. Uzun gecikmede yeni beceri için kanıt yetersiz kaldı. |
| [TEST003](deneyler/TEST003/36641a1f7a216bb0/K0001-3819d5dd) | [Sonuç](deneyler/TEST003/36641a1f7a216bb0/K0001-3819d5dd/SONUC.md) · [Colab](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST003/36641a1f7a216bb0/K0001-3819d5dd/QHM_TEST003_CPU.ipynb) | 1013-B’nin doğruluğu beşinci nötr işarette %93,3’ten %59,5’e düştü. |
| [TEST004](deneyler/TEST004/47f6b905463d900c/K0001-8637a4e9) | [Sonuç](deneyler/TEST004/47f6b905463d900c/K0001-8637a4e9/SONUC.md) · [Colab](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST004/47f6b905463d900c/K0001-8637a4e9/QHM_TEST004_CPU.ipynb) | 1013-B’de altı ara işarette C kolu iki ölçümde de %100’e ulaştı. |
| [TEST005](deneyler/TEST005/e9a9cfa45739e923/K0001-3293dc20) | [Sonuç](deneyler/TEST005/e9a9cfa45739e923/K0001-3293dc20/SONUC.md) · [Colab](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST005/e9a9cfa45739e923/K0001-3293dc20/QHM_TEST005_CPU.ipynb) | Üç karar sonrası tek sonuçla 194 parametreli D kolu %78,5, donmuş ağ %48,5 doğruluk sağladı. |
| [TEST006](deneyler/TEST006/60eba3f5341aa804/K0001-b7852391) | [Sonuç](deneyler/TEST006/60eba3f5341aa804/K0001-b7852391/SONUC.md) · [Colab](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST006/60eba3f5341aa804/K0001-b7852391/QHM_TEST006_CPU.ipynb) | Yeni bağlantılar fayda sağladı. Öğrenilen kayıt seçici sabit kuralı geçemedi. |
| [TEST007](deneyler/TEST007/f7ba2596fc417f30/K0001-4e4e4bed) | [Sonuç](deneyler/TEST007/f7ba2596fc417f30/K0001-4e4e4bed/SONUC.md) · [Colab](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST007/f7ba2596fc417f30/K0001-4e4e4bed/QHM_TEST007_CPU.ipynb) | Eski beceri korundu. Eski ortama dönünce yeni beceride 8,9–9,1 puan kayıp görüldü. |
| [TEST008](deneyler/TEST008/4447c3997a871db5/K0001-af7b0f6c) | [Sonuç](deneyler/TEST008/4447c3997a871db5/K0001-af7b0f6c/SONUC.md) · [Colab](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST008/4447c3997a871db5/K0001-af7b0f6c/QHM_TEST008_CPU.ipynb) | Eski ortama dönüşte en büyük değişim GRU çekirdeğinde görüldü. Yeni yöntem iki doğrulamada da üç puanlık üstünlük hedefine ulaşamadı. |
| [TEST009 REV2](deneyler/TEST009/REV2) | [Ara sonuç](deneyler/TEST009/REV2/SONUC.md) · [Colab doğrulaması](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST009/REV2/QHM_TEST009_REV2_CPU.ipynb) | Eski ortama dönüşte KAPI, sürekli öğrenmeye göre 7,13 ve 6,65 yüzde puan önde. Her grupta dokuz ölçütten sekizi geçti. |
| [TEST010 REV1](deneyler/TEST010/REV1) | [Sonuç](deneyler/TEST010/REV1/SONUC.md) · [Açık defter](deneyler/TEST010/REV1/QHM_TEST010_CPU.ipynb) | 18/18 birim. Geçici iz erken doğrulukta +1,35 ve +2,02 puan sağladı. |
| [TEST011 REV1](deneyler/TEST011/REV1) | [Sonuç](deneyler/TEST011/REV1/SONUC.md) · [Colab](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST011/REV1/QHM_TEST011_CPU.ipynb) | 75/75 aşama. Budamayla etkin bağ × tur sayısı %25,16 azaldı. Gölge ağ dahil edildiğinde toplam gösterge arttı. |
| [TEST012 REV1](deneyler/TEST012/REV1) | [Sonuç](deneyler/TEST012/REV1/SONUC.md) · [Colab](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST012/REV1/QHM_TEST012_CPU.ipynb) | 76/76 aşama. 256 hücreli ağ 384 hücreli ağın 0,50 puan gerisinde kaldı. Gürültüde düzeltilmiş bekleme farkı −47,41 tur. |
| [TEST013 REV2](deneyler/TEST013/REV2) | [Sonuç](deneyler/TEST013/REV2/SONUC.md) · [Colab](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST013/REV2/QHM_TEST013_CPU.ipynb) | 86/86 aşama. Nadir dönüşte +12,76 puan. 24 kesintide tam devam. Gürültü önce başladığında üstünlük yok. |
| [TEST014 REV1.1](deneyler/TEST014/REV1_1) | [Sonuç](deneyler/TEST014/REV1_1/SONUC.md) · [Colab](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST014/REV1_1/QHM_TEST014_CPU.ipynb) | 62/62 aşama. Gürültü sonrası terslemede %75,32. Kapısız kalıcı aktarım belirsiz. 30 kesme ve 6 son kayıt eşleşti. |
| [TEST015 REV1](deneyler/TEST015/REV1) | [Sonuç](deneyler/TEST015/REV1/SONUC.md) · [Yapay örnek](deneyler/TEST015/REV1/QHM_TEST015_CPU.ipynb) | 85/85 aşama, 24/24 kesinti denetimi. Geçici iz ve yön seçimi olmadan kalıcı ters kural %94,65. Kesintisiz yaşamda erken dönüş hedefleri geçilmedi. |

TEST001–013 klasörlerinde kaynak kodu, çıktı hücreleri temiz Colab defteri, testler, deney planı ve açık sonuçlar bulunur. Yüzdeler farklı görev ve kontrol koşullarına aittir.

### Kalıcı hafızayı nasıl ölçüyoruz?

TEST013’te geçici izler kaldırıldığında kalıcı kapı çalışmaya devam ediyor. Resmî koşu sonrası ek denetimde tam tersleme görevini aynı ağda iki kez okuduk. Kapı açıkken doğruluk %82,51, kapı nötrken %15,52 oldu. Ayrı bir eğitim kolundaki %22,31, bu müdahalenin kontrolü olarak kullanılamaz. [Ayrıntılar ve dört çapraz okuma](deneyler/TEST013/REV2/SONUC.md)

Eski temel görev korunurken aynı girdilere farklı cevaplar gerektiren iki kuraldan biri güçlendi, diğeri zayıfladı. İki kuralı aynı anda saklamak ve doğru olanı dışarıdan ipucu almadan seçmek ayrı araştırma soruları.

### Tekrarlanabilirlik ve gizlilik

TEST001 ve TEST002 için bağımsız çalışma yolları vardır. TEST003–013’ün birim testleri yapay verilerle çalışır. Özgün koşular doğrulanmış önceki arşivleri gerektirir. TEST009 REV2 ve TEST010–014 açık defterleri toplu sonuçları arşivsiz denetler. TEST013 ve TEST014 defterlerinde ayrıca üretilmiş verilerle küçük bir deney çalışır. TEST014 yayını toplu sonuçlar, karar denetimi ve yapay örnekle sınırlıdır. TEST015 ayrıca gerçek öğrenme modülünü içerir. TEST015 defteri yapay bir örnek çalıştırır. Toplu kararları aynı dizindeki dogrula.py yeniden hesaplar. Özel bağlantılar, öğrenci ağırlıkları, deneyim bankaları ve oturum kayıtları yayımlanmaz.

<!-- QHM:TEST001:BASLA -->
## TEST001

Görev: sıfırdan başlayan küçük bir ağ, ilk ve son işaret arasındaki bağı kendi ağırlıklarında öğrenebiliyor mu? Qwen'in yalnız sonuç olayına verdiği kısa tepki buna katkı sağlıyor mu?

Durum: tamamlandı · 2026-12-25

**Yeni ağ**

- TAM KAYIT (referans): örüntü öğrenimi pilotu OLUMLU.
- YENİ_AĞ: eşik altı. Geçmeyen ölçüt: ilk işareti çevirme.
- Q_TEPKİ: örüntü öğrenimi pilotu OLUMLU.
- Q_KARIŞIK: eşik altı. Geçmeyen ölçüt: ilk işareti çevirme, ortak doğru sayısı.
- BASİT_SONUÇ: örüntü öğrenimi pilotu OLUMLU.
- KİMLİK: örüntü öğrenimi pilotu OLUMLU.
- TAM KAYIT, öğrenen gövde ve güçlü donuk gövde (64 üzerinden): 64/46, 64/58, 64/62.
- YENİ_AĞ, öğrenen gövde ve güçlü donuk gövde (64 üzerinden): 53/43, 64/41, 64/45.
- Tam kayıtla, hiç eğitilmemiş gövde ve en iyi doğrusal çıkış da en az bir tohumda 48 eşiğini geçti. Bu yüzden eşiği geçmek tek başına yeni temsil kanıtı değildir; iki gövde arasındaki farka bakılmalıdır.
- TAM KAYIT, ağın bu örüntüyü anı kısıtı olmadan öğrenip öğrenemediğini gösterir. YENİ_AĞ aynı ağın, yarısı sonuçsuz olaylar arasından rastgele seçilmiş 56 anıyla geldiği yerdir; öteki dört kolla eşit bütçededir.

**Qwen'in sınırlı rolü**

- Ek yarar gösterilmedi (her tohumda her kontrolden en az 4 fazla koşulu sağlanmadı).
- Basit sonuç işareti en az aynı başarıyı verdi; sonraki mimariye Qwen zorunlu taşınmamalı.
- Tavan etkisi: şu kontrollerde +4 fark aritmetik olarak mümkün değildi: YENI_AG/431, YENI_AG/719, Q_KARISIK/719, BASIT_SONUC/431, BASIT_SONUC/719, BASIT_SONUC/1013, KIMLIK/431, KIMLIK/719, KIMLIK/1013.

| Tarih | Koşu | YENİ_AĞ ortak doğru (64) | Yeni ağ | Qwen rolü |
|---|---|---|---|---|
| 2026-12-25 | [`K0001-d210f85a`](deneyler/TEST001/72faff340e7c14cd/K0001-d210f85a) | 64, 64, 53 | eşik altı | ek yarar gösterilmedi |

Kod: [QHM_TEST001_T4.py](deneyler/TEST001/72faff340e7c14cd/K0001-d210f85a/QHM_TEST001_T4.py) · Sonuç: [SONUC.md](deneyler/TEST001/72faff340e7c14cd/K0001-d210f85a/SONUC.md) · Sayılar: [sonuc.json](deneyler/TEST001/72faff340e7c14cd/K0001-d210f85a/sonuc.json)

Kısıtlar: küçük sentetik panel, üç tohum, işletimsel eşikler. Biyolojik iddia yoktur.
<!-- QHM:TEST001:BITIR -->

## Aynı çalışmanın üç parçası

[Dibekgöz](https://github.com/ceceli33/Dibekgoz) ajanın hangi ihtiyacı karşılayamadığını davranışlarından araştırıyor. **Qwen-H3-Memory** bu ihtiyaca göre bellek ve bağlantı seçimini, [AVUL](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-) ise kararın sınırlı geri bildirimle nasıl iyileşebildiğini sınıyor. İlk bölümde ortak sınamamız, iki kaynaktan yalnızca seçtiğinin sonucunu gören bir öğrencinin su bulma göreviydi.

[Çalışma kitabı · Bölüm 1](BOLUM_1.md) · [AVUL T40 sonuçları](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/effcac465f4471be2ae4c99c35ffe1689d971c8d/deneyler/5A/SONUC.md) · [QHM 101–110 karşılaştırması](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-101-110/QHM_110_SONUC.md)

## Lisans

Bu depodaki özgün çalışmalar için [Dibekgoz ile aynı lisans koşulları](LICENSE.md) geçerlidir. Qwen ve diğer üçüncü taraf bileşenleri kendi lisanslarına tabidir.

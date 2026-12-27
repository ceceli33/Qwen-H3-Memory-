# TEST015 REV1 · Çelişen kuralları geri çağırma

**Dört ayrı kurala dönüşte tam öğrenci %93,29, iki yuvalı öğrenci %74,44 doğruluğa ulaştı.** Öğrencinin eski yollarına erişimini kısıtlayınca önce öğrenilen iki kural daha çok zarar gördü. İki yeni kuralın çeliştiği ayrı sınamada ek kapasite üstünlük sağlamadı.

[Deney planı](DENEY_PLANI.md) · [Toplu ölçümler](sonuc.json) · [13 kararı denetle](dogrula.py) · [Öğrenme modülü](memory15.py) · [Yapay CPU örneği](ornek_secim.py) · [Tek hücreli örnek](QHM_TEST015_CPU.ipynb)

## Resmî CPU koşusu

85 aşama tamamlandı. 6 öğrenci, 3 bağımsız köken ve her kökende iki dünya ile iki zamanlama var. 2.880 çift puan sayımlardan denetlendi. Altı öğrenci için dörder kesinti noktasından 256 turluk devam birbiriyle eşleşti. Bu turda dil modeli kullanılmadı. Önceki geliştirme sonuçları bu tablolara katılmadı.

13 kararın 5’i desteklendi. Bunlar N/U çiftinin iki sınaması, kalıcı aktarım, dört kurala dönüş ve CPU maliyeti. G/H ve J/K çiftlerinin ikişer sınaması, iki değişim ve iki yaşam ölçütü olumsuz sonuçlandı. Olumsuz karar, önceden belirlenen üstünlük koşulunun sağlanamadığını gösterir.

## F · Dört farklı kurala dönüş

Dört kuralın arasına eski O görevini yerleştirdik. Son durumdan dört ayrı kopya aldık. Her kopya 64 turda kendi eylemlerinin sonuçlarına göre yalnız yolunu seçti. İlk üç sütun dört kuralın eşit ağırlıklı doğruluk yüzdeleridir. En zayıf sütunu, her eşleşmedeki en düşük 64. tur puanının ortalamasıdır.

| Öğrenci | İlk | 16 tur | 64 tur | En zayıf | Eski O |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tam öğrenci | 61,35 | 86,25 | 93,29 | 90,49 | 96,82 |
| Dört yuva | 61,25 | 86,51 | 92,32 | 87,06 | 96,82 |
| İki yuva | 61,66 | 72,06 | 74,44 | 48,24 | 91,30 |
| Yalnız son iki | 61,60 | 72,29 | 73,82 | 48,18 | 96,82 |
| TEST014 devamı | 54,30 | 58,66 | 61,98 | 53,56 | 85,12 |
| Koruma | 60,06 | 79,52 | 90,75 | 86,57 | 97,63 |
| Üçlü terim yok | 61,03 | 84,35 | 93,27 | 90,47 | 95,82 |
| Yazma kapalı | 47,91 | 50,80 | 51,54 | 43,63 | 97,45 |

Tam öğrenci, 12 eşleşmenin tamamında iki yuvalı sürümü ve kendi son iki yoluyla sınırlandırılmış kopyasını geçti. Ortalama farklar +18,85 ve +19,47 puan. Son iki yola erişim bırakıldığında öğrenilme sırasına göre kayıplar 37,41 / 37,59 / 2,88 / 0,00 puan oldu. Dört yuvalı sürümle 11 eşleşmede puanlar aynıydı. Bu bulgu dört yoldan fazlasının zorunlu olduğunu göstermiyor.

## A · Aynı girdide iki farklı doğru seçim

J, iki kuralın farklı yanıt istediği girdilerde iki ayrı dönüşün de doğru olma yüzdesidir. İpucuyla ilk seçimden önce iki ödülsüz gözlem devresi var. Gizli dönüşte ipucu verilmiyor. Önceki yöntemin devamı ve iki yuva sütunları aynı akışta 64 tur sonundaki J puanlarıdır.

| Çift | İpucuyla J | Gizli 16 | Gizli 64 | İki yuva | TEST014 | İlk yerine X | Ortak 64 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| NU | 85,70 | 79,04 | 87,03 | 65,17 | 55,19 | 72,69 | 89,22 |
| GH | 83,27 | 72,26 | 83,27 | 83,79 | 30,27 | 28,81 | 91,73 |
| JK | 78,96 | 74,95 | 78,96 | 79,44 | 21,51 | 34,14 | 93,26 |

N/U iki sınamayı da geçti. J/K ve G/H’de tam öğrenci, aynı temsili kullanan iki yuvalı eşten en az 5 puan daha iyi olma koşulunu karşılayamadı. Bu iki çiftin her birinde 12 eşleşmeden birinde gizli 64 J sıfıra düştü. Dört kuraldaki ortalama puan, çelişen iki yanıtın birlikte doğruluğuyla aynı ölçü değildir.

## B · Ters kural kalıcılaştı mı?

N kalıcı biçimde tersine döndü. Araya eski görev girdi. T tekrar geldiğinde yeni sonuç almadan, geçici izleri ve yön seçimini çıkarıp yalnız mevcut kodlayıcıyla tek katsayı vektörünü okuduk. Kısa yanıltma ve kontrol sütunlarında tekrar N ölçüldü.

| Öğrenci | Ara öncesi T | Tek vektör T | Kısa yanıltma | Kontrol |
| --- | ---: | ---: | ---: | ---: |
| Tam öğrenci | 95,43 | 94,65 | 95,18 | 95,88 |
| İki yuva | 95,30 | 95,04 | 94,94 | 95,88 |
| TEST014 devamı | 80,41 | 67,20 | 82,97 | 83,17 |
| Yazma kapalı | 95,18 | 14,58 | 85,42 | 85,42 |

Ana adayın ara öncesine göre kaybı 0,78 puan, kısa yanıltma sonrasında kontrolüne göre kaybı 0,70 puan. Her ikisi de 2 puanlık sınır içinde. Bu okuma devralınan donmuş özellik çıkarıcıya dayanıyor.

## C · Gürültü içinde değişim

Gürültü 128 tur önce başladı. Sabit N ve yalnız ipucu değişiminde açılan yeni alarmlar yanlış alarm sayıldı. Kaçırılan olayların süresi 320 tur kabul edildi.

| Akış | Yeni alarm | Bekleme (tur) | Doğru % | İki yuva % | TEST014 % |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sabit N | 0/12 | 320,0 | 91,90 | 91,90 | 70,35 |
| Tam ters T | 12/12 | 137,3 | 79,24 | 78,72 | 76,24 |
| Yeni tablo J | 1/12 | 317,3 | 62,32 | 62,32 | 55,20 |
| Yalnız ipucu | 0/12 | 320,0 | 95,62 | 95,44 | 84,45 |

Tam tersleme 12/12 kez algılandı. Ancak 320. turda iki yuvaya göre +0,52 puanlık fark hedeflenen 2 puanın altında. Yeni kural J, N ile 32 cevabın 14’ünde ayrılıyor. 12 değişimin yalnız biri algılandı. Sabit gürültüde yanlış alarm olmaması tüm değişimlerin yakalanabildiği anlamına gelmiyor.

## Y · Kesintisiz yaşam

| Öğrenci | Nadir 16 | Nadir 64 | Yeni 16 | Yeni 64 | O başlangıç | O sonu | Ödül | Ölüm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tam öğrenci | 69,96 | 92,87 | 65,60 | 87,64 | 97,75 | 91,12 | 0,5049 | 0,08 |
| İki yuva | 66,28 | 85,95 | 72,36 | 90,53 | 97,75 | 90,80 | 0,4899 | 0,08 |
| Eski iki seçenek | 69,34 | 75,90 | 50,38 | 53,74 | 84,10 | 78,12 | 0,3634 | 2,58 |
| TEST014 devamı | 73,31 | 79,45 | 55,03 | 59,83 | 84,43 | 85,29 | 0,4077 | 1,33 |
| Koruma | 69,74 | 89,41 | 69,73 | 91,82 | 97,75 | 97,75 | 0,5084 | 0,08 |
| Yalın | 64,36 | 64,98 | 49,63 | 50,63 | 84,43 | 84,41 | 0,2761 | 10,58 |

Nadir dönüşte 16. turda TEST014 devamına göre −3,35 puan, yeni çiftin dönüşünde iki yuvalı öğrenciye göre −6,77 puan fark oluştu. İki erken dönüş hedefi de geçilmedi. Tam öğrencinin eski O doğruluğu 6,63 puan geriledi. Eski yolu yazmadan önce yeniden sınayan koruma kolu 12 akışta da eski kararlarını korudu. Bu ek kol dört kuralda %90,75 aldı. Koruma kolu ana öğrencinin yerine geçirilmedi.

## D · İşlem ve süreklilik

Tek öğrencinin aynı yaşamındaki üç dönüşümlü tekrarın ortancalarıyla tam öğrencinin CPU süresi TEST014 devamının 0,083 katı, yalının 1,420 katıydı. Yalnız karar ve sonuç işleme süresi ölçüldü. Ortam, kurulum ve dosya işlemleri hariçtir. Bu oranlar donanıma bağlıdır.

## İki ortamın karşılaştırması

Aynı kaynaklar ve aynı olaylarla ikinci bir CPU ortamında 85 aşama yeniden tamamlandı. 13 kararın tamamı ve 81 davranış karşılaştırması aynı çıktı. Süre oranları donanıma göre değişti. Altı öğrencinin beşinde son kayıtlar bayt düzeyinde farklıydı. Sayısal durumdaki en büyük mutlak fark 7,11 × 10⁻¹⁵’in altındaydı. İki ortamın son durumlarını ayrı kopyalarda 256 tur daha çalıştırdığımızda her öğrencinin eylemleri ve sonuçları eşleşti. Bu ek denetim örneklem sayısını artırmıyor. Tablolar ilk CPU ölçümüne ait.

## Açık denetim

Python 3.10 veya üzeriyle bu dizinde çalıştırın. İlk komutta yalnız standart kütüphane, ikinci komutta NumPy gerekir.

```sh
python dogrula.py
python ornek_secim.py
```

Açık paket toplu farkları, karar denetimini, gerçek öğrenme modülünü ve yapay bir örneği içerir. Defter yapay örnekte eğitim bölümünün sonunu açıkça bildirir. Özgün 85 aşamanın yeniden üretilmesi özel başlangıç kayıtlarını gerektirir. Ham geçmişler ve eğitilmiş durumlar paylaşılmadı.

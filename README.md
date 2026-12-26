# Qwen-H3-Memory-

**Qwen-H3-Memory, [Dibekgoz](https://github.com/ceceli33/Dibekgoz) ajan eğitimi araştırmamızın bir yan kolu ve laboratuvarımızın ikinci deney koludur.** Bu çalışma aslında Dibekgoz’un kendi sayfasında yer alacaktı. Ana öğrenciyi korumak ve iki kolun deney kayıtlarının karışmasını önlemek için ayrı bir depo açtık.

## Araştırmanın amacı

Küçük bir sinir ağının deneyimlerinden ne öğrendiğini ve geçici kayıtlar kaldırıldığında hangi kararları koruduğunu araştırıyoruz. Qwen’in rolü, kullanıldığı deneylerde olay sonrasında anı seçimine yardımcı bir sinyal sağlamakla sınırlı. TEST007, TEST008 ve TEST009’da Qwen çağrılmadı. Kapı seçimini yeni ağ yapıyor.

[Colab’da TEST001’i aç](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST001/72faff340e7c14cd/K0001-d210f85a/QHM_TEST001_T4.ipynb) · [Çalıştırma kılavuzu](deneyler/TEST001/72faff340e7c14cd/K0001-d210f85a/README_TEST001.md) · [Deney planı](deneyler/TEST001/72faff340e7c14cd/K0001-d210f85a/DENEY_PLANI.md)

Tekrar için T4 seçin. Drive ve GitHub sorularına H yanıtını vererek kişisel arşiv veya yayın anahtarı olmadan çalışabilirsiniz.

## Deney günlüğü

**TEST009 REV2** ile 42 aşamalık planın ilk 12 doğrulamasını tamamladık. Eski ortama dönüşte KAPI iki grupta da yeni beceriyi daha iyi korudu. D1’de unutmayı azaltma, D2’de ilk öğrenme hedefi karşılanmadı. TEST010’da geçici iz erken öğrenmeyi hızlandırdı. Dört mekanizma birlikte geriledi.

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

Her deneyin klasöründe kaynak kodu, çıktı hücreleri temiz Colab defteri, testler, deney planı ve açık sonuçlar bulunur. Yüzdeler farklı görev ve kontrol koşullarına aittir.

### Tekrarlanabilirlik ve gizlilik

TEST001 ve TEST002 için bağımsız çalışma yolları vardır. TEST003–010’un birim testleri yapay verilerle çalışır. Bu deneylerin özgün koşuları doğrulanmış önceki arşivleri gerektirir. TEST009 REV2 ve TEST010 açık defterleri arşivsiz olarak yayımlanan sayıları denetler. Özel Drive bağlantıları, öğrenci ağırlıkları, ham deneyim bankaları ve oturum kayıtları yayımlanmaz.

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

## Lisans

Bu depodaki özgün çalışmalar için [Dibekgoz ile aynı lisans koşulları](LICENSE.md) geçerlidir. Qwen ve diğer üçüncü taraf bileşenleri kendi lisanslarına tabidir.

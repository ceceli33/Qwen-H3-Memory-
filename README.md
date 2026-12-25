# Qwen-H3-Memory-

**Qwen-H3-Memory, [Dibekgöz](https://github.com/ceceli33/Dibekgoz) ajan eğitimi araştırmamızın bir yan kolu ve laboratuvarımızın ikinci deney koludur.** Bu çalışma aslında Dibekgöz’ün kendi sayfasında yer alacaktı. Ana öğrenciyi korumak ve iki kolun deney kayıtlarının karışmasını önlemek için ayrı bir depo açtık.

## Araştırmanın amacı

Küçük bir sinir ağının deneyimlerinden ne öğrendiğini ve geçici kayıtlar kaldırıldığında hangi kararları koruduğunu araştırıyoruz. Qwen yalnızca olay sonrasında hangi deneyimlerin saklanacağına yardımcı bir sinyal veriyor. Kapı seçimini yeni ağ yapıyor.

[Colab’da TEST001’i aç](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST001/72faff340e7c14cd/K0001-d210f85a/QHM_TEST001_T4.ipynb) · [Çalıştırma kılavuzu](deneyler/TEST001/72faff340e7c14cd/K0001-d210f85a/README_TEST001.md) · [Deney planı](deneyler/TEST001/72faff340e7c14cd/K0001-d210f85a/DENEY_PLANI.md)

Tekrar için T4 seçin. Drive ve GitHub sorularına H yanıtını vererek kişisel arşiv veya yayın anahtarı olmadan çalışabilirsiniz.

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

Bu depodaki özgün çalışmalar için [Dibekgöz ile aynı lisans koşulları](LICENSE.md) geçerlidir. Qwen ve diğer üçüncü taraf bileşenleri kendi lisanslarına tabidir.

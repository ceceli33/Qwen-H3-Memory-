# QHM TEST001 sonuç raporu

Deney `72faff340e7c14cd` · Koşu `K0001-d210f85a` · Başlangıç 2026-12-25T06:12:12Z · Bitiş 2026-12-25T06:15:38Z

Model: Qwen/Qwen2.5-1.5B-Instruct @ `989aa7980e4cf806f80c7fef2b1adb7bc71aa306` · float16 · Tesla T4 · 1543714304 parametre

Parametre özeti önce ve sonra aynı: `498d0a6899aff991b5872248d526b8bad3164aa95a5e3525777a715c4c60fe6b`

## 1. Yeni ağ hangi örüntüyü kendi ağırlıklarında öğrendi?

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

## 2. Qwen'in sınırlı olay tepkisi ölçülebilir katkı sağladı mı?

- Ek yarar gösterilmedi (her tohumda her kontrolden en az 4 fazla koşulu sağlanmadı).
- Basit sonuç işareti en az aynı başarıyı verdi; sonraki mimariye Qwen zorunlu taşınmamalı.
- Tavan etkisi: şu kontrollerde +4 fark aritmetik olarak mümkün değildi: YENI_AG/431, YENI_AG/719, Q_KARISIK/719, BASIT_SONUC/431, BASIT_SONUC/719, BASIT_SONUC/1013, KIMLIK/431, KIMLIK/719, KIMLIK/1013.

## Ölçümler

**Kalıcı öğrenme: iki dünyada da doğru dizi (64 üzerinden)**

| Kol | T431 | T719 | T1013 |
|---|---|---|---|
| TAM KAYIT (referans) | 64 | 64 | 64 |
| YENİ_AĞ | 64 | 64 | 53 |
| Q_TEPKİ | 64 | 64 | 63 |
| Q_KARIŞIK | 53 | 64 | 42 |
| BASİT_SONUÇ | 64 | 64 | 63 |
| KİMLİK | 64 | 64 | 63 |

**Pekiştirme öncesi ve sonrası doğruluk % (3 tohum, 2 dünya ortalaması)**

| Kol | Önce | Önce, anı açık | Kalıcı | Temiz açılış aynı |
|---|---|---|---|---|
| TAM KAYIT (referans) | 54 | 65 | 100 | evet |
| YENİ_AĞ | 54 | 58 | 96 | evet |
| Q_TEPKİ | 54 | 62 | 100 | evet |
| Q_KARIŞIK | 54 | 57 | 91 | evet |
| BASİT_SONUÇ | 54 | 61 | 100 | evet |
| KİMLİK | 54 | 58 | 100 | evet |

**Karşı açıklamalar, doğruluk %**

| Kol | Durum sıfır | Gövde geri | Donuk gövde | Donuk gövde, güçlü | Başa dönüş | İlk işaret çevirme |
|---|---|---|---|---|---|---|
| TAM KAYIT (referans) | 50 | 52 | 53 | 86 | 50 | 100 |
| YENİ_AĞ | 50 | 52 | 50 | 67 | 50 | 92 |
| Q_TEPKİ | 50 | 49 | 51 | 75 | 50 | 99 |
| Q_KARIŞIK | 50 | 51 | 51 | 67 | 50 | 84 |
| BASİT_SONUÇ | 50 | 51 | 50 | 73 | 50 | 99 |
| KİMLİK | 50 | 51 | 52 | 72 | 50 | 99 |

**Dünya bazında kalıcı doğruluk %**

| Kol | T431 A | T431 B | T719 A | T719 B | T1013 A | T1013 B |
|---|---|---|---|---|---|---|
| TAM KAYIT (referans) | 100 | 100 | 100 | 100 | 100 | 100 |
| YENİ_AĞ | 100 | 100 | 100 | 100 | 94 | 83 |
| Q_TEPKİ | 100 | 100 | 100 | 100 | 100 | 98 |
| Q_KARIŞIK | 89 | 94 | 100 | 100 | 100 | 66 |
| BASİT_SONUÇ | 100 | 100 | 100 | 100 | 100 | 98 |
| KİMLİK | 100 | 100 | 100 | 100 | 100 | 98 |

**Seçilen anılar (kol başına ortalama adet)**

| Kol | Artış | Azalış | Sonuçsuz | Yanlış pekişen | Sınama kaybı |
|---|---|---|---|---|---|
| TAM KAYIT (referans) | 80.0 | 80.0 | 160.0 | 0.0 | 0.004 |
| YENİ_AĞ | 13.3 | 13.3 | 29.3 | 0.0 | 0.110 |
| Q_TEPKİ | 20.7 | 27.5 | 7.8 | 0.0 | 0.013 |
| Q_KARIŞIK | 13.2 | 13.0 | 29.8 | 0.0 | 0.320 |
| BASİT_SONUÇ | 15.5 | 31.5 | 9.0 | 0.0 | 0.013 |
| KİMLİK | 17.2 | 21.3 | 17.5 | 0.0 | 0.024 |

**Q_TEPKİ eksi kontrol (persistent_pair farkı, eşik +4)**

| Kontrol | T431 | T719 | T1013 |
|---|---|---|---|
| YENİ_AĞ | +0 | +0 | +10 |
| Q_KARIŞIK | +11 | +0 | +21 |
| BASİT_SONUÇ | +0 | +0 | +0 |
| KİMLİK | +0 | +0 | +0 |

**Durumda ne okunuyor? Doğrusal okuyucu % (ilk işareti taşımak tek başına öğrenme değildir)**

| Ağ | İlk işaret 1. adım | İlk işaret 2. adım | İlk işaret 3. adım | İlk işaret 4. adım | İlk işaret 5. adım | İlk-son ilişkisi |
|---|---|---|---|---|---|---|
| Rastgele başlangıç | 100 | 100 | 100 | 100 | 100 | 90 |
| TAM KAYIT (referans) | 100 | 100 | 100 | 100 | 100 | 100 |
| YENİ_AĞ | 100 | 100 | 100 | 100 | 100 | 100 |

**Koridor yaşamı (betimsel, hükme girmez): 5 kaynakla başlar, 64 koridor**

| Kol | Önce geçilen | Sonra geçilen | Sonra kaynak |
|---|---|---|---|
| TAM KAYIT (referans) | 54.8 | 64.0 | 69.0 |
| YENİ_AĞ | 54.8 | 64.0 | 64.0 |
| Q_TEPKİ | 54.8 | 64.0 | 68.7 |
| Q_KARIŞIK | 54.8 | 64.0 | 58.0 |
| BASİT_SONUÇ | 54.8 | 64.0 | 68.7 |
| KİMLİK | 54.8 | 64.0 | 68.7 |

## Maliyet

Küçük ağ süresi: 114 sn. Qwen aşaması: 89 sn, tepe VRAM 2983 MB.

## Sınırlar

- Eşikler işletimsel pilot eşikleridir; üç tohum ve 64 dizilik küçük panel istatistiksel kesinlik vermez.
- Aynı 64 sınama dizisi bütün kollarda kullanılır; tek kol seçip en iyi sonuç diye sunulamaz.
- Olay metni getirinin yönünden başka işe yarar bilgi taşımaz. Bu yüzden BASİT_SONUÇ kolunu +4 geçmek bu çevrede beklenmez.
- İki eylemin de denenmesi kontrollü keşiftir; özerk keşif veya irade kanıtı değildir.
- Koridor yaşamı betimseldir ve hükme girmez.
- Amigdala yalnız işlevsel benzetmedir; hiçbir sonuç biyolojik bir yapı oluştuğunu göstermez.

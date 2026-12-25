# QHM TEST002 sonuç raporu

Deney `58edbad9bb9584b1` · Koşu `K0001-e50fe246` · 2026-12-25T07:24:02Z · 2026-12-25T07:28:02Z

Kaynak: TEST001 gerçek arşivi. Ebeveyn eski kararları 384/384. TEST001 gerçek Qwen tablosu yeniden kullanıldı, bu koşuda model yüklenmedi.

## Hükümler

- 1. Yeni örüntü (YENİ_AĞ, birincil aday): BELİRSİZ. Geçmeyen: K1013: uzun panel ortak doğruluk, ihtiyaç işareti çiftleri.
- Öteki kollar: Q_TEPKİ BELİRSİZ; Q_KARIŞIK BELİRSİZ; BASİT_SONUÇ BELİRSİZ; KİMLİK BELİRSİZ; KORUMASIZ BELİRSİZ; TAM_KAYIT (ref.) BELİRSİZ.
- 2. Eski beceri: YENİ_AĞ korundu, KORUMASIZ kayıp var.
- 3. Yaşam (YENİ_AĞ, aynı ağın geçmişi açık eksi kapalı): bu simülasyonda yaşam katkısı var; fark +30.2 [+23.0; +36.0] geçit.
- 4. Qwen'in olay tepkisi: doğru olay eşlemesi yararlı, Qwen'e özgü ek yarar gösterilmedi.

## Ölçümler

**Ana ölçü: uzun gecikmede A ve B birlikte doğru % (512 durum)**

| Kol | K431 | K719 | K1013 | 4 ara | 6 ara |
|---|---|---|---|---|---|
| YENİ_AĞ | 96 | 94 | 71 | 98 | 76 |
| Q_TEPKİ | 97 | 99 | 67 | 100 | 75 |
| Q_KARIŞIK | 96 | 83 | 71 | 98 | 69 |
| BASİT_SONUÇ | 96 | 87 | 64 | 97 | 68 |
| KİMLİK | 96 | 89 | 72 | 100 | 72 |
| KORUMASIZ | 97 | 89 | 75 | 99 | 74 |
| TAM_KAYIT (ref.) | 98 | 90 | 75 | 100 | 75 |

**Öğrenmenin izi: ortak doğru % (T0 ebeveyn, T1 yaşam sonrası, T2 pekiştirme, T3 temiz açılış)**

| Köken | T0 | T1 | T2 | T3 | T3 yeni birleşim |
|---|---|---|---|---|---|
| K431 | 50 | 37 | 96 | 96 | 100 |
| K719 | 50 | 72 | 94 | 94 | 96 |
| K1013 | 50 | 75 | 71 | 71 | 99 |

**Tek dünya doğruluğu %, T3 uzun panel**

| Kol | K431 A | K431 B | K719 A | K719 B | K1013 A | K1013 B |
|---|---|---|---|---|---|---|
| YENİ_AĞ | 100 | 96 | 98 | 94 | 99 | 72 |
| Q_TEPKİ | 100 | 97 | 100 | 99 | 92 | 75 |
| Q_KARIŞIK | 100 | 96 | 86 | 97 | 98 | 73 |
| BASİT_SONUÇ | 100 | 96 | 89 | 98 | 92 | 72 |
| KİMLİK | 100 | 96 | 98 | 90 | 98 | 75 |
| KORUMASIZ | 100 | 97 | 98 | 89 | 100 | 75 |
| TAM_KAYIT (ref.) | 100 | 98 | 100 | 90 | 100 | 75 |

**Geçmiş gerçekten kullanılıyor mu? (%, köken ve dünya ortalaması)**

| Kol | Açık | İhtiyaç sonrası sıfır | Hep sıfır | İhtiyaç çifti | İlk X/Y çifti |
|---|---|---|---|---|---|
| YENİ_AĞ | 93 | 50 | 50 | 87 | 87 |
| Q_TEPKİ | 94 | 50 | 50 | 88 | 88 |
| Q_KARIŞIK | 92 | 50 | 50 | 83 | 83 |
| BASİT_SONUÇ | 91 | 50 | 50 | 83 | 83 |
| KİMLİK | 93 | 50 | 50 | 86 | 86 |
| KORUMASIZ | 93 | 50 | 50 | 86 | 86 |
| TAM_KAYIT (ref.) | 94 | 50 | 50 | 87 | 87 |

**Eski beceri: 64 kararda doğru (T0 > T1 > T3)**

| Kol | K431 A | K431 B | K719 A | K719 B | K1013 A | K1013 B |
|---|---|---|---|---|---|---|
| YENİ_AĞ | 64>64>64 | 64>60>64 | 64>64>64 | 64>64>64 | 64>64>64 | 64>64>64 |
| Q_TEPKİ | 64>64>64 | 64>60>64 | 64>64>64 | 64>64>64 | 64>64>64 | 64>64>64 |
| Q_KARIŞIK | 64>64>64 | 64>60>64 | 64>64>64 | 64>64>64 | 64>64>64 | 64>64>64 |
| BASİT_SONUÇ | 64>64>64 | 64>60>64 | 64>64>64 | 64>64>64 | 64>64>64 | 64>64>64 |
| KİMLİK | 64>64>64 | 64>60>64 | 64>64>64 | 64>64>64 | 64>64>64 | 64>64>64 |
| KORUMASIZ | 64>64>60 | 64>60>61 | 64>64>50 | 64>64>55 | 64>64>32 | 64>64>64 |
| TAM_KAYIT (ref.) | 64>64>64 | 64>60>64 | 64>64>64 | 64>64>64 | 64>64>64 | 64>64>64 |

**Yaşam: 64 geçitlik 32 bölüm**

| Kol | Geçilen | Geçmiş kapalı | Fark [%95] | Tamamlayan % | Düşük stok turu % |
|---|---|---|---|---|---|
| YENİ_AĞ | 58.7 | 28.5 | +30.2 [+23.0; +36.0] | 78 | 20 |
| Q_TEPKİ | 58.4 | 28.5 | +29.9 [+18.2; +38.5] | 78 | 19 |
| Q_KARIŞIK | 53.6 | 28.9 | +24.7 [+16.5; +32.7] | 65 | 28 |
| BASİT_SONUÇ | 52.9 | 28.8 | +24.1 [+14.7; +32.4] | 57 | 31 |
| KİMLİK | 56.4 | 28.5 | +27.9 [+22.2; +33.6] | 69 | 26 |
| KORUMASIZ | 60.0 | 28.9 | +31.1 [+24.4; +36.6] | 82 | 19 |
| TAM_KAYIT (ref.) | 57.7 | 28.5 | +29.2 [+22.9; +35.5] | 76 | 18 |

**Pekiştirme sırasında log kaybı (uzun panel ortalaması)**

| Kol | 0 | 25 | 75 | 150 | 300 | Alan |
|---|---|---|---|---|---|---|
| YENİ_AĞ | 0.901 | 0.512 | 0.280 | 0.240 | 0.330 | 0.332 |
| Q_TEPKİ | 0.901 | 0.505 | 0.218 | 0.198 | 0.281 | 0.290 |
| Q_KARIŞIK | 0.901 | 0.489 | 0.260 | 0.293 | 0.392 | 0.361 |
| BASİT_SONUÇ | 0.901 | 0.484 | 0.314 | 0.316 | 0.394 | 0.381 |
| KİMLİK | 0.901 | 0.514 | 0.234 | 0.227 | 0.304 | 0.312 |
| KORUMASIZ | 0.901 | 0.481 | 0.245 | 0.225 | 0.306 | 0.310 |
| TAM_KAYIT (ref.) | 0.901 | 0.450 | 0.241 | 0.223 | 0.324 | 0.308 |

**Qwen: kontrol alanı eksi Q_TEPKİ alanı (artı: Q_TEPKİ daha az kayıp)**

| Kontrol | Fark [%95] | %97,5 | K431 | K719 | K1013 |
|---|---|---|---|---|---|
| Q_KARIŞIK | +0.070 [+0.012; +0.168] | [+0.011; +0.171] | +0.027 | +0.170 | +0.014 |
| BASİT_SONUÇ | +0.090 [+0.002; +0.165] | [-0.002; +0.169] | +0.000 | +0.104 | +0.167 |
| KİMLİK | +0.021 [+0.004; +0.046] | [+0.002; +0.047] | +0.012 | +0.047 | +0.005 |
| YENİ_AĞ | +0.042 [+0.012; +0.066] | [+0.010; +0.068] | +0.011 | +0.058 | +0.056 |
| KORUMASIZ | +0.019 [-0.024; +0.090] | [-0.026; +0.094] | -0.020 | +0.090 | -0.012 |
| TAM_KAYIT (ref.) | +0.018 [-0.026; +0.052] | [-0.029; +0.056] | -0.028 | +0.030 | +0.052 |

**Gövde katkısı: aynı kayıtla uzun panel tek dünya %**

| Kol | Öğrenen gövde | T1 gövdesi donuk | T0 gövdesi + en iyi doğrusal |
|---|---|---|---|
| YENİ_AĞ | 93 | 67 | 57 |
| Q_TEPKİ | 94 | 62 | 57 |
| Q_KARIŞIK | 92 | 68 | 59 |
| BASİT_SONUÇ | 91 | 68 | 58 |
| KİMLİK | 93 | 66 | 57 |
| KORUMASIZ | 93 | 67 | 57 |
| TAM_KAYIT (ref.) | 94 | 67 | 65 |

**Saklanan yeni anılar (dünya başına ortalama)**

| Kol | Adet | Eşsiz karar | Gerçek | Stok azaldı | Stok sabit | Besin turu | Eski kayıt |
|---|---|---|---|---|---|---|---|
| YENİ_AĞ | 56 | 54 | 28 | 26 | 30 | 23 | 32 |
| Q_TEPKİ | 56 | 54 | 24 | 22 | 34 | 48 | 32 |
| Q_KARIŞIK | 56 | 54 | 31 | 26 | 30 | 24 | 32 |
| BASİT_SONUÇ | 56 | 54 | 30 | 19 | 37 | 23 | 32 |
| KİMLİK | 56 | 54 | 18 | 14 | 42 | 47 | 32 |
| KORUMASIZ | 56 | 54 | 28 | 26 | 30 | 23 | 0 |
| TAM_KAYIT (ref.) | 640 | 320 | 320 | 320 | 320 | 320 | 32 |

**İhtiyaç durumdan okunuyor mu? Kör doğrusal sonda % (YENİ_AĞ, uzun panel)**

| Ağ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| T0 | 100 | 100 | 100 | 100 | 98 | 88 | 84 | 69 | 75 |
| T3 | 100 | 100 | 100 | 100 | 100 | 99 | 96 | 86 | 84 |

Bir köken dışarıda bırakıldığında YENİ_AĞ yaşam farkı: +28.0, +29.0, +33.5 geçit. Q_KARIŞIK eksi Q_TEPKİ alan farkı: +0.092, +0.021, +0.098.

## Maliyet

Küçük ağ: 236 sn. Bu koşuda Qwen: 0 sn.

## Sınırlar

- Üç köken var. Aralıklar pilot içindir; adımlar, diziler ve iki dünya bağımsız eğitim sayılmaz.
- T0 ebeveyni ihtiyaç işaretini tanımadığı için uzun panelde tam %50 ortak doğru yapar; kıyas noktası sıfır değil budur.
- Yeni birleşim panelindeki üçlüleri ebeveyn TEST001 eğitiminde ihtiyaçsız biçimde görmüş olabilir. Birincil panel 4 ve 6 adımlı yeni dizilerdir.
- TEST001 sonrası keşifte 4 ve 6 adımlı eski kurala bakılmıştı; burada kural farklı, uzunluk ailesi benzerdir.
- Bir kararın iki eylem sonucu bu iki kapılı görevde aynı bilgiyi taşır. Öteki kapı yalnız eğitimde denenen karşıolgudur.
- Olay metni tüketilen kaynağın stokundaki net değişimdir: sabit ya da azaldı. Net artış bu fizikte oluşmaz; 48 satırın 16'sı etkindir.
- Metin kaynağın adını taşır. Kapı su ve besin turlarını buradan ayırabilir; KİMLİK kolu bu yüzden zorunludur.
- Karar anında geçici bankayı okuyan bir yol yoktur. Yaşam, bu küçük simülasyonla sınırlıdır.
- Amigdala yalnız işlevsel benzetmedir; hiçbir sonuç biyolojik bir yapı oluştuğunu göstermez.

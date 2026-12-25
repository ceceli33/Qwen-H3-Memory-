# QHM TEST007 raporu

Deney `f7ba2596fc417f30` · Koşu `K0001-4e4e4bed`

Kaynaklar: TEST002 `58edbad9bb9584b1/K0001-e50fe246`, TEST004 `47f6b905463d900c/K0001-8637a4e9`, TEST005 `e9a9cfa45739e923/K0001-3293dc20`, TEST006 `60eba3f5341aa804/K0001-b7852391`.

## 1. Büyüyen ağ, uzun eğitimde baştan büyük ağa yetişti mi?

- **Hüküm: olumsuz.** 4096. turda N 6 ara: G %75,7, baştan büyük %79,9; fark -4,2 [-6,8; -1,5] puan, yaşam farkı -1,9 [-7,2; 3,4] tur (%95 aralık). Ölçüt en çok 2 puan ve 5 tur geride kalmaktı; aralık ölçütü aşıyorsa eşdeğer denmez.
- Farkın gidişi (G - baştan büyük): 1024'te -4,6, 2048'de -4,5, 4096'da -4,2 puan.
- Son 1024 turda (3072'den 4096'ya, eğri paneli) değişim: küçük -0,2, G -0,9, baştan büyük +3,0, bütün ağ -1,6 puan.
- Güçlü taban: bütün ağ %77,9. Hedef %75'e ulaşma: G 5/6 öğrenci, ortanca 9216 karar; baştan büyük 6/6 öğrenci, ortanca en çok 3072 karar; bütün ağ 6/6 öğrenci, ortanca en çok 3072 karar.
- Eski becerilere maliyet (1024 > 4096): O 6 ara G %83,3 > %84,0, baştan büyük %84,0 > %84,7, bütün ağ %84,6 > %85,1. TEST001 en düşük: G 64, baştan büyük 64, bütün ağ 64 / 64.
- Başlangıç biçimi: ilk 1024 tur bütün öğrencilerde aynı kararlarla yeniden kuruldu; eğitim tam durumdan kesintisiz sürdü.

## 2. Yeni kural, gerçek kapasite ihtiyacını gürültüden ayırdı mı?

- **Hüküm: değişmeyen O'da BELİRSİZ; gürültüsü artırılmış O'da BELİRSİZ.** Gereksiz birim açan öğrenci (12'de): değişmeyen O'da eski kural G 3, yeni kural Y 0; gürültülü O'da G 12, Y 4.
- Bedeli: gerçekten değişen N'de Y - G farkı +1,6 (tarama) ve -7,5 puan (doğrulama).
- N başladıktan sonra ilk açılma (ortanca tur, A): G 40, Y 152, gölgesiz YS 56.
- Gölge gerekli miydi? Gölgesiz eş YS'nin N'deki farkı -1,4 puan; gürültülü O'da açan öğrenci YS 2/6, Y 2/6.

## 3. Birimler zarar vermeden kaldırılabildi mi?

- **Hüküm: budama olumsuz; seçimin rastgele silmeye üstünlüğü: üstünlük gösterilmedi.** Etkin birim x tur, budamasız eşe oranla %90 (tarama) ve %83 (doğrulama); ölçüt en çok %85.
- Silinen birim 33, geri alınan 10 (12 öğrenci). İkinci N evresinin sonunda budamalı - budamasız: -1,9 ve -2,8 puan; yaşam -5,0 ve -3,6 tur.
- Rastgele silen eşe göre son fark: N -1,2 puan, yaşam -2,0 tur (5 öğrenci). Aynı anlık kopyadan bütün kardeşler ölçüldüğünde seçilen birimi çıkarmak, ortalama birimi çıkarmaya göre N'de +0,7, O'da +0,3 puan fark verdi (32 silme).
- Bedeli ayrı yazılır: gölge, denetim ve yedek hesapları tablolar/butce.csv içindedir; bölüm sonundaki tabloda özetlenir.

## 4. Eski ve yeni beceriler çevre değişince korundu mu?

- **Hüküm: O'yu koruma olumlu; O'dan sonra N'yi koruma olumsuz.** 96 eski kayıtla, N yaşandıktan sonra O'da güncellemesiz fark +4,5 ve +2,4 puan; O'da 1024 tur kaldıktan sonra N'de -9,1 ve -8,9 puan (tarama, doğrulama).
- Hedefin önemi (olumlu): kendi eski karar farkı, aynı kayıtların yazılı sonucuna göre sonda O'da +19,1 puan; eski tekrarı kapalı eşe göre +24,6 puan.
- Aynı 96 yeri eski ve yeni beceriler arasında bölüşmek (PAY): olumsuz. N'yi koruma hükmü olumsuz; O dönüşünde N farkı (PAY - ana) +1,0 ve +1,7 puan. İlk N öğreniminde bedeli -2,4 ve -3,2 puan.
- N'ye ikinci geçişte eski düzeyin 3 puan altına dönen öğrenci: banka açık 0/6 hemen, 3/6 en geç son ölçümde; banka boş 0/6 hemen, 0/6 en geç son ölçümde; yalnız ağırlık 0/6 hemen, 4/6 en geç son ölçümde (son ikisi 256 tur izlendi); PAY 2/6 hemen, 5/6 en geç son ölçümde.
- Yanlış alışkanlık: başlangıçta O'da yanlış olan kararlardan sonda hâlâ yanlış olanlar: ana %41,4, yazılı sonuç %36,8, eski kapalı %43,5. Başta doğru olup doğru kalanlar: %89,1, %64,3, %58,7.

## Hükümler

**Her hüküm ayrıdır; eşikler koşudan önce kilitlendi**

| Soru | Hüküm |
|---|---|
| Uzun eğitimde yetişme | olumsuz |
| Değişmeyen O'da seçici büyüme | BELİRSİZ |
| Gürültülü O'da seçici büyüme | BELİRSİZ |
| Budamanın verimi ve zararsızlığı | olumsuz |
| Silinecek birimi seçmenin üstünlüğü | üstünlük gösterilmedi |
| O'yu koruma (96 eski kayıt) | olumlu |
| O'dan sonra N'yi koruma | olumsuz |
| Eski karar farkını hedeflemenin yararı | olumlu |
| Eski payı bölüşmenin ek yararı | olumsuz |
| Bölüşen payda O'yu koruma | olumlu |

Eğriler: `gelisim_egrisi.svg`, `yasam_egrisi.svg`

## Uzun eğitim

**1024 / 2048 / 4096. turda ortalamalar (altı öğrenci)**

| Kol | N 4 | N 6 | N 7 | N 8 | N yaşam | O 6 | O yaşam | TEST004 6 | TEST001 en düşük |
|---|---|---|---|---|---|---|---|---|---|
| sabit küçük (2 birim) | 64,9 / 67,0 / 68,7 | 62,2 / 64,8 / 65,7 | 60,7 / 62,7 / 63,2 | 58,4 / 60,5 / 60,4 | 105,0 / 108,0 / 111,6 | 82,1 / 81,8 / 80,8 | 127,3 / 127,3 / 127,1 | 100,0 / 100,0 / 100,0 | 64 / 64 |
| TEST006 büyüme kuralı (G) | 71,1 / 75,5 / 79,7 | 69,3 / 71,5 / 75,7 | 67,0 / 69,4 / 72,1 | 64,4 / 65,7 / 67,0 | 115,2 / 120,3 / 123,4 | 83,3 / 83,0 / 84,0 | 127,6 / 126,8 / 127,2 | 100,0 / 100,0 / 99,8 | 64 / 64 |
| baştan büyük (6 birim) | 77,7 / 78,6 / 82,4 | 73,9 / 76,0 / 79,9 | 70,6 / 72,3 / 75,7 | 66,8 / 68,3 / 71,1 | 121,9 / 124,3 / 125,3 | 84,0 / 84,8 / 84,7 | 127,6 / 127,4 / 127,1 | 100,0 / 100,0 / 99,9 | 64 / 64 |
| bütün ağ, 96 eski kayıt | 80,4 / 82,4 / 83,0 | 78,0 / 77,7 / 77,9 | 74,8 / 73,9 / 73,3 | 71,9 / 69,1 / 69,7 | 125,8 / 126,8 / 126,9 | 84,6 / 84,9 / 85,1 | 127,1 / 127,2 / 127,6 | 100,0 / 99,9 / 99,7 | 64 / 64 |

**4096. turda öğrenci başına N 6 ara %**

| Kol | 431-A | 431-B | 719-A | 719-B | 1013-A | 1013-B |
|---|---|---|---|---|---|---|
| sabit küçük (2 birim) | 65,7 | 72,9 | 69,3 | 64,4 | 54,8 | 66,8 |
| TEST006 büyüme kuralı (G) | 72,9 | 83,1 | 76,5 | 80,9 | 64,5 | 76,4 |
| baştan büyük (6 birim) | 78,7 | 84,8 | 83,8 | 81,6 | 69,5 | 81,0 |
| bütün ağ, 96 eski kayıt | 74,3 | 82,6 | 75,6 | 79,9 | 72,9 | 81,8 |

**Hedefe ilk ulaşma (6 ara eğri paneli; karar sayısı = 3 x tur, ilk 1024 tur dahil; ≤: 1024. turda zaten ulaşılmıştı)**

| Kol | %70 | %75 |
|---|---|---|
| sabit küçük (2 birim) | -, 12288, 12288, -, -, ≤3072 | -, -, -, -, -, 6144 |
| TEST006 büyüme kuralı (G) | ≤3072, 3840, ≤3072, 3840, 9216, ≤3072 | 9216, 9216, ≤3072, 9216, -, 3840 |
| baştan büyük (6 birim) | ≤3072, ≤3072, ≤3072, ≤3072, 4608, ≤3072 | ≤3072, ≤3072, ≤3072, 4608, 6144, ≤3072 |
| bütün ağ, 96 eski kayıt | ≤3072, ≤3072, ≤3072, ≤3072, ≤3072, ≤3072 | ≤3072, ≤3072, ≤3072, 3840, 4608, ≤3072 |

## Dönüşlü akış: O 256 > N 1024 > O 1024 > N 1024

**Tarama (A): N 6 ara %, bölüm sonlarında**

| Kol | O1 | N1 | O2 | N2 |
|---|---|---|---|---|
| sabit küçük (2 birim) | 54,5 | 62,1 | - | - |
| TEST006 büyüme kuralı (G) | 54,5 | 67,6 | 60,2 | 73,0 |
| baştan büyük (6 birim) | 54,9 | 73,7 | 61,5 | 76,7 |
| yeni büyüme kuralı (Y) | 54,5 | 69,2 | 60,5 | 76,1 |
| yeni kural, gölgesiz (YS) | 54,5 | 67,9 | - | - |
| yeni kural + budama (YB) | 54,5 | 67,4 | 56,5 | 74,2 |
| yeni kural + rastgele silme (YR) | - | - | - | - |
| bütün ağ, 96 eski kayıt | 55,8 | 78,5 | 69,4 | 76,6 |
| bütün ağ, eski kayıtta yazılı sonuç | 56,6 | 67,0 | 58,4 | 63,6 |
| bütün ağ, eski tekrar kapalı | 55,6 | 63,6 | 54,3 | 57,7 |
| bütün ağ, eski payı bölüşen | 55,6 | 76,2 | 70,4 | 82,6 |

**Tarama (A): O 6 ara %, bölüm sonlarında**

| Kol | O1 | N1 | O2 | N2 |
|---|---|---|---|---|
| sabit küçük (2 birim) | 82,4 | 82,0 | - | - |
| TEST006 büyüme kuralı (G) | 82,4 | 83,0 | 84,9 | 84,3 |
| baştan büyük (6 birim) | 82,8 | 83,9 | 84,7 | 84,4 |
| yeni büyüme kuralı (Y) | 82,4 | 82,8 | 85,6 | 84,9 |
| yeni kural, gölgesiz (YS) | 82,4 | 83,7 | - | - |
| yeni kural + budama (YB) | 82,4 | 83,2 | 83,8 | 82,9 |
| yeni kural + rastgele silme (YR) | - | - | - | - |
| bütün ağ, 96 eski kayıt | 85,1 | 85,4 | 84,0 | 82,9 |
| bütün ağ, eski kayıtta yazılı sonuç | 82,8 | 65,5 | 71,5 | 63,8 |
| bütün ağ, eski tekrar kapalı | 77,7 | 57,4 | 64,0 | 58,4 |
| bütün ağ, eski payı bölüşen | 85,9 | 86,2 | 82,7 | 87,2 |

**Tarama (A): N yaşam turu, bölüm sonlarında**

| Kol | O1 | N1 | O2 | N2 |
|---|---|---|---|---|
| sabit küçük (2 birim) | 79,2 | 106,4 | - | - |
| TEST006 büyüme kuralı (G) | 79,2 | 115,6 | 100,1 | 125,5 |
| baştan büyük (6 birim) | 81,2 | 120,5 | 100,0 | 125,5 |
| yeni büyüme kuralı (Y) | 79,2 | 118,6 | 102,7 | 125,1 |
| yeni kural, gölgesiz (YS) | 79,2 | 115,9 | - | - |
| yeni kural + budama (YB) | 79,2 | 109,7 | 86,5 | 120,1 |
| yeni kural + rastgele silme (YR) | - | - | - | - |
| bütün ağ, 96 eski kayıt | 83,2 | 126,0 | 121,8 | 126,5 |
| bütün ağ, eski kayıtta yazılı sonuç | 81,2 | 119,5 | 93,5 | 109,9 |
| bütün ağ, eski tekrar kapalı | 83,6 | 105,7 | 77,9 | 95,4 |
| bütün ağ, eski payı bölüşen | 80,6 | 124,8 | 122,9 | 127,6 |

**Tarama (A): O yaşam turu, bölüm sonlarında**

| Kol | O1 | N1 | O2 | N2 |
|---|---|---|---|---|
| sabit küçük (2 birim) | 127,1 | 127,4 | - | - |
| TEST006 büyüme kuralı (G) | 127,1 | 127,3 | 127,5 | 127,5 |
| baştan büyük (6 birim) | 127,5 | 126,8 | 127,4 | 127,4 |
| yeni büyüme kuralı (Y) | 127,1 | 127,4 | 127,7 | 127,7 |
| yeni kural, gölgesiz (YS) | 127,1 | 127,5 | - | - |
| yeni kural + budama (YB) | 127,1 | 127,5 | 127,3 | 127,2 |
| yeni kural + rastgele silme (YR) | - | - | - | - |
| bütün ağ, 96 eski kayıt | 127,4 | 127,4 | 127,0 | 127,3 |
| bütün ağ, eski kayıtta yazılı sonuç | 127,5 | 120,6 | 124,7 | 113,9 |
| bütün ağ, eski tekrar kapalı | 126,9 | 95,3 | 115,1 | 90,0 |
| bütün ağ, eski payı bölüşen | 127,7 | 127,4 | 127,7 | 128,0 |

**Tarama (A): TEST001 en düşük /64 ve TEST004 6 ara %**

| Kol | TEST001 (N1, O2, N2) | TEST004 (N1, O2, N2) |
|---|---|---|
| sabit küçük (2 birim) | 64, -, - | 100,0, -, - |
| TEST006 büyüme kuralı (G) | 64, 64, 64 | 100,0, 100,0, 100,0 |
| baştan büyük (6 birim) | 64, 64, 64 | 100,0, 100,0, 99,9 |
| yeni büyüme kuralı (Y) | 64, 64, 64 | 100,0, 100,0, 100,0 |
| yeni kural, gölgesiz (YS) | 64, -, - | 100,0, -, - |
| yeni kural + budama (YB) | 64, 64, 64 | 100,0, 100,0, 100,0 |
| yeni kural + rastgele silme (YR) | 64, 64, 64 | -, -, - |
| bütün ağ, 96 eski kayıt | 64, 64, 64 | 100,0, 100,0, 100,0 |
| bütün ağ, eski kayıtta yazılı sonuç | 64, 56, 59 | 95,5, 94,9, 94,6 |
| bütün ağ, eski tekrar kapalı | 34, 38, 28 | 61,9, 61,3, 59,0 |
| bütün ağ, eski payı bölüşen | 64, 64, 64 | 100,0, 100,0, 100,0 |

**Doğrulama (B): N 6 ara %, bölüm sonlarında**

| Kol | O1 | N1 | O2 | N2 |
|---|---|---|---|---|
| TEST006 büyüme kuralı (G) | 52,9 | 75,6 | 64,4 | 79,9 |
| baştan büyük (6 birim) | 53,3 | 73,5 | 63,3 | 74,3 |
| yeni büyüme kuralı (Y) | 52,9 | 68,0 | 60,4 | 75,2 |
| yeni kural + budama (YB) | 52,9 | 65,6 | 58,6 | 72,4 |
| bütün ağ, 96 eski kayıt | 53,2 | 79,5 | 70,6 | 81,5 |
| bütün ağ, eski payı bölüşen | 53,7 | 76,3 | 72,2 | 85,2 |

**Doğrulama (B): O 6 ara %, bölüm sonlarında**

| Kol | O1 | N1 | O2 | N2 |
|---|---|---|---|---|
| TEST006 büyüme kuralı (G) | 83,0 | 84,3 | 86,1 | 84,8 |
| baştan büyük (6 birim) | 83,1 | 84,2 | 84,8 | 82,4 |
| yeni büyüme kuralı (Y) | 83,0 | 83,6 | 85,4 | 84,4 |
| yeni kural + budama (YB) | 83,0 | 83,2 | 85,0 | 83,7 |
| bütün ağ, 96 eski kayıt | 83,9 | 84,0 | 86,1 | 85,0 |
| bütün ağ, eski payı bölüşen | 83,7 | 85,9 | 86,6 | 87,5 |

**Doğrulama (B): N yaşam turu, bölüm sonlarında**

| Kol | O1 | N1 | O2 | N2 |
|---|---|---|---|---|
| TEST006 büyüme kuralı (G) | 68,1 | 123,4 | 102,1 | 126,5 |
| baştan büyük (6 birim) | 71,2 | 121,5 | 108,3 | 115,0 |
| yeni büyüme kuralı (Y) | 68,1 | 111,6 | 89,0 | 121,9 |
| yeni kural + budama (YB) | 68,1 | 110,3 | 91,0 | 118,3 |
| bütün ağ, 96 eski kayıt | 72,5 | 126,2 | 122,9 | 127,1 |
| bütün ağ, eski payı bölüşen | 69,0 | 126,7 | 123,8 | 127,7 |

**Doğrulama (B): O yaşam turu, bölüm sonlarında**

| Kol | O1 | N1 | O2 | N2 |
|---|---|---|---|---|
| TEST006 büyüme kuralı (G) | 127,5 | 127,8 | 127,7 | 127,9 |
| baştan büyük (6 birim) | 127,6 | 127,9 | 127,9 | 127,5 |
| yeni büyüme kuralı (Y) | 127,5 | 127,9 | 127,9 | 127,9 |
| yeni kural + budama (YB) | 127,5 | 128,0 | 128,0 | 127,9 |
| bütün ağ, 96 eski kayıt | 128,0 | 127,6 | 127,9 | 127,6 |
| bütün ağ, eski payı bölüşen | 127,7 | 128,0 | 128,0 | 128,0 |

**Doğrulama (B): TEST001 en düşük /64 ve TEST004 6 ara %**

| Kol | TEST001 (N1, O2, N2) | TEST004 (N1, O2, N2) |
|---|---|---|
| TEST006 büyüme kuralı (G) | 64, 64, 64 | 100,0, 100,0, 100,0 |
| baştan büyük (6 birim) | 64, 64, 64 | 100,0, 100,0, 100,0 |
| yeni büyüme kuralı (Y) | 64, 63, 63 | 100,0, 100,0, 100,0 |
| yeni kural + budama (YB) | 64, 64, 64 | 100,0, 100,0, 100,0 |
| bütün ağ, 96 eski kayıt | 64, 64, 64 | 100,0, 100,0, 99,9 |
| bütün ağ, eski payı bölüşen | 64, 63, 64 | 100,0, 99,9, 100,0 |

**Yaşam ayrıntısı, A kümesi, ikinci N sonunda N yaşamı (128 bölümde ortalama)**

| Kol | susuzluktan ölen | açlıktan ölen | düşük stokta geçen tur % |
|---|---|---|---|
| TEST006 büyüme kuralı (G) | 3,3 | 0,3 | 0,8 |
| baştan büyük (6 birim) | 2,3 | 1,2 | 0,6 |
| yeni büyüme kuralı (Y) | 4,0 | 0,3 | 0,6 |
| yeni kural + budama (YB) | 6,3 | 5,3 | 1,9 |
| bütün ağ, 96 eski kayıt | 0,8 | 1,0 | 0,5 |
| bütün ağ, eski kayıtta yazılı sonuç | 8,3 | 20,2 | 3,8 |
| bütün ağ, eski tekrar kapalı | 27,3 | 24,8 | 7,7 |
| bütün ağ, eski payı bölüşen | 0,5 | 0,0 | 0,1 |

**Koruma ihlalleri, öğrenci bazında (sınır: 3 puan, 5 tur, 60 karar; HEPSI: 96 eski kayıt, PAY: bölüşen pay)**

| Öğrenci, küme, kol | ihlaller |
|---|---|
| 431-A A HEPSI | N 6 ara, O'dan sonra -9,1 |
| 431-A A PAY | N 6 ara, O'dan sonra -7,9 |
| 431-B A HEPSI | N 6 ara, O'dan sonra -10,4; N yaşamı, O'dan sonra -5,9 |
| 431-B A PAY | N 6 ara, O'dan sonra -6,2 |
| 719-A A HEPSI | N 6 ara, O'dan sonra -10,2 |
| 719-A A PAY | N 6 ara, O'dan sonra -5,9; N yaşamı, O'dan sonra -6,4 |
| 719-B A HEPSI | N 6 ara, O'dan sonra -7,6 |
| 1013-A A HEPSI | N 6 ara, O'dan sonra -7,5; N yaşamı, O'dan sonra -10,0 |
| 1013-B A HEPSI | N 6 ara, O'dan sonra -9,9 |
| 1013-B A PAY | N 6 ara, O'dan sonra -9,9 |
| 431-B B HEPSI | N 6 ara, O'dan sonra -12,0 |
| 431-B B PAY | N 6 ara, O'dan sonra -10,0; N yaşamı, O'dan sonra -5,5 |
| 719-A B HEPSI | N 6 ara, O'dan sonra -24,2; N yaşamı, O'dan sonra -12,9 |
| 719-A B PAY | N 6 ara, O'dan sonra -4,1 |
| 719-B B HEPSI | N yaşamı, O'dan sonra -6,2 |
| 1013-A B HEPSI | N 6 ara, O'dan sonra -5,0 |
| 1013-A B PAY | N 6 ara, O'dan sonra -3,7; N yaşamı, O'dan sonra -7,3 |
| 1013-B B HEPSI | N 6 ara, O'dan sonra -7,9 |
| 1013-B B PAY | N 6 ara, O'dan sonra -3,8 |

**N'ye ikinci geçişte eski düzeyin 3 puan altına dönene kadar yaşanan tur (0: güncellemesiz; -: dönülmedi)**

| Durum | Öğrenciler |
|---|---|
| banka açık (A) | -, 256, -, 256, 256, - |
| banka açık (B) | 0, -, -, 0, 64, 1024 |
| banka boş, 256 tur (A) | -, -, -, -, -, - |
| yalnız ağırlık dosyası, 256 tur (A) | 256, 128, -, 128, 128, - |
| bölüşen pay (A) | 256, 256, 512, 0, 0, - |
| bölüşen pay (B) | 0, 256, 256, 0, 64, 512 |

## Büyüme ve budama

**Birim açılma turları (öğrenci sırası: 431-A, 431-B, 719-A, 719-B, 1013-A, 1013-B)**

| Çevre | Kol | A | B |
|---|---|---|---|
| değişmeyen O | TEST006 büyüme kuralı (G) | 352; -; 880; -; 832; - | -; -; -; -; -; - |
| değişmeyen O | yeni büyüme kuralı (Y) | -; -; -; -; -; - | -; -; -; -; -; - |
| gürültülü O | TEST006 büyüme kuralı (G) | 160,272; 160,384; 160,480; 208,384; 192,400; 432 | 176,288; 208,288; 224,416; 224,368; 272,480; 224,288 |
| gürültülü O | yeni büyüme kuralı (Y) | 816; -; -; 256; -; - | 672; 720; -; -; -; - |

**YB'nin birim günlüğü**

| Öğrenci | olaylar (tur: olay birim) |
|---|---|
| 431-A A | 400: açıldı 2+3; 2016: açıldı 4+5 |
| 431-B A | 400: açıldı 2+3; 944: açıldı 4+5; 1344: çıkarıldı 3; 1472: çıkarıldı 5; 1600: çıkarıldı 4; 2048: açıldı 6+7; 2304: çıkarıldı 6; 2672: geri alındı 5 |
| 719-A A | 432: açıldı 2+3; 784: açıldı 4+5; 1536: çıkarıldı 2 |
| 719-B A | 400: açıldı 2+3; 752: açıldı 4+5; 1472: çıkarıldı 4; 1856: çıkarıldı 5; 2208: geri alındı 5; 2640: geri alındı 4 |
| 1013-A A | 416: açıldı 2+3; 768: açıldı 4+5; 1216: çıkarıldı 2; 1728: çıkarıldı 5; 2176: çıkarıldı 3; 2464: geri alındı 3; 2528: açıldı 6+7 |
| 1013-B A | 432: açıldı 2+3; 1456: açıldı 4+5; 1728: çıkarıldı 5; 1856: çıkarıldı 2; 1984: çıkarıldı 4; 2448: açıldı 6+7; 2560: geri alındı 5 |
| 431-A B | 464: açıldı 2+3; 1168: açıldı 4+5; 1664: çıkarıldı 4; 1920: geri alındı 4; 2304: çıkarıldı 4 |
| 431-B B | 512: açıldı 2+3; 864: açıldı 4+5; 1216: çıkarıldı 2; 1536: çıkarıldı 4; 1872: geri alındı 2; 2176: çıkarıldı 5; 2304: çıkarıldı 2; 2832: geri alındı 5 |
| 719-A B | 416: açıldı 2+3; 896: açıldı 4+5; 1536: çıkarıldı 3; 1664: çıkarıldı 4; 1792: çıkarıldı 5; 2464: açıldı 6+7; 3280: geri alındı 4 |
| 719-B B | 480: açıldı 2+3; 832: açıldı 4+5; 1152: çıkarıldı 5; 1344: çıkarıldı 4; 1600: çıkarıldı 3; 2160: açıldı 6+7; 2432: çıkarıldı 6; 2816: açıldı 8+9; 3200: çıkarıldı 9; 3200: arşivden kalıcı silindi 6 |
| 1013-A B | 448: açıldı 2+3; 800: açıldı 4+5; 1472: çıkarıldı 2; 1664: çıkarıldı 5; 1792: çıkarıldı 3; 2368: çıkarıldı 4; 2480: geri alındı 4; 2960: açıldı 6+7 |
| 1013-B B | 448: açıldı 2+3; 800: açıldı 4+5; 1088: çıkarıldı 4; 1536: çıkarıldı 5; 2480: açıldı 6+7 |

**YB'nin sonda kalan birimleri: neden açıldı, kesilince ne kaybolur (puan; TEST001'de değişen karar)**

| Öğrenci | birim | açan işaret | N 6 ara | O 6 ara | TEST001 |
|---|---|---|---|---|---|
| 431-A A | 2 | hata 0.95, düzensizlik 5.9, gölge kanıtı 1.9 | +9,3 | +2,1 | 0 |
| 431-A A | 3 | hata 0.95, düzensizlik 5.9, gölge kanıtı 1.9 | +14,6 | +5,3 | 0 |
| 431-A A | 4 | hata 0.90, düzensizlik 3.6, gölge kanıtı 0.8 | +0,4 | +2,3 | 0 |
| 431-A A | 5 | hata 0.90, düzensizlik 3.6, gölge kanıtı 0.8 | +2,4 | -0,8 | 0 |
| 431-B A | 2 | hata 0.95, düzensizlik 5.5, gölge kanıtı 1.6 | +10,5 | +1,0 | 0 |
| 431-B A | 5 | hata 1.03, düzensizlik 2.3, gölge kanıtı 0.7 | +1,3 | +0,5 | 0 |
| 431-B A | 7 | hata 0.91, düzensizlik 2.4, gölge kanıtı 0.9 | +2,4 | +2,5 | 0 |
| 719-A A | 3 | hata 0.91, düzensizlik 4.1, gölge kanıtı 2.4 | +6,2 | +2,3 | 0 |
| 719-A A | 4 | hata 1.12, düzensizlik 3.8, gölge kanıtı 1.0 | +9,5 | +3,7 | 0 |
| 719-A A | 5 | hata 1.12, düzensizlik 3.8, gölge kanıtı 1.0 | -0,5 | +0,6 | 0 |
| 719-B A | 2 | hata 0.92, düzensizlik 3.7, gölge kanıtı 2.8 | +1,8 | -2,1 | 0 |
| 719-B A | 3 | hata 0.92, düzensizlik 3.7, gölge kanıtı 2.8 | +16,2 | -2,7 | 0 |
| 719-B A | 4 | hata 1.17, düzensizlik 6.2, gölge kanıtı 1.3 | +0,4 | -2,7 | 0 |
| 719-B A | 5 | hata 1.17, düzensizlik 6.2, gölge kanıtı 1.3 | +5,3 | -0,1 | 0 |
| 1013-A A | 3 | hata 0.91, düzensizlik 5.1, gölge kanıtı 1.7 | +0,9 | +0,1 | 0 |
| 1013-A A | 4 | hata 1.10, düzensizlik 2.0, gölge kanıtı 1.7 | -0,1 | -0,3 | 0 |
| 1013-A A | 6 | hata 1.14, düzensizlik 2.9, gölge kanıtı 1.1 | -0,1 | +0,7 | 0 |
| 1013-A A | 7 | hata 1.14, düzensizlik 2.9, gölge kanıtı 1.1 | +0,8 | -0,6 | 0 |
| 1013-B A | 3 | hata 0.95, düzensizlik 6.3, gölge kanıtı 2.3 | +13,2 | +4,0 | 0 |
| 1013-B A | 5 | hata 1.00, düzensizlik 2.6, gölge kanıtı 0.8 | +6,2 | -2,1 | 0 |
| 1013-B A | 6 | hata 0.95, düzensizlik 5.4, gölge kanıtı 0.9 | +2,8 | +0,4 | 0 |
| 1013-B A | 7 | hata 0.95, düzensizlik 5.4, gölge kanıtı 0.9 | +0,9 | +1,9 | 0 |
| 431-A B | 2 | hata 1.03, düzensizlik 2.7, gölge kanıtı 1.4 | -1,8 | -1,2 | 0 |
| 431-A B | 3 | hata 1.03, düzensizlik 2.7, gölge kanıtı 1.4 | -0,5 | -0,8 | 3 |
| 431-A B | 5 | hata 1.02, düzensizlik 2.3, gölge kanıtı 1.3 | +1,2 | +1,3 | 0 |
| 431-B B | 3 | hata 0.92, düzensizlik 10.0, gölge kanıtı 0.9 | +17,2 | -1,1 | 0 |
| 431-B B | 5 | hata 0.97, düzensizlik 2.9, gölge kanıtı 1.7 | +6,3 | +2,1 | 0 |
| 719-A B | 2 | hata 0.96, düzensizlik 2.7, gölge kanıtı 2.0 | +11,9 | +13,1 | 0 |
| 719-A B | 4 | hata 1.11, düzensizlik 2.8, gölge kanıtı 0.9 | -0,5 | -0,1 | 0 |
| 719-A B | 6 | hata 0.95, düzensizlik 9.5, gölge kanıtı 2.0 | +0,7 | +2,8 | 0 |
| 719-A B | 7 | hata 0.95, düzensizlik 9.5, gölge kanıtı 2.0 | +4,0 | +0,5 | 0 |
| 719-B B | 2 | hata 0.92, düzensizlik 6.0, gölge kanıtı 1.9 | +7,3 | +2,5 | 0 |
| 719-B B | 7 | hata 0.90, düzensizlik 2.0, gölge kanıtı 2.3 | +11,6 | +3,9 | 0 |
| 719-B B | 8 | hata 1.21, düzensizlik 6.5, gölge kanıtı 1.0 | -0,5 | -0,6 | 0 |
| 1013-A B | 4 | hata 1.08, düzensizlik 3.4, gölge kanıtı 0.9 | +4,2 | +0,7 | 0 |
| 1013-A B | 6 | hata 1.10, düzensizlik 2.3, gölge kanıtı 0.7 | +0,7 | -0,1 | 0 |
| 1013-A B | 7 | hata 1.10, düzensizlik 2.3, gölge kanıtı 0.7 | +2,2 | +0,5 | 0 |
| 1013-B B | 2 | hata 0.90, düzensizlik 6.2, gölge kanıtı 0.8 | +15,5 | +6,7 | 0 |
| 1013-B B | 3 | hata 0.90, düzensizlik 6.2, gölge kanıtı 0.8 | +12,3 | -1,9 | 0 |
| 1013-B B | 6 | hata 0.98, düzensizlik 6.2, gölge kanıtı 1.5 | +0,7 | +1,0 | 0 |
| 1013-B B | 7 | hata 0.98, düzensizlik 6.2, gölge kanıtı 1.5 | +5,6 | +0,1 | 0 |

Bütün kolların bütün birimleri için aynı bilgi: `tablolar/birim_katkisi.csv`; bütün açılma, gölge, silme ve geri alma olayları: `tablolar/birim_gunlugu.csv` ve `gunluk/`.

Baştan büyük ağ değişmeyen O'da budamayla yaşayınca: silinen birim 3, 4, 4, 4, 3, 4; O 6 ara %81,9, budamasız eş %82,9.

**Maliyet, dönüşlü akış, A kümesi (3328 tur ortalaması)**

| Kol | sondaki öğrenen sayı | etkin birim x tur | eğitim dizisi | gölge dizisi | denetim dizisi | yedek sayı (en çok) | geçici sayı | işlemci sn |
|---|---|---|---|---|---|---|---|---|
| TEST006 büyüme kuralı (G) | 582 | 18651 | 249600 | 0 | 0 | 0 | 9906 | 17,3 |
| baştan büyük (6 birim) | 582 | 19968 | 249600 | 0 | 0 | 0 | 9906 | 17,1 |
| yeni büyüme kuralı (Y) | 582 | 16677 | 249600 | 25000 | 0 | 0 | 9906 | 22,3 |
| yeni kural + budama (YB) | 550 | 15072 | 249600 | 28392 | 90816 | 1051 | 10456 | 25,7 |
| bütün ağ, 96 eski kayıt | 9780 | 6656 | 249600 | 0 | 0 | 0 | 37500 | 22,7 |
| bütün ağ, eski kayıtta yazılı sonuç | 9780 | 6656 | 249600 | 0 | 0 | 0 | 37500 | 22,1 |
| bütün ağ, eski tekrar kapalı | 9780 | 6656 | 249600 | 0 | 0 | 0 | 37500 | 21,2 |
| bütün ağ, eski payı bölüşen | 9780 | 6656 | 249600 | 0 | 7166 | 0 | 37500 | 23,1 |

## Kaynak ve devam

İlk 1024 turun yeniden kurulması: 6 öğrencide 18 kol denendi, 18'i kabul edildi (bütün kararlar aynı, ağırlık farkı en çok 1e-12); bayt bayt aynı olan 18.

## Yenilik notu

- **Mevcut yöntemin uygulaması:** GRU, sıfır çıkışla genişleme (Net2Net ailesi; Yoon ve ark. DEN, 1708.01547), eski çıktıya bağlı tekrar (dark experience replay, 2004.07211), Yd satırlarında grup küçültme (group lasso), rezervuar benzeri yer değiştirme.
- **Yeni bileşim:** arşive alınan birimin karar vermeden izlenip aynı kimlikle dönmesi; küçültme baskısının yalnız kararların %6'sından azını taşıyan birime uygulanması; eski payın bir bölümünün, olumlu sonuç almış yeni turların o anki karar farkına ayrılması.
- **Bu projeye özgü olabilecek kural:** büyüme tetiği U = (gᵀ(XᵀX)⁺g / s² - k) / √(2k). X, bir turda her gözlenen bağlamdan kaç karar verildiği (ortalanmış); g = Xᵀ(y - ȳ); y, turun tek gecikmiş sonucu; k serbestlik. Birim ancak ortalama hata ≥ 0,9 ve U ≥ 2 iken aday olur. Gerekçe: ödül gürültüsü her bağlamda hatayı eşit yükseltir (U ≈ 0), öğrenilmemiş ilişki bağlamlar arasında sistemli fark bırakır (U > 0).
- En yakın alternatifler: TEST006'nın birikimli hata eşiği (CUSUM) ve DEN'in kayıp eşiği; ikisi de gürültü ile yetersizliği ayırmaz. Ayıran deney bu koşudadır: aynı O çevresinde yalnız ödül gürültüsü yükseltilir. İstatistiğin kendisi klasik bir varyans çözümlemesidir; yeni olan, onu tek gecikmiş sonuçla kapasite kararına bağlamaktır.
- Literatür taranmadı, yalnız talimattaki üç okuma dikkate alındı. Öncelik iddiası yoktur.

## Sınırlar

- Üç bağımsız eğitim kökeni vardır; dünya, başlangıç ve sıra tekrarları yeni köken değildir. Aralıklar altı öğrenci arasındaki değişkenlikten hesaplanır ve geniştir. Uzun eğitim yalnız bir akışta ölçüldü; doğrulama kümesi yoktur.
- Tek öğrencinin sonucu oynaktır: yuvarlama düzeyindeki fark bile 6 ara sonucunu 10 puan değiştirebilir.
- G ile baştan büyük ağ 1024. turdan sonra aynı boydadır. Aralarındaki fark mimari değil eğitim tarihçesidir.
- Bağlam düzensizliği ölçüsü elle seçilmiş bağlamlara (ihtiyaç ve zemin işareti) dayanır. Yeni ilişki bu işaretlerle ilgisizse ölçü onu göremez. Eşikler de elle kondu; ağın bulduğu kurallar değildir.
- Gölge aday aynı eylemin gözlenmiş sonucunu öngörür; seçilmeyen kapının ne vereceğini bilmez. Tasarım ağlarında gölgenin ek yararı görülmedi (YS ile karşılaştırın).
- Budamanın küçültme baskısı YB'yi yalnız silmede değil öğrenmede de Y'den ayırır. Birimler O ve N'de ortak kullanıldığı için tek birimin değeri ötekilere bağlıdır.
- Eski pay, öğrencinin başlangıçtaki yanlış tercihlerini de korur; 'yanlış kalan' payı bunu gösterir. PAY kolunda korunan yeni tercihlerin bir bölümü henüz öğrenilmekteyken yazılmıştır.
- Yaşam 128 turda kesilir; iyi politikaların farkı bu tavanda sıkışır. N çevresi yapaydır.
- Qwen bu testte hiç çağrılmadı; projedeki donmuş amigdala rolü duruyor.

Hiçbir ağırlık Dibekgöz'e veya ana öğrenciye aktarılmadı.

Süre 1979 sn (yalnız son oturum). Aşama başına en yüksek bellek 202 MB. Python 3.13, NumPy 2.4.6.

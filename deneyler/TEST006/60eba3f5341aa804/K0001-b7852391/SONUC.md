# QHM TEST006 raporu

Deney `60eba3f5341aa804` · Koşu `K0001-b7852391`

Kaynaklar: TEST001 `72faff340e7c14cd/K0001-d210f85a`, TEST002 `58edbad9bb9584b1/K0001-e50fe246`, TEST004 `47f6b905463d900c/K0001-8637a4e9`, TEST005 `e9a9cfa45739e923/K0001-3293dc20`.

## 1. Ajan hangi deneyimlerini saklayacağını kendi sonraki sonuçlarından öğrenebildi mi?

- **Hüküm: olumsuz.** Öğrenen seçici (M) yeni çevrede 6 arada %78,2; aynı kapasitedeki en iyi rakip P sabit kural 64 ile farkı taramada -2,8, doğrulamada -2,4 puan. Ölçüt en az 5 puandı.
- Ne işe yaradı: 64 kayıtlık bankada en yüksek ortalama %80,9 ile P sabit kural 64. M'nin seçici öğrenmesi kapalı eşinden (M0) farkı taramada +2,7, doğrulamada -1,0 puan; rezervuardan (R) farkı +13,3 ve +10,4.
- Hangi kontrol ayırdı (Z1, altı öğrenci): aynı turu 16 kez sunmak (R1) tek sunuma göre +0,6 puan; farklı eski turları sunmak (FIFO - R0) +1,9 puan; bankayı 1024 tura çıkarmak (TAM - FIFO) +4,5 puan. Tekrar miktarı, geçmiş çeşitliliği ve kapasite böyle ayrıldı.
- Bedeli: 64 tur yeri, 1024 güncelleme ve 16.384 yeni tur sunumu bütün ana kollarda aynı. Seçici 10 özellik ağırlığı ve bir basınç sayısı öğrenir; eğitim süresi FIFO'da 7,0, M'de 7,7 işlemci saniyesi.
- Unutma basıncı koşu sonunda üst sınıra (8) dayandı (ortalama 8,0): öğrenilen seçici, pratikte çok sunulmuş kaydı çıkaran basit bir kurala yaklaştı.

## 2. Yeni bağlantı yararlı mıydı ve ağ zamanını kendi sinyalinden belirleyebildi mi?

- **Hüküm: ağın kendi açtığı bağlantı olumlu; bağlantı gereksinimi olumlu; zamanlamanın ek değeri: ek değer gösterilmedi.** Yalnız 194 sayı öğrenen küçük yol %61,2, kendi sinyaliyle açılan (G) %68,0, baştan açık eş %71,9, rastgele zamanda açılan %66,2.
- Ne işe yaradı: G'nin küçük sabitten farkı taramada +5,9, doğrulamada +8,5 puan. Açılan birimler kesilince doğruluk %59,1 olur; geri takılınca kararlar birebir döner.
- Hangi kontrol ayırdı: G - baştan açık -4,3 ve -3,3 puan; G - rastgele zaman +0,4 ve +4,6 puan (tarama, doğrulama). Değişmeyen eski çevrede gereksiz bağlantı açılan ağ: 3/6.
- Bedeli: etkin birim x tur ortalaması G 5278, baştan açık 6144, küçük 2048. Öğrenen sayı 194'ten en çok 582'ye çıkar; bütün ağ güncellemesi (9780 sayı) aynı deneyimle %77,8 verdi. Tetik eşiği elle konmuştur.

## 3. Yeni çevreyi öğrenirken önceki yaşam becerilerini koruyabildi mi?

- **Hüküm: olumlu (yeni çevrede kazanç olumlu, eskiye dönüşte koruma olumlu).** Sabit eski payla N'de 6 ara önce %53,5, sonra %77,8; yaşam önce 74,9, sonra 126,0 tur. O'ya dönüldüğünde, hiç güncelleme yapılmadan 6 ara önce %81,2, sonra %83,7; yaşam önce 127,2, sonra 127,1 tur.
- Ne işe yaradı: eski turlarda gürültülü sonucu değil, öğrencinin kendi eski karar farkını hedef almak. Aynı kayıtlar ve aynı sunumla yazılı sonucu hedef alan eş (SONUC) O'da %66,3 verdi.
- Hangi kontrol ayırdı: eski tekrar kapalıyken O 6 ara %56,7 ve TEST001 görevi en düşük 27/64; öğrenen tek banka (KARMA) O'da %61,6, en düşük 11/64. Sabit payda TEST001 en düşük 64/64.
- Dönüşte başlangıç düzeyine (en çok 3 puan altı) ek deneyim istemeden ulaşan öğrenci: banka açık 18/18, banka silinmiş 6/6, yalnız ağırlık dosyasından açılmış 6/6. O'da 256 tur yaşayınca N 6 ara %77,8 iken %74,5 oldu (yeni beceriyi koruma hükmü: BELİRSİZ).
- 7-8 araya aktarım hükmü (N): olumlu. Öğrenci bazında ölçüt ihlali: yok.
- Bedeli: 96 kayıtlık ayrı eski pay ve her güncellemede 8 eski sunum. TEST004 görevinin 6 arası: başta %100,0, sonda %100,0.

## 4. Donmuş Qwen'in olay sinyali anı seçimini iyileştirip öğrenmeyi hızlandırdı mı?

- **Hüküm: olumsuz.** İlk 512 turun eğri alanında gerçek tepkinin (Q) farkı: rastgele olay koduna (K) göre taramada +0,2, doğrulamada -1,3 puan; basit sonuç özelliklerine (S) göre +0,3 ve -0,2. Ölçüt ikisinde de en az 3 puandı.
- Ne işe yaradı: Qwen kapalı seçiciye (M) göre fark -0,1 ve +0,1 puan. Eğri alanları: M %63,3, Q %63,3, K %63,6, S %63,1.
- Hangi kontrol ayırdı: Q'nun, satırları karışık tabloya (QK) farkı 0,0, olay bağı kopuk tabloya (QZ) farkı +0,6 puan; tutarlı bir ayrılma yok. Aynı anı kararları sabitlenip Qwen kapatılınca öğrencinin kararları ve ağırlıkları birebir aynı kaldı: Qwen yalnız yazma seçimine dokunuyor.
- Bedeli: bu koşuda model yüklenmedi, 24 satırlık sabit tablo okundu. Son 6 ara: Q %78,7, K %77,7, S %80,4; yaşam 125,7, 126,3, 126,5 tur.

## Dibekgöz için

- Yalnız kopyada sınanacak en küçük yöntem: yeni deneyim öğrenilirken 96 eski turu, öğrencinin kendi eski karar farkına bağlayarak küçük ve sabit bir payla tekrar etmek. Denetimi de aynı deneyde koşulmalı: aynı kayıtlar, yazılı sonuç hedefiyle.
- Dibekgöz'de işe yarayacağı gösterilmedi. Hiçbir ağırlık aktarılmadı, hiçbir aday ana öğrenciye terfi ettirilmedi.

## Hükümler

**Her hüküm ayrıdır. Tarama ve doğrulama kümelerinin ikisi de geçerse olumlu, ikisi de geçmezse olumsuz, yalnız biri geçerse BELİRSİZ**

| Ölçüm | Hüküm |
|---|---|
| I. Anı seçimi (M) | olumsuz |
| II. Kendi sinyaliyle bağlantı (G) | olumlu |
| II. Bağlantı gereksinimi | olumlu |
| II. Zamanlamanın ek değeri | ek değer gösterilmedi |
| II. Daha az bağlantıyla aynı başarı | olumsuz |
| III. Uyum ve koruma | olumlu |
| III. Yeni beceri, O'ya dönüşten sonra | BELİRSİZ |
| III. 7-8 araya aktarım | olumlu |
| IV. Qwen'in anı seçimine katkısı | olumsuz |

Eğriler: `gelisim_egrisi.svg`, `donus_egrisi.svg`, `yasam_egrisi.svg`

## Bütün kollar

**Tarama (S1/Y1 başlangıcı, iki sıra): ortalama doğruluk % ve yaşam turu; TEST001 en düşük /64**

| Kol | N 4 | N 6 | N 7 | N 8 | N yaşam | O 6 | O yaşam | TEST004 6 | TEST001 | öğrenci |
|---|---|---|---|---|---|---|---|---|---|---|
| donmuş TEST005 C | 56,1 | 54,3 | 53,7 | 52,8 | 78,9 | 80,9 | 127,0 | 100,0 | 64 | 12 |
| R0 belleksiz, tek sunum | 78,5 | 76,0 | 73,9 | 71,0 | 124,8 | 84,8 | 127,3 | 100,0 | 64 | 12 |
| R1 yalnız mevcut tur, 16 sunum | 78,5 | 76,6 | 74,4 | 71,4 | 123,9 | 84,9 | 127,8 | 100,0 | 64 | 6 |
| FIFO son 64 tur | 80,9 | 77,7 | 74,0 | 70,2 | 125,6 | 83,8 | 126,8 | 100,0 | 64 | 12 |
| R rezervuar 64 | 67,3 | 64,7 | 62,6 | 61,4 | 111,0 | 76,4 | 125,7 | 99,8 | 64 | 12 |
| P sabit kural 64 | 84,3 | 80,7 | 77,7 | 74,3 | 127,2 | 84,4 | 127,4 | 100,0 | 64 | 12 |
| M öğrenen seçici 64 | 81,0 | 77,9 | 75,0 | 72,3 | 125,2 | 84,8 | 127,3 | 100,0 | 64 | 12 |
| M0 seçici öğrenmesi kapalı | 77,4 | 75,2 | 72,1 | 69,0 | 126,0 | 82,4 | 127,2 | 100,0 | 64 | 12 |
| Tam banka 1024 | 86,4 | 82,5 | 79,6 | 76,1 | 127,7 | 82,6 | 127,3 | 100,0 | 64 | 6 |
| sabit küçük, 194 sayı | 63,9 | 61,6 | 59,9 | 57,9 | 105,4 | 82,3 | 127,0 | 100,0 | 64 | 12 |
| 4 ek birim baştan açık | 75,3 | 71,7 | 69,0 | 65,8 | 119,5 | 83,5 | 127,4 | 100,0 | 64 | 12 |
| G kendi sinyaliyle açılan | 69,8 | 67,4 | 65,4 | 63,2 | 114,9 | 83,1 | 127,2 | 100,0 | 64 | 12 |
| aynı sayıda, rastgele zamanda | 69,8 | 67,0 | 65,1 | 62,8 | 112,8 | 82,9 | 127,5 | 100,0 | 64 | 12 |
| eski tekrar kapalı | 68,3 | 64,8 | 62,4 | 60,4 | 115,1 | 57,6 | 89,5 | 65,6 | 34 | 12 |
| öğrenen saklama, tek banka | 70,8 | 66,6 | 64,7 | 62,2 | 119,3 | 63,4 | 101,1 | 78,1 | 44 | 12 |
| rastgele saklama, tek banka | 69,5 | 65,4 | 62,3 | 59,3 | 115,6 | 67,7 | 118,6 | 81,0 | 57 | 6 |
| sabit pay, yazılı sonuç hedefli | 73,2 | 66,2 | 63,0 | 62,0 | 116,3 | 66,3 | 113,5 | 97,7 | 60 | 6 |
| Q gerçek Qwen tepkisi | 83,5 | 79,1 | 75,5 | 71,9 | 126,2 | 83,4 | 127,4 | 100,0 | 64 | 12 |
| QK satırları karışık | 82,6 | 79,1 | 75,5 | 72,2 | 126,3 | 85,1 | 127,5 | 100,0 | 64 | 6 |
| QZ turdan tura kopuk | 81,3 | 80,2 | 78,1 | 75,0 | 126,4 | 84,6 | 127,5 | 100,0 | 64 | 6 |
| K rastgele olay kodu | 80,0 | 76,9 | 73,6 | 70,4 | 126,5 | 84,4 | 127,2 | 100,0 | 64 | 12 |
| S basit sonuç özellikleri | 82,7 | 79,2 | 75,5 | 71,8 | 126,1 | 83,8 | 127,0 | 100,0 | 64 | 12 |

**Doğrulama (S2/Y2 başlangıcı, üçüncü sıra): ortalama doğruluk % ve yaşam turu; TEST001 en düşük /64**

| Kol | N 4 | N 6 | N 7 | N 8 | N yaşam | O 6 | O yaşam | TEST004 6 | TEST001 | öğrenci |
|---|---|---|---|---|---|---|---|---|---|---|
| donmuş TEST005 C | 53,1 | 52,0 | 51,5 | 51,2 | 66,7 | 81,7 | 127,6 | 100,0 | 64 | 6 |
| FIFO son 64 tur | 83,4 | 78,2 | 74,7 | 70,9 | 127,0 | 83,4 | 127,6 | 100,0 | 64 | 6 |
| R rezervuar 64 | 70,6 | 68,4 | 66,3 | 63,5 | 120,3 | 77,8 | 127,3 | 99,9 | 64 | 6 |
| P sabit kural 64 | 86,3 | 81,2 | 76,5 | 72,4 | 127,4 | 83,7 | 127,7 | 99,9 | 64 | 6 |
| M öğrenen seçici 64 | 82,3 | 78,8 | 75,0 | 70,7 | 127,1 | 83,1 | 127,3 | 100,0 | 64 | 6 |
| M0 seçici öğrenmesi kapalı | 83,1 | 79,8 | 76,1 | 71,5 | 127,3 | 82,7 | 127,7 | 99,9 | 64 | 6 |
| sabit küçük, 194 sayı | 62,7 | 60,6 | 58,7 | 57,2 | 97,1 | 82,2 | 127,8 | 100,0 | 64 | 6 |
| 4 ek birim baştan açık | 77,0 | 72,4 | 68,3 | 64,5 | 122,8 | 83,1 | 127,6 | 100,0 | 64 | 6 |
| G kendi sinyaliyle açılan | 68,6 | 69,1 | 66,1 | 64,2 | 119,7 | 83,3 | 127,8 | 100,0 | 64 | 6 |
| aynı sayıda, rastgele zamanda | 67,4 | 64,5 | 62,0 | 59,4 | 106,2 | 83,3 | 127,5 | 100,0 | 64 | 6 |
| eski tekrar kapalı | 69,8 | 65,5 | 61,5 | 58,3 | 114,0 | 55,0 | 76,8 | 67,2 | 27 | 6 |
| öğrenen saklama, tek banka | 67,2 | 65,1 | 62,8 | 60,0 | 112,5 | 58,1 | 85,4 | 69,5 | 11 | 6 |
| Q gerçek Qwen tepkisi | 81,0 | 77,8 | 73,2 | 68,8 | 124,7 | 82,9 | 127,7 | 99,9 | 63 | 6 |
| K rastgele olay kodu | 84,2 | 79,2 | 75,3 | 71,0 | 126,0 | 83,9 | 127,7 | 100,0 | 64 | 6 |
| S basit sonuç özellikleri | 83,8 | 82,7 | 78,9 | 74,9 | 127,2 | 84,8 | 127,9 | 100,0 | 64 | 6 |

**Yeni çevre, 6 ara %: köken başına (tarama / doğrulama)**

| Kol | 431 | 719 | 1013 |
|---|---|---|---|
| donmuş TEST005 C | 51,5 / 52,7 | 59,7 / 50,5 | 51,8 / 52,8 |
| R0 belleksiz, tek sunum | 76,4 / - | 76,5 / - | 75,1 / - |
| R1 yalnız mevcut tur, 16 sunum | 78,0 / - | 75,0 / - | 76,8 / - |
| FIFO son 64 tur | 81,2 / 77,4 | 77,5 / 79,8 | 74,3 / 77,4 |
| R rezervuar 64 | 67,7 / 71,9 | 64,0 / 69,7 | 62,2 / 63,7 |
| P sabit kural 64 | 82,7 / 78,9 | 81,4 / 81,7 | 78,0 / 82,9 |
| M öğrenen seçici 64 | 82,0 / 79,2 | 77,9 / 78,2 | 73,9 / 79,0 |
| M0 seçici öğrenmesi kapalı | 73,4 / 78,7 | 79,9 / 84,3 | 72,3 / 76,6 |
| Tam banka 1024 | 83,0 / - | 82,4 / - | 82,2 / - |
| sabit küçük, 194 sayı | 61,2 / 63,9 | 63,5 / 58,9 | 60,1 / 58,9 |
| 4 ek birim baştan açık | 72,4 / 73,2 | 74,1 / 70,4 | 68,6 / 73,6 |
| G kendi sinyaliyle açılan | 68,2 / 71,3 | 69,7 / 68,6 | 64,4 / 67,3 |
| aynı sayıda, rastgele zamanda | 64,3 / 69,6 | 69,8 / 60,5 | 67,0 / 63,4 |
| eski tekrar kapalı | 66,1 / 63,5 | 62,3 / 69,3 | 65,9 / 63,6 |
| öğrenen saklama, tek banka | 67,1 / 64,6 | 63,4 / 64,9 | 69,2 / 65,7 |
| rastgele saklama, tek banka | 70,8 / - | 64,2 / - | 61,4 / - |
| sabit pay, yazılı sonuç hedefli | 62,6 / - | 68,9 / - | 67,2 / - |
| Q gerçek Qwen tepkisi | 81,7 / 84,2 | 77,2 / 79,4 | 78,4 / 69,9 |
| QK satırları karışık | 77,2 / - | 77,8 / - | 82,1 / - |
| QZ turdan tura kopuk | 78,4 / - | 80,0 / - | 82,3 / - |
| K rastgele olay kodu | 78,5 / 74,4 | 77,9 / 81,4 | 74,5 / 81,7 |
| S basit sonuç özellikleri | 81,4 / 76,9 | 79,3 / 89,0 | 77,1 / 82,2 |

**Eşlenmiş farklar, %95 aralık (yalnız önek veya bölüm seçimi) ve farkın artı olduğu köken sayısı**

| Kıyas | Ölçü | Tarama | Doğrulama |
|---|---|---|---|
| M - FIFO | 6 ara puan | +0,3 [-0,1; 0,7] · 2/3 köken | +0,6 [0,1; 1,2] · 2/3 köken |
| M - FIFO | yaşam turu | -0,3 [-1,4; 0,7] · 1/3 köken | +0,1 [-0,8; 1,0] · 2/3 köken |
| M - M0 | 6 ara puan | +2,7 [2,3; 3,2] · 2/3 köken | -1,0 [-1,6; -0,4] · 2/3 köken |
| M - M0 | yaşam turu | -0,8 [-1,9; 0,4] · 1/3 köken | -0,2 [-1,0; 0,7] · 1/3 köken |
| M - P | 6 ara puan | -2,8 [-3,1; -2,4] · 0/3 köken | -2,4 [-2,9; -1,8] · 1/3 köken |
| M - P | yaşam turu | -1,9 [-2,8; -1,1] · 1/3 köken | -0,3 [-1,1; 0,5] · 2/3 köken |
| M - R | 6 ara puan | +13,3 [12,8; 13,8] · 3/3 köken | +10,4 [9,6; 11,1] · 3/3 köken |
| M - R | yaşam turu | +14,2 [12,3; 16,3] · 3/3 köken | +6,8 [4,7; 9,0] · 3/3 köken |
| BASTAN - KUCUK | 6 ara puan | +10,1 [9,7; 10,5] · 3/3 köken | +11,8 [11,3; 12,3] · 3/3 köken |
| BASTAN - KUCUK | yaşam turu | +14,1 [11,6; 16,7] · 3/3 köken | +25,8 [22,0; 29,4] · 3/3 köken |
| FIFO - G | 6 ara puan | +10,2 [9,8; 10,6] · 3/3 köken | +9,1 [8,4; 9,8] · 3/3 köken |
| FIFO - G | yaşam turu | +10,7 [8,8; 12,6] · 3/3 köken | +7,3 [5,4; 9,3] · 3/3 köken |
| G - BASTAN | 6 ara puan | -4,3 [-4,7; -3,9] · 0/3 köken | -3,3 [-4,0; -2,6] · 0/3 köken |
| G - BASTAN | yaşam turu | -4,6 [-6,4; -2,8] · 0/3 köken | -3,1 [-5,1; -1,1] · 1/3 köken |
| G - KUCUK | 6 ara puan | +5,9 [5,5; 6,2] · 3/3 köken | +8,5 [8,0; 9,0] · 3/3 köken |
| G - KUCUK | yaşam turu | +9,5 [7,0; 12,1] · 3/3 köken | +22,6 [19,1; 26,2] · 3/3 köken |
| G - RAST | 6 ara puan | +0,4 [0,0; 0,7] · 1/3 köken | +4,6 [4,1; 5,1] · 3/3 köken |
| G - RAST | yaşam turu | +2,1 [0,3; 3,9] · 1/3 köken | +13,5 [10,4; 16,6] · 3/3 köken |
| Q - K | eğri alanı | +0,2 [0,0; 0,3] · 1/3 köken | -1,3 [-1,5; -1,0] · 0/3 köken |
| Q - M | eğri alanı | -0,1 [-0,2; 0,1] · 1/3 köken | +0,1 [-0,2; 0,3] · 2/3 köken |
| Q - QK | eğri alanı | 0,0 [-0,2; 0,2] · 1/3 köken | - |
| Q - QZ | eğri alanı | +0,6 [0,3; 0,8] · 3/3 köken | - |
| Q - S | eğri alanı | +0,3 [0,2; 0,5] · 2/3 köken | -0,2 [-0,4; 0,1] · 2/3 köken |

**O > N > O ve O > N > N: ortalamalar**

| Kol | Ölçü | başlangıç | N sonunda | O'ya dönüp 256 tur | N'de 256 tur daha |
|---|---|---|---|---|---|
| sabit eski pay | N 6 ara % | 53,5 | 77,8 | 74,5 | 77,8 |
| sabit eski pay | O 4 ara % | 87,1 | 90,1 | 90,5 | 90,3 |
| sabit eski pay | O 6 ara % | 81,2 | 83,7 | 85,4 | 84,1 |
| sabit eski pay | N yaşam | 74,9 | 126,0 | 122,2 | 126,6 |
| sabit eski pay | O yaşam | 127,2 | 127,1 | 127,6 | 127,4 |
| eski tekrar kapalı | N 6 ara % | 53,5 | 65,0 | 62,3 | 66,0 |
| eski tekrar kapalı | O 4 ara % | 87,1 | 60,2 | 68,5 | 60,2 |
| eski tekrar kapalı | O 6 ara % | 81,2 | 56,7 | 65,4 | 57,1 |
| eski tekrar kapalı | N yaşam | 74,9 | 114,7 | 107,6 | 118,3 |
| eski tekrar kapalı | O yaşam | 127,2 | 85,2 | 114,8 | 85,5 |
| öğrenen saklama, tek banka | N 6 ara % | 53,5 | 66,1 | 63,9 | 65,4 |
| öğrenen saklama, tek banka | O 4 ara % | 87,1 | 63,8 | 71,5 | 64,0 |
| öğrenen saklama, tek banka | O 6 ara % | 81,2 | 61,6 | 68,0 | 60,2 |
| öğrenen saklama, tek banka | N yaşam | 74,9 | 117,0 | 113,6 | 118,4 |
| öğrenen saklama, tek banka | O yaşam | 127,2 | 95,9 | 119,2 | 98,7 |

Sabit payda öğrenci bazında ihlaller: yok.

TEST004 görevinin 6 arasında 3 puandan fazla kayıp (ölçüt dışında, sabit pay): yok.

**Bankada ne tutuldu? (tarama ve doğrulama ortalaması)**

| Kol | eşsiz sunulan | ortalama yaş | bir kaydın en çok sunumu | düşük stok % | olumlu % | en az görülen bağlam % | sonucu doğru yönü gösteren % (dış ölçüm) | eski kayıt % |
|---|---|---|---|---|---|---|---|---|
| FIFO son 64 tur | 1019,7 | 31,5 | 20,4 | 6,3 | 67,7 | 7,5 | 77,9 | 0,0 |
| R rezervuar 64 | 235,0 | 292,1 | 160,9 | 8,2 | 62,6 | 7,1 | 76,4 | 0,0 |
| P sabit kural 64 | 1018,9 | 35,9 | 17,4 | 4,6 | 81,0 | 7,0 | 85,0 | 0,0 |
| M öğrenen seçici 64 | 991,6 | 37,9 | 20,9 | 5,1 | 70,0 | 7,1 | 79,5 | 0,0 |
| M0 seçici öğrenmesi kapalı | 946,0 | 63,7 | 72,7 | 5,8 | 67,6 | 7,1 | 78,4 | 0,0 |
| Tam banka 1024 | 961,0 | 291,5 | 107,2 | 7,0 | 64,1 | 10,3 | 76,8 | 0,0 |
| eski tekrar kapalı | 1015,3 | 79,4 | 36,1 | 7,9 | 62,0 | 9,0 | 76,3 | 0,0 |
| öğrenen saklama, tek banka | 1013,9 | 82,2 | 25,7 | 6,8 | 63,0 | 8,9 | 77,2 | 1,3 |
| rastgele saklama, tek banka | 974,0 | 133,5 | 85,3 | 6,2 | 65,7 | 8,6 | 77,5 | 7,0 |
| Q gerçek Qwen tepkisi | 978,3 | 39,5 | 22,2 | 4,9 | 67,1 | 7,1 | 78,4 | 0,0 |
| K rastgele olay kodu | 998,0 | 36,3 | 19,6 | 5,0 | 70,1 | 7,0 | 79,4 | 0,0 |
| S basit sonuç özellikleri | 985,8 | 38,6 | 21,8 | 6,4 | 68,1 | 7,0 | 79,1 | 0,0 |

**M'nin öğrendiği ağırlıklar: artı değer kaydı tutmaya, eksi değer çıkarmaya iter (ortalama ve işareti artı olan öğrenci)**

| Özellik | ortalama | artı |
|---|---|---|
| yazılırkenki mutlak hata | 0,081 | 12/18 |
| sonuç | -0,028 | 7/18 |
| sonuç x beklenti | 0,108 | 13/18 |
| düşük stok | -0,043 | 5/18 |
| ihtiyaç | 0,002 | 10/18 |
| yaş | -0,003 | 11/18 |
| sunum sayısı | 0,000 | 8/18 |
| güncel mutlak hata | -0,203 | 2/18 |
| benzer bağlam yoğunluğu | -0,014 | 10/18 |
| ortalama mutlak karar farkı | -0,186 | 2/18 |
| unutma basıncı (sonda) | 7,98 | - |

**Çevrimdışı eşlenmiş kontrol: FIFO kolunun yaşadığı aynı kararlar ve sonuçlar, yalnız tutma değişir (Z1, 6 ara %)**

| Tutma | 431-A | 431-B | 719-A | 719-B | 1013-A | 1013-B | ortalama |
|---|---|---|---|---|---|---|---|
| FIFO | 82,6 | 81,1 | 84,4 | 71,2 | 73,2 | 75,3 | 78,0 |
| P | 80,5 | 83,5 | 92,3 | 75,7 | 77,8 | 91,2 | 83,5 |
| M | 76,4 | 79,2 | 85,1 | 69,6 | 78,5 | 81,1 | 78,3 |
| M0 | 77,7 | 73,2 | 80,4 | 65,5 | 73,3 | 72,3 | 73,7 |

**Kapasite kontrolü (üç öğrenci, Z1, 6 ara %)**

| Kol | 16 | 64 | 256 |
|---|---|---|---|
| FIFO | 77,2 | 75,7 | 76,5 |
| M | 71,6 | 77,1 | 78,4 |

**Bağlantı açılma turları (G)**

| Öğrenci | ikişer birimin açıldığı turlar |
|---|---|
| 1013-A-Z1 | 144, 352 |
| 1013-A-Z2 | 112, 272 |
| 1013-A-Z3 | 160, 272 |
| 1013-B-Z1 | 144, 464 |
| 1013-B-Z2 | 96, 272 |
| 1013-B-Z3 | 128, 288 |
| 431-A-Z1 | 80, 176 |
| 431-A-Z2 | 80, 192 |
| 431-A-Z3 | 192, 320 |
| 431-B-Z1 | 144, 320 |
| 431-B-Z2 | 80, 176 |
| 431-B-Z3 | 304, 416 |
| 719-A-Z1 | 160, 352 |
| 719-A-Z2 | 112, 304 |
| 719-A-Z3 | 80, 208 |
| 719-B-Z1 | 176, 384 |
| 719-B-Z2 | 176, 336 |
| 719-B-Z3 | 96, 224 |

Değişmeyen O çevresinde açılma sayısı, ağ sırasıyla: 0, 1, 0, 1, 1, 0.

**D ailesi (TEST005 D başlangıcı, farklı eğitim geçmişi; yalnız 194 sayı, Z1)**

| Ağ | başlangıç N 6 | sonra N 6 | başlangıç O 6 | sonra O 6 |
|---|---|---|---|---|
| 431-A | 52,6 | 72,3 | 95,2 | 95,4 |
| 431-B | 40,6 | 53,4 | 63,9 | 63,5 |
| 719-A | 55,8 | 64,6 | 88,9 | 87,3 |
| 719-B | 53,3 | 61,4 | 79,0 | 79,1 |
| 1013-A | 51,2 | 51,0 | 59,1 | 56,0 |
| 1013-B | 49,5 | 71,9 | 95,3 | 95,8 |

**Eğri panelinde %65'e ilk ulaşılan ölçüm noktası (18 öğrenci)**

| Kol | ulaşan | ortanca tur |
|---|---|---|
| K rastgele olay kodu | 18 | 512 |
| M öğrenen seçici 64 | 18 | 512 |
| Q gerçek Qwen tepkisi | 18 | 512 |
| S basit sonuç özellikleri | 18 | 512 |

## Yenilik notu

- Bilinen yöntemler: FIFO ve rezervuar bankası, deneyim tekrarı, hataya göre öncelik, sınıra gelince ağ genişletme, Page'in birikimli toplam (CUSUM) değişim denetimi, eski çıktıya bağlı tekrar (dark experience replay ve öğrenmeyi unutmama ailesi), doğrusal ridge regresyonu.
- Bu projede eklenen seçici kuralı: v = w·φ - ρ·n/15. w, bir devrede sunulan kayıtların u_i = <g_i, Σ_j (y_j - ȳ) e_j h_j> değerini öngörür; g_i kaydın son kat türevi, toplam ise bir sonraki devrenin henüz eğitime girmemiş gerçek turlarıdır. ρ, taze hata ile banka hatası arasındaki farkla artar. En yakın bilinen alternatifler: türev uyumuna dayalı örnek seçimi ve öncelikli tekrar. Ayıracak deney: aynı yazma sırasında u yerine g_i'nin büyüklüğünü kullanan eş ve ρ'nun sabit tutulduğu eş.
- Bu projede eklenen bağlama kuralı: gecikmiş toplu sonuçla yaşanmış eski turda, gürültülü sonucu yeniden öğretmek yerine öğrencinin aynı üç kararındaki eski farkını (m - m0)² ile korumak. Ayıracak kontrol bu koşuda vardır: SONUC kolu, aynı kayıtlar ve sunum sayısı, hedef yazılı sonuç.
- Literatür taranmadı; bu kurallar için öncelik veya ilk olma iddiası yoktur.
- Elenen fikirler (tasarım ağlarında): faydayı hata azalmasıyla ölçmek (zor ve gürültülü kaydı seçti, FIFO'nun 10 puan altında), yalnız büyük hatalı veya yalnız küçük hatalı kaydı tutmak, bağlam dengeli FIFO, yeni bağlantıyı geri gelen hatanın ana yönüne kurmak (rastgele girişten ayrılmadı), son 128 turun ortalama hatasına bakan tetik (değişmeyen çevrede 24 ağın 18'inde gereksiz açılma), eski kaydı yalnız yazılı sonucuyla tekrar etmek (eski çevrede 6 ara %78'den %64-68'e düştü).

## Sınırlar

- Üç bağımsız eğitim kökeni vardır. Dünya, başlangıç ve sıra tekrarları yeni köken sayılmaz. %95 aralıkları yalnız önek veya yaşam bölümü seçimini kapsar; köken ve koşu belirsizliğini kapsamaz.
- Tek koşular oynaktır: tasarım ağlarında yuvarlama düzeyindeki bir fark bile tek öğrencinin sonucunu 10 puandan fazla değiştirebildi. Bu yüzden tek ağ sayıları değil, eşlenmiş ortalamalar ve köken tutarlılığı okunmalı.
- N çevresi yapaydır: aynı işaret sözlüğü, ikinci bir zemin gözlemi. O'dan farkı gözlenebilir; öğrenci için çevre değişimini tanıma sorunu bu testte kolaydır.
- Eski payın hedefi öğrencinin TEST006 başındaki kendi karar farkıdır. Yeni bilgi vermez ama 96 kayıtlık sabit yer ve her güncellemede 8 sunum ister. TEST004 aralarındaki kayıplar ayrı tabloda verilir.
- Öğrenen seçicinin özellikleri, fayda tanımı ve basınç denetimi elle tasarlandı; öğrenilen yalnız ağırlıkları ve basıncın değeridir. Bağlantı açma eşiği de elle konmuştur, ağın bulduğu bir kural değildir.
- Fayda, birinci dereceden bir yaklaşımdır: son katta türev ile sonraki turların eylem-sonuç kanıtının uyumu. Tek gürültülü sonuç yüzünden zayıf bir sinyaldir.
- Qwen tablosu sabittir ve yalnız kaynak ile sonuç bilgisini taşır; ajana yeni bilgi veremez. Arşiv yeni zemin ilişkisini temsil etmez. Sonuç biyolojik amigdala iddiası değildir.
- R1, QK, QZ, çevrimdışı kontrol ve farklı kapasiteler yalnız tarama kümesinin bir bölümünde koştu. D ailesinin eğitim geçmişi C'den farklıdır; ikisinin farkı mimari farkı sayılmaz.
- Bölüm 128 turda kesilir; iyi politikaların yaşam farkı bu tavanla sıkışır.

Süre 2303 sn (yalnız son oturum), birim başına en yüksek bellek 188 MB. Eğitimde toplam 331776 yaşam turu, 995328 karar yaşandı; başlangıçtaki 48 ağ TEST005 sayılarını birebir verdi.

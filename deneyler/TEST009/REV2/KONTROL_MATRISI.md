# Kontrol matrisi

| Açıklama | Beklenen belirti | Çürütecek ölçüm | Eş | Sonraki karar |
|---|---|---|---|---|
| Kaybın bir bölümü yeni öğrenme değil, yavaş ortalamanın hızlı ağırlığa yaklaşması | Yalnız ortalama dalında kalıcı ağırlık düşer | Kalıcı ağırlık sabit kalır | Tam dondurma, analitik sonuç | Durunca ortalama da durmalı |
| Moment ağı sıfır gradyanda oynatıyor | Yalnız moment dalında hızlı ağırlık düşer | Hızlı ağırlık sabit | Moment sıfır | Kapanışta moment sıfırlanmalı |
| Taze gürültü çekirdeği sürüklüyor | Yalnız çekirdek hareket edince N düşer, çekirdek dışında düşmez | Fark yok | Aynı geçmiş ve kapalı döngü | Çekirdeği koruyan ya da durduran kural |
| Kayıp tek bir tensör ailesinde | Bir ailenin geri takılması kaybın çoğunu getirir | Aynı sayıda rastgele koordinat aynı işi görür | Aynı sayı, aynı boy, yarı geri alma | Yerel koruma yerine bütün çekirdek |
| Yalnız küçük adım yarıyor | YARIM ve ESNORM, KAPI ve SEC kadar iyi | Belirgin geride | YARIM, ESNORM | Seçicilik iddiası düşer |
| Yalnız az güncelleme yarıyor | RAST, KAPI kadar iyi | RAST N1'de geride | Aynı öğrencide aynı sayı | Zamanlama iddiası düşer |
| Kanıtın içeriği önemsiz | KARIS, KAPI kadar iyi | KARIS N1'de geride | Bağ karıştırma | Kapı iddiası düşer |
| Ham hata yeter | HATA gürültüde kapalı kalır | Gürültüde açık | HATA | Çelişki kanıtı gereksiz |
| Sürekli donup az unutuyor | Kural değişince açılmaz, uyum HEPSI'den geri | Açılır, uyum eş | Kural değişimi, 9. kapı | Aday elenir |
| Hatırlama değil hızlı yeniden öğrenme | N2'nin 0. turu düşük, sonrası hızlı | 0. tur N1'e yakın | Sıfır güncellemeli ölçüm | Ayrı yazılır |
| Geçici iz taşıyor | Geçici iz silinince N düşer | Aynı kalır | IKI okumaları, ayrı süreç | Geçici uyum sayılır |
| Yeni denklem süs | Doluluk çıkarılınca kararlar değişmez | Çok karar değişir | Çıkar, boz, sıfırla, geri tak | Mimari iddia düşer |
| Kökene özgü | Yeni kökenlerde yön değişir | Yön aynı | Üç yeni köken | Genelleme yazılmaz |

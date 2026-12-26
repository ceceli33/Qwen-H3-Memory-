# TEST009 REV2 · Kısa doğrulama sonuçları

**KAPI, eski göreve dönüldüğünde yeni beceriyi 12 eşleşmenin 11’inde sürekli öğrenen HEPSI’den daha iyi korudu.** D1’de unutmayı azaltma avantajı hedefin biraz altında kaldı. D2’de ilk öğrenme zayıfladı. Başarı için her iki gruptaki tüm ölçütler gerekliydi. 42 aşamanın 30’u bu kısa koşunun dışında kaldığı için tam deney kararı verilmedi.

## Yeni beceri doğruluğu

N1 yeni görevin ilk döneminin, O2 eski göreve dönüşün, N2 ise yeni göreve ikinci geçişin sonundaki ölçümdür. Tablodaki üç ölçüm de yeni görevdeki altı ara işaretli sınamayı gösterir. Yalnız kalıcı ağırlıklar kullanıldı. Son sütun, O2’de aynı grubun HEPSI koluna göre farkı gösterir.

| Grup | Öğrenme kuralı | N1 (%) | O2 (%) | N2 (%) | O2 farkı (puan) |
|---|---|---:|---:|---:|---:|
| D1 | HEPSI | 76,02 | 72,15 | 80,91 | 0 |
| D1 | OLG | 78,80 | 76,76 | 84,57 | +4,61 |
| D1 | P | 78,38 | 73,74 | 82,81 | +1,58 |
| D1 | KAPI | 80,22 | 79,28 | 82,02 | +7,13 |
| D2 | HEPSI | 78,53 | 69,31 | 78,64 | 0 |
| D2 | OLG | 74,42 | 74,77 | 78,52 | +5,46 |
| D2 | P | 77,30 | 74,64 | 81,51 | +5,33 |
| D2 | KAPI | 74,89 | 75,95 | 79,77 | +6,65 |

OLG önceki deneydeki olgunlaşan bellek, P hataya göre öğrenme hızını değiştiren karşılaştırma koludur. KAPI, tutarlı karşı kanıt biriktiğinde güncellemeyi açar. Farklar yuvarlamadan önce hesaplandı.

## Hangi iki hedef kaçtı?

- **D1** grubunda N1’den O2’ye HEPSI 3,866 puan, KAPI 0,941 puan kaybetti. Kayıptaki iyileşme 2,924 puan oldu. Eşik en az 3 puandı.
- **D2** grubunda KAPI ilk öğrenmede HEPSI’nin 3,649 puan gerisinde kaldı. İzin verilen en büyük fark 2 puandı. O2’deki avantaj bu ilk maliyeti ortadan kaldırmıyor.

Her grupta üç köken ve köken başına iki dünya kullanıldı. Bunlar 12 bağımsız köken sayılmaz. D1’de bölüm uzunlukları 256, 1024, 1024 ve 1024 turdu. D2’de bir kez üretilen 144, 864, 912 ve 832 turluk takvim altı öğrenciye de uygulandı. Gruplar başlangıç ağı ve olay sırası bakımından da farklıydı. D2’deki gerilemenin nedenini ayırmak için aynı ağ ve olaylarla yalnızca öğrenme kapısının açılma zamanını değiştiren bir kontrol gerekir.

[Sayılar](sonuc.json) dosyasında `h_` sürekli öğrenen HEPSI kolunu, `esler` kimliksiz eşleştirilmiş puanları, `kapi` eşik sonuçlarını gösterir. Yaşam farkları tur, TEST001 sayıları 64 üzerinden doğru sayısıdır. Özel arşiv ve ağırlıklar dağıtıma dahil edilmedi.

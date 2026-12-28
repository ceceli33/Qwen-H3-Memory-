# 101–110 · T40 öncesi sınırlı CPU pilotu

28 Aralık 2026. Sınama başlamadan seçilen program. Ana soru, beş girişli QHM 100 nöronunun geçmişten seçtiği bir yolu, T28'in çelişen kararlarında kullanmanın karma görevde su oranını artırıp artırmadığı. Yardımcı her adımda yalnız seçilen sonuca erişir. AVUL'un iki seçenekli kapalı döngüsü ve keşif kuralı korunur. Sıfırdan AVUL eğitimi, GPU ve kalıcı güncelleme yok.

| No | Otomatik aşama |
|---|---|
| 101 | AVUL T40 kaynak kilitleri, sekiz T28/T39 çifti ve yükle-kaydet denetimi |
| 102 | QHM 100 imzalı eşik nöronu için 32 × 32 doğruluk tablosu ve bağımsız sabit/gürültü/tersleme deneyi |
| 103 | Eklenti kapalıyken 8 kökte tarihsel ana karma dünyayı özgün rollout ve kayıtla karşılaştır |
| 104 | Seçilmeyen sonuçları ters çevir, kaynakları aynala, yarıda durum kopyala. Kararlar ve öğrenme durumunu denetle |
| 105 | Yeni A kümesi, 8 kök × 2048 karma adım, üç kol |
| 106 | Yeni B kümesi, aynı büyüklük ve yöntem, yeni rastgele bant |
| 107 | Sabit ve daha önce karşılaşılan ilişkiler, iki küme, 1024’er adım |
| 108 | Bağımsız gürültü ve yanlı gürültü, iki küme, 1024’er adım |
| 109 | Güçlü ve zayıf ek ilişki, her biri 2048 adım, iki küme |
| 110 | Eşli farklar, işlem süresi, kaynak bütünlüğü, pilot kararı |

Yeni dünya tohumu 11010001 veya 11020001 + 100 × görev sırası + kök sırası. Görev sırası mix, stable, prior, null, biased, additive, weakadditive. Kökler 8701–8708. A ve B aynı köklerin farklı dünyalarıdır. Her kol aynı banttan kendi kararlarına göre öğrenir. Kollar T28, T28 + QHM oylaması, T28 + oylamasız aynı toplam kanıt. Sabit eşikler ve katsayılar bridge.c içinde. Ölçülen sonuçlardan sonra ayar yapılmayacak.

Pilot işareti için 101–104 kontrolleri ve her iki kümede karma su farkı en az +1 yüzde puan, en az 6/8 pozitif kök, karma Brier artışı en çok 0,005 gerekli. Eski görev koruması ayrıca her kümede stable ve prior kaybı en çok 1 puan. Gürültüde her kümede ve görevde müdahale oranı en çok %10 (iki eylemden en az birinin puanı değişen adım). Bütçe koşulu karma iki küme birleştirildiğinde ortanca eşli işlemci süre oranı en çok 1,20 ve C durumu en çok 1 KiB. Beşli oylamaya özgü katkı için her iki kümede oylamasız rakibe en az +0,5 puan ve 6/8 pozitif kök aranır. Diğer ölçüler tanısal. Bu eşikler AVUL'un resmi terfi koşulları değildir.

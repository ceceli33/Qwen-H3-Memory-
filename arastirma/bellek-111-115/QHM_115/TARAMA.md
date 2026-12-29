# QHM 115 · Geçmiş taraması ve ikinci plan

29 Aralık 2026. Başlangıç planı hızlı yanıtı kalıcı yazımdan ayırmak, seçimi sonuçtan öğrenmek, uyku sırasında çelişkileri incelemek, önemi güvenle karıştırmamak ve eski değeri korumaktı. Önce mimari, geçmiş deneyler ve kırmızı takım görevlerini alan üç ayrı yazılım ajanı depolardaki önceki kod ve sonuçları aradı. Bulgular ana deney ile bağımsız kolların planları yazılmadan önce karşılaştırıldı. Buradaki tarihsel sayılar eski deneylerin kendi görevlerindendir. Farklı deneylerin paydaları toplanmaz.

| Kaynak ve sabit GitHub sürümü | Eski bulgu | Planı nasıl değiştirdi? |
|---|---|---|
| ceceli33/Ba-larca • 8a01d3631db1eb71b6342ba522337463574c8ac9 • kayitlar/0001-0100/BAG-0001/bellek.py ve okuyucu/oku.c | DKA1 v2, 56 bileşen, 126 yuva. Programı QHM 111–114'ün incelenen dosyalarında bulamadık. | Asıl kod ve C okuyucu taşındı. Duyu kodu, karar anısı ve tam işlem belleği ayrı ölçüldü. |
| Aynı depo • BAG-0003/uyku ve BAG-0010/ani | Kısmi dönüşte her iki yönde tüm eski tabloyu uyandırmak 549 ve 571, yalnız çelişen bağları güncellemek 959 ve 968 doğru verdi. Yerel yedek 973 ve 977'ye çıkardı. Yön başına 1.024 eşleme. Aynı hatalı gözlemi tekrar etmek bağımsız tanık etkisi vermedi. | Yerel yedeksiz, tek yedekli ve toplu işlem ayrıldı. Kopya ve iki duyuya ortak yanlış eklendi. |
| ceceli33/Dibekgoz • 4fc8f063186b8bf0f178f379570fa4cb0c4af45e • okul/006B/Ders4A, Ders4B ve Ders4H | Bellek kapatılınca kazanım garanti değildi. Önemle seçilen tekrar gecikmede rastgeleyi geçmemişti. | Ağırlık dışında geçici kayıt bırakmayan bir kol ve eş bütçeli rastgele tekrar kondu. |
| ceceli33/Dibekgoz_0.1_-AVUL- • c04458953e65991dd704e478cd6232d01f33fbb8 • deneyler/seriler/T111-T120/kod/hipokampus.py, T141-T150/kod/ek150.py, T161-T170/kod/uyku17.py | Üç ayrı yolda sağlam kayıp 0/80 iken aynı yanıt üç defa kullanıldığında 74/80. Kalıcı seçimde sonraki sonuçla eski ve aday kaybı karşılaştırılıyor. | Yeniden prova gözlem sayısını artırmıyor. Kaynak kimliği, kopya ve gizlenmiş köken ayrı zorlandı. |
| ceceli33/Qwen-H3-Memory- • d5aaed993df992c5a7b88c553cd80cda907e4e27 • deneyler/TEST015/REV1 ve arastirma/dusuk-maliyet-61-100/91-100/engine.h | Eski ve yeni adayın karşılaştırılması eski başarıyı korurken dönüşlerde bedel doğurabiliyordu. | Aynı adresin ilk öğrenme, değişim, iki baskı dönemi ve dönüş başarısı birlikte sayıldı. |
| QHM 113 ve 114 • temel/ | Anlık genel isabet ile anıyı baskı altında tutmak ayrıştı. S ve hızlı yanıt uyuşunca yazma, araştırmacının koyduğu güçlü bir kuraldı. | Eski dört devre, 3B bağlantılar, gözlem bütçesi ve el kuralı korundu. 240 önceki sayım ve 114 eğitim kilidi doğrulandı. |

## Sınırlar

Tarama sırasında QHM ana deposunun birinci bölümü 110 ile bitiyordu. 111–114 deneylerinde bu serinin kaynakları kullanıldı. Aktarım DKA1 v2 olay belleğiyle sınırlı. BAG-0004’teki 16 baytlık işaret izi ve BAG-0011’deki ayrı içeriği kurtarma farklı işlerdir. Arşiv kişisel görüntü, ses, öğrenilmiş ağırlık veya ham günlük içermez.

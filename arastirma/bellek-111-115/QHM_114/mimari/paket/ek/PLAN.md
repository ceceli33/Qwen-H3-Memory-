# Ek sınama ön kaydı · Başlangıç ağırlıkları

Bu denetim ilk deneyden sonra tasarlandı. İlk tabloya eklenmez. Tek bir eğitim başlangıcındaki küçük farkın başka ilklemelerde de pozitif kalıp kalmadığını araştırır.

- Ana kaynağın SHA-256 özeti a87993509e772ca9ba9d93661e88332e357051e61b42a64290ed5b2d2ca9ec09.
- Ağırlık tohumları 7100 (ilk koşunun karşılığı), 7101, 7102, 7103. Her birinde aynı eğitim örnekleri, aynı geliştirme grubu, aynı örnek sırası ve aynı seçim kuralı kullanılır. En iyi eğitim geçişi her model için yeniden seçilir.
- Bütün ilklemelerde yeni A2 grubunda 1147700–1147763 ve B2 grubunda 1147764–1147827 kullanılır. Bunlar dünya tohumlarıdır. Her başlangıcın altı ortamı birlikte kalır. Aynı 128 dünya dört kez görüldüğü için 512 bağımsız dünya olarak sayılmaz.
- Her ilklemeyi ayrı raporla. İki grupta da dört devre eksi ortak çift farkının alt %95 sınırı sıfırı geçerse o başlatma genel isabet koşulunu karşılar. Üç yeni ilklemeye de taşınmadıkça bulguyu başlatmaya dayanıklı diye niteleme. Sabit isabeti, değişim isabetini ve çift yönü ayrıca değerlendir. Kolların hiçbiri sonradan elenmez.

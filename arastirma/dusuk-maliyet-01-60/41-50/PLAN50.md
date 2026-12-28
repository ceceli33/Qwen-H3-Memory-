# QHM 41–50 · Doğrulama planı

28 Aralık 2026. Yerel kayıt, dış ön kayıt yok. Geliştirmede 410510 başlangıçlı 48 yaşam kullanıldı. İlk pilot sonrası güncelleme sırası sabitlendi. İkinci pilot sonrası doğrudan komşulara da 1/8 olasılıkla dönme ve DENSE karşılaştırması eklendi. Ana testler iki ayrı 192 başlangıç kümesi, 41500101 ve 42500101. Her başlangıçta 8 koşul, 9 yöntem, 12.288 seçim ve içeride 1.229 keşif. Aynı başlangıçtaki koşullar ve evreler bağımsız sayılmaz. İki koşunun aynı tohumla tekrarı yeni kanıt sayılmaz. A, B, A evrelerinde sınırlar sırasıyla 3872–4320 ve 7968–8416 arasında.

## Mimari koşul

Her düğüm ilk iki halka komşusunu bilir, dörder ikili işareti kendisi biriktirir. 64 seçimde en çok iki arama isteği. Yanıt, tek eşin 4 × 64 bit geçmişi ve bir adres. İzlemede tek eşin tek bitinin 64 gözlemi. Bütün ağı gören bir aday seçici ya da eşleşme takvimi yasak. Ortak ödül, blok saati, doğrudan adresli taşıma ve eylem için oy toplama var. Adresler rastgele permüte edilir. Denetçi ve veri üretici gizli hedefleri görür. Kararda yalnız sunulan iki girdinin ilgili işaretleri ve keşif kuraları vardır. Öğrenme seçilmiş girdiyi ve seçilmiş ödülü alır. Merkezi taramasız keşif ve tümüyle dağıtık donanım ayrı iddialardır.

## Ölçütler

İki küme ayrı ayrı geçmeli. Ana yöntem LOCAL. Aynı ikilinin iki yönde taşınan aynı işaretli kopyası bir bağ sayılır, oylamada iki oy olabilir. Tam başarı istenen işaretli çiftler kümesine eksiksiz ve fazlasız eşitlik. Esas ölçü değişim evresi B'nin **son güncellemesi**. Üç evreyi aynı dünyada doğru bitirme, gecikme ve erken ödül ayrıca verilecek.

1. Mimari denetimde ters işlem sırası, adres etiketlerinin permütasyonu, iki kopuk bileşen ve normal/olay temelli kararların tüm kontrolleri geçmeli. Halka karşısındaki tek güçlü çiftte B sonu ≥%90, FIXED ve SHAM en çok %5. B son 1024'te tüm oyları eşitlik kurasıyla susturmanın etkisi ≥9 yüzde puan.
2. Tek zayıf çiftin uyumu %64. LOCAL B sonu ≥%75 ve BRIEF'ten ≥40 yüzde puan iyi. Tam gürültü yaşamı boyunca en az bir açılma ≤%8. Geçici 256 adımlık sahte sinyalde açılmalar ve son durum ayrıca gösterilecek. Geçici sinyali hiç kullanmama iddiası yok.
3. İki karşılıklı uzak çift aynı anda değişirken B sonunda tam eşleşme ≥%70, son 1024'te müdahale etkisi ≥6 puan. Bir çift kaybolunca eski ikinci bağın B sonu etkinliği ≤%5, ilk bağın korunması ≥%85, son A sonunda iki doğru bağ ≥%70. Serbest konum ve ortak uç ayrıca raporlanacak.
4. İki iş yükünde EVENT ve LOCAL aynı kararlar. EVENT ortanca süreleri LOCAL ve aynı doğrulamalı geniş arama DENSE'ten düşük olmalı. Önceki tek bağ WEAVE'in durum ve süresini geçme ayrı hedef. 16 adet hazır dünya, 1 ısınma + 9 dönüşümlü zaman turu. İletişim miktarı ayrı, fiziksel enerji ölçülmüyor.

Ana çalışma dışında üç ajanın bağımsız tanıları kendi dosyalarında tanımlıdır. Ana ağ için keşif, kimlik ve doğrulama kanıtı yerine geçmezler. Sonuçlar sentetik CPU deneyidir.

# QHM TEST004 deney planı (REV1)

Bu plan ve kod, gerçek altı ağda herhangi bir öğrenme sonucu görülmeden kilitlendi. Mimari ve öğrenme hızları ayrı tasarım kökenlerinde (11-83 ve 101-116) seçildi; ayrıntı MIMARI_KARARI.md içindedir.

## Soru

Ağ, TEST003'teki dış dönüşüm verilmeden, yalnız kendi seçtiği eylemlerin doğal sonucundan öğrenerek uzun gecikmedeki kararını düzeltebiliyor mu? Çözüm ayrılmış örneklerde, daha uzun gecikmelerde ve temiz açılışta sürüyor mu?

## Kaynak ve başlangıç

TEST002 `58edbad9bb9584b1/K0001-e50fe246` koşusunun altı YENI_AG ağı (431, 719, 1013; A ve B). Her iki TAMAM.json özeti, okunan her dosya ve ortak kod parçaları doğrulanır. Eski görev 384/384, uzun panel 491/481/364 ve altı ağın 2-6 ara sayıları TEST003 kaydıyla birebir tutmazsa koşu tanı kaydı bırakıp durur.

## Kollar

| Kol | Öğrenen bağlantı | Sayı |
|---|---|---|
| A | yok, donmuş ebeveyn | 0 |
| B | yalnız eylem çıkışı | 98 |
| C | mevcut ağın tamamı | 9586 |
| D | asıl aday: iki birimli düzeltici geri besleme yolu, eski ağırlıkların tamamı sabit | 194 |
| Y | D ile aynı yapı, zamanda geriye yayılım yerine yerel iz kuralı | 194 |
| E | D yapısı, öğrenme kapalı; aynı yaşam | 0 |
| F, FB, FC, FY | D, B, C, Y ile aynı bütçe; sonuç 32'lik blok içinde karıştırılır | aynı |
| R | TEST003 dış dönüşümü, yalnız referans | - |

D: her işaretten sonra `a = tanh(h K + c)`, `h ← h + a Y`. Y sıfırdan başlar; ilk kararlar ebeveynle birebir aynıdır. Yol her adımda aynıdır; adım numarası, kalan süre veya işaret kimliği görmez.

Öğrenme: yapılan eylemin gerçekleşen sonucunu tahmin eden lojistik kayıp, Adam, kırpma 1. Hızlar B 0,1; C 0,004; D 0,02; Y 0,005. Özdenetimli sinyal ve öğretmen etiketi yoktur.

## Deneyim

- 1536 gerçek karar; 4, 5 ve 6 aradan 512'şer. İki bağımsız sıra. Köken, dünya ve kollar aynı dış sırayı ve aynı rastgele sayıları görür.
- 32'lik blok: gözle, karar ver (%10 rastgele keşif), sonucu yaşa. Tüketilen stok korunduysa +1, azaldıysa -1. Seçilmeyen kapının sonucu hesaplanmaz. Ölümde çevre sıfırlanır, ağırlıklar kalır.
- Blok başına 8 güncelleme; her biri kendi son 256 deneyiminden 24 ve bütün kollarda aynı 32 eski TEST001 kaydından 8 örnek kullanır. Toplam 384 güncelleme.
- İki kapılı kesin görevde eylem ile sonucun çarpımı doğru kapıyı verir. Bu yüzden gerçek sonuçlu kolların öğrenme sinyali aynıdır; deneyimden öğrenme iddiası bu sınırda tutulur.

## Veri bölmesi

İlk dört nötr işaretin 256 öneği sabit tohumla 128 eğitim, 32 geliştirme, 96 değerlendirme olarak ayrılır. Bir öneğin bütün devamları, işaret değişimleri ve A/B eşleri aynı bölmededir. 4-6 ara değerlendirmesi 768, 3072 ve 12288 örnektir; bunlar güncellemelere girmez ama TEST003 tarafından tanı için taranmıştı. 7 ve 8 ara: değerlendirme öneklerinden, TEST003 örnekleri dışlanarak 256'şar ara dizi x 8. 2-3 ara tam evrendir ve yalnız koruma için bildirilir. Kapalı TEST001 görevi 64 örnektir.

## Ölçüm

Ana ölçüm, yalnız ağırlık dosyası ve ham işaretlerle açılan ayrı Python sürecinden gelir. Ek olarak: ihtiyaç, ilk, son ve ihtiyaç+ilk çevirme çiftleri; 0, 32, 64, 128, 256, 512, 1536 deneyimde eğri; yolu kapatma, ilk haline döndürme, geri yükleme, yalnız son işarette açma ve kapatma; C için gövde/çıkış çaprazı; TEST003 sondaları; 32 bölüm x en çok 64 geçitlik donuk yaşam. Güven aralıkları önek gruplarını veya yaşam bölümlerini 2000 kez eşlenmiş örnekler. Eğri ve değerlendirme öğrenmeyi, durmayı veya seçimi etkilemez.

## Karar kuralları

B, C, D ve Y için ayrı ayrı; odak ağ 1013-B, iki sıranın ikisi de sağlamalı.

1. **Kazanım:** 6 arada temiz doğruluk en az %80, ebeveyne göre en az 20 puan artış, ihtiyaç çiftlerinde en az %70 birlikte doğru, bütün ağlarda temiz açılış kararları birebir aynı. Aynı değilse GEÇERSİZ.
2. **Sonuç katkısı:** kendi karıştırılmış eşinden 6 arada en az 10 puan fazla. Karıştırılmış eşin ebeveyne göre değişimi ayrıca yazılır.
3. **Ek değer (D ve Y):** B ve C'nin iyisinden en az 5 puan fazla; ya da başarıya (6 arada %80 ve ihtiyaç çiftinde %70, sonraki bütün noktalarda korunarak) B ve C'nin her birinin en çok yarısı kadar deneyimle ulaşma.
4. **Koruma:** her ağ ve sırada eski görev en az 60/64; bütün ağlarda 4 arada ve 1013-B dışındaki beş ağda 6 arada düşüş en çok 3 puan.
5. **Görülmeyen uzunluk:** 1013-B'de 7 ve 8 aranın her birinde ebeveyne göre en az 10 puan artış.

Yaşam farkları ayrı verilir. Eksik birim BELİRSİZ yazılır. Hükümler tek bir sonuç altında birleştirilmez ve sonuç görüldükten sonra değiştirilmez.

## Bütçe ve durma

12 birim (6 ağ x 2 sıra) sırayla tamamlanır; erken durma ve kontrol noktası seçimi yoktur. Kesilen koşu kaydedilmiş birimleri korur, yarım birimi aynı tohumlarla baştan yapar. GPU, Qwen ve dış servis kullanılmaz. Hiçbir ağ ana öğrenciye terfi ettirilmez.
